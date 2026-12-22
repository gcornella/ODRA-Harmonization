"""Rebuild the ODRA pair for IMU-EMG-RPE-Estimation.

The source is CC BY 4.0, so the ODRA version is shared; this script is the record of how it was
made and reproduces the shared file exactly.

    Source: https://doi.org/10.5281/zenodo.17259404 (version 1.1)
    Needs:  <source>/Data/Raw Data/<person>_<kg>_<set>.csv
            <source>/Code/Preprocessing/rpes.csv

Single-arm dumbbell bicep curls at 5, 10 and 15 kg, one CSV per set, from a Delsys Trigno
sensor on the outside of the wrist: acceleration in g and rotation rate in degrees per second at
370.37 Hz. A second sensor on the biceps recorded electromyography at 2148.15 Hz.

The set A321_10_6 becomes stream `Subject A321 trial6`, task `Bicep curl - 10 kg`.

Repetitions are counted from rpes.csv, where the participant rated the effort of every
repetition: the number of ratings in a set is the number of repetitions. The authors' repetition
marks (rep_indexes_corrected.txt) and the paper's total of 1,003 give the same counts. The
count written in the second row of rpes.csv is one lower for T417_10_1 and T417_10_2 and is
not used.

Changes: four sets are empty files in the release and cannot be used. The electromyography is
not kept. No sample is filtered, resampled or trimmed.
"""
import csv
import os

from _common import CHANNELS, parse_args, require, write_pair

KEY = "IMU-EMG-RPE-Estimation"
COLUMNS = ("ACC X (G)", "ACC Y (G)", "ACC Z (G)",
           "GYRO X (deg/s)", "GYRO Y (deg/s)", "GYRO Z (deg/s)")
RATE = "370.3704 Hz"


def read_counts(path):
    """Set name -> number of effort ratings, one per repetition."""
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.reader(fh))
    counts = {}
    for i, name in enumerate(rows[0]):
        # rows[1] is a written count; the ratings start below it.
        counts[name.strip()] = sum(1 for r in rows[2:] if i < len(r) and r[i].strip())
    return counts


def read_set(path):
    """The six wrist channels, or None when the file holds no samples."""
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = [[c.strip() for c in r] for r in csv.reader(fh, skipinitialspace=True)]
    # Ten files were saved again with an extra index column, so the columns are found by name.
    header = next((n for n, r in enumerate(rows) if COLUMNS[0] in r), None)
    if header is None:
        return None
    idx = [rows[header].index(c) for c in COLUMNS]
    if any(rows[header + 1][i] != RATE for i in idx):
        raise ValueError("%s: unexpected sampling rate %s" % (path, rows[header + 1]))
    cols, ended = [[] for _ in idx], False
    for row in rows[header + 2:]:
        cells = [row[i] if i < len(row) else "" for i in idx]
        if not any(cells):
            ended = True            # the electromyography is longer, so the wrist cells run out
            continue
        if ended or not all(cells):
            raise ValueError("%s: a gap inside the wrist signal" % path)
        for col, value in zip(cols, cells):
            col.append(float(value))
    return cols if cols[0] else None


def main():
    args = parse_args(KEY, "<source>/Data/Raw Data/*.csv and "
                           "<source>/Code/Preprocessing/rpes.csv")
    raw = require(os.path.join(args.source, "Data", "Raw Data"), "the raw recordings")
    counts = read_counts(require(os.path.join(args.source, "Code", "Preprocessing", "rpes.csv"),
                                 "the effort ratings"))

    names = sorted(f[:-4] for f in os.listdir(raw) if f.endswith(".csv"))
    if set(names) != set(counts):
        raise SystemExit("recordings and ratings do not list the same sets: %s"
                         % sorted(set(names) ^ set(counts)))

    data, reps, empty = {}, {}, []
    for name in names:
        columns = read_set(os.path.join(raw, name + ".csv"))
        if columns is None:
            empty.append(name)
            continue
        person, load, number = name.split("_")
        stream = "Subject %s trial%s" % (person, number)
        task = "Bicep curl - %s kg" % load
        data.setdefault(stream, {})[task] = dict(zip(CHANNELS, columns))
        reps.setdefault(stream, {})[task] = counts[name]

    print("sets %d | empty in the release: %s" % (len(names), ", ".join(empty)))
    write_pair(KEY, data, reps, args.out)


if __name__ == "__main__":
    main()
