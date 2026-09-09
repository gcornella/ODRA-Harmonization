"""Inspect one ODRA dataset: pick a file, list what is in it, plot an entry.

This repository does not count repetitions. The visualiser reads a harmonised pair, reports
its participants, streams and tasks, and plots the raw three-axis signal of whichever entry
you choose, so you can see what a dataset looks like before using it.

    python visualization/dataVisualizer.py                  choose interactively
    python visualization/dataVisualizer.py MyoGym           summary only
    python visualization/dataVisualizer.py MyoGym --plot    summary and a plot
"""
import argparse
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from odra import io, metadata
from odra.io import axes, gyro, load, stream_parts


def choose(prompt, options):
    """Numbered menu; returns the chosen option."""
    for i, o in enumerate(options, 1):
        print("  %3d  %s" % (i, o))
    while True:
        raw = input("%s [1-%d, blank to cancel]: " % (prompt, len(options))).strip()
        if not raw:
            return None
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        print("  not a valid choice")


def summarise(key, data, reps):
    meta = metadata.dataset(key)
    participants, sides, trials = set(), set(), set()
    for s in data:
        p, side, trial = stream_parts(s)
        participants.add(p)
        if side:
            sides.add(side)
        if trial:
            trials.add(trial)

    tasks_distinct = {metadata.movement_of(key, t) for v in data.values() for t in v}
    tasks = sorted({t for v in data.values() for t in v})
    entries = sum(len(v) for v in data.values())
    total = sum(reps[u][t] for u, v in data.items() for t in v)
    chans = sorted({c for v in data.values() for ch in v.values() for c in ch})

    print("\n" + "=" * 78)
    print("%s  (%s, %s)" % (meta["display"], meta["year"], "ODRA-" + meta["odra_class"]))
    print("=" * 78)
    print("  licence          %s   [%s]" % (meta["licence"], meta["redistribution"]))
    if meta.get("source_url"):
        print("  source           %s" % meta["source_url"])
    if meta.get("doi"):
        print("  doi              https://doi.org/%s" % meta["doi"])
    print("  sampling rate    %g Hz%s"
          % (meta["fs"], "  (gyroscope %g Hz)" % meta["fs_gyro"] if meta.get("fs_gyro") else ""))
    print("  channels         %s" % ", ".join(chans))
    print()
    print("  participants     %d%s" % (len(participants),
          "" if meta.get("n_from_streams", True) else
          "   (stream keys are recordings, not people; the registry says %d)" % meta["n_used"]))
    print("  streams          %d%s%s" % (len(data),
          "   sides: %s" % ", ".join(sorted(sides)) if sides else "",
          "   trials up to %d" % max(trials) if trials else ""))
    print("  tasks            %d task keys, %d distinct tasks" % (len(tasks), len(tasks_distinct)))
    print("  entries          %d" % entries)
    print("  repetitions      %s" % f"{total:,}")

    per = defaultdict(lambda: [0, 0])
    for u, v in data.items():
        for t in v:
            per[t][0] += 1
            per[t][1] += reps[u][t]
    print("\n  %-46s %8s %10s" % ("task", "entries", "reps"))
    for t in tasks:
        print("  %-46s %8d %10s" % (t[:46], per[t][0], f"{per[t][1]:,}"))
    print()
    return tasks


def plot_entry(key, data, reps, stream, task):
    import matplotlib.pyplot as plt

    meta = metadata.dataset(key)
    fs = meta["fs"]
    payload = data[stream][task]
    trip = axes(payload)
    if trip is None:
        print("no plottable triplet in this entry")
        return
    x, y, z = (np.asarray(c, dtype=float) for c in trip)
    t = np.arange(x.size) / fs
    names = ("ax", "ay", "az") if "ax" in payload else ("roll", "pitch", "yaw")

    g = gyro(payload)
    rows = 2 if g else 1
    fig, ax = plt.subplots(rows, 1, figsize=(11, 3.2 * rows), sharex=False, squeeze=False)

    for c, n in zip((x, y, z), names):
        ax[0][0].plot(t, c, linewidth=0.8, label=n)
    ax[0][0].set_ylabel("acceleration" if "ax" in payload else "angle (deg)")
    ax[0][0].legend(loc="upper right", ncol=3, fontsize=8)
    ax[0][0].set_title("%s  |  %s  |  %s  |  %d reps labelled, %.1f s at %g Hz"
                       % (meta["display"], stream, task, reps[stream][task], x.size / fs, fs),
                       fontsize=10)

    if g:
        fs_g = metadata.gyro_rate(key)
        gt = np.arange(len(g[0])) / fs_g
        for c, n in zip(g, ("gx", "gy", "gz")):
            ax[1][0].plot(gt, np.asarray(c, dtype=float), linewidth=0.8, label=n)
        ax[1][0].set_ylabel("angular velocity")
        ax[1][0].legend(loc="upper right", ncol=3, fontsize=8)
    ax[-1][0].set_xlabel("time (s)")
    for a in ax.ravel():
        a.grid(alpha=0.25)
    fig.tight_layout()
    plt.show()


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dataset", nargs="?", help="dataset key, e.g. MyoGym")
    ap.add_argument("--plot", action="store_true", help="also plot an entry")
    ap.add_argument("--stream", help="stream to plot, e.g. 'Subject 1'")
    ap.add_argument("--task", help="task to plot")
    args = ap.parse_args()

    present = io.available()
    if not present:
        print("No dataset files found in %s.\n"
              "Download the ODRA archive from Zenodo, or rebuild a dataset with a script "
              "in processing/build/." % io.DATA_DIR)
        return 1

    key = args.dataset
    if key is None:
        print("Datasets present in %s:\n" % io.DATA_DIR)
        key = choose("Dataset", present)
        if key is None:
            return 0
    if key not in present:
        print("%r is not available locally. Present: %s" % (key, ", ".join(present)))
        return 1

    data, reps = load(key)
    tasks = summarise(key, data, reps)

    if not (args.plot or args.stream or args.task):
        return 0

    stream = args.stream
    if stream is None:
        stream = choose("Stream", sorted(data))
        if stream is None:
            return 0
    task = args.task
    if task is None:
        task = choose("Task", sorted(data[stream]))
        if task is None:
            return 0
    if stream not in data or task not in data.get(stream, {}):
        print("no entry for %r / %r" % (stream, task))
        return 1
    plot_entry(key, data, reps, stream, task)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
