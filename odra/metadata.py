"""Access to datasets.yaml, the registry of the 25 harmonised datasets."""
import os

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY_PATH = os.path.join(ROOT, "datasets.yaml")
CLASSES = ("Fitness", "Rehab", "ADL")
# A second axis, independent of domain: who performed the movement. Domain and
# population do not nest, so they are reported side by side rather than crossed.
POPULATIONS = ("unimpaired", "impaired")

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


def gyro_rate(key):
    """Gyroscope rate, which equals the accelerometer rate unless the source differed."""
    meta = dataset(key)
    return meta.get("fs_gyro") or meta["fs"]


def movement_of(key, task):
    """Task keys sometimes encode a condition as well as the movement.

    REALDISP writes '<movement> - <placement scenario>' and PTExercises writes
    '<movement>_<execution type>'. Where `movement_split` is set in the registry the part
    before the first separator is the movement; elsewhere the task key is the movement.
    """
    sep = dataset(key).get("movement_split")
    return task.split(sep)[0].strip() if sep else task
