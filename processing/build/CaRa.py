"""Rebuild the ODRA pairs for CaRa-Fitness and CaRa-ADL.

CaRa is CC BY 4.0, so the pairs ship with ODRA. This script reproduces them exactly.
One source release yields two ODRA datasets, so this one script builds both.

    Source: https://github.com/bbvisual/CaRaCount
    Needs:  <source>/CaRa dataset/{train,val}/<Action>/<P n>/<Session k>/*.csv

Files are named <epoch_ms>_<P n>_<action>_<reps>.csv with columns timestamp in milliseconds
then ax, ay, az, gx, gy, gz and no header. The action name in the filename is the task id; it
differs from the folder name for seven actions and is the more specific of the two. Trials are
ordered by the leading timestamp within a participant-and-action pair, so trial1 is always the
short Session 1 exemplar.

Changes: the train and val folders are a modeling split over action classes, not a quality
split, so both are used. The folder under train/Swinging named after a person rather than a
participant number is excluded: it cannot be attributed to P1-P10 and its name is a personal
identifier. The 50 actions are partitioned by domain into the two subsets. Fifteen ADL actions
are then removed on the criterion documented in docs/cleaning/, and two
entries are removed because their label implies a rate above 3.3 repetitions per second, which
no arm or whole-body movement sustains. One hammering recording of participant 10 is stored twice
in the source, labeled 5 and 15; the copy labeled 5 is removed because the signal shows about
15 blows.
"""
import csv
import os
import re
from collections import defaultdict

from _common import CHANNELS, parse_args, write_pair

FS = 100.0
IMPOSSIBLE_S_PER_REP = 0.3
MISLABELED_COPIES = {(10, 4, "Usingahammer")}      # participant, trial, action
NAME = re.compile(r"^(\d+)_(P\d+)_(.+)_(\d+)\.csv$")

# Physical training and sport. ODRA has no third bucket, so music, kitchen, office, tool-use
# and locomotion actions all fall to ADL, Walking among them.
FITNESS = {
    "Bouncingball", "Boxing", "Crunch", "Jumpingjack", "Jumpshot", "Playingbadminton",
    "Pullup", "Lunge", "Pushup", "Squat", "Skippingrope",
}

# (i) a single or compound act rather than a cycle; (ii) a continuous manipulation whose
# repetition boundary is set by the object rather than the movement; (iii) the wrist is not
# the primary moving segment.
REMOVE = {
    "Drinkingwater": "i", "Pickingup": "i", "Pouringwater": "i",
    "Puttingclothesinawashingmachine": "i", "Puttingdishesintoakitchencabinet": "i",
    "Packing": "i", "Hanginglaundry": "i", "Usingchopsticks": "i",
    "Gratingcucumber": "ii", "Peelingcucumber": "ii", "Slicingcucumber": "ii",
    "Spreading": "ii", "Readingnewspaper": "ii", "Writing": "ii",
    "Typing": "iii",
}


def scan(root):
    items = defaultdict(list)
    skipped = []
    for split in sorted(os.listdir(root)):
        sp = os.path.join(root, split)
        if not os.path.isdir(sp):
            continue
        for action in sorted(os.listdir(sp)):
            ap = os.path.join(sp, action)
            for person in sorted(os.listdir(ap)):
                pp = os.path.join(ap, person)
                for session in sorted(os.listdir(pp)):
                    spp = os.path.join(pp, session)
                    if not os.path.isdir(spp):
                        continue
                    for f in sorted(os.listdir(spp)):
                        if not f.endswith(".csv"):
                            continue
                        m = NAME.match(f)
                        if m is None:
                            skipped.append(os.path.join(spp, f))
                            continue
                        items[(m.group(3), int(m.group(2)[1:]))].append(
                            (int(m.group(1)), int(m.group(4)), os.path.join(spp, f)))
    for k in items:
        items[k].sort()
    return items, skipped


def load(path):
    chans = [[] for _ in CHANNELS]
    with open(path, newline="") as fh:
        for row in csv.reader(fh):
            if not row or not row[0].strip():
                continue
            for i in range(6):
                chans[i].append(float(row[i + 1]))
    return dict(zip(CHANNELS, chans))


def main():
    args = parse_args("CaRa-Fitness", "<source>/CaRa dataset/{train,val}/...")
    root = os.path.join(args.source, "CaRa dataset")
    if not os.path.isdir(root):
        root = args.source
    items, skipped = scan(root)
    if skipped:
        print("excluded as unattributable to a participant number:")
        for s in skipped:
            print("   %s" % os.path.relpath(s, root))

    out = {"CaRa-Fitness": ({}, {}), "CaRa-ADL": ({}, {})}
    dropped_actions = defaultdict(lambda: [0, 0])
    dropped_entries = []
    for (task, person), lst in sorted(items.items()):
        subset = "CaRa-Fitness" if task in FITNESS else "CaRa-ADL"
        data, reps = out[subset]
        for idx, (_, n, path) in enumerate(lst):
            if task in REMOVE:
                dropped_actions[task][0] += 1
                dropped_actions[task][1] += n
                continue
            if (person, idx + 1, task) in MISLABELED_COPIES:
                continue
            payload = load(path)
            if (len(payload["ax"]) / FS) / n < IMPOSSIBLE_S_PER_REP:
                dropped_entries.append((subset, person, idx + 1, task, n))
                continue
            stream = "Subject %d trial%d" % (person, idx + 1)
            data.setdefault(stream, {})[task] = payload
            reps.setdefault(stream, {})[task] = n

    print("\nremoved %d actions, %d entries, %s repetitions"
          % (len(dropped_actions), sum(v[0] for v in dropped_actions.values()),
             format(sum(v[1] for v in dropped_actions.values()), ",")))
    for t in sorted(dropped_actions):
        print("   %-34s (%s)  %3d entries  %5d reps"
              % (t, REMOVE[t], dropped_actions[t][0], dropped_actions[t][1]))
    for subset, person, trial, task, n in dropped_entries:
        print("   impossible rate: %s Subject %d trial%d / %s, %d reps"
              % (subset, person, trial, task, n))

    for key, (data, reps) in out.items():
        write_pair(key, data, reps, args.out)


if __name__ == "__main__":
    main()
