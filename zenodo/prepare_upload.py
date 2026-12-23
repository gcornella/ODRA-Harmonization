"""Package the ODRA datasets that may be shared, for the data record.

Two tiers of datasets.yaml ship: `included`, whose open license permits sharing a modified
version, and `permission`, whose authors agreed in writing. The rest are analyzed in this
repository but never shared; their rebuild scripts are in processing/build/. The script
packages nothing outside those two tiers, so datasets.yaml is the only way to alter what ships.

Each dataset becomes its own zip, so a user can take VIDIMU at 5 MB without downloading
HGAG-DATA at 740 MB. A zip holds the data, the repetitions and the cleaning instructions,
which include the license and the citation. One more zip, ODRA-all-21-datasets.zip, holds the same
data together: ODRA_data.json has the signals and ODRA_reps.json the repetitions, with the name of
the dataset as the first key. Alongside the zips go the registry, a page with every
license and citation, the catalogue of the reviewed datasets that are not in ODRA, and a manifest
listing every file with its size and SHA-256.

A zip that already holds the current files is kept, so running this again is fast.

    python zenodo/prepare_upload.py
    python zenodo/prepare_upload.py --out D:/odra-upload
"""
import argparse
import hashlib
import json
import os
import re
import sys
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from odra import io, metadata
from processing import set_links

ROOT = metadata.ROOT
REPO = "https://github.com/gcornella/ODRA-Harmonization"
DEFAULT_OUT = os.path.join(ROOT, "zenodo", "upload")
COMBINED = "ODRA-all-21-datasets.zip"
OVERVIEW = os.path.join("zenodo", "ODRA_overview.png")   # the picture shown on the record
CATALOGUE = os.path.join("docs", "landscape_catalogue.csv")   # Tables 2-6 of the paper
DOI = os.path.join(ROOT, "zenodo", "doi.txt")   # the DOI of the record; not in git
CDLA = os.path.join(ROOT, "docs", "licenses", "CDLA-Permissive-2.0.md")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def chunks(parts):
    """The bytes of a zip member. A part is the path of a file or the bytes themselves."""
    for part in parts:
        if isinstance(part, bytes):
            yield part
            continue
        with open(part, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                yield chunk


def write_zip(path, members):
    """Write {name: parts} to a zip, unless the zip already holds exactly that."""
    if os.path.exists(path):
        with zipfile.ZipFile(path) as zf:
            stored = {i.filename: i.CRC for i in zf.infolist()}
        if set(stored) == set(members):
            for name, parts in members.items():
                crc = 0
                for chunk in chunks(parts):
                    crc = zlib.crc32(chunk, crc)
                if crc != stored[name]:
                    break
            else:
                return
    with zipfile.ZipFile(path + ".tmp", "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for name, parts in members.items():
            if len(parts) == 1 and isinstance(parts[0], str):
                zf.write(parts[0], name)
                continue
            with zf.open(name, "w", force_zip64=True) as fh:
                for chunk in chunks(parts):
                    fh.write(chunk)
    os.replace(path + ".tmp", path)


def package(key, out):
    data_path, reps_path = io.paths(key)
    meta = metadata.dataset(key)
    zip_path = os.path.join(out, "%s-ODRAadjusted.zip" % key)
    members = {os.path.basename(data_path): [data_path], os.path.basename(reps_path): [reps_path],
               metadata.cleaning_name(key): [metadata.cleaning_path(key)]}
    if meta["license"].startswith("CDLA"):
        members[os.path.basename(CDLA)] = [CDLA]
    write_zip(zip_path, members)

    entry = {"dataset": key, "file": os.path.basename(zip_path), "license": meta["license"],
             "shared_because": "open license" if meta["redistribution"] == "included"
             else "written permission from the authors"}
    if meta.get("terms"):
        entry["terms"] = meta["terms"]
    entry.update({"doi": meta.get("doi"), "source_url": meta.get("source_url"),
                  "bytes": os.path.getsize(zip_path), "sha256": sha256(zip_path)})
    raw = os.path.getsize(data_path) + os.path.getsize(reps_path)
    print("%-24s %7.1f MB -> %6.1f MB  (%s)"
          % (key, raw / 1e6, entry["bytes"] / 1e6, entry["shared_because"]), flush=True)
    return entry


def combine(keys, out):
    """All shared datasets in one pair of files, with the name of the dataset as the first key.

    The text of every dataset is copied as it is, so every value is the one of its own file.
    """
    data = []
    for n, key in enumerate(keys):
        data += [b"%s%s: " % (b",\n" if n else b"{", json.dumps(key).encode()), io.paths(key)[0]]
    reps = json.dumps({key: io.load_reps(key) for key in keys}, indent=1).encode()
    members = {"ODRA_data.json": data + [b"}\n"], "ODRA_reps.json": [reps + b"\n"],
               "datasets.yaml": [os.path.join(ROOT, "datasets.yaml")],
               "LICENSES-AND-CITATIONS.md": [os.path.join(out, "LICENSES-AND-CITATIONS.md")],
               os.path.basename(CDLA): [CDLA]}
    for key in keys:
        members["cleaning/" + metadata.cleaning_name(key)] = [metadata.cleaning_path(key)]
    path = os.path.join(out, COMBINED)
    write_zip(path, members)
    print("\n%-24s %7.1f MB  (the %d datasets together)"
          % (COMBINED, os.path.getsize(path) / 1e6, len(keys)), flush=True)
    return {"file": COMBINED, "datasets": keys, "bytes": os.path.getsize(path),
            "sha256": sha256(path)}


def licenses_page(tiers):
    groups = (("included", "Shared under an open license", []),
              ("permission", "Shared with the authors' written permission",
               ["These datasets have no open license that covers this copy. The authors agreed "
                "to its inclusion in ODRA under the conditions listed. For any other use, ask "
                "the authors.", ""]),
              (None, "Not in this record: rebuild from the original", []))
    lines = ["# Licenses and citations", "",
             "Each dataset keeps the terms its own authors chose. Cite the original authors of "
             "every dataset you use.", ""]
    for tier, title, intro in groups:
        lines += ["## " + title, ""] + intro
        for key in tiers:
            if tiers[key] != tier and not (tier is None and tiers[key] not in metadata.SHIPPED):
                continue
            info, url = metadata.cleaning(key), metadata.dataset(key).get("source_url")
            lines += ["### " + key, "", "- License: %s" % info["license"]["name"],
                      "- Conditions: %s" % info["license"]["conditions"]]
            lines += ["- Cite: %s" % c for c in info["citation"]]
            if url:
                lines.append("- Source: %s" % url)
            lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    tiers = {k: metadata.dataset(k)["redistribution"] for k in metadata.datasets()}
    shipped = [k for k in tiers if tiers[k] in metadata.SHIPPED]
    withheld = [k for k in tiers if k not in shipped]
    missing = [k for k in shipped if not all(os.path.exists(p) for p in io.paths(k))]
    if missing:
        raise SystemExit("files not present in %s: %s" % (io.DATA_DIR, ", ".join(missing)))
    differ = [k for k in tiers
              if metadata.cleaning(k)["license"]["shared_with_odra"] != (k in shipped)]
    if differ:
        raise SystemExit("datasets.yaml and docs/cleaning/ disagree on whether these may be "
                         "shared: %s" % ", ".join(differ))
    print("packaging %d datasets, %d under an open license and %d with written permission; "
          "withholding %d\n" % (len(shipped), sum(tiers[k] == "included" for k in shipped),
                                sum(tiers[k] == "permission" for k in shipped), len(withheld)))

    with ThreadPoolExecutor(max_workers=4) as pool:
        entries = list(pool.map(lambda k: package(k, args.out), shipped))

    with open(os.path.join(args.out, "LICENSES-AND-CITATIONS.md"), "w", encoding="utf-8",
              newline="\n") as fh:
        fh.write(licenses_page(tiers))

    manifest = {"version": metadata.load_registry()["meta"]["version"],
                "combined": combine(shipped, args.out), "included": entries, "withheld": []}
    for key in withheld:
        meta = metadata.dataset(key)
        manifest["withheld"].append({
            "dataset": key, "license": meta["license"],
            "reason": meta.get("redistribution_reason",
                               "no license is attached to the source and no permission was "
                               "received, so a modified copy cannot be shared"),
            "source_url": meta.get("source_url"),
            "rebuild_with": "processing/build/"})

    for extra in ("datasets.yaml", "LICENSE", OVERVIEW, CATALOGUE):
        with open(os.path.join(ROOT, extra), "rb") as a, \
                open(os.path.join(args.out, os.path.basename(extra)), "wb") as b:
            b.write(a.read())
    # The README of the record has the link to the record, and full links to the files of the
    # repository, which the record does not hold.
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        text = fh.read()
    if os.path.exists(DOI):
        with open(DOI, encoding="utf-8") as fh:
            text = set_links.readme(text, fh.read().strip())
    text = re.sub(r"!\[\]\(results/", "![](%s/results/" % (REPO + "/raw/main"), text)
    text = re.sub(r"\]\((results|docs)/", r"](%s/\1/" % (REPO + "/blob/main"), text)
    text = text.replace("](zenodo/%s)" % os.path.basename(OVERVIEW),
                        "](%s)" % os.path.basename(OVERVIEW))        # next to the README there
    with open(os.path.join(args.out, "README.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    with open(os.path.join(args.out, "MANIFEST.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1)

    total = sum(f["bytes"] for f in entries)
    print("\n%d zips, %.0f MB total, written to %s" % (len(entries), total / 1e6, args.out))
    print("Withheld, rebuild scripts provided instead: %s" % ", ".join(withheld))
    expected = {f["file"] for f in entries} | {COMBINED, "datasets.yaml", "README.md", "LICENSE",
                                               os.path.basename(OVERVIEW), os.path.basename(CATALOGUE),
                                               "LICENSES-AND-CITATIONS.md", "MANIFEST.json"}
    stale = sorted(set(os.listdir(args.out)) - expected)
    if stale:
        print("Left over from an earlier run, do not upload: %s" % ", ".join(stale))


if __name__ == "__main__":
    main()
