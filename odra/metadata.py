"""Access to datasets.yaml, the registry of the 26 harmonized datasets, and to the cleaning
instructions kept per dataset in docs/cleaning/."""
import os
import re

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY_PATH = os.path.join(ROOT, "datasets.yaml")
CLASSES = ("Fitness", "Rehab", "ADL")
# A second axis, independent of domain: who performed the movement. Domain and
# population do not nest, so they are reported side by side rather than crossed.
POPULATIONS = ("unimpaired", "impaired")

# Tiers whose files are shared; see the header of datasets.yaml.
SHIPPED = ("included", "permission")

_CACHE = {}


def load_registry(path=None):
    """Return the parsed registry, cached."""
    path = path or REGISTRY_PATH
    if path not in _CACHE:
        with open(path, encoding="utf-8") as fh:
            _CACHE[path] = yaml.safe_load(fh)
    return _CACHE[path]


def datasets(odra_class=None, redistribution=None, population=None):
    """Dataset keys in registry order, filtered by class, redistribution tier or population."""
    reg = load_registry()["datasets"]
    out = []
    for key, meta in reg.items():
        if odra_class and meta["odra_class"] != odra_class:
            continue
        if redistribution and meta["redistribution"] != redistribution:
            continue
        if population and meta.get("population") != population:
            continue
        out.append(key)
    return out


def dataset(key):
    """Metadata for one dataset."""
    reg = load_registry()["datasets"]
    if key not in reg:
        raise KeyError("%r is not in datasets.yaml; known keys: %s" % (key, ", ".join(reg)))
    meta = dict(reg[key])
    meta["key"] = key
    return meta


REGISTRY = property(load_registry)


def cleaning_name(key):
    """File name of a dataset's cleaning instructions, next to its _data and _reps files."""
    return "%s-ODRAadjusted_cleaning_instructions.md" % key


def cleaning_path(key):
    """The version-controlled copy. The copies in data/ and in the download are made from it."""
    return os.path.join(ROOT, "docs", "cleaning", cleaning_name(key))


def cleaning(key):
    """The parts of a cleaning file that the tools use: its text is written for people.

    Returns the one-line summary, the citations, the license lines, the ODRA column of the
    before-and-after table, and the names listed under "What was removed".
    """
    with open(cleaning_path(key), encoding="utf-8") as fh:
        text = fh.read()

    def section(title):
        found = re.search(r"^## %s\n(.*?)(?=^## |\Z)" % title, text, re.S | re.M)
        if not found:
            raise ValueError("%s has no section '%s'" % (cleaning_name(key), title))
        return found.group(1)

    def field(name):
        return re.search(r"^- %s: (.+)$" % name, section("License"), re.M).group(1).strip()

    table = {row[0].strip(): row[2].strip()
             for row in (line.strip("|").split("|")
                         for line in section("Before and after cleaning").splitlines()
                         if line.startswith("| "))}
    removed = {}
    for title, body in re.findall(r"^### (\w+)\n(.*?)(?=^### |\Z)", section("What was removed"),
                                  re.S | re.M):
        removed[title.lower()] = [
            {"names": names.split("; "), "why": why}
            for names, why in re.findall(r"^- \*\*(.+?)\.\*\* (.+)$", body, re.M)]
    citation = section("Citation").strip().split("\n\n")[0]
    return {
        "in_short": re.search(r"^\*\*In short:\*\* (.+)$", text, re.M).group(1),
        "citation": [line[2:] for line in citation.splitlines() if line.startswith("- ")],
        "license": {"name": field("License"), "conditions": field("Conditions"),
                    "shared_with_odra": field("Shared in ODRA") == "yes"},
        "odra": {"participants": table["Participants"], "signal_streams": table["Signal streams"],
                 "exercises": table["Exercises"], "repetitions": table["Repetitions"]},
        "removed": {part: removed.get(part, [])
                    for part in ("tasks", "participants", "recordings", "signals")}}


def subject_names(key):
    """Subject numbers given to a dataset that used codes: {ID in the source: ID in ODRA}."""
    with open(os.path.join(ROOT, "processing", "subject_names.yaml"), encoding="utf-8") as fh:
        return yaml.safe_load(fh).get(key, {})


def task_names(key):
    """Readable names given to the tasks of a dataset: {name in the source: name in ODRA}."""
    with open(os.path.join(ROOT, "processing", "task_names.yaml"), encoding="utf-8") as fh:
        return yaml.safe_load(fh).get(key, {})


def gyro_rate(key):
    """Gyroscope rate, which equals the accelerometer rate unless the source differed."""
    meta = dataset(key)
    return meta.get("fs_gyro") or meta["fs"]


def movement_of(key, task):
    """Task keys sometimes encode a condition as well as the movement.

    REALDISP writes '<movement> - <placement scenario>' and PTExercises writes
    '<movement> - <execution type>'. Where `movement_split` is set in the registry the part
    before the first separator is the movement; elsewhere the task key is the movement.
    """
    sep = dataset(key).get("movement_split")
    return task.split(sep)[0].strip() if sep else task
