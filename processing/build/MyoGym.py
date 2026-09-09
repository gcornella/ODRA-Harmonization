"""Rebuild the ODRA pair for MyoGym.

MyoGym carries no licence, so rights to redistribute a reformatted copy were never granted.
Download the original yourself and run this script; it reproduces the shared file exactly.

    Source: https://github.com/lok63/HAR-for-fitness-data
    Needs:  <source>/data/MyoGym/MyoGym.mat

Layout, from the dataset's own read-me: raw_data is 2017041 x 17, with columns 1, 10 and 14
timestamps in ms, 2-9 the eight EMG channels, 11-13 acceleration and 15-17 angular velocity;
raw_data_labels holds the exercise in column 1 (1-30, or 99 for NULL) and the participant in
column 2 (1-10). A Myo armband on the right forearm at 50 Hz. Each participant performed each
of the 30 exercises as one set of ten repetitions.

Changes: rows labelled 99 are the rest between sets and are dropped; the EMG channels and the
timestamps are not exported, the timestamps because they start at zero, are not monotonic and
wrap at a signed 32-bit boundary. Two participant-and-exercise pairs were interrupted by a
labelled rest and occupy two runs of rows; those runs are concatenated, because the label of
ten repetitions covers the whole set.
"""
import os

import numpy as np
import scipy.io as sio

from _common import CHANNELS, parse_args, require, write_pair

KEY = "MyoGym"
FS = 50.0
REPS_PER_SET = 10
NULL_LABEL = 99

NAMES = {
    1: "Seated Cable Rows", 2: "One-Arm Dumbbell Row",
    3: "Wide-Grip Pulldown Behind The Neck", 4: "Bent Over Barbell Row",
    5: "Reverse Grip Bent-Over Row", 6: "Wide-Grip Front Pulldown",
    7: "Bench Press", 8: "Incline Dumbbell Flyes", 9: "Incline Dumbbell Press",
    10: "Dumbbell Flyes", 11: "Pushups", 12: "Leverage Chest Press",
    13: "Close-Grip Barbell Bench Press", 14: "Bar Skullcrusher",
    15: "Triceps Pushdown", 16: "Bench Dip", 17: "Overhead Triceps Extension",
    18: "Tricep Dumbbell Kickback", 19: "Spider Curl",
    20: "Dumbbell Alternate Bicep Curl", 21: "Incline Hammer Curl",
    22: "Concentration Curl", 23: "Cable Curl", 24: "Hammer Curl",
    25: "Upright Barbell Row", 26: "Side Lateral Raise", 27: "Front Dumbbell Raise",
    28: "Seated Dumbbell Shoulder Press", 29: "Car Drivers", 30: "Lying Rear Delt Raise",
}
ACC = [10, 11, 12]      # zero-based; read-me columns 11-13
GYR = [14, 15, 16]      # zero-based; read-me columns 15-17


def main():
    args = parse_args(KEY, "<source>/data/MyoGym/MyoGym.mat")
    mat = require(os.path.join(args.source, "data", "MyoGym", "MyoGym.mat"), "MyoGym.mat")

    m = sio.loadmat(mat)
    raw, lab = m["raw_data"], m["raw_data_labels"]
    ex, pe = lab[:, 0].astype(int), lab[:, 1].astype(int)

    key = pe * 1000 + ex
    cut = np.flatnonzero(np.diff(key)) + 1
    starts = np.concatenate(([0], cut))
    ends = np.concatenate((cut, [len(key)]))

    runs = {}
    for s, e in zip(starts, ends):
        if ex[s] == NULL_LABEL:
            continue
        runs.setdefault((int(pe[s]), int(ex[s])), []).append((int(s), int(e)))

    data, reps = {}, {}
    for (person, exercise), segs in sorted(runs.items()):
        idx = np.concatenate([np.arange(s, e) for s, e in segs])
        block = raw[idx]
        stream = "Subject %d" % person
        task = NAMES[exercise]
        cols = ACC + GYR
        data.setdefault(stream, {})[task] = {
            name: block[:, c].tolist() for name, c in zip(CHANNELS, cols)}
        reps.setdefault(stream, {})[task] = REPS_PER_SET

    write_pair(KEY, data, reps, args.out)


if __name__ == "__main__":
    main()
