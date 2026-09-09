"""Statistical comparison of the data quality index across ODRA groupings.

Two questions, tested separately because the axes are independent and are not crossed:

    1. Does the quality index differ across the three movement domains?
    2. Is the quality index lower for impaired than for unimpaired participants?

Both are tested at two levels of analysis, and the difference between them matters more than
any p-value here.

RECORDING LEVEL treats each of the 13,883 recordings as an observation. Recordings within a
dataset share participants, a device, a sampling rate and a protocol, so they are not
independent. At this n almost any difference reaches significance, and the p-values are
therefore reported as descriptive only. Effect sizes are the informative output.

DATASET LEVEL treats each dataset's median as one observation, n = 25. This respects the
clustering, at the cost of power. It is the conservative test and the one to quote.

For the population comparison the dataset level has n = 2 against n = 23, which cannot
separate "impaired" from "these two particular datasets". That limitation is reported rather
than hidden by a recording-level p-value.

    python processing/qualityStatistics.py
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
from scipy import stats

from odra import metadata

RESULTS = os.path.join(metadata.ROOT, "results")
XLSX = os.path.join(RESULTS, "dataset_characteristics.xlsx")
OUT = os.path.join(RESULTS, "quality_statistics.txt")
METRIC = "quality_index"


def cliffs_delta(a, b):
    """Non-parametric effect size in [-1, 1]: P(a > b) - P(a < b).

    Reported instead of Cohen's d because the index is bounded and skewed. Thresholds follow
    the usual convention: 0.147 negligible, 0.33 small, 0.474 medium.
    """
    a, b = np.asarray(a), np.asarray(b)
    n = a.size * b.size
    if n == 0:
        return np.nan
    # rank-based computation, so this stays tractable at n = 10,000
    joint = np.concatenate([a, b])
    ranks = stats.rankdata(joint)
    ra = ranks[:a.size].sum()
    u = ra - a.size * (a.size + 1) / 2.0
    return 2.0 * u / n - 1.0


def magnitude(d):
    d = abs(d)
    if np.isnan(d):
        return "undefined"
    if d < 0.147:
        return "negligible"
    if d < 0.33:
        return "small"
    if d < 0.474:
        return "medium"
    return "large"


def epsilon_squared(h, n, k):
    """Effect size for Kruskal-Wallis, in [0, 1]."""
    return (h - k + 1) / (n - k) if n > k else np.nan


def describe(fh, name, groups):
    fh.write("\n  %-14s %7s %9s %9s %9s\n" % (name, "n", "median", "IQR low", "IQR high"))
    for label, v in groups:
        fh.write("  %-14s %7d %9.3f %9.3f %9.3f\n"
                 % (label, len(v), np.median(v),
                    np.percentile(v, 25), np.percentile(v, 75)))


def compare(fh, title, groups, paired_note=""):
    """Kruskal-Wallis or Mann-Whitney as appropriate, with effect sizes and post-hoc."""
    labels = [g[0] for g in groups]
    data = [np.asarray(g[1], dtype=float) for g in groups]
    data = [d[np.isfinite(d)] for d in data]
    n_total = sum(d.size for d in data)

    fh.write("\n%s\n%s\n" % (title, "-" * len(title)))
    describe(fh, "group", list(zip(labels, data)))
    if paired_note:
        fh.write("\n  %s\n" % paired_note)

    if min(d.size for d in data) < 3:
        fh.write("\n  Not tested: a group has fewer than 3 observations.\n")
        return

    if len(data) > 2:
        h, p = stats.kruskal(*data)
        eps = epsilon_squared(h, n_total, len(data))
        fh.write("\n  Kruskal-Wallis   H = %.2f, df = %d, p = %s\n"
                 % (h, len(data) - 1, fmt_p(p)))
        fh.write("  Effect size      epsilon-squared = %.4f\n" % eps)
        f, pf = stats.f_oneway(*data)
        fh.write("  One-way ANOVA    F = %.2f, p = %s   (reported for comparison; the\n"
                 "                   index is bounded and skewed, so Kruskal-Wallis is\n"
                 "                   the primary test)\n" % (f, fmt_p(pf)))

        fh.write("\n  Pairwise Mann-Whitney, Holm-corrected:\n")
        pairs = list(itertools.combinations(range(len(data)), 2))
        raw = []
        for i, j in pairs:
            u, pu = stats.mannwhitneyu(data[i], data[j], alternative="two-sided")
            raw.append(pu)
        adj = holm(raw)
        for (i, j), pu, pa in zip(pairs, raw, adj):
            d = cliffs_delta(data[i], data[j])
            fh.write("    %-11s vs %-11s  p = %-10s p_adj = %-10s "
                     "Cliff's delta = %+.3f (%s)\n"
                     % (labels[i], labels[j], fmt_p(pu), fmt_p(pa), d, magnitude(d)))
    else:
        u, p = stats.mannwhitneyu(data[0], data[1], alternative="two-sided")
        d = cliffs_delta(data[0], data[1])
        fh.write("\n  Mann-Whitney U   U = %.0f, p = %s\n" % (u, fmt_p(p)))
        fh.write("  Effect size      Cliff's delta = %+.3f (%s)\n" % (d, magnitude(d)))


def holm(pvals):
    """Holm-Bonferroni adjustment."""
    p = np.asarray(pvals, dtype=float)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, idx in enumerate(order):
        val = (len(p) - rank) * p[idx]
        running = max(running, val)
        adj[idx] = min(running, 1.0)
    return adj


def fmt_p(p):
    if not np.isfinite(p):
        return "n/a"
    return "%.3g" % p if p >= 1e-300 else "<1e-300"


def main():
    entries = pd.read_excel(XLSX, "entries")
    summary = pd.read_excel(XLSX, "datasets")
    entries = entries[np.isfinite(entries[METRIC])]

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("Data quality index: statistical comparison across ODRA groupings\n")
        fh.write("=" * 70 + "\n")
        fh.write("\nThe movement-domain and population axes are independent and are tested\n"
                 "separately. They are not crossed: every recording contributes once to a\n"
                 "domain and once to a population.\n")

        fh.write("\n\n" + "=" * 70 + "\n")
        fh.write("DATASET LEVEL  (n = %d datasets, one median each)\n" % len(summary))
        fh.write("The conservative analysis. Recordings within a dataset share participants,\n"
                 "device and protocol, so the dataset is the independent unit.\n")
        fh.write("=" * 70 + "\n")

        compare(fh, "Question 1. Quality index across movement domains",
                [(c, summary.loc[summary["odra_class"] == c, METRIC].values)
                 for c in metadata.CLASSES])

        imp = summary.loc[summary["population"] == "impaired", METRIC].values
        unimp = summary.loc[summary["population"] == "unimpaired", METRIC].values
        compare(fh, "Question 2. Quality index by population",
                [("unimpaired", unimp), ("impaired", imp)],
                paired_note=("Only %d datasets record impaired participants, so this "
                             "comparison cannot separate\n  the effect of impairment from "
                             "the identity of those two datasets." % len(imp)))

        fh.write("\n\n" + "=" * 70 + "\n")
        fh.write("RECORDING LEVEL  (n = %d recordings)\n" % len(entries))
        fh.write("Descriptive only. Recordings within a dataset are not independent, so the\n"
                 "p-values below are inflated by pseudoreplication; at this sample size a\n"
                 "negligible difference still reaches p < 0.001. Read the effect sizes.\n")
        fh.write("=" * 70 + "\n")

        compare(fh, "Question 1. Quality index across movement domains",
                [(c, entries.loc[entries["odra_class"] == c, METRIC].values)
                 for c in metadata.CLASSES])
        compare(fh, "Question 2. Quality index by population",
                [("unimpaired",
                  entries.loc[entries["population"] == "unimpaired", METRIC].values),
                 ("impaired",
                  entries.loc[entries["population"] == "impaired", METRIC].values)])

        fh.write("\n\n" + "=" * 70 + "\n")
        fh.write("HOW TO REPORT\n")
        fh.write("=" * 70 + "\n")
        fh.write("Quote the dataset-level tests. They respect the clustering and are the\n"
                 "defensible answer to 'do these groups differ'. Where a dataset-level test\n"
                 "is not significant, say so plainly: with 25 datasets, and 2 of them\n"
                 "recording impaired participants, ODRA is descriptively imbalanced but\n"
                 "underpowered for inference about impairment. That is itself the finding.\n")
    print(open(OUT, encoding="utf-8").read())
    print("written to %s" % OUT)


if __name__ == "__main__":
    main()
