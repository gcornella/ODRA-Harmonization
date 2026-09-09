"""Copy the ODRA JSON pairs into this repository under their release names, rewriting the
stream keys to one convention.

Every dataset ends up keyed as

    Subject <id>[ <side>][ trial<n>]

where <id> keeps the identifier the source used, <side> is present only where the same
execution was recorded on both sides or the two sides are separate executions, and trial<n>
is present only where a participant-and-task pair was recorded more than once.

Source files are read from the storage copy and never modified. Output is written as
<Name>-ODRAadjusted_data.json and <Name>-ODRAadjusted_reps.json.

The data files reach 700 MB, so their top-level keys are rewritten with a structural scan
rather than by parsing the whole document: inside the root object a string can only be a
stream key, because every value at that level is itself an object.
"""
import json
import os
import re
import sys

# The folder holding the pre-harmonisation JSON pairs. This is a one-off migration that was
# run once to produce the released files; it is kept for the record rather than for reuse, so
# the location is supplied rather than hard-coded:
#     python processing/harmonize_streams.py --source <folder>
# or by setting ODRA_HARMONIZE_SRC.
SRC = os.environ.get("ODRA_HARMONIZE_SRC", "")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "data")

STRUCT = re.compile(r'[{}\[\]"]')


def rewrite_top_level_keys(text, mapping):
    """Return `text` with every top-level object key replaced via `mapping`."""
    out = []
    pos = 0
    depth = 0
    in_string = False
    key_start = None
    for m in STRUCT.finditer(text):
        c = m.group()
        i = m.start()
        if in_string:
            if c == '"' and text[i - 1] != "\\":
                in_string = False
                if key_start is not None:
                    old = text[key_start + 1:i]
                    new = mapping.get(old)
                    if new is None:
                        raise KeyError("unmapped stream key %r" % old)
                    out.append(text[pos:key_start])
                    out.append(json.dumps(new))
                    pos = i + 1
                    key_start = None
            continue
        if c == '"':
            in_string = True
            key_start = i if depth == 1 else None
        elif c in "{[":
            depth += 1
        elif c in "}]":
            depth -= 1
    out.append(text[pos:])
    return "".join(out)


# ---------------------------------------------------------------- rename rules

def identity(keys):
    return {k: k for k in keys}


def prefix_subject(keys):
    """'Subject_1', '1', 'ND4' -> 'Subject 1', 'Subject ND4'."""
    out = {}
    for k in keys:
        core = k[len("Subject_"):] if k.startswith("Subject_") else k
        out[k] = "Subject %s" % core
    return out


def keep_id_add_subject(keys):
    """'H01 left', 'S40 right' -> 'Subject H01 left'."""
    return {k: "Subject %s" % k for k in keys}


def spar_side(keys):
    """'L_Subject 1' -> 'Subject 1 left'."""
    side = {"L": "left", "R": "right"}
    out = {}
    for k in keys:
        m = re.match(r"^([LR])_Subject (\S+)$", k)
        out[k] = "Subject %s %s" % (m.group(2), side[m.group(1)])
    return out


def mmfit_session(keys):
    """'w00L' -> 'Subject w00 left'."""
    side = {"L": "left", "R": "right"}
    return {k: "Subject %s %s" % (k[:-1], side[k[-1]]) for k in keys}


def ulift_trial(keys):
    """'Subject105_01' -> 'Subject 105 trial1'."""
    out = {}
    for k in keys:
        m = re.match(r"^Subject(\d+)_(\d+)$", k)
        out[k] = "Subject %s trial%d" % (m.group(1), int(m.group(2)))
    return out


def shift_trials(keys):
    """REALDISP and IMU-Exercise-Prediction.

    'Subject 1 left' holds the tasks recorded once; 'Subject 1 left trial1' and 'trial2' hold
    the few tasks recorded again. The bare key is really the first trial, so shift the whole
    numbering up by one and give every stream an explicit trial index.
    """
    out = {}
    for k in keys:
        m = re.match(r"^Subject (\S+) (left|right)(?: trial(\d+))?$", k)
        if m is None:
            raise ValueError(k)
        n = 1 if m.group(3) is None else int(m.group(3)) + 1
        out[k] = "Subject %s %s trial%d" % (m.group(1), m.group(2), n)
    return out


RULES = {
    "REALDISP": ("REALDISP", shift_trials),
    "MHEALTH": ("MHealth", identity),
    "BodyWeight": ("BodyWeight", identity),
    "MyoGym": ("MyoGym", identity),
    "SPAR": ("SPAR", spar_side),
    "RecoFit": ("recofit", prefix_subject),
    "CrossFit": ("crossfit", prefix_subject),
    "MM-Fit": ("mmfit", mmfit_session),
    "uLimb-UZH-C": ("uLimb-UZH-C", keep_id_add_subject),
    "uLimb-UZH-alpha": ("uLimb-UZH-alpha", keep_id_add_subject),
    "PTExercises": ("PTExercises", identity),
    "VIDIMU": ("VIDIMU", keep_id_add_subject),
    "SmartLift": ("SmartLift", identity),
    "JU-IMU-ROM-ND": ("JU-IMU-ROM-ND", prefix_subject),
    "JU-IMU-ROM-Stroke": ("JU-IMU-ROM-Stroke", prefix_subject),
    "uLift": ("uLift", ulift_trial),
    "IMU-Exercise-Prediction": ("IMU-Exercise-Prediction", shift_trials),
    "DWC-Fitness": ("DWC-Fitness", prefix_subject),
    "DWC-Rehab": ("DWC-Rehab", prefix_subject),
    "DWC-ADL": ("DWC-ADL", prefix_subject),
    "HGAG-DATA": ("HGAG", prefix_subject),
    "GymRep-IMU": ("GymRep-IMU", identity),
    "CaRa-Fitness": ("CaRa-Fitness", identity),
    "CaRa-ADL": ("CaRa-ADL", identity),
    "RehabSimUCI": ("RehabSimUCI", prefix_subject),
}

SORT = re.compile(r"^Subject (.+?)(?: (left|right))?(?: trial(\d+))?$")


def sort_key(name):
    m = SORT.match(name)
    ident, side, trial = m.group(1), m.group(2) or "", int(m.group(3) or 0)
    num = int(re.sub(r"\D", "", ident) or 0)
    return (num, ident, side, trial)


def main(only=None):
    if not SRC:
        sys.exit("No source folder. Pass --source <folder> or set ODRA_HARMONIZE_SRC.\n"
                 "This script is the record of how the released files were produced; it is\n"
                 "not needed to use ODRA. To obtain the data see the README.")
    os.makedirs(OUT, exist_ok=True)
    for name, (legacy, rule) in RULES.items():
        if only and name not in only:
            continue
        reps_in = os.path.join(SRC, legacy + "_reps.json")
        data_in = os.path.join(SRC, legacy + "_data.json")
        if not (os.path.exists(reps_in) and os.path.exists(data_in)):
            print("%-26s SOURCE MISSING" % name)
            continue

        reps = json.load(open(reps_in, encoding="utf-8"))
        mapping = rule(list(reps))
        assert len(set(mapping.values())) == len(mapping), "%s: rename collision" % name

        new_reps = {mapping[k]: v for k, v in reps.items()}
        new_reps = {k: new_reps[k] for k in sorted(new_reps, key=sort_key)}
        p = os.path.join(OUT, "%s-ODRAadjusted_reps.json" % name)
        with open(p + ".tmp", "w", encoding="utf-8") as f:
            json.dump(new_reps, f, indent=1)
        os.replace(p + ".tmp", p)

        text = open(data_in, encoding="utf-8").read()
        text = rewrite_top_level_keys(text, mapping)
        p = os.path.join(OUT, "%s-ODRAadjusted_data.json" % name)
        with open(p + ".tmp", "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(p + ".tmp", p)

        sample = list(new_reps)[:2]
        print("%-26s %4d streams  %-46s %6.0f MB"
              % (name, len(new_reps), str(sample), os.path.getsize(p) / 1e6))


if __name__ == "__main__":
    argv = sys.argv[1:]
    if "--source" in argv:
        i = argv.index("--source")
        SRC = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    main(argv or None)
