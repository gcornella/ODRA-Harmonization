"""Rebuild the ODRA pair for SmartLift.

SmartLift carries no license, so rights to redistribute a reformatted copy were never granted.
Download the original yourself and run this script; it reproduces the shared file exactly.

    Source: https://github.com/EfthimiosVlahos/SmartLift-Analysis-Project
    Needs:  <source>/data/raw/MetaMotion/*.csv

An MbientLab MetaMotion wristband writes one CSV per sensor per set, named
<participant>-<exercise>-<intensity>[<n>][-rpeN]_MetaWear_<timestamp>_<device>_<sensor>_<rate>_<firmware>.csv
The accelerometer runs at 12.5 Hz and the gyroscope at 25 Hz, and each is kept at its own
native rate rather than resampled, so the gyroscope channels are about twice as long as the
accelerometer channels in the same entry. The repository's merged 5 Hz pickle is not used for
the samples, and, as explained below, not used for the set list either.

Sets are counted from the raw exports, which give 78 exercise recordings. The repository's own
processed output, `01_data_processed.pkl`, reports 85, but seven of those are the same
recording entered twice with the date shifted by one day: in `C-row-heavy`, for example, sets
85 and 19 both run 14:05:37.400 to 14:05:46 with 44 rows, on 14 and 15 January. Counting the
raw exports avoids inheriting that inflation.

Changes: the six non-exercise `rest` sets are not exported. The 21 exercise recordings filed
under participant E are not exported either: each one holds the same samples as a recording of
A (15) or D (6), so they are not a fifth person. Sets are grouped into trials, so a
participant's nth set of an exercise lands in `Subject <p> trial<n>` in recording order.
Repetitions are the protocol figures the intensity implies: 5 per heavy set, 10 per medium.
"""
import csv
import hashlib
import os
import re
from collections import defaultdict

from _common import CHANNELS, parse_args, require, write_pair

KEY = "SmartLift"
LABEL = re.compile(r"^([A-E])-([a-z]+)-(heavy|medium|sitting|standing)")
FILE = re.compile(r"^(?P<label>.+?)_MetaWear_(?P<stamp>[^_]+)_[^_]+_"
                  r"(?P<sensor>Accelerometer|Gyroscope)_")

EXERCISES = {"bench": "Bench press", "ohp": "Overhead press", "squat": "Squat",
             "dead": "Deadlift", "row": "Bent-over row"}
REPS = {"heavy": 5, "medium": 10}
COPIED_PARTICIPANT = "E"
ACC_COLUMNS = ("x-axis (g)", "y-axis (g)", "z-axis (g)")
GYR_COLUMNS = ("x-axis (deg/s)", "y-axis (deg/s)", "z-axis (deg/s)")


def read(path, columns):
    with open(path, newline="") as fh:
        rows = list(csv.reader(fh))
    header = rows[0]
    idx = [header.index(c) for c in columns]
    cols = [[] for _ in idx]
    for row in rows[1:]:
        if not row or not row[0].strip():
            continue
        for i, j in enumerate(idx):
            cols[i].append(float(row[j]))
    return cols


def main():
    args = parse_args(KEY, "<source>/data/raw/MetaMotion/*.csv")
    root = args.source
    for candidate in (os.path.join("data", "raw", "MetaMotion"),
                      os.path.join("SmartLift-Analysis-Project-main", "data", "raw",
                                   "MetaMotion")):
        if os.path.isdir(os.path.join(root, candidate)):
            root = os.path.join(root, candidate)
            break
    require(root, "the MetaMotion folder")

    # One set is one accelerometer export; the gyroscope companion shares its label and
    # timestamp. Some sets were exported twice under firmware 1.4.4 and 1.4.41, and those
    # duplicates share a label and timestamp too.
    gyro_by_key, acc_files = {}, []
    for fname in sorted(os.listdir(root)):
        m = FILE.match(fname)
        if m is None:
            continue
        key = (m.group("label"), m.group("stamp"))
        if m.group("sensor") == "Gyroscope":
            gyro_by_key[key] = os.path.join(root, fname)
        else:
            acc_files.append((key, os.path.join(root, fname)))

    # Deduplicate on the samples within a label and timestamp, which drops a re-export of the
    # very same recording. The copies filed under E are dropped further down.
    sets, seen = {}, set()
    for n, (key, path) in enumerate(acc_files):
        digest = (key, hashlib.md5(repr(read(path, ACC_COLUMNS)).encode()).hexdigest())
        if digest in seen:
            continue
        seen.add(digest)
        entry = {"Accelerometer": path}
        if key in gyro_by_key:
            entry["Gyroscope"] = gyro_by_key[key]
        sets[(key, n)] = entry

    rested, copies, parsed = 0, 0, []
    for (label, stamp), files in ((k[0], v) for k, v in sets.items()):
        lm = LABEL.match(label)
        if lm is None:
            continue
        participant, exercise, intensity = lm.group(1), lm.group(2), lm.group(3)
        if exercise not in EXERCISES or intensity not in REPS:
            rested += 1
            continue
        if participant == COPIED_PARTICIPANT:
            copies += 1
            continue
        parsed.append((participant, stamp, exercise, intensity, files))

    parsed.sort(key=lambda x: (x[0], x[1]))
    trial = defaultdict(int)
    data, reps = {}, {}
    for participant, stamp, exercise, intensity, files in parsed:
        task = "%s - %s (%d repetitions)" % (EXERCISES[exercise], intensity, REPS[intensity])
        trial[(participant, task)] += 1
        stream = "Subject %s trial%d" % (participant, trial[(participant, task)])
        payload = dict(zip(CHANNELS[:3], read(files["Accelerometer"], ACC_COLUMNS)))
        if "Gyroscope" in files:
            payload.update(zip(CHANNELS[3:], read(files["Gyroscope"], GYR_COLUMNS)))
        data.setdefault(stream, {})[task] = payload
        reps.setdefault(stream, {})[task] = REPS[intensity]

    print("non-exercise rest sets not exported: %d" % rested)
    print("copies filed under participant %s not exported: %d" % (COPIED_PARTICIPANT, copies))
    write_pair(KEY, data, reps, args.out)


if __name__ == "__main__":
    main()
