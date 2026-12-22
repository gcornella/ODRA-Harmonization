"""Loading the harmonized ODRA JSON pairs.

A dataset is two files that share their keys exactly:

    <Name>-ODRAadjusted_data.json   data[stream][task] -> {"ax": [...], "ay": [...], ...}
    <Name>-ODRAadjusted_reps.json   reps[stream][task] -> repetitions performed (a number)

Streams are named `Subject <id>[ <side>][ trial<n>]`. The side and trial parts are present
only where the source distinguishes them, so `Subject 3`, `Subject 3 left` and
`Subject 3 left trial2` are all valid and mean what they say. Two sources do not say which
person made a recording, so CrossFit uses `Recording <id>` and MM-Fit `Workout <id> <side>`.
"""
import json
import os
import re

from .metadata import ROOT, SHIPPED, dataset

DATA_DIR = os.environ.get("ODRA_DATA_DIR") or os.path.join(ROOT, "data")

# Accelerometer first; VIDIMU publishes orientation instead, as Euler angles in degrees.
AXIS_TRIPLETS = (("ax", "ay", "az"), ("roll", "pitch", "yaw"))
GYRO_TRIPLET = ("gx", "gy", "gz")

STREAM = re.compile(r"^(?:Subject|Recording|Workout) (.+?)(?: (left|right))?(?: trial(\d+))?$")


def stream_parts(stream):
    """Split a stream key into (participant, side or None, trial number or None)."""
    m = STREAM.match(stream)
    if m is None:
        raise ValueError("stream key %r does not follow 'Subject <id>[ side][ trialN]'" % stream)
    return m.group(1), m.group(2), (int(m.group(3)) if m.group(3) else None)


def paths(key):
    return (os.path.join(DATA_DIR, "%s-ODRAadjusted_data.json" % key),
            os.path.join(DATA_DIR, "%s-ODRAadjusted_reps.json" % key))


def available():
    """Dataset keys whose files are actually present locally."""
    from .metadata import datasets
    return [k for k in datasets() if all(os.path.exists(p) for p in paths(k))]


def _missing(key):
    meta = dataset(key)
    tier = meta["redistribution"]
    if tier in SHIPPED:
        return ("%s should be in %s. See 'Getting the data' in README.md, or set "
                "ODRA_DATA_DIR to the folder that holds the ODRA files." % (key, DATA_DIR))
    return ("%s is not redistributed: its license is %r. Download the original from %s and "
            "run processing/build/%s.py to recreate the pair in %s."
            % (key, meta["license"], meta["source_url"], key, DATA_DIR))


def load_reps(key):
    """Repetition labels for one dataset."""
    _, p = paths(key)
    if not os.path.exists(p):
        raise FileNotFoundError(_missing(key))
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def load(key):
    """Return (data, reps) for one dataset, checking that their keys agree."""
    dp, rp = paths(key)
    if not (os.path.exists(dp) and os.path.exists(rp)):
        raise FileNotFoundError(_missing(key))
    with open(dp, encoding="utf-8") as fh:
        data = json.load(fh)
    reps = load_reps(key)
    d = {(u, t) for u, v in data.items() for t in v}
    r = {(u, t) for u, v in reps.items() for t in v}
    if d != r:
        raise ValueError("%s: the data and repetition files disagree on %d entries"
                         % (key, len(d ^ r)))
    return data, reps


def axes(payload):
    """Return the (x, y, z) movement triplet of one entry, or None if absent.

    Accelerometer where the dataset has one, otherwise the released orientation triplet.
    """
    if not isinstance(payload, dict):
        return None
    for names in AXIS_TRIPLETS:
        if all(n in payload for n in names):
            return payload[names[0]], payload[names[1]], payload[names[2]]
    return None


def gyro(payload):
    """Return the (gx, gy, gz) triplet if the dataset carries one, else None.

    Not every dataset has a gyroscope, and in SmartLift it is sampled at a different rate
    from the accelerometer, so these channels can be longer than the movement triplet.
    """
    if isinstance(payload, dict) and all(n in payload for n in GYRO_TRIPLET):
        return tuple(payload[n] for n in GYRO_TRIPLET)
    return None
