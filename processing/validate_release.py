"""Check every ODRA pair before release, and prove the tools run on the files alone.

The promise of the release is that a user downloads the JSON pairs, installs the
requirements, and everything in this repository works with no further setup. This script
tries to break that promise. It runs two passes.

Structure, per dataset:
  the two files parse, and are objects of objects
  their keys match exactly, stream for stream and task for task
  every stream key parses as `Subject <id>[ <side>][ trial<n>]` (Recording in CrossFit,
  Workout in MM-Fit)
  every entry has a movement triplet, either ax/ay/az or roll/pitch/yaw
  channel names are drawn from the known set and match what datasets.yaml declares
  every channel is a list of finite numbers, non-empty, and not constant
  the movement channels of an entry are equal length
  every repetition label is a positive whole number
  no duplicate stream or task keys survived parsing
  the totals agree with datasets.yaml
  the cleaning instructions are there, agree with the pair, and nothing they list as
  removed is still in it

Usability, once per dataset: the public API is exercised exactly as a new user would, with
`ODRA_DATA_DIR` pointed at the release folder and nothing else configured.

    python processing/validate_release.py
    python processing/validate_release.py --data-dir zenodo/unpacked
"""
import argparse
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from odra import io, metadata
from odra.io import axes, stream_parts
from odra.quality import describe, quality_index

KNOWN_CHANNELS = {"ax", "ay", "az", "gx", "gy", "gz", "roll", "pitch", "yaw"}
MOVEMENT = (("ax", "ay", "az"), ("roll", "pitch", "yaw"))


def duplicate_keys(path):
    """json.load silently keeps the last of a repeated key, so check the raw text."""
    dupes = []

    def hook(pairs):
        names = [k for k, _ in pairs]
        for name, n in Counter(names).items():
            if n > 1:
                dupes.append(name)
        return dict(pairs)

    with open(path, encoding="utf-8") as fh:
        json.load(fh, object_pairs_hook=hook)
    return dupes


def check_structure(key, data_dir):
    problems = []
    data_path = os.path.join(data_dir, "%s-ODRAadjusted_data.json" % key)
    reps_path = os.path.join(data_dir, "%s-ODRAadjusted_reps.json" % key)
    for p in (data_path, reps_path):
        if not os.path.exists(p):
            return ["missing file %s" % os.path.basename(p)], {}

    for p in (data_path, reps_path):
        try:
            dupes = duplicate_keys(p)
        except json.JSONDecodeError as exc:
            return ["%s is not valid JSON: %s" % (os.path.basename(p), exc)], {}
        if dupes:
            problems.append("%s has duplicate keys: %s"
                            % (os.path.basename(p), sorted(set(dupes))[:5]))

    with open(data_path, encoding="utf-8") as fh:
        data = json.load(fh)
    with open(reps_path, encoding="utf-8") as fh:
        reps = json.load(fh)

    if not isinstance(data, dict) or not isinstance(reps, dict):
        return ["the top level of a file is not an object"], {}

    d_pairs = {(u, t) for u, v in data.items() for t in v}
    r_pairs = {(u, t) for u, v in reps.items() for t in v}
    if d_pairs != r_pairs:
        problems.append("data and reps disagree on %d entries, e.g. %s"
                        % (len(d_pairs ^ r_pairs), sorted(d_pairs ^ r_pairs)[:3]))

    meta = metadata.dataset(key)
    declared = set(meta.get("channels") or [])
    seen_channels, n_reps, entries = set(), 0, 0

    for stream, tasks in data.items():
        try:
            stream_parts(stream)
        except ValueError as exc:
            problems.append(str(exc))
        if not isinstance(tasks, dict):
            problems.append("%s does not map to an object" % stream)
            continue
        for task, payload in tasks.items():
            entries += 1
            if not isinstance(payload, dict):
                problems.append("%s / %s is not an object" % (stream, task))
                continue
            unknown = set(payload) - KNOWN_CHANNELS
            if unknown:
                problems.append("%s / %s has unknown channels %s"
                                % (stream, task, sorted(unknown)))
            seen_channels |= set(payload)
            if not any(all(c in payload for c in trip) for trip in MOVEMENT):
                problems.append("%s / %s has no movement triplet" % (stream, task))
                continue

            lengths = {}
            for name, values in payload.items():
                if not isinstance(values, list) or not values:
                    problems.append("%s / %s / %s is empty or not a list"
                                    % (stream, task, name))
                    continue
                arr = np.asarray(values, dtype=float)
                if not np.isfinite(arr).all():
                    problems.append("%s / %s / %s has non-finite values"
                                    % (stream, task, name))
                if arr.size > 1 and float(np.std(arr)) == 0.0:
                    problems.append("%s / %s / %s is constant" % (stream, task, name))
                lengths[name] = arr.size

            trip = next((t for t in MOVEMENT if all(c in lengths for c in t)), None)
            if trip and len({lengths[c] for c in trip}) != 1:
                problems.append("%s / %s movement channels differ in length: %s"
                                % (stream, task, {c: lengths[c] for c in trip}))

            label = reps.get(stream, {}).get(task)
            if not (isinstance(label, int) and not isinstance(label, bool) and label > 0):
                problems.append("%s / %s has a bad repetition label %r"
                                % (stream, task, label))
            else:
                n_reps += label

    if declared and seen_channels != declared:
        problems.append("channels present %s do not match datasets.yaml %s"
                        % (sorted(seen_channels), sorted(declared)))

    stats = {"streams": len(data), "entries": entries,
             "tasks": len({t for v in data.values() for t in v}), "stored_reps": n_reps}
    return problems, stats


def check_cleaning(key, data_dir):
    """The cleaning instructions must describe the pair they sit next to."""
    path = os.path.join(data_dir, metadata.cleaning_name(key))
    if not os.path.exists(path):
        return ["missing file %s" % os.path.basename(path)]
    info = metadata.cleaning(key)
    with open(path, "rb") as a, open(metadata.cleaning_path(key), "rb") as b:
        same = a.read() == b.read()
    with open(os.path.join(data_dir, "%s-ODRAadjusted_reps.json" % key),
              encoding="utf-8") as fh:
        reps = json.load(fh)
    meta = metadata.dataset(key)
    problems = []
    if not same:
        problems.append("the cleaning instructions differ from docs/cleaning/; run "
                        "processing/sync_cleaning.py")

    stated = info["odra"]
    for field, actual in (("participants", meta["n_used"]), ("signal_streams", len(reps)),
                          ("exercises", meta["tasks_used"]),
                          ("repetitions", meta["reps_used"])):
        if stated[field].replace(",", "").split()[0] != str(actual):
            problems.append("the cleaning instructions state %s %s, expected %s"
                            % (stated[field], field, actual))

    movements = {metadata.movement_of(key, t).lower() for v in reps.values() for t in v}
    for group in info["removed"]["tasks"]:
        for name in group["names"]:
            if name.lower() in movements:
                problems.append("%r is listed as removed but is in the pair" % name)
    people = {stream_parts(s)[0] for s in reps}
    for group in info["removed"]["participants"]:
        for name in group["names"]:
            if name in people:
                problems.append("participant %s is listed as removed but is in the pair" % name)
    for group in info["removed"]["recordings"]:
        for name in group["names"]:
            stream, _, task = name.partition(", ")
            if stream in reps and (not task or task in reps[stream]):
                problems.append("%r is listed as removed but is in the pair" % name)
    return problems


def check_usable(key):
    """Exercise the public API the way a new user would."""
    problems = []
    try:
        data, reps = io.load(key)
        stream = next(iter(data))
        task = next(iter(data[stream]))
        person, side, trial = stream_parts(stream)
        trip = axes(data[stream][task])
        if trip is None:
            problems.append("odra.io.axes returned nothing for %s / %s" % (stream, task))
        else:
            d = describe(*trip, fs=metadata.dataset(key)["fs"], reps=reps[stream][task])
            q = quality_index(d["periodicity"], d["period_ratio"], d["snr_db"])
            if d["n_samples"] <= 0:
                problems.append("descriptors report no samples for %s / %s" % (stream, task))
            if q is not None and not (np.isnan(q) or 0.0 <= q <= 1.0):
                problems.append("quality index out of range: %r" % q)
    except Exception as exc:                                  # noqa: BLE001
        problems.append("%s: %s" % (type(exc).__name__, exc))
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", default=None,
                    help="folder holding the release pairs (default: the repository's data/)")
    args = ap.parse_args()

    data_dir = args.data_dir or io.DATA_DIR
    os.environ["ODRA_DATA_DIR"] = os.path.abspath(data_dir)
    io.DATA_DIR = os.environ["ODRA_DATA_DIR"]
    print("validating %s\n" % io.DATA_DIR)

    total_problems = 0
    print("%-24s %8s %8s %7s %10s   %s"
          % ("dataset", "streams", "entries", "tasks", "reps", "result"))
    for key in metadata.datasets():
        problems, stats = check_structure(key, io.DATA_DIR)
        problems = list(problems)
        if not problems:
            problems += check_cleaning(key, io.DATA_DIR)
            problems += check_usable(key)
        total_problems += len(problems)
        verdict = "ok" if not problems else "%d PROBLEM(S)" % len(problems)
        print("%-24s %8s %8s %7s %10s   %s"
              % (key, stats.get("streams", "-"), stats.get("entries", "-"),
                 stats.get("tasks", "-"),
                 format(stats.get("stored_reps", 0), ","), verdict))
        for p in problems[:6]:
            print("      - %s" % p)

    print()
    if total_problems:
        print("%d problem(s) found. The release is not ready." % total_problems)
        return 1
    print("All %d datasets pass: structure is valid and the tools run on the files alone."
          % len(metadata.datasets()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
