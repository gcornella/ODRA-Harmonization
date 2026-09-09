"""Shared plumbing for the rebuild scripts.

Fourteen of ODRA's twenty-five datasets are not redistributed, because their licences do not
permit sharing a modified version. For each one this folder holds a script that rebuilds the
identical ODRA pair from the user's own download of the original release.

Every script takes the same shape:

    python processing/build/<Dataset>.py --source <path to the unpacked original>

and writes <Dataset>-ODRAadjusted_data.json and _reps.json into data/. The full reasoning
behind every removal and rename is in docs/dataset-cleaning-instructions.md; the scripts are
that document made executable.
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from odra import metadata  # noqa: E402

DATA_DIR = os.environ.get("ODRA_DATA_DIR") or os.path.join(ROOT, "data")
CHANNELS = ("ax", "ay", "az", "gx", "gy", "gz")
STREAM_ORDER = re.compile(r"^Subject (.+?)(?: (left|right))?(?: trial(\d+))?$")


def parse_args(key, source_hint):
    meta = metadata.dataset(key)
    ap = argparse.ArgumentParser(
        description="Rebuild the ODRA pair for %s from the original release.\n\n"
                    "Licence: %s  -> %s\nDownload: %s\nExpected layout: %s"
                    % (key, meta["licence"], meta["redistribution"],
                       meta["source_url"], source_hint),
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", required=True,
                    help="folder holding the unpacked original release")
    ap.add_argument("--out", default=DATA_DIR, help="where to write (default: %s)" % DATA_DIR)
    args = ap.parse_args()
    if not os.path.isdir(args.source):
        ap.error("--source %r is not a folder. Download the original from %s and unpack it."
                 % (args.source, meta["source_url"]))
    return args


def stream_sort_key(name):
    m = STREAM_ORDER.match(name)
    if m is None:
        raise ValueError("stream key %r does not follow the ODRA convention" % name)
    ident, side, trial = m.group(1), m.group(2) or "", int(m.group(3) or 0)
    return (int(re.sub(r"\D", "", ident) or 0), ident, side, trial)


def write_pair(key, data, reps, out_dir):
    """Write the pair, after checking the two halves agree key for key."""
    d = {(u, t) for u, v in data.items() for t in v}
    r = {(u, t) for u, v in reps.items() for t in v}
    if d != r:
        raise ValueError("%s: data and reps disagree on %d entries" % (key, len(d ^ r)))
    for name in data:
        stream_sort_key(name)

    os.makedirs(out_dir, exist_ok=True)
    order = sorted(data, key=stream_sort_key)
    for suffix, obj in (("_data.json", {k: data[k] for k in order}),
                        ("_reps.json", {k: reps[k] for k in order})):
        path = os.path.join(out_dir, "%s-ODRAadjusted%s" % (key, suffix))
        with open(path + ".tmp", "w", encoding="utf-8") as fh:
            json.dump(obj, fh, indent=1 if suffix.endswith("reps.json") else None)
        os.replace(path + ".tmp", path)

    meta = metadata.dataset(key)
    stored = sum(x for v in reps.values() for x in v.values())

    # Where both wrists record one execution the count is stored once per stream, so summing
    # entries would double it. `sides: 2` marks those; there a repetition is counted once per
    # participant, task and trial. Datasets whose two sides are separate executions, such as
    # SPAR, are marked `sides: 1` and every stream counts.
    if meta.get("sides", 1) >= 2:
        once = {}
        for stream, tasks in reps.items():
            person, _, trial = STREAM_ORDER.match(stream).group(1, 2, 3)
            for task, n in tasks.items():
                slot = (person, task, trial)
                once[slot] = max(once.get(slot, 0), n)
        physical = sum(once.values())
    else:
        physical = stored

    print("\n%s rebuilt into %s" % (key, out_dir))
    print("  streams %d | tasks %d | entries %d | repetitions %s%s"
          % (len(data), len({t for v in data.values() for t in v}), len(d),
             format(physical, ","),
             "" if physical == stored else "  (%s stored across streams)" % format(stored, ",")))
    expected = meta.get("reps_used")
    if expected and physical != expected:
        print("  WARNING: expected %s repetitions from datasets.yaml, got %s"
              % (format(expected, ","), format(physical, ",")))
    else:
        print("  matches datasets.yaml")


def require(path, what):
    if not os.path.exists(path):
        raise SystemExit("Could not find %s at\n  %s\nCheck --source points at the unpacked "
                         "release." % (what, path))
    return path
