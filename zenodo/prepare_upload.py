"""Package the redistributable ODRA datasets for a Zenodo deposit.

Only the datasets whose licence permits redistribution of a modified version are packaged.
The rest are analysed in this repository but never shared; their rebuild scripts are in
processing/build/ instead. The script refuses to package anything outside the permitted tier,
so a licence change in datasets.yaml is the only way to alter what ships.

Each dataset becomes its own zip so a user can take VIDIMU at 5 MB without downloading
HGAG-DATA at 740 MB. Alongside them go the registry, the licence notice and the cleaning
documentation, plus a manifest listing every file with its size and SHA-256.

    python zenodo/prepare_upload.py
    python zenodo/prepare_upload.py --out D:/odra-zenodo
"""
import argparse
import hashlib
import json
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from odra import io, metadata

ROOT = metadata.ROOT
DEFAULT_OUT = os.path.join(ROOT, "zenodo", "upload")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    included = metadata.datasets(redistribution="included")
    withheld = [k for k in metadata.datasets() if k not in included]
    print("packaging %d datasets; withholding %d whose licence does not permit resharing\n"
          % (len(included), len(withheld)))

    manifest = {"version": metadata.load_registry()["meta"]["version"],
                "included": [], "withheld": []}

    for key in included:
        meta = metadata.dataset(key)
        data_path, reps_path = io.paths(key)
        if not (os.path.exists(data_path) and os.path.exists(reps_path)):
            print("%-24s SKIPPED, files not present in %s" % (key, io.DATA_DIR))
            continue
        zip_path = os.path.join(args.out, "%s-ODRAadjusted.zip" % key)
        notice = (
            "%s, harmonised for ODRA.\n\n"
            "This is a reformatted copy of a dataset published by other researchers. It is\n"
            "not an original data collection and it does not replace the original release.\n"
            "Cite the original authors.\n\n"
            "  source   %s\n  doi      %s\n  licence  %s\n\n"
            "Changes made to the original are documented in\n"
            "docs/dataset-cleaning-instructions.md in the ODRA-Harmonization repository.\n"
            % (meta["display"], meta.get("source_url") or "see the paper",
               meta.get("doi") or "none", meta["licence"]))
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            zf.write(data_path, os.path.basename(data_path))
            zf.write(reps_path, os.path.basename(reps_path))
            zf.writestr("%s-README.txt" % key, notice)
        raw = os.path.getsize(data_path) + os.path.getsize(reps_path)
        packed = os.path.getsize(zip_path)
        manifest["included"].append({
            "dataset": key, "file": os.path.basename(zip_path),
            "licence": meta["licence"], "doi": meta.get("doi"),
            "bytes": packed, "sha256": sha256(zip_path)})
        print("%-24s %7.1f MB -> %6.1f MB  (%s)"
              % (key, raw / 1e6, packed / 1e6, meta["licence"]))

    for key in withheld:
        meta = metadata.dataset(key)
        manifest["withheld"].append({
            "dataset": key, "licence": meta["licence"],
            "reason": meta.get("redistribution_reason",
                               "no licence is attached to the source, so the right to "
                               "reshare a modified copy was never granted"),
            "source_url": meta.get("source_url"),
            "rebuild_with": "processing/build/"})

    for extra in ("datasets.yaml", "README.md", "LICENSE",
                  os.path.join("docs", "dataset-cleaning-instructions.md")):
        src = os.path.join(ROOT, extra)
        if os.path.exists(src):
            dst = os.path.join(args.out, os.path.basename(extra))
            with open(src, "rb") as a, open(dst, "wb") as b:
                b.write(a.read())

    with open(os.path.join(args.out, "MANIFEST.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1)

    total = sum(f["bytes"] for f in manifest["included"])
    print("\n%d zips, %.0f MB total, written to %s"
          % (len(manifest["included"]), total / 1e6, args.out))
    print("Withheld, rebuild scripts provided instead: %s"
          % ", ".join(f["dataset"] for f in manifest["withheld"]))


if __name__ == "__main__":
    main()
