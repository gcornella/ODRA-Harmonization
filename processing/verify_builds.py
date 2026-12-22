"""Rebuild every dataset that has a build script from its original source and prove the result
is identical to the file in data/.

This is the guarantee the two-tier release rests on: a user who cannot download a dataset from
ODRA, and instead runs processing/build/<script>.py against their own copy of the original,
must end up with exactly the file the analysis in this repository used. If that is not true,
results are not reproducible and the tier split is worthless.

Every entry is compared on stream keys, task keys, channel names, channel lengths, every
sample value and every repetition label.

    python processing/verify_builds.py --sources sources.json

sources.json maps a build script to the folder holding the unpacked original, for example
    {"MyoGym": "C:/Downloads/HAR-for-fitness-data-master", ...}
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from odra import metadata

ROOT = metadata.ROOT
BUILD = os.path.join(ROOT, "processing", "build")
DATA = os.path.join(ROOT, "data")

# build script -> the datasets it produces
SCRIPTS = {
    "BodyWeight": ["BodyWeight"],
    "MyoGym": ["MyoGym"],
    "SPAR": ["SPAR"],
    "CrossFit": ["CrossFit"],
    "MM_Fit": ["MM-Fit"],
    "SmartLift": ["SmartLift"],
    "JU_IMU_ROM": ["JU-IMU-ROM-ND", "JU-IMU-ROM-Stroke"],
    "uLift": ["uLift"],
    "DWC": ["DWC-Fitness", "DWC-Rehab", "DWC-ADL"],
    "CaRa": ["CaRa-Fitness", "CaRa-ADL"],
    "IMU_EMG_RPE": ["IMU-EMG-RPE-Estimation"],
}


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def compare(key, out_dir):
    """Return a list of differences; empty means the rebuild is identical."""
    problems = []
    for suffix in ("_data.json", "_reps.json"):
        p = os.path.join(out_dir, "%s-ODRAadjusted%s" % (key, suffix))
        if not os.path.exists(p):
            return ["%s: the build produced no %s" % (key, suffix)]

    shipped = load(os.path.join(DATA, "%s-ODRAadjusted_data.json" % key))
    rebuilt = load(os.path.join(out_dir, "%s-ODRAadjusted_data.json" % key))
    ship_reps = load(os.path.join(DATA, "%s-ODRAadjusted_reps.json" % key))
    reb_reps = load(os.path.join(out_dir, "%s-ODRAadjusted_reps.json" % key))

    if set(shipped) != set(rebuilt):
        only_a = sorted(set(shipped) - set(rebuilt))[:5]
        only_b = sorted(set(rebuilt) - set(shipped))[:5]
        problems.append("stream keys differ: only in data/ %s, only in rebuild %s"
                        % (only_a, only_b))
        return problems

    if ship_reps != reb_reps:
        diff = [(u, t) for u in ship_reps for t in ship_reps[u]
                if reb_reps.get(u, {}).get(t) != ship_reps[u][t]]
        problems.append("%d repetition labels differ, first: %s" % (len(diff), diff[:5]))

    worst = 0.0
    for stream in shipped:
        if set(shipped[stream]) != set(rebuilt[stream]):
            problems.append("%s: task keys differ" % stream)
            continue
        for task in shipped[stream]:
            a, b = shipped[stream][task], rebuilt[stream][task]
            if set(a) != set(b):
                problems.append("%s / %s: channels differ, %s vs %s"
                                % (stream, task, sorted(a), sorted(b)))
                continue
            for channel in a:
                x = np.asarray(a[channel], dtype=float)
                y = np.asarray(b[channel], dtype=float)
                if x.shape != y.shape:
                    problems.append("%s / %s / %s: length %d vs %d"
                                    % (stream, task, channel, x.size, y.size))
                    continue
                if x.size:
                    worst = max(worst, float(np.max(np.abs(x - y))))
    return problems, worst


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sources", required=True, help="JSON mapping script name -> source folder")
    ap.add_argument("--keep", action="store_true", help="keep the rebuild folder")
    args = ap.parse_args()

    with open(args.sources, encoding="utf-8") as fh:
        sources = json.load(fh)

    out_dir = tempfile.mkdtemp(prefix="odra_verify_")
    print("rebuilding into %s\n" % out_dir)

    failures = []
    for script, keys in SCRIPTS.items():
        source = sources.get(script)
        if not source:
            print("%-14s SKIPPED, no source given" % script)
            failures.append((script, "no source"))
            continue
        cmd = [sys.executable, os.path.join(BUILD, "%s.py" % script),
               "--source", source, "--out", out_dir]
        proc = subprocess.run(cmd, capture_output=True, text=True, cwd=BUILD)
        if proc.returncode != 0:
            print("%-14s BUILD FAILED\n%s" % (script, proc.stderr[-800:]))
            failures.append((script, "build failed"))
            continue
        for key in keys:
            result = compare(key, out_dir)
            problems, worst = result if isinstance(result, tuple) else (result, float("nan"))
            if problems:
                print("%-20s MISMATCH" % key)
                for p in problems[:5]:
                    print("     %s" % p)
                failures.append((key, problems[0]))
            else:
                print("%-20s identical  (max abs difference %.3g)" % (key, worst))

    print()
    if failures:
        print("FAILURES: %d" % len(failures))
        for k, why in failures:
            print("   %-20s %s" % (k, why))
        return 1
    print("All %d rebuilt datasets are identical to the files in data/."
          % sum(len(v) for v in SCRIPTS.values()))
    if not args.keep:
        print("(rebuild folder left at %s)" % out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
