"""Rebuild the ODRA pair for MM-Fit.

MM-Fit states no licence for the inertial data, so rights to redistribute a reformatted copy
were never granted. Download the original yourself and run this script.

    Source: https://mmfit.github.io
    Needs:  <source>/w<NN>/w<NN>_sw_<l|r>_acc.npy, _gyr.npy and w<NN>_labels.csv

Two Mobvoi TicWatch Pro smartwatches, one per wrist, nominally 100 Hz. The `.npy` arrays are
(N, 5): frame index, timestamp, then the three axes. `w<NN>_labels.csv` gives start frame, end
frame, repetitions and exercise for each set, three sets per exercise per session. The earbud,
both smartphones, heart rate and the 2D and 3D pose streams are not used.

Changes:

`lunges` is removed, deleting one entry per session per wrist. The wrist barely leads the
movement, so it fails the same criterion applied elsewhere in ODRA.

`bicep_curls` counts are halved, with odd totals rounded up so 31 becomes 16. The paper
specifies "bicep curls (alternating arms)", so a watch on one wrist sees one movement cycle
per two annotated repetitions. The other nine exercises keep their summed source labels.

Streams are sessions crossed with wrists, `Subject w00 left` and `Subject w00 right`, not
participants: ten people recorded the twenty-one sessions and the mapping is published on the
dataset site rather than in the files, so participant identity cannot be recovered from the
data. `datasets.yaml` records the participant count as 10 and marks it as not derivable from
the streams.
"""
import csv
import math
import os
import re

import numpy as np

from _common import parse_args, require, write_pair

KEY = "MM-Fit"
SIDES = {"l": "left", "r": "right"}
EXCLUDE = {"lunges"}
HALVED = {"bicep_curls"}


def main():
    args = parse_args(KEY, "<source>/w<NN>/w<NN>_sw_<l|r>_acc.npy")
    root = args.source
    for candidate in ("mm-fit", os.path.join("mm-fit", "mm-fit")):
        if os.path.isdir(os.path.join(root, candidate)):
            root = os.path.join(root, candidate)
            break
    sessions = sorted(d for d in os.listdir(root)
                      if re.fullmatch(r"w\d+", d) and os.path.isdir(os.path.join(root, d)))
    if not sessions:
        require(os.path.join(root, "w00"), "the session folders")

    data, reps_out = {}, {}
    dropped = 0
    for session in sessions:
        folder = os.path.join(root, session)
        with open(os.path.join(folder, "%s_labels.csv" % session), newline="") as fh:
            labels = [(int(a), int(b), int(c), d) for a, b, c, d in csv.reader(fh) if d]

        for tag, side in SIDES.items():
            acc_path = os.path.join(folder, "%s_sw_%s_acc.npy" % (session, tag))
            gyr_path = os.path.join(folder, "%s_sw_%s_gyr.npy" % (session, tag))
            if not os.path.exists(acc_path):
                continue
            acc = np.load(acc_path)
            gyr = np.load(gyr_path) if os.path.exists(gyr_path) else None
            stream = "Subject %s %s" % (session, side)

            by_exercise = {}
            for start, end, reps, exercise in labels:
                if exercise in EXCLUDE:
                    dropped += 1
                    continue
                sel = (acc[:, 0] >= start) & (acc[:, 0] <= end)
                block = acc[sel][:, 2:5]
                gblock = None
                if gyr is not None:
                    gsel = (gyr[:, 0] >= start) & (gyr[:, 0] <= end)
                    gblock = gyr[gsel][:, 2:5]
                cur = by_exercise.setdefault(exercise, {"acc": [], "gyr": [], "reps": 0})
                cur["acc"].append(block)
                if gblock is not None:
                    cur["gyr"].append(gblock)
                cur["reps"] += reps

            for exercise, cur in by_exercise.items():
                a = np.concatenate(cur["acc"]) if cur["acc"] else np.empty((0, 3))
                payload = {"ax": a[:, 0].tolist(), "ay": a[:, 1].tolist(),
                           "az": a[:, 2].tolist()}
                if cur["gyr"]:
                    g = np.concatenate(cur["gyr"])
                    payload.update(gx=g[:, 0].tolist(), gy=g[:, 1].tolist(),
                                   gz=g[:, 2].tolist())
                n = cur["reps"]
                if exercise in HALVED:
                    n = int(math.ceil(n / 2.0))
                data.setdefault(stream, {})[exercise] = payload
                reps_out.setdefault(stream, {})[exercise] = n
        print("  %s done" % session, flush=True)

    print("\nlunges entries not exported: %d" % dropped)
    write_pair(KEY, data, reps_out, args.out)


if __name__ == "__main__":
    main()
