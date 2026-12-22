"""Inspect one ODRA dataset: pick a file, list what is in it, plot an entry.

This repository does not count repetitions. The visualizer reads a harmonized pair, reports
its participants, streams and tasks, and plots the raw three-axis signal of whichever entry
you choose, so you can see what a dataset looks like before using it.

    python visualization/dataVisualizer.py                  choose interactively
    python visualization/dataVisualizer.py MyoGym           summary only
    python visualization/dataVisualizer.py MyoGym --plot    summary and a plot
    python visualization/dataVisualizer.py MyoGym --browse  page through every recording

In --browse, use the buttons or the keys: right/left arrow for next/previous, x to mark a
recording as bad (press again to undo), q to close. Marks are saved to
testing/<dataset>-marked.json. --start 20 opens at recording 20, and --stream "Subject 3"
shows only the streams whose name contains that text.
"""
import argparse
import json
import os
import sys
from collections import defaultdict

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
    print("  license          %s   [%s]" % (meta["license"], meta["redistribution"]))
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


def draw_entry(fig, key, data, reps, stream, task, position="", marked=False):
    """Draw one entry into fig: movement triplet on top, gyroscope below when there is one."""
    meta = metadata.dataset(key)
    fs = meta["fs"]
    payload = data[stream][task]
    trip = axes(payload)
    if trip is None:
        fig.text(0.5, 0.5, "no plottable triplet in this entry", ha="center", fontsize=16)
        return
    accel = "ax" in payload
    seconds = len(trip[0]) / fs
    panels = [(trip, ("ax", "ay", "az") if accel else ("roll", "pitch", "yaw"), fs,
               "acceleration" if accel else "angle (deg)")]
    g = gyro(payload)
    if g:
        panels.append((g, ("gx", "gy", "gz"), metadata.gyro_rate(key), "angular velocity"))

    ax = fig.subplots(len(panels), 1, sharex=True, squeeze=False)[:, 0]
    for a, (channels, names, rate, label) in zip(ax, panels):
        for c, n in zip(channels, names):
            a.plot(np.arange(len(c)) / rate, np.asarray(c, dtype=float), linewidth=0.9, label=n)
        a.set_xlim(0, seconds)
        a.set_ylabel(label, fontsize=14)
        a.tick_params(labelsize=13)
        a.grid(alpha=0.25)
        a.legend(loc="lower right", ncol=3, fontsize=12)
    ax[-1].set_xlabel("time (s)", fontsize=14)

    name = meta["display"].strip("“”")
    ax[0].set_title("%s%s  |  %s  |  %s\nlabel: %d repetitions, %.1f s at %g Hz"
                    % (position, name, stream, task, reps[stream][task], seconds, fs),
                    fontsize=16)
    if marked:
        fig.text(0.01, 0.985, "MARKED AS BAD", fontsize=15, va="top", color="firebrick",
                 fontweight="bold")
    fig.subplots_adjust(left=0.08, right=0.985, bottom=0.15, hspace=0.1, top=0.88)


def plot_entry(key, data, reps, stream, task):
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(14, 8))
    draw_entry(fig, key, data, reps, stream, task)
    plt.show()


class Browser:
    """Page through every recording of a dataset, one per page."""

    def __init__(self, key, data, reps, entries, start, marks_path):
        import matplotlib.pyplot as plt

        self.key, self.data, self.reps = key, data, reps
        self.entries, self.marks_path = entries, marks_path
        self.i = min(max(start, 1), len(entries)) - 1
        self.marks = []
        if os.path.exists(marks_path):
            with open(marks_path, encoding="utf-8") as fh:
                self.marks = [tuple(m) for m in json.load(fh)]
        for action in ("back", "forward", "quit"):      # these keys page here instead
            plt.rcParams["keymap." + action] = []
        self.fig = plt.figure(figsize=(14, 8))
        self.fig.canvas.mpl_connect("key_press_event", self.on_key)
        self.draw()

    def draw(self):
        from matplotlib.widgets import Button

        stream, task = self.entries[self.i]
        self.fig.clear()
        draw_entry(self.fig, self.key, self.data, self.reps, stream, task,
                   "%d of %d  |  " % (self.i + 1, len(self.entries)),
                   (stream, task) in self.marks)
        self.buttons = []
        for x, text, act in ((0.08, "Previous", lambda e: self.step(-1)),
                             (0.23, "Next", lambda e: self.step(1)),
                             (0.38, "Mark as bad (x)", lambda e: self.mark())):
            button = Button(self.fig.add_axes([x, 0.02, 0.14, 0.055]), text)
            button.label.set_fontsize(13)
            button.on_clicked(act)
            self.buttons.append(button)
        self.fig.canvas.draw_idle()

    def step(self, by):
        self.i = (self.i + by) % len(self.entries)
        self.draw()

    def mark(self):
        entry = self.entries[self.i]
        if entry in self.marks:
            self.marks.remove(entry)
        else:
            self.marks.append(entry)
        os.makedirs(os.path.dirname(self.marks_path), exist_ok=True)
        with open(self.marks_path, "w", encoding="utf-8") as fh:
            json.dump(self.marks, fh, indent=1, ensure_ascii=False)
        self.draw()

    def on_key(self, event):
        import matplotlib.pyplot as plt

        if event.key in ("right", "n", " "):
            self.step(1)
        elif event.key in ("left", "p"):
            self.step(-1)
        elif event.key == "x":
            self.mark()
        elif event.key == "q":
            plt.close(self.fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dataset", nargs="?", help="dataset key, e.g. MyoGym")
    ap.add_argument("--plot", action="store_true", help="also plot an entry")
    ap.add_argument("--stream", help="stream to plot, e.g. 'Subject 1'")
    ap.add_argument("--task", help="task to plot")
    ap.add_argument("--browse", action="store_true", help="page through every recording")
    ap.add_argument("--start", type=int, default=1, help="recording to open first in --browse")
    args = ap.parse_args()

    present = io.available()
    if not present:
        print("No dataset files found in %s.\n"
              "See 'Getting the data' in README.md, or rebuild a dataset with a script "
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
    summarise(key, data, reps)

    if args.browse:
        import matplotlib.pyplot as plt

        entries = [(u, t) for u, v in data.items() for t in v
                   if (args.stream or "") in u and (args.task or "") in t]
        if not entries:
            print("no recording matches")
            return 1
        marks_path = os.path.join(metadata.ROOT, "testing", "%s-marked.json" % key)
        browser = Browser(key, data, reps, entries, args.start, marks_path)
        plt.show()
        if browser.marks:
            print("%d marked as bad, saved in %s" % (len(browser.marks), marks_path))
        return 0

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
