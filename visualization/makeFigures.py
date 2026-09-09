"""Render every figure the paper needs and save them as PNGs, without opening a window.

Runs the visualiser's plotting over a representative entry of each dataset and writes the
results to results/figures/, so the figures can be inspected or pasted into a document
without anyone running an interactive session.

Produces:
    results/figures/signals/<dataset>.png      one representative entry per dataset
    results/figures/signals/overview_*.png     contact sheets, one per ODRA class
plus whatever processing/datasetCharacteristics.py writes: the class-composition pie chart,
the ranking bars and the quality distribution.

    python visualization/makeFigures.py
    python visualization/makeFigures.py --datasets MyoGym SPAR
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from odra import io, metadata
from odra.io import axes, load

FIGURES = os.path.join(metadata.ROOT, "results", "figures", "signals")
COLOURS = {"Fitness": "#3f6fb5", "Rehab": "#c05b4d", "ADL": "#5c9e6a"}


def representative(data, reps):
    """The entry closest to the dataset's median duration, so the picture is typical."""
    entries = [(u, t, len(ch["ax"] if "ax" in ch else ch["roll"]))
               for u, v in data.items() for t, ch in v.items()]
    if not entries:
        return None
    median = np.median([n for _, _, n in entries])
    return min(entries, key=lambda e: abs(e[2] - median))[:2]


def plot_one(key, ax_top, ax_bottom=None, seconds=25.0):
    meta = metadata.dataset(key)
    data, reps = load(key)
    picked = representative(data, reps)
    if picked is None:
        return
    stream, task = picked
    payload = data[stream][task]
    fs = meta["fs"]
    trip = axes(payload)
    x, y, z = (np.asarray(c, dtype=float) for c in trip)
    n = min(x.size, int(seconds * fs)) if seconds else x.size
    t = np.arange(n) / fs
    names = ("ax", "ay", "az") if "ax" in payload else ("roll", "pitch", "yaw")

    for c, name in zip((x, y, z), names):
        ax_top.plot(t, c[:n], linewidth=0.8, label=name)
    ax_top.set_title("%s  ·  %s  ·  %s" % (meta["display"].replace("“", "")
                                           .replace("”", ""), stream, task),
                     fontsize=9, loc="left")
    ax_top.set_ylabel("acceleration" if "ax" in payload else "angle (deg)", fontsize=8)
    ax_top.legend(loc="upper right", ncol=3, fontsize=7, framealpha=.85)
    ax_top.grid(alpha=.25)
    ax_top.tick_params(labelsize=7)
    ax_top.set_xlabel("time (s)  ·  %g Hz  ·  %s reps labelled"
                      % (fs, reps[stream][task]), fontsize=8)
    for spine in ("top", "right"):
        ax_top.spines[spine].set_visible(False)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datasets", nargs="*")
    ap.add_argument("--seconds", type=float, default=25.0,
                    help="how much of each entry to draw (0 for all)")
    args = ap.parse_args()

    os.makedirs(FIGURES, exist_ok=True)
    keys = args.datasets or io.available()

    for key in keys:
        fig, ax = plt.subplots(figsize=(9, 2.8))
        try:
            plot_one(key, ax, seconds=args.seconds)
        except Exception as exc:                                # noqa: BLE001
            plt.close(fig)
            print("  %-24s skipped: %s" % (key, exc))
            continue
        fig.tight_layout()
        path = os.path.join(FIGURES, "%s.png" % key)
        fig.savefig(path, dpi=170)
        plt.close(fig)
        print("  %-24s -> %s" % (key, os.path.basename(path)))

    # Contact sheet per class, so a reader can compare a whole class at a glance.
    for cls in metadata.CLASSES:
        members = [k for k in keys if metadata.dataset(k)["odra_class"] == cls]
        if not members:
            continue
        rows = len(members)
        fig, axs = plt.subplots(rows, 1, figsize=(9, 2.4 * rows))
        axs = np.atleast_1d(axs)
        for ax, key in zip(axs, members):
            try:
                plot_one(key, ax, seconds=args.seconds)
                for line in ax.get_lines():
                    line.set_alpha(.9)
                ax.set_facecolor("none")
                ax.title.set_color(COLOURS[cls])
            except Exception as exc:                            # noqa: BLE001
                ax.set_visible(False)
                print("  overview %s: %s skipped (%s)" % (cls, key, exc))
        fig.suptitle("ODRA-%s: one representative recording per dataset" % cls,
                     fontsize=12, y=.999)
        fig.tight_layout(rect=(0, 0, 1, .995))
        path = os.path.join(FIGURES, "overview_%s.png" % cls)
        fig.savefig(path, dpi=150)
        plt.close(fig)
        print("  overview_%-16s -> %s" % (cls, os.path.basename(path)))

    print("\nfigures written to %s" % FIGURES)


if __name__ == "__main__":
    main()
