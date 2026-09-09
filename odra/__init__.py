"""ODRA-Harmonization: read and describe the harmonised ODRA dataset pairs.

ODRA is not an original data collection. Twenty-four of its twenty-five datasets were
collected and published by other research groups and remain their work; this package only
reformats them into one layout. RehabSimUCI is the single dataset introduced with this work.
Cite the original authors of any dataset you use; `odra.metadata` carries the references.
"""
from .metadata import (CLASSES, POPULATIONS, REGISTRY, dataset, datasets,
                       load_registry)
from .io import DATA_DIR, available, axes, load, load_reps, stream_parts

__all__ = [
    "CLASSES", "POPULATIONS", "REGISTRY", "dataset", "datasets", "load_registry",
    "DATA_DIR", "available", "axes", "load", "load_reps", "stream_parts",
]
__version__ = "1.0.0"
