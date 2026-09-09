"""Rebuild the ODRA pair for SPAR.

SPAR is GPL-3.0. That licence does permit modification and redistribution, but it is
copyleft: distributing a derived file would attach GPL obligations to everything shipped
alongside it. ODRA therefore does not redistribute it. Download the original yourself and run
this script; it reproduces the shared file exactly.

    Source: https://github.com/dmbee/SPAR-dataset
    Needs:  <source>/csv/S<n>_E<e>_<L|R>.csv

Apple Watch 2 and 3 on the exercising arm at 50 Hz, accelerometer in G and gyroscope in
radians per second. 20 participants performed 7 shoulder physiotherapy exercises with each
shoulder in turn, 20 repetitions each, giving 280 files.

Changes: format conversion only, nothing removed. The gyroscope columns `wx`, `wy`, `wz`
become `gx`, `gy`, `gz` without unit conversion, so they stay in radians per second. Exercise
6 is written `Bent-over row with 3 lb dumbbell`, correcting the README's `dumbell`; the other
six names are unchanged. Repetitions are not halved despite two streams per participant,
because each shoulder is a separate execution.
"""
import csv
import os
import re

from _common import CHANNELS, parse_args, require, write_pair

KEY = "SPAR"
REPS_PER_SET = 20
NAME = re.compile(r"^S(\d+)_E(\d+)_([LR])\.csv$")
SIDE = {"L": "left", "R": "right"}

# Exercise index to name, in the order the README lists them.
EXERCISES = {
    0: "Pendulum",
    1: "Abduction",
    2: "Forward elevation",
    3: "Internal rotation with resistance band",
    4: "External rotation with resistance band",
    5: "Lower trapezius row with resistance band",
    6: "Bent-over row with 3 lb dumbbell",
}
SOURCE_COLUMNS = ("ax", "ay", "az", "wx", "wy", "wz")


def main():
    args = parse_args(KEY, "<source>/csv/S<n>_E<e>_<L|R>.csv")
    root = args.source
    if os.path.isdir(os.path.join(root, "csv")):
        root = os.path.join(root, "csv")
    require(root, "the csv folder")

    data, reps = {}, {}
    for fname in sorted(os.listdir(root)):
        m = NAME.match(fname)
        if m is None:
            continue
        subject, exercise, side = int(m.group(1)), int(m.group(2)), m.group(3)
        with open(os.path.join(root, fname), newline="") as fh:
            rows = list(csv.reader(fh))
        header = rows[0]
        idx = [header.index(c) for c in SOURCE_COLUMNS]
        cols = [[] for _ in CHANNELS]
        for row in rows[1:]:
            if not row or not row[0].strip():
                continue
            for i, j in enumerate(idx):
                cols[i].append(float(row[j]))

        stream = "Subject %d %s" % (subject, SIDE[side])
        task = EXERCISES[exercise]
        data.setdefault(stream, {})[task] = dict(zip(CHANNELS, cols))
        reps.setdefault(stream, {})[task] = REPS_PER_SET

    write_pair(KEY, data, reps, args.out)


if __name__ == "__main__":
    main()
