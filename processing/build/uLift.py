"""Rebuild the ODRA pair for uLift.

uLift carries no licence, so rights to redistribute a reformatted copy were never granted.
Download the original yourself and run this script; it reproduces the shared file exactly.

    Source: https://github.com/JeiKeiLim/uLift-dataset
    Needs:  <source>/uLift_sensor_dataset/Subject<N>/Subject<N>_<date>_<time>_segment<NN>_<class>.csv
            and the matching .info beside each

A single wrist-worn 3-axis accelerometer built on a BNO055 with a BLE link. The paper notes
that because of the wireless link "the sampling rate varied and averaged around 60 Hz"; there
is no gyroscope. CSV columns are sample index, timestamp in milliseconds, ax, ay, az, with no
header. The second line of each .info file is segment_index,CLASS_NAME,repetitions.

Changes:

Rest segments and the `_whole.csv` uninterrupted recordings are not exported.

Duplicate timestamps are removed. The CSVs repeat millisecond stamps because BLE delivers
samples in bursts, so a 3,088-row segment can hold only 2,006 distinct stamps; the last row of
each repeated stamp is kept. This is the only transformation applied to the values, and it
brings the effective rate to about 60 Hz, the average the paper reports.

False starts are excluded. The archive holds 2,394 segments and 23,777 repetitions, but 39 are
one-repetition segments immediately preceding a full set of the same class in the same
session, for example PUSH_PRESS as segment 7 with 1 repetition and segment 8 with 10.
Excluding these aborted starts gives 2,355 segments and 23,738 repetitions, exactly the
repository README's totals.
"""
import csv
import os
import re
from collections import defaultdict

from _common import parse_args, require, write_pair

KEY = "uLift"
NAME = re.compile(r"^Subject(?P<subject>\d+)_(?P<session>\d{4}_\d{4}_\d{6})"
                  r"_segment(?P<segment>\d+)_(?P<cls>\w+)\.csv$")


def read_info(path):
    """Second line is segment_index,CLASS_NAME,repetitions."""
    with open(path) as fh:
        lines = [ln.strip() for ln in fh if ln.strip()]
    parts = lines[1].split(",")
    return parts[1], int(parts[2])


def read_csv(path):
    """Columns are index, timestamp_ms, ax, ay, az. Keep the last row of each timestamp."""
    latest = {}
    order = []
    with open(path, newline="") as fh:
        for row in csv.reader(fh):
            if len(row) < 5 or not row[0].strip():
                continue
            stamp = int(row[1])
            if stamp not in latest:
                order.append(stamp)
            latest[stamp] = (float(row[2]), float(row[3]), float(row[4]))
    ax, ay, az = [], [], []
    for stamp in order:
        x, y, z = latest[stamp]
        ax.append(x); ay.append(y); az.append(z)
    return {"ax": ax, "ay": ay, "az": az}


def main():
    args = parse_args(KEY, "<source>/uLift_sensor_dataset/Subject<N>/*.csv")
    root = args.source
    for candidate in ("uLift_sensor_dataset",
                      os.path.join("uLift-dataset-master", "uLift_sensor_dataset")):
        if os.path.isdir(os.path.join(root, candidate)):
            root = os.path.join(root, candidate)
            break
    require(root, "the uLift_sensor_dataset folder")

    # Collect every exercise segment, keyed by subject and session.
    sessions = defaultdict(list)
    for folder in sorted(os.listdir(root)):
        fp = os.path.join(root, folder)
        if not os.path.isdir(fp):
            continue
        for fname in sorted(os.listdir(fp)):
            m = NAME.match(fname)
            if m is None or m.group("cls") in ("rest", "whole"):
                continue
            info = os.path.join(fp, fname[:-4] + ".info")
            if not os.path.exists(info):
                continue
            task, reps = read_info(info)
            sessions[(m.group("subject"), m.group("session"))].append(
                (int(m.group("segment")), task, reps, os.path.join(fp, fname)))

    # A false start is a one-repetition segment with a fuller set of the same class later in
    # the same session. Excluding them leaves exactly one segment per session and class, so a
    # session becomes one stream with no task appearing twice.
    trial_of = {}
    for subject in sorted({s for s, _ in sessions}):
        for n, session in enumerate(sorted(t for s, t in sessions if s == subject), 1):
            trial_of[(subject, session)] = n

    dropped = 0
    data, reps_out = {}, {}
    for (subject, session), segments in sorted(sessions.items()):
        segments.sort()
        keep = []
        for i, (index, task, reps, path) in enumerate(segments):
            if reps == 1 and any(t == task and r > 1 for _, t, r, _ in segments[i + 1:]):
                dropped += 1
                continue
            keep.append((index, task, reps, path))
        if not keep:
            continue
        base = trial_of[(subject, session)]
        for _, task, reps, path in keep:
            # A session can still hold two genuine sets of one class, both with several
            # repetitions, so neither is a false start. A stream carries one entry per task,
            # so the second set moves to the next free trial slot for that participant.
            trial = base
            while task in data.get("Subject %s trial%d" % (subject, trial), {}):
                trial += 1
            stream = "Subject %s trial%d" % (subject, trial)
            data.setdefault(stream, {})[task] = read_csv(path)
            reps_out.setdefault(stream, {})[task] = reps
        print("  %-22s %2d segments" % ("Subject %s trial%d" % (subject, base), len(keep)),
              flush=True)

    print("\nfalse starts excluded: %d" % dropped)
    write_pair(KEY, data, reps_out, args.out)


if __name__ == "__main__":
    main()
