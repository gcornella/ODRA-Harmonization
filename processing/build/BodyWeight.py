"""Rebuild the ODRA pair for BodyWeight.

The BodyWeight release carries no licence file; its README says only "The dataset is free to
use for anyone, so if you use it please cite it". That is permission to use, not an explicit
grant to redistribute a modified copy, so ODRA does not reshare it. Download the original
yourself and run this script.

    Source: https://github.com/andrebert/body-weight-exercises
    Needs:  <source>/<participant>.zip, one per participant

The zips are read in place, so they do not need unpacking first. Inside each,
<participant>/<exercise>/set<n>/<placement>/acc-<axis>-<rep> holds one repetition per file,
with the values on the first line and their timestamps on the second. `TL` and `TR` are the
left and right wrists; the other placements are elsewhere on the body and are not used.

An entry is one participant, wrist, set and exercise: the repetition files are concatenated in
order and the repetition label is how many there were. Sets become trials, so a participant
contributes `Subject <n> left trial1` to `trial3` and the same on the right.

Changes: two of the eight exercises, `li` and `ru`, are not exported; they have no wrist
recordings in the release. The six that remain are named in full.

Repetitions are not doubled for the two wrists: both watches record one execution, so a set of
ten counted at each wrist is ten repetitions performed, not twenty.
"""
import io
import os
import re
import zipfile
from collections import defaultdict

from _common import parse_args, require, write_pair

KEY = "BodyWeight"
WRISTS = {"TL": "left", "TR": "right"}
EXERCISES = {
    "bi": "Bicycle crunch",
    "cr": "Crunches",
    "ha": "Jumping jack",
    "kn": "Squats",
    "lu": "Lunges",
    "mo": "Mountain climbers",
}
AXES = {"acc-x": "ax", "acc-y": "ay", "acc-z": "az",
        "rot-x": "gx", "rot-y": "gy", "rot-z": "gz"}
ENTRY = re.compile(r"^(?P<participant>\d+)/(?P<exercise>[a-z]+)/set(?P<set>\d+)/"
                   r"(?P<placement>[A-Z0-9]+)/(?P<axis>acc-[xyz]|rot-[xyz])-(?P<rep>\d+)$")


def main():
    args = parse_args(KEY, "<source>/<participant>.zip")
    root = args.source
    zips = sorted((f for f in os.listdir(root) if f.endswith(".zip")),
                  key=lambda f: int(os.path.splitext(f)[0]))
    if not zips:
        for candidate in ("body-weight-exercises-master",):
            if os.path.isdir(os.path.join(root, candidate)):
                root = os.path.join(root, candidate)
                zips = sorted((f for f in os.listdir(root) if f.endswith(".zip")),
                              key=lambda f: int(os.path.splitext(f)[0]))
                break
    require(os.path.join(root, zips[0]) if zips else root, "the participant zip files")

    data, reps = {}, {}
    for zname in zips:
        participant = int(os.path.splitext(zname)[0])
        with zipfile.ZipFile(os.path.join(root, zname)) as zf:
            # channel values per (wrist, set, exercise, axis), indexed by repetition number
            bucket = defaultdict(lambda: defaultdict(dict))
            for info in zf.infolist():
                m = ENTRY.match(info.filename.replace("\\", "/"))
                if m is None:
                    continue
                if m.group("placement") not in WRISTS or m.group("exercise") not in EXERCISES:
                    continue
                key = (WRISTS[m.group("placement")], int(m.group("set")),
                       EXERCISES[m.group("exercise")])
                with zf.open(info) as fh:
                    line = io.TextIOWrapper(fh).readline()
                bucket[key][AXES[m.group("axis")]][int(m.group("rep"))] = \
                    [float(v) for v in line.split()]

            for (side, set_no, task), channels in sorted(bucket.items()):
                payload, count = {}, None
                for channel, by_rep in channels.items():
                    order = sorted(by_rep)
                    payload[channel] = [v for rep in order for v in by_rep[rep]]
                    count = len(order) if count is None else count
                stream = "Subject %d %s trial%d" % (participant, side, set_no)
                data.setdefault(stream, {})[task] = payload
                reps.setdefault(stream, {})[task] = count
        print("  participant %-3d done" % participant, flush=True)

    write_pair(KEY, data, reps, args.out)


if __name__ == "__main__":
    main()
