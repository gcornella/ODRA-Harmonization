"""Rebuild the ODRA pairs for JU-IMU-ROM-ND and JU-IMU-ROM-Stroke.

JU-IMU is CC BY-NC-ND 4.0. The NoDerivatives term forbids sharing a modified version, and a
reformatted file is a modification, so ODRA does not redistribute it. Download the original
yourself and run this script; it reproduces the shared files exactly. One release yields two
ODRA datasets, so this one script builds both.

    Source: https://github.com/youngminoh7/JU-IMU
    Needs:  <source>/ROM_<participant>_<movement>.csv   (the ROM archive, 574 files)

Five inertial units at a mean 80 Hz give 45 columns per file. The paper places sensor 1 on the
right wrist, sensor 2 on the left wrist, sensor 3 on the trunk and sensors 4 and 5 on the
upper arms. ODRA keeps the accelerometer and gyroscope of the wrist of the limb being tested
and drops the magnetometer, the trunk and both upper arms.

The ADL archive of the same release is not used: ROM movements are simple single-joint motions
at the shoulder, elbow and wrist that produce a countable cyclic wrist signal, which the ADL
movements do not.

Changes: nothing removed. Every participant, movement and file in the download is used. The
repetition label is the protocol figure of five, which the paper states for every movement.

Which wrist is the tested limb is not recorded in the files. Every non-disabled participant
used the right wrist; among the stroke participants the tested limb is the affected side and
varies, so the map below records it per participant. It was recovered by matching the
released ODRA files against each sensor in the source, and each participant matches exactly
one, so the map is a verified fact about the release rather than an assumption.
"""
import csv
import os
import re

from _common import CHANNELS, parse_args, require, write_pair

REPS_PER_MOVEMENT = 5
NAME = re.compile(r"^ROM_((ND|Stroke)\d+)_(.+)\.csv$")

# participant -> source sensor index (1 = right wrist, 2 = left wrist)
WRIST = {
    # Non-disabled: right wrist throughout.
    "ND4": 1, "ND5": 1, "ND6": 1, "ND7": 1, "ND8": 1, "ND10": 1, "ND11": 1,
    "ND14": 1, "ND15": 1, "ND16": 1, "ND17": 1, "ND18": 1, "ND19": 1, "ND20": 1,
    "ND21": 1, "ND22": 1, "ND23": 1, "ND24": 1, "ND25": 1, "ND26": 1, "ND27": 1,
    "ND28": 1, "ND29": 1, "ND30": 1, "ND31": 1, "ND32": 1, "ND33": 1,
    # Stroke: the affected side, which differs between participants.
    "Stroke2": 1, "Stroke3": 1, "Stroke4": 1, "Stroke5": 1, "Stroke6": 2,
    "Stroke7": 2, "Stroke8": 2, "Stroke9": 1, "Stroke10": 2, "Stroke12": 1,
    "Stroke13": 1, "Stroke14": 1, "Stroke15": 2, "Stroke16": 1,
}


def main():
    args = parse_args("JU-IMU-ROM-ND", "<source>/ROM_<participant>_<movement>.csv")
    root = args.source
    for candidate in ("ROM", os.path.join("ROM", "ROM")):
        if os.path.isdir(os.path.join(root, candidate)):
            root = os.path.join(root, candidate)
            break
    require(root, "the ROM csv folder")

    out = {"JU-IMU-ROM-ND": ({}, {}), "JU-IMU-ROM-Stroke": ({}, {})}
    unknown = set()
    for fname in sorted(os.listdir(root)):
        m = NAME.match(fname)
        if m is None:
            continue
        participant, group, movement = m.group(1), m.group(2), m.group(3)
        sensor = WRIST.get(participant)
        if sensor is None:
            unknown.add(participant)
            continue

        with open(os.path.join(root, fname), newline="") as fh:
            rows = list(csv.reader(fh))
        header = rows[0]
        wanted = ["sensor%d.acc%s" % (sensor, a) for a in "xyz"] + \
                 ["sensor%d.gyr%s" % (sensor, a) for a in "xyz"]
        idx = [header.index(c) for c in wanted]
        cols = [[] for _ in CHANNELS]
        for row in rows[1:]:
            if not row or not row[0].strip():
                continue
            for i, j in enumerate(idx):
                cols[i].append(float(row[j]))

        key = "JU-IMU-ROM-ND" if group == "ND" else "JU-IMU-ROM-Stroke"
        data, reps = out[key]
        stream = "Subject %s" % participant
        data.setdefault(stream, {})[movement] = dict(zip(CHANNELS, cols))
        reps.setdefault(stream, {})[movement] = REPS_PER_MOVEMENT

    if unknown:
        print("WARNING: no tested-limb entry for %s; these were skipped. If the release has "
              "grown, extend WRIST in this script." % ", ".join(sorted(unknown)))

    for key, (data, reps) in out.items():
        write_pair(key, data, reps, args.out)


if __name__ == "__main__":
    main()
