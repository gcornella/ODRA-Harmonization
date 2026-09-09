"""Rebuild the ODRA pairs for DWC-Fitness, DWC-Rehab and DWC-ADL.

DWC carries no licence, so rights to redistribute a reformatted copy were never granted.
Download the original yourself and run this script; it reproduces the shared files exactly.
One source release yields three ODRA datasets, so this one script builds all three.

    Source: https://github.com/cvlab-stonybrook/ExRAC  (archive DWC_v1)
    Needs:  <source>/real_data/metadata_v1.json
            <source>/real_data/<subject>/<path_index>/sensor.csv

Wrist accelerometer and gyroscope at 100 Hz. Source columns acc_x/y/z become ax/ay/az and
gryo_x/y/z (the source's spelling) become gx/gy/gz. The synthetic `syn_data` set is not used.

The source holds 1,502 recordings but only 1,379 distinct subject-and-action pairs, because 31
pairs were recorded more than once. Each pair becomes one entry, concatenating its recordings
in ascending path_index order, with the repetition label the sum of their `count` fields.

Actions are numbered rather than named in the source. The names below were assigned during
adaptation and the number-to-name map is recorded here so the rebuild is exact. The 50 actions
are partitioned by domain into the three subsets; eight are removed on the criterion in
docs/dataset-cleaning-instructions.md and so do not appear in this map.
"""
import csv
import json
import os
from collections import defaultdict

from _common import CHANNELS, parse_args, require, write_pair

FS = 100.0
SOURCE_COLUMNS = ("acc_x", "acc_y", "acc_z", "gryo_x", "gryo_y", "gryo_z")

# action_category -> (task name, subset). Actions removed under the definitional criterion,
# (i) single or compound acts, (ii) object-bounded manipulations, (iii) the wrist not being
# the primary moving segment, are absent from this map and are therefore not exported:
# step, throwing ball, pick up, drinking/eating, flipping pages, pealing, slicing, grating.
CATEGORY_NAMES = {
    1: ("tapping pen", "DWC-ADL"),
    2: ("waving hand", "DWC-ADL"),
    3: ("clapping hand", "DWC-ADL"),
    6: ("walking", "DWC-ADL"),
    7: ("watering", "DWC-ADL"),
    8: ("brushing teeth", "DWC-ADL"),
    9: ("brushing hair", "DWC-ADL"),
    11: ("scanning", "DWC-ADL"),
    12: ("parade", "DWC-ADL"),
    13: ("dumbell curl", "DWC-Fitness"),
    14: ("squat", "DWC-Fitness"),
    15: ("lunge", "DWC-Fitness"),
    16: ("push up", "DWC-Fitness"),
    17: ("overhead press", "DWC-Fitness"),
    18: ("sit up", "DWC-Fitness"),
    19: ("stretching", "DWC-Fitness"),
    21: ("skipping", "DWC-Fitness"),
    22: ("pumping fist", "DWC-Fitness"),
    23: ("tennis racket swinging", "DWC-Fitness"),
    24: ("rope training", "DWC-Fitness"),
    27: ("stirring", "DWC-ADL"),
    30: ("rolling flour", "DWC-ADL"),
    31: ("cleaning dishes", "DWC-ADL"),
    32: ("sweeping", "DWC-ADL"),
    33: ("mopping", "DWC-ADL"),
    34: ("wiping table", "DWC-ADL"),
    35: ("wiping window", "DWC-ADL"),
    36: ("ironing", "DWC-ADL"),
    37: ("nailing", "DWC-ADL"),
    38: ("sawing", "DWC-ADL"),
    39: ("painting", "DWC-ADL"),
    40: ("flipping", "DWC-ADL"),
    41: ("cutting", "DWC-ADL"),
    42: ("shaking clothes", "DWC-ADL"),
    43: ("playing ukulele", "DWC-ADL"),
    44: ("playing drum", "DWC-ADL"),
    45: ("playing cajon", "DWC-ADL"),
    46: ("shoulder extension", "DWC-Rehab"),
    47: ("shoulder abduction", "DWC-Rehab"),
    48: ("shoulder scaption", "DWC-Rehab"),
    49: ("wrist rotation", "DWC-Rehab"),
    50: ("hip rotation", "DWC-Rehab"),
}


def load(path):
    with open(path, newline="") as fh:
        rows = list(csv.reader(fh))
    header = rows[0]
    idx = [header.index(c) for c in SOURCE_COLUMNS]
    cols = [[] for _ in CHANNELS]
    for row in rows[1:]:
        if not row or not row[0].strip():
            continue
        for i, j in enumerate(idx):
            cols[i].append(float(row[j]))
    return cols


def main():
    args = parse_args("DWC-Fitness", "<source>/real_data/<subject>/<path_index>/sensor.csv")
    root = args.source
    for candidate in ("real_data", os.path.join("DWC_v1", "real_data")):
        if os.path.isdir(os.path.join(root, candidate)):
            root = os.path.join(root, candidate)
            break
    require(os.path.join(root, "metadata_v1.json"), "metadata_v1.json")

    with open(os.path.join(root, "metadata_v1.json"), encoding="utf-8") as fh:
        meta = json.load(fh)

    pairs = defaultdict(list)
    for record in meta.values():
        pairs[(record["subject_id"], record["action_category"])].append(
            (record["path_index"], record["count"]))

    out = {n: ({}, {}) for n in ("DWC-Fitness", "DWC-Rehab", "DWC-ADL")}
    skipped = defaultdict(lambda: [0, 0])
    for (subject, category), recordings in sorted(pairs.items(), key=lambda kv: str(kv[0])):
        named = CATEGORY_NAMES.get(int(category))
        if named is None:
            skipped[category][0] += 1
            skipped[category][1] += sum(c for _, c in recordings)
            continue
        task, subset = named
        cols = [[] for _ in CHANNELS]
        total = 0
        for path_index, count in sorted(recordings, key=lambda x: int(x[0])):
            got = load(os.path.join(root, str(subject), str(path_index), "sensor.csv"))
            for i in range(6):
                cols[i].extend(got[i])
            total += count
        data, reps = out[subset]
        stream = "Subject %s" % subject
        data.setdefault(stream, {})[task] = dict(zip(CHANNELS, cols))
        reps.setdefault(stream, {})[task] = total
        print("  %-10s %-26s %6d samples" % (stream, task, len(cols[0])), flush=True)

    print("\nnot exported, removed under the definitional criterion: %d action categories, "
          "%d entries, %s repetitions"
          % (len(skipped), sum(v[0] for v in skipped.values()),
             format(sum(v[1] for v in skipped.values()), ",")))

    for key, (data, reps) in out.items():
        write_pair(key, data, reps, args.out)


if __name__ == "__main__":
    main()
