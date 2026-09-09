"""Describe and rank every ODRA dataset, overall and within each ODRA class.

Writes to results/:
    dataset_characteristics.xlsx   per-entry, per-task, per-dataset sheets and the rankings
    dataset_characteristics.txt    the same rankings as plain text
    figures/odra_class_totals.png  participants, tasks and repetitions per class
    figures/dataset_rankings.png   the ranking bars
    figures/quality_index_by_group.png  the primary outcome, by domain and population
    figures/quality_by_dataset.png quality index distribution per dataset
    figures/odra_population_totals.png  the impairment axis, unimpaired vs impaired
    figures/signal_descriptors.png  supporting descriptors, supplementary

No repetitions are counted anywhere here. The quality index describes how well a recording
*supports* counting; see odra/quality.py for its definition. Ranking datasets by it says
which corpora are easy and which are hard, not which method is best.

    python processing/datasetCharacteristics.py
    python processing/datasetCharacteristics.py --datasets MyoGym SPAR
"""
import argparse
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd

from odra import io, metadata
from odra.io import axes, load, stream_parts
from odra.quality import describe, quality_index

ROOT = metadata.ROOT
RESULTS = os.path.join(ROOT, "results")
FIGURES = os.path.join(RESULTS, "figures")


def _round(v, n=4):
    """JSON-safe rounding: NaN and infinity become null."""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if not np.isfinite(f):
        return None
    return round(f, n)


def entry_rows(key):
    """One row per entry, with its descriptors."""
    meta = metadata.dataset(key)
    fs = meta["fs"]
    data, reps = load(key)
    rows = []
    for stream, tasks in data.items():
        person, side, trial = stream_parts(stream)
        for task, payload in tasks.items():
            trip = axes(payload)
            if trip is None:
                continue
            n = reps[stream][task]
            d = describe(*trip, fs=fs, reps=n)
            d.update(dataset=key, odra_class=meta["odra_class"],
                     population=meta.get("population", "unimpaired"), stream=stream,
                     participant=person, side=side or "", trial=trial or 0,
                     task=task, movement=metadata.movement_of(key, task), reps=n)
            d["quality_index"] = quality_index(d["periodicity"], d["period_ratio"],
                                               d["snr_db"])
            rows.append(d)
    return rows


def dataset_summary(key, rows):
    """One row per dataset, mixing registry facts with measured descriptors."""
    meta = metadata.dataset(key)
    df = pd.DataFrame(rows)
    derived_n = df["participant"].nunique() if len(df) else 0
    return {
        "dataset": key,
        "display": meta["display"],
        "year": meta["year"],
        "odra_class": meta["odra_class"],
        "population": meta.get("population", "unimpaired"),
        "condition": meta.get("condition") or "",
        "redistribution": meta["redistribution"],
        "licence": meta["licence"],
        "fs_hz": meta["fs"],
        "participants": meta["n_used"] if not meta.get("n_from_streams", True) else derived_n,
        "participants_from_streams": bool(meta.get("n_from_streams", True)),
        "streams": df["stream"].nunique() if len(df) else 0,
        "task_keys": df["task"].nunique() if len(df) else 0,
        # "tasks" counts distinct movements, collapsing the condition variants some
        # datasets encode as separate keys; "task_keys" is the raw key count.
        "tasks": df["movement"].nunique() if len(df) else 0,
        "entries": len(df),
        "repetitions": physical_reps(key, df),
        "repetitions_stored": int(df["reps"].sum()) if len(df) else 0,
        "hours": float(df["duration_s"].sum() / 3600.0) if len(df) else 0.0,
        "median_cadence_s": float(df["cadence_s"].median()) if len(df) else np.nan,
        "median_amplitude": float(df["amplitude"].median()) if len(df) else np.nan,
        "median_p2p": float(df["p2p"].median()) if len(df) else np.nan,
        "median_periodicity": float(df["periodicity"].median()) if len(df) else np.nan,
        "median_snr_db": float(df["snr_db"].replace(np.inf, np.nan).median()) if len(df) else np.nan,
        "quality_index": float(df["quality_index"].median()) if len(df) else np.nan,
    }


def physical_reps(key, df):
    """Repetitions actually performed, which is not always the sum over entries.

    Where a dataset records the same execution on both wrists it stores the count once per
    stream, so summing entries would double it. The registry marks those with `sides: 2`;
    there the count is taken once per participant, task and trial. Datasets whose two sides
    are separate executions, such as SPAR where each shoulder is exercised in turn, are
    marked `sides: 1` and every stream counts.
    """
    if not len(df):
        return 0
    if metadata.dataset(key).get("sides", 1) < 2:
        return int(df["reps"].sum())
    once = df.groupby(["participant", "task", "trial"])["reps"].max()
    return int(once.sum())


RANKINGS = [
    ("participants", "Most participants", False),
    ("tasks", "Most distinct tasks", False),
    ("repetitions", "Most repetitions", False),
    ("hours", "Most hours of signal", False),
    ("quality_index", "Best data quality index", False),
    ("median_periodicity", "Most repeatable signal", False),
    ("median_cadence_s", "Fastest cadence", True),
]


def write_rankings(fh, summary, title):
    fh.write("\n%s\n%s\n" % (title, "=" * len(title)))
    for col, label, ascending in RANKINGS:
        s = summary.dropna(subset=[col]).sort_values(col, ascending=ascending)
        if s.empty:
            continue
        fh.write("\n  %s\n" % label)
        for i, (_, r) in enumerate(s.head(5).iterrows(), 1):
            v = r[col]
            if col in ("repetitions", "participants", "tasks"):
                txt = format(int(v), ",")
            elif isinstance(v, float) and abs(v) < 100:
                txt = "%.3f" % v
            else:
                txt = "%.0f" % v
            fh.write("    %d. %-26s %s\n" % (i, r["dataset"], txt))


def figure_class_totals(summary, path):
    """Composition by movement domain: participants, distinct tasks and repetitions.

    Panels are lettered and captioned underneath rather than titled above, so the three
    donuts sit close together and read as one figure rather than three.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    classes = list(metadata.CLASSES)
    colours = {"Fitness": "#3f6fb5", "Rehab": "#c05b4d", "ADL": "#5c9e6a"}
    fields = [("participants", "Participants"), ("tasks", "Distinct tasks"),
              ("repetitions", "Repetitions")]

    fig, axs = plt.subplots(1, 3, figsize=(13.5, 6.0))
    for n, (ax, (col, label)) in enumerate(zip(axs, fields)):
        vals = [summary.loc[summary["odra_class"] == c, col].sum() for c in classes]
        total = sum(vals)
        # A thin ring leaves a wide hole, so the per-class counts fit inside without the
        # wedge percentages, which sit at 0.78 of the radius, running into them.
        wedges, _, autotexts = ax.pie(
            vals, labels=None, autopct=lambda p: "%.0f%%" % p, startangle=90,
            pctdistance=0.82, colors=[colours[c] for c in classes],
            wedgeprops=dict(width=0.36, edgecolor="white"))
        for t in autotexts:
            t.set_color("white")
            t.set_fontweight("bold")
            t.set_fontsize(16)
        ax.text(0, 0, "\n".join("%s %s" % (c, format(int(v), ","))
                                for c, v in zip(classes, vals)),
                ha="center", va="center", fontsize=14, linespacing=1.6)
        ax.set_xlabel("(%s) %s\n%s total"
                      % ("ABC"[n], label, format(int(total), ",")),
                      fontsize=19, labelpad=52)

    # Legend sits between the rings and the panel captions, so the letters stay closest to
    # the text that refers to them.
    fig.legend(wedges, ["ODRA-" + c for c in classes], loc="lower center",
               ncol=3, frameon=False, fontsize=17, bbox_to_anchor=(.5, .155))
    # Pie axes are incompatible with tight_layout, so the margins are set explicitly.
    fig.subplots_adjust(left=.02, right=.98, top=1.0, bottom=.19, wspace=.02)
    fig.savefig(path, dpi=160)
    plt.close(fig)


GROUPS = [("odra_class", "Fitness", "ODRA-Fitness", "#3f6fb5"),
          ("odra_class", "Rehab", "ODRA-Rehab", "#c05b4d"),
          ("odra_class", "ADL", "ODRA-ADL", "#5c9e6a"),
          ("population", "unimpaired", "ODRA-Unimpaired", "#8a919c"),
          ("population", "impaired", "ODRA-Impaired", "#b8443a")]


def _grouped_bars(ax, entries, col, label, annotate_fmt="%.2f", fs=1.0):
    """One panel: median and interquartile range of `col` for each of the five groupings."""
    import numpy as np
    xpos = np.arange(len(GROUPS))
    meds, los, his = [], [], []
    for field, level, _, _ in GROUPS:
        v = entries.loc[entries[field] == level, col].replace(
            [np.inf, -np.inf], np.nan).dropna()
        meds.append(float(np.median(v)) if len(v) else np.nan)
        los.append(float(np.percentile(v, 25)) if len(v) else np.nan)
        his.append(float(np.percentile(v, 75)) if len(v) else np.nan)
    meds, los, his = np.array(meds), np.array(los), np.array(his)

    bars = ax.bar(xpos, meds, color=[g[3] for g in GROUPS], width=.72,
                  edgecolor="white", linewidth=.8, zorder=2)
    # Population bars are hatched: ODRA-Rehab and ODRA-Impaired are close in hue, and colour
    # alone would suggest they are comparable members of one set rather than two groupings.
    for bar, (field, _, _, _) in zip(bars, GROUPS):
        if field == "population":
            bar.set_hatch("//")
            bar.set_edgecolor("white")
    ax.errorbar(xpos, meds, yerr=[meds - los, his - meds], fmt="none",
                ecolor="#33333388", elinewidth=1.1, capsize=3, zorder=3)
    for x, m, h in zip(xpos, meds, his):
        ax.annotate(annotate_fmt % m, xy=(x, h), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=9 * fs,
                    fontweight="bold", color="#222")

    ax.axvline(2.5, color="#bbb", linewidth=1, linestyle=(0, (3, 3)), zorder=1)
    ax.set_xticks(xpos)
    ax.set_xticklabels([g[2].replace("ODRA-", "") for g in GROUPS],
                       rotation=30, ha="right", fontsize=9 * fs)
    ax.grid(axis="y", alpha=.22, zorder=0)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.tick_params(axis="y", labelsize=8.5 * fs)
    top, bottom = np.nanmax(his), min(0, np.nanmin(los) * 1.15)
    ax.set_ylim(bottom, top * 1.18 if top > 0 else 1)
    return meds


def _group_legend(fig, y=-.01, ncol=5, fontsize=9.5):
    import matplotlib.pyplot as plt
    handles = [plt.Rectangle((0, 0), 1, 1, facecolor=g[3], edgecolor="white",
                             hatch="//" if g[0] == "population" else None)
               for g in GROUPS]
    fig.legend(handles, [g[2] for g in GROUPS], loc="lower center", ncol=ncol,
               frameon=False, fontsize=fontsize, bbox_to_anchor=(.5, y))


def figure_population_totals(summary, path):
    """The impairment axis as one stacked bar per quantity.

    Domain and population are independent: ODRA-Rehab is mostly unimpaired people performing
    rehabilitation movements, so crossing the two axes would mislead and this figure asks only
    who performed the movements. Each bar runs the full 100%, which is what makes the
    imbalance legible: the impaired share is a sliver whose width is the finding.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pops = list(metadata.POPULATIONS)
    colours = {"unimpaired": "#8a919c", "impaired": "#b8443a"}
    fields = [("datasets", "Datasets"), ("participants", "Participants"),
              ("tasks", "Distinct tasks"), ("repetitions", "Repetitions")]

    totals = {}
    for pop in pops:
        sub = summary[summary["population"] == pop]
        totals[pop] = {"datasets": len(sub), "participants": sub["participants"].sum(),
                       "tasks": sub["tasks"].sum(),
                       "repetitions": sub["repetitions"].sum()}
    grand = {col: totals["unimpaired"][col] + totals["impaired"][col] for col, _ in fields}

    fig, ax = plt.subplots(figsize=(7.8, 3.7))
    ypos = np.arange(len(fields))[::-1]
    left = np.zeros(len(fields))
    for pop in pops:
        share = np.array([100.0 * totals[pop][col] / grand[col] if grand[col] else 0
                          for col, _ in fields])
        ax.barh(ypos, share, left=left, height=.6, color=colours[pop],
                label="ODRA-%s" % pop.capitalize(), edgecolor="white", linewidth=.8)
        for y, w, l, (col, _) in zip(ypos, share, left, fields):
            n = totals[pop][col]
            if pop == "unimpaired":
                ax.text(l + w / 2, y, "%s   %.1f%%" % (format(int(n), ","), w),
                        va="center", ha="center", color="white", fontsize=12)
            else:
                # The impaired slice is too thin to label inside, so it is labelled outside.
                ax.text(101.5, y, "%s   %.1f%%" % (format(int(n), ","), w),
                        va="center", ha="left", color=colours[pop],
                        fontsize=12, fontweight="bold")
        left = left + share

    ax.set_yticks(ypos)
    ax.set_yticklabels([label for _, label in fields], fontsize=13)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xlabel("share of ODRA (%)", fontsize=12.5)
    ax.tick_params(axis="x", labelsize=11.5)
    ax.grid(axis="x", alpha=.2)
    ax.set_axisbelow(True)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.tick_params(axis="y", length=0)

    # Legend placed in figure coordinates rather than through tight_layout: an anchored
    # legend fights its box, which left a dead gap under the axis.
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .015),
               ncol=2, frameon=False, fontsize=12.5)
    fig.subplots_adjust(left=.20, right=.79, top=.96, bottom=.28)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def figure_quality(entries, path):
    """The primary outcome on its own: data quality index for each of the five groupings.

    The five bars are not a partition. Every recording contributes once to a movement domain
    and once to a population, which is why the two groupings are separated by a divider and
    the population bars are hatched.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.4, 5.4))
    _grouped_bars(ax, entries, "quality_index", "Data quality index", fs=1.65)
    ax.set_ylabel("data quality index per recording", fontsize=15)
    _group_legend(fig, y=.008, ncol=3, fontsize=14)
    fig.subplots_adjust(left=.13, right=.97, top=.97, bottom=.36)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def figure_quality_by_dataset(entries, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colours = {"Fitness": "#3f6fb5", "Rehab": "#c05b4d", "ADL": "#5c9e6a"}
    order = (entries.groupby("dataset")["quality_index"].median()
             .sort_values().index.tolist())
    cls = entries.groupby("dataset")["odra_class"].first()
    fig, ax = plt.subplots(figsize=(12.5, 9.6))
    parts = [entries.loc[entries["dataset"] == d, "quality_index"].dropna().values
             for d in order]
    kw = dict(patch_artist=True, widths=0.65,
              flierprops=dict(markersize=2.5, alpha=0.35))
    try:                                   # matplotlib >= 3.11
        bp = ax.boxplot(parts, orientation="horizontal", **kw)
    except TypeError:
        bp = ax.boxplot(parts, vert=False, **kw)
    for patch, d in zip(bp["boxes"], order):
        patch.set_facecolor(colours[cls[d]])
        patch.set_alpha(0.75)
    for m in bp["medians"]:
        m.set_color("black")
        m.set_linewidth(1.4)

    pop = entries.groupby("dataset")["population"].first()
    ax.set_yticklabels(["%s %s" % (d, "\u25c6" if pop.get(d) == "impaired" else " ")
                        for d in order], fontsize=14)
    for tick, d in zip(ax.get_yticklabels(), order):
        if pop.get(d) == "impaired":
            tick.set_color("#b8443a")
            tick.set_fontweight("bold")

    ax.set_xlabel("data quality index per recording (higher supports counting better)",
                  fontsize=17, labelpad=12)
    ax.tick_params(axis="x", labelsize=14)
    ax.grid(axis="x", alpha=0.25)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=colours[c]) for c in metadata.CLASSES]
    handles.append(plt.Line2D([], [], marker="D", linestyle="none", color="#b8443a",
                              markersize=9))
    # Below the axis: at this font size an in-axes legend covers the lowest-scoring boxes.
    ax.legend(handles, ["ODRA-" + c for c in metadata.CLASSES] + ["impaired participants"],
              loc="upper center", bbox_to_anchor=(.5, -.085), ncol=4, frameon=False,
              fontsize=15)
    fig.subplots_adjust(left=.215, right=.985, top=.99, bottom=.145)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def figure_descriptors(entries, path):
    """Supporting descriptors, for Supplementary Material.

    The quality index is reported separately as the primary outcome; these four say why a
    group scores as it does. Each keeps its own panel because the units are unrelated, and
    panels are lettered and captioned underneath to match the composition figures.
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cols = [("cadence_s", "Cadence (s per repetition)", "%.2f"),
            ("p2p", "Peak-to-peak excursion", "%.2f"),
            ("periodicity", "Periodicity", "%.2f"),
            ("snr_db", "In-band SNR (dB)", "%.2f")]

    fig, axs = plt.subplots(2, 2, figsize=(12.5, 10.4))
    for n, (ax, (col, label, fmt)) in enumerate(zip(axs.ravel(), cols)):
        _grouped_bars(ax, entries, col, label, annotate_fmt=fmt, fs=1.65)
        ax.set_xlabel("(%s) %s" % ("ABCD"[n], label), fontsize=17, labelpad=16)

    _group_legend(fig, y=.005, ncol=5, fontsize=13)
    fig.subplots_adjust(left=.09, right=.97, top=.98, bottom=.20, hspace=.50, wspace=.22)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def figure_rankings(summary, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colours = {"Fitness": "#3f6fb5", "Rehab": "#c05b4d", "ADL": "#5c9e6a"}
    # Top row is what each dataset contributes, bottom row is how its signals behave. The
    # quality index is not repeated here: it is the primary outcome and has its own figures.
    # Peak-to-peak excursion is deliberately not one of the bottom-row panels. Sources publish
    # accelerometry in g or in m/s2 and VIDIMU in degrees, and the registry records no unit,
    # so ranking datasets on excursion would rank unit conventions. The three panels used here
    # are all unit-free or in seconds, and so are comparable across all 25 datasets.
    cols = [("participants", "Participants"),
            ("tasks", "Distinct tasks"),
            ("repetitions", "Repetitions"),
            ("median_periodicity", "Periodicity"),
            ("median_snr_db", "In-band SNR (dB)"),
            ("median_cadence_s", "Cadence (s per repetition)")]
    fig, axs = plt.subplots(2, 3, figsize=(19, 12.5))
    for n, (ax, (col, label)) in enumerate(zip(axs.ravel(), cols)):
        s = summary.dropna(subset=[col]).sort_values(col)
        ax.barh(s["dataset"], s[col],
                color=[colours[c] for c in s["odra_class"]])
        ax.set_xlabel("(%s) %s" % ("ABCDEF"[n], label), fontsize=18, labelpad=14)
        ax.tick_params(axis="y", labelsize=11)
        ax.tick_params(axis="x", labelsize=13)
        ax.grid(axis="x", alpha=0.25)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        if col == "repetitions":
            ax.set_xscale("log")
        if col == "median_snr_db":
            # This is the only panel that goes negative, and 0 dB is the meaningful boundary:
            # below it more power sits outside the repetition band than inside it.
            ax.axvline(0, color="#444", linewidth=1.0)
    handles = [plt.Rectangle((0, 0), 1, 1, color=colours[c]) for c in metadata.CLASSES]
    fig.legend(handles, ["ODRA-" + c for c in metadata.CLASSES], loc="lower center",
               ncol=3, frameon=False, fontsize=17)
    # wspace has to clear the longest dataset name, which is drawn into the gap on its left.
    fig.subplots_adjust(left=.105, right=.99, top=.99, bottom=.115,
                        hspace=.34, wspace=.48)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--datasets", nargs="*", help="limit to these dataset keys")
    args = ap.parse_args()

    os.makedirs(FIGURES, exist_ok=True)
    keys = args.datasets or io.available()
    missing = [k for k in metadata.datasets() if k not in io.available()]

    all_rows, summaries = [], []
    for key in keys:
        print("  %-26s ..." % key, end="", flush=True)
        rows = entry_rows(key)
        all_rows.extend(rows)
        summaries.append(dataset_summary(key, rows))
        print(" %5d entries" % len(rows), flush=True)

    entries = pd.DataFrame(all_rows)
    summary = pd.DataFrame(summaries).sort_values(["odra_class", "dataset"])

    per_task = (entries.groupby(["dataset", "odra_class", "task"])
                .agg(entries=("reps", "size"), repetitions=("reps", "sum"),
                     median_cadence_s=("cadence_s", "median"),
                     median_amplitude=("amplitude", "median"),
                     median_p2p=("p2p", "median"),
                     median_periodicity=("periodicity", "median"),
                     quality_index=("quality_index", "median"))
                .reset_index())

    by_population = (summary.groupby("population")
                     .agg(datasets=("dataset", "size"),
                          participants=("participants", "sum"),
                          tasks=("tasks", "sum"),
                          entries=("entries", "sum"),
                          repetitions=("repetitions", "sum"),
                          hours=("hours", "sum"),
                          median_cadence_s=("median_cadence_s", "median"),
                          median_p2p=("median_p2p", "median"),
                          median_periodicity=("median_periodicity", "median"),
                          quality_index=("quality_index", "median"))
                     .reset_index())

    by_class = (summary.groupby("odra_class")
                .agg(datasets=("dataset", "size"), participants=("participants", "sum"),
                     tasks=("tasks", "sum"), task_keys=("task_keys", "sum"),
                     entries=("entries", "sum"), repetitions=("repetitions", "sum"),
                     hours=("hours", "sum"),
                     median_cadence_s=("median_cadence_s", "median"),
                     median_p2p=("median_p2p", "median"),
                     median_periodicity=("median_periodicity", "median"),
                     quality_index=("quality_index", "median"))
                .reset_index())

    xlsx = os.path.join(RESULTS, "dataset_characteristics.xlsx")
    with pd.ExcelWriter(xlsx, engine="openpyxl") as xl:
        summary.to_excel(xl, sheet_name="datasets", index=False)
        by_class.to_excel(xl, sheet_name="by_class", index=False)
        by_population.to_excel(xl, sheet_name="by_population", index=False)
        per_task.to_excel(xl, sheet_name="tasks", index=False)
        entries.to_excel(xl, sheet_name="entries", index=False)
    print("\nwrote %s" % xlsx)

    txt = os.path.join(RESULTS, "dataset_characteristics.txt")
    with open(txt, "w", encoding="utf-8") as fh:
        fh.write("ODRA dataset characteristics\n")
        fh.write("%d datasets described, %d entries, %s repetitions\n"
                 % (len(summary), len(entries), format(int(entries["reps"].sum()), ",")))
        if missing:
            fh.write("not present locally, so not described: %s\n" % ", ".join(missing))
        fh.write("\nODRA is a harmonisation of datasets published by other groups; only "
                 "RehabSimUCI is introduced with this work.\n")
        fh.write("\n\nPER POPULATION\n==============\n")
        fh.write(by_population.to_string(index=False, float_format=lambda v: "%.3f" % v))
        fh.write("\n\n\nPER CLASS\n=========\n")
        fh.write(by_class.to_string(index=False, float_format=lambda v: "%.3f" % v))
        fh.write("\n\n\nPER DATASET\n===========\n")
        fh.write(summary.drop(columns=["display", "licence"]).to_string(
            index=False, float_format=lambda v: "%.3f" % v))
        write_rankings(fh, summary, "\n\nRANKINGS, ALL DATASETS")
        for c in metadata.CLASSES:
            sub = summary[summary["odra_class"] == c]
            if not sub.empty:
                write_rankings(fh, sub, "\nRANKINGS, ODRA-%s" % c)
    print("wrote %s" % txt)

    # Summary for the GitHub Pages dashboard. It carries statistics only, never signal
    # samples, so the datasets ODRA may not redistribute can still be browsed before download.
    site_dir = os.path.join(ROOT, "site")
    os.makedirs(site_dir, exist_ok=True)
    payload = {"generated": pd.Timestamp.utcnow().strftime("%Y-%m-%d"),
               "classes": list(metadata.CLASSES), "datasets": []}
    for _, row in summary.iterrows():
        meta = metadata.dataset(row["dataset"])
        tasks = per_task[per_task["dataset"] == row["dataset"]]
        payload["datasets"].append({
            "key": row["dataset"], "display": meta["display"], "year": meta["year"],
            "odra_class": row["odra_class"], "licence": meta["licence"],
            "population": row["population"], "condition": row["condition"],
            "redistribution": meta["redistribution"], "doi": meta.get("doi"),
            "source_url": meta.get("source_url"),
            "introduced_here": bool(meta.get("introduced_here", False)),
            "fs_hz": meta["fs"], "fs_gyro_hz": meta.get("fs_gyro"),
            "channels": meta["channels"],
            "participants": int(row["participants"]),
            "participants_from_streams": bool(row["participants_from_streams"]),
            "streams": int(row["streams"]), "task_keys": int(row["task_keys"]),
            "tasks": int(row["tasks"]), "entries": int(row["entries"]),
            "repetitions": int(row["repetitions"]),
            "repetitions_stored": int(row["repetitions_stored"]),
            "hours": round(float(row["hours"]), 3),
            "median_cadence_s": _round(row["median_cadence_s"]),
            "median_amplitude": _round(row["median_amplitude"]),
            "median_p2p": _round(row["median_p2p"]),
            "median_periodicity": _round(row["median_periodicity"]),
            "median_snr_db": _round(row["median_snr_db"]),
            "quality_index": _round(row["quality_index"]),
            "source_n": meta.get("n"), "source_tasks": meta.get("tasks"),
            "source_reps": meta.get("reps"),
            # Distinct from the "tasks" count above, which this key used to shadow.
            "task_table": [{"task": t["task"], "entries": int(t["entries"]),
                            "repetitions": int(t["repetitions"]),
                            "median_cadence_s": _round(t["median_cadence_s"]),
                            "median_amplitude": _round(t["median_amplitude"]),
                            "median_p2p": _round(t["median_p2p"]),
                            "median_periodicity": _round(t["median_periodicity"]),
                            "quality_index": _round(t["quality_index"])}
                           for _, t in tasks.sort_values("task").iterrows()],
        })
    payload["populations"] = list(metadata.POPULATIONS)
    payload["by_population"] = [{k: (v if not isinstance(v, float) else round(v, 3))
                                 for k, v in rec.items()}
                                for rec in by_population.to_dict(orient="records")]
    payload["by_class"] = [{k: (v if not isinstance(v, float) else round(v, 3))
                            for k, v in rec.items()}
                           for rec in by_class.to_dict(orient="records")]
    with open(os.path.join(site_dir, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1)
    # The same payload as a script, so the dashboard also works when index.html is opened
    # straight from disk: fetch() refuses file:// URLs, a <script> tag does not.
    with open(os.path.join(site_dir, "summary.js"), "w", encoding="utf-8") as fh:
        fh.write("window.ODRA_SUMMARY = ")
        json.dump(payload, fh, separators=(",", ":"))
        fh.write(";\n")
    print("wrote %s and summary.js" % os.path.join(site_dir, "summary.json"))

    figure_class_totals(summary, os.path.join(FIGURES, "odra_class_totals.png"))
    figure_population_totals(summary, os.path.join(FIGURES, "odra_population_totals.png"))
    figure_rankings(summary, os.path.join(FIGURES, "dataset_rankings.png"))
    figure_quality(entries, os.path.join(FIGURES, "quality_index_by_group.png"))
    figure_quality_by_dataset(entries, os.path.join(FIGURES, "quality_by_dataset.png"))
    figure_descriptors(entries, os.path.join(FIGURES, "signal_descriptors.png"))
    print("wrote 6 figures to %s" % FIGURES)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
