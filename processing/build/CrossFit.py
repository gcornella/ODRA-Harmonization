"""Rebuild the ODRA pair for CrossFit.

The CrossFit release carries no licence file, so rights to redistribute a reformatted copy
were never granted. Download the original yourself and run this script.

    Source: https://drive.google.com/drive/folders/16nTxPOIrvc_9mST9FaizMYjh2fhdrtHc
            (the Sensors_CrossFit_HAR_RepCounting archive)
    Needs:  <source>/HAR_Crossfit_Sensors_Data/data/constrained_workout/preprocessed_numpy_data/
                np_exercise_data/<Exercise>/<Exercise>_<id>.npy
                np_reps_data/<Exercise>/<Exercise>_<id>_<n>.npy

Each exercise recording is an (18, N) array. Rows 0 to 5 are the wrist smartwatch,
accelerometer then gyroscope; the remaining twelve rows are the ankle watch and derived
streams and are not exported. The watch sensors sample irregularly and the published signals
were interpolated and resampled at 100 Hz.

The repetition count of a recording is the number of per-repetition files it has in
`np_reps_data`, which is how the release stores the segmentation.

Changes: the `Null` class is removed, deleting 7 recordings. `Null` marks non-exercise periods
rather than a countable exercise: its recordings run 36 to 131 seconds and carry only one or
two nominal repetitions. Afterwards the files hold 5,461 repetitions, the total the paper
reports. Nothing else is dropped or renamed.

Stream keys are recording identifiers, not participants. The 54 participants are not
identified in the files, so `datasets.yaml` records the count and marks it as not derivable
from the streams.
"""
import os
import re
from collections import defaultdict

import numpy as np

from _common import CHANNELS, parse_args, require, write_pair

KEY = "CrossFit"
EXCLUDE = {"Null"}
WRIST_ROWS = range(6)
FILE = re.compile(r"^(?P<exercise>.+)_(?P<recording>\d+)\.npy$")
REP_FILE = re.compile(r"^(?P<exercise>.+)_(?P<recording>\d+)_(?P<rep>\d+)\.npy$")


def main():
    args = parse_args(KEY, "<source>/HAR_Crossfit_Sensors_Data/data/constrained_workout/"
                           "preprocessed_numpy_data/")
    root = args.source
    for candidate in (
            os.path.join("HAR_Crossfit_Sensors_Data", "data", "constrained_workout",
                         "preprocessed_numpy_data"),
            os.path.join("Sensors_CrossFit_HAR_RepCounting", "HAR_Crossfit_Sensors_Data",
                         "data", "constrained_workout", "preprocessed_numpy_data"),
            "preprocessed_numpy_data"):
        if os.path.isdir(os.path.join(root, candidate)):
            root = os.path.join(root, candidate)
            break
    exercise_dir = require(os.path.join(root, "np_exercise_data"), "np_exercise_data")
    reps_dir = require(os.path.join(root, "np_reps_data"), "np_reps_data")

    # Repetition count per recording: how many per-repetition files it has.
    counts = defaultdict(int)
    for exercise in sorted(os.listdir(reps_dir)):
        folder = os.path.join(reps_dir, exercise)
        if not os.path.isdir(folder):
            continue
        for fname in os.listdir(folder):
            m = REP_FILE.match(fname)
            if m:
                counts[(m.group("exercise"), m.group("recording"))] += 1

    data, reps, dropped = {}, {}, 0
    for exercise in sorted(os.listdir(exercise_dir)):
        folder = os.path.join(exercise_dir, exercise)
        if not os.path.isdir(folder):
            continue
        for fname in sorted(os.listdir(folder)):
            m = FILE.match(fname)
            if m is None:
                continue
            if exercise in EXCLUDE:
                dropped += 1
                continue
            arr = np.load(os.path.join(folder, fname))
            stream = "Subject %s" % m.group("recording")
            n = counts.get((m.group("exercise"), m.group("recording")), 0)
            data.setdefault(stream, {})[exercise] = {
                name: arr[row].tolist() for name, row in zip(CHANNELS, WRIST_ROWS)}
            reps.setdefault(stream, {})[exercise] = n

    print("Null recordings not exported: %d" % dropped)
    write_pair(KEY, data, reps, args.out)


if __name__ == "__main__":
    main()
