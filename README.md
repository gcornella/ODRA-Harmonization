# ODRA-Harmonization

**ODRA is a harmonisation of datasets published by other research groups. It is not our data.**

Twenty-four of the twenty-five datasets below were designed, collected, labelled and released
by other people. Their authors did the hard part. This repository does one narrow thing: it
puts those releases into a single file layout so that they can be read with one loader, and
it documents every change made along the way so the conversion can be reproduced or
disputed. One dataset, **RehabSimUCI**, is introduced with this work.

If you use any dataset through ODRA, **cite its original authors**. The reference and DOI for
each are in the table below and in `datasets.yaml`. If ODRA itself saved you work, please also
cite this work.

---

## Start here

| | |
|---|---|
| **[Browse all 25 datasets](https://gcornella.github.io/ODRA-Harmonization/)** | Interactive dashboard. Participants, tasks, repetitions, sampling rate and signal quality, per dataset and per task, with no download and no install. |
| **Download the data** | _The Zenodo record is not published yet; the DOI will appear here._ Eleven datasets ship as files; the other fourteen are rebuilt locally with a script. See [Getting the data](#getting-the-data). |
| **[What was changed and why](docs/dataset-cleaning-instructions.md)** | Every edit to every dataset, dataset by dataset. |
| **[Figures and reports](results/)** | The generated workbook, text report and figures, committed so they can be read without running anything. |

Inspect a dataset on the dashboard before you decide whether it is worth downloading. It is
generated from `site/summary.json`, which carries statistics only and never signal samples, so
the fourteen datasets ODRA cannot redistribute are still fully browsable there.

---

## What ODRA is

Repetition counting from wrist-worn sensors is evaluated on scattered datasets in scattered
formats. Each release has its own directory layout, its own units, its own labelling
convention and its own idea of what a "repetition" is. The cost of adding a second dataset to
an evaluation is high enough that most papers do not, which makes results hard to compare.

ODRA collects the public datasets that meet the criteria below and rewrites them into one
format. The result is that reading twenty-five corpora costs the same as reading one.

### Inclusion criteria

A dataset is included when all of the following hold.

1. **Publicly downloadable**, without an application process or a private agreement.
2. **Wrist- or forearm-worn** wearable sensing. Sensors elsewhere on the body may be present
   in the source, but a wrist or forearm stream must exist.
3. **Repetitive tasks** — the recorded activity consists of a movement performed repeatedly.
4. **Usable ground truth** at repetition or set level.
5. **Time-resolved signals in which individual repetitions are resolvable.** Eligible signals
   are raw inertial measurements such as acceleration and angular velocity; directly released
   time-resolved orientation or kinematic representations such as quaternions, rotation
   matrices, Euler angles, or wearable-derived orientation and joint-angle trajectories; and
   band-limited or otherwise derived wearable signals in which repetitions remain individually
   resolvable, whether or not the full movement kinematics are retained.

Criterion 5 is deliberately broad. VIDIMU publishes orientation rather than acceleration and
HGAG-DATA publishes a 30–90 Hz band-passed signal in which the movement band has been filtered
away, yet in both cases repetitions are still resolvable in the released signal. Both are in.

**Licensing is treated separately from inclusion.** A dataset can meet all five criteria and
still not be redistributable. Those datasets are still analysed here — the figures and
statistics cover all twenty-five — but their files are not shared. See
[Getting the data](#getting-the-data).

---

## The datasets

`ODRA` columns are what the harmonised files contain. Source columns are the figures published
by the original authors. Where they differ, the entry in
[docs/dataset-cleaning-instructions.md](docs/dataset-cleaning-instructions.md) says why.

| Dataset | Year | N | N used | Tasks | Tasks used | Reps | Reps used | Class | Data |
|---|---|---|---|---|---|---|---|---|---|
| [REALDISP](https://doi.org/10.24432/C5GP6D) | 2014 | 17 | 17 | 33 | 27 | 23,480 | 21,860 | Fitness | included |
| [MHEALTH](https://doi.org/10.24432/C5TW22) | 2014 | 10 | 10 | 12 | 4 | >800 | 800 | Fitness | included |
| [“BodyWeight”](https://github.com/andrebert/body-weight-exercises) | 2017 | 26 | 23 | 8 | 6 | 11,087 | 7,473 | Fitness | script |
| [MyoGym](https://doi.org/10.1145/3123024.3124400) | 2017 | 10 | 10 | 30 | 30 | 3,000 | 3,000 | Fitness | script |
| [SPAR](https://doi.org/10.1088/1361-6579/aacfd9) | 2018 | 20 | 20 | 7 | 7 | 5,600 | 5,600 | Rehab | script |
| [RecoFit](https://doi.org/10.1145/2556288.2557116) | 2018 | 94 | 94 | 73 | 35 | 28,807 | 20,654 | Fitness | included |
| [CrossFit](https://doi.org/10.3390/s19030714) | 2019 | 54 | 54 | 10 | 10 | 5,470 | 5,461 | Fitness | script |
| [MM-Fit](https://doi.org/10.1145/3432701) | 2020 | 10 | 10 | 10 | 9 | 6,160 | 5,238 | Fitness | script |
| [uLimb-UZH-C](https://doi.org/10.7910/DVN/FU3QZ9) | 2021 | 5 | 5 | 30 | 10 | ~900 | 302 | ADL | included |
| [uLimb-UZH-α](https://doi.org/10.7910/DVN/FU3QZ9) | 2021 | 20 | 19 | 30 | 10 | ~3,600 | 1,139 | ADL | included |
| [“PTExercises”](https://doi.org/10.24432/C5JK60) | 2022 | 5 | 5 | 8 | 8 | 1,200 | 1,200 | Rehab | included |
| [VIDIMU](https://doi.org/10.5281/zenodo.8210563) | 2023 | 16 | 16 | 13 | 7 | ~800 | 640 | Rehab | included |
| [SmartLift](https://github.com/EfthimiosVlahos/SmartLift-Analysis-Project) | 2023 | 5 | 5 | 10 | 10 | 560 | 560 | Fitness | script |
| [JU-IMU-ROM-ND](https://doi.org/10.3390/s24010210) | 2023 | 27 | 27 | 14 | 14 | 1,890 | 1,890 | Rehab | script |
| [JU-IMU-ROM-Stroke](https://doi.org/10.3390/s24010210) | 2023 | 14 | 14 | 14 | 14 | 980 | 980 | Rehab | script |
| [uLift](https://doi.org/10.1109/ACCESS.2024.3363437) | 2024 | 35 | 35 | 15 | 13 | 23,738 | 23,738 | Fitness | script |
| [IMU-Exercise-Prediction](https://simtk.org/projects/imu-exercise) | 2024 | 19 | 19 | 37 | 37 | 3,212 | 3,212 | Fitness | included |
| [DWC-Fitness](https://doi.org/10.1609/aaai.v38i9.28869) | 2024 | 37 | 37 | 13 | 11 | 9,384 | 8,671 | Fitness | script |
| [DWC-Rehab](https://doi.org/10.1609/aaai.v38i9.28869) | 2024 | 31 | 31 | 5 | 5 | 4,035 | 4,035 | Rehab | script |
| [DWC-ADL](https://doi.org/10.1609/aaai.v38i9.28869) | 2024 | 37 | 34 | 32 | 26 | 35,839 | 29,506 | ADL | script |
| [HGAG-DATA](https://doi.org/10.17632/mkhn7kxjvy.3) | 2025 | 43 | 43 | 11 | 11 | 23,648 | 23,648 | ADL | included |
| [“GymRep-IMU”](https://www.kaggle.com/datasets/shakthisairam123/gym-workout-imu-dataset) | 2025 | 1 | 1 | 21 | 21 | 1,896 | 1,896 | Fitness | included |
| [CaRa-Fitness](https://github.com/bbvisual/CaRaCount) | 2025 | 10 | 10 | 11 | 11 | 6,336 | 6,321 | Fitness | script |
| [CaRa-ADL](https://github.com/bbvisual/CaRaCount) | 2025 | 10 | 10 | 39 | 24 | 29,107 | 19,460 | ADL | script |
| **RehabSimUCI** *(introduced in this work)* | 2026 | 20 | 20 | 12 | 12 | 6,310 | 6,310 | Rehab | included |

Names in quotation marks are our labels: those releases carry no short name of their own.

**DWC-Fitness / -Rehab / -ADL** are one source dataset split by domain, as are
**CaRa-Fitness / -ADL**, and **uLimb-UZH-C / -α** are the control and patient arms of one
release. Cite the parent dataset in each case.

---

## The format

Each dataset is two JSON files that share their keys exactly:

```
<Name>-ODRAadjusted_data.json     data[stream][task] -> {"ax": [...], "ay": [...], "az": [...]}
<Name>-ODRAadjusted_reps.json     reps[stream][task] -> repetitions performed (one number)
```

The `-ODRAadjusted` suffix is deliberate. These files are **not** the original releases; they
have been reformatted, and in most cases some tasks have been removed. The suffix keeps that
distinction visible in a filename so an adjusted file is never mistaken for the source.

### Streams

A stream key is

```
Subject <id>[ <side>][ trial<n>]
```

The `<id>` is the identifier the source used, so `Subject 1`, `Subject H01`, `Subject ND4` and
`Subject w00` all occur. `<side>` appears only where the source distinguishes wrists, and
`trial<n>` only where a participant performed the same task more than once. All three shapes
are valid:

```
Subject 1                    MyoGym: one sensor, one session
Subject 1 left               SPAR: each shoulder exercised in turn
Subject 1 left trial2        REALDISP: both wrists, repeated recordings
```

**Streams are not independent samples.** A participant wearing a watch on each wrist
contributes two streams of the same execution, so any evaluation that holds out subjects must
group all streams belonging to one person. `odra.io.stream_parts()` splits a key into
`(participant, side, trial)` for exactly this purpose.

### Channels

Most datasets carry `ax`, `ay`, `az` and, where the source published one, a gyroscope as
`gx`, `gy`, `gz`. Counting normally uses the accelerometer; the gyroscope is kept so it is
available to anyone who wants it. VIDIMU has no accelerometer in its release and is stored as
Euler angles, `roll`, `pitch`, `yaw`, in degrees. `odra.io.axes()` returns whichever movement
triplet a dataset has, so code does not need to know which.

The criterion throughout is not "is this an accelerometer" but **is this a time-resolved
signal in which repetitions are resolvable**. Orientation qualifies, and so does a
band-limited signal whose movement kinematics have been filtered away, as long as the
repetitions can still be told apart.

Sampling rates differ, from 12.5 Hz in SmartLift to 200 Hz in HGAG-DATA, and are in
`datasets.yaml`. SmartLift stores each sensor at its own native rate, so its gyroscope
channels are about twice as long as its accelerometer channels in the same entry;
`fs_gyro` records that.

### Repetitions

A repetition label counts **repetitions actually performed**. Recording one set of ten
repetitions with a sensor on each wrist is ten repetitions, not twenty, even though the JSON
stores the count once per stream. Where the two sides are separate executions, as in SPAR
where each shoulder is exercised in turn, both are counted.

---

## Getting the data

**GitHub does not host the data.** The twenty-five pairs total about 2.4 GB and eight single
files exceed GitHub's 100 MB per-file limit, so the data lives in a Zenodo record and this
repository holds only code and documentation. Nothing under `data/` is committed.

> **Zenodo record:** _not published yet. The DOI will be linked here and in `CITATION.cff`._
> Until then, every dataset can be rebuilt from its original release with the scripts in
> `processing/build/`, and all 25 can be browsed on the
> [dashboard](https://gcornella.github.io/ODRA-Harmonization/).

The datasets fall into three tiers, and the difference is purely legal:

| tier | count | what you do |
|---|---|---|
| **included** | 11 | download from Zenodo; ready to use |
| **script** | 11 | the source carries no licence, so rights to reshare were never granted. Download the original yourself and run `processing/build/<Dataset>.py` |
| **prohibited** | 3 | the licence forbids or encumbers redistribution of a modified version. Same procedure: download the original and run the script |

The **script** tier is not a judgement about those datasets. A release with no licence file is
"all rights reserved" by default; the authors simply never stated terms, and we will not
assume permission they did not give. **SPAR** is GPL-3.0, whose copyleft would attach to
everything distributed alongside it, and the two **JU-IMU-ROM** sets are CC BY-NC-ND, whose
NoDerivatives term forbids sharing a modified version — and a reformatted file is a
modification.

Every build script reproduces its dataset **exactly**: `processing/verify_builds.py`
rebuilds all fourteen from their originals and compares stream keys, task keys, channel names,
channel lengths, every sample value and every repetition label against the released files. The
maximum absolute difference is 0 for all fourteen. Results computed from a rebuilt file are
therefore identical to results computed from a shared one. All twenty-five datasets are
included in the figures and statistics in `results/`; only the files differ in how you obtain
them. Each script prints the download URL it expects and the folder layout it needs, and the
full recipe for every dataset is in
[docs/dataset-cleaning-instructions.md](docs/dataset-cleaning-instructions.md).

```bash
python processing/build/MyoGym.py --source "C:/Downloads/HAR-for-fitness-data-master"
```

---

## Installation

```bash
git clone https://github.com/gcornella/ODRA-Harmonization.git
cd ODRA-Harmonization
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

```bash
.venv\Scripts\activate
```

On macOS or Linux use `source .venv/bin/activate` instead. Then install the dependencies:

```bash
pip install -r requirements.txt
```

Six packages, nothing exotic: `numpy`, `scipy`, `pandas`, `matplotlib`, `openpyxl`, `PyYAML`.

Put the dataset files in `data/`, or point `ODRA_DATA_DIR` at wherever you keep them:

```bash
set ODRA_DATA_DIR=D:\odra\data
```

---

## Usage

Inspect one dataset — participants, streams, tasks, and a plot of any entry:

```bash
python visualization/dataVisualizer.py
```

Run it with no arguments to choose from a menu, or name a dataset directly:

```bash
python visualization/dataVisualizer.py MyoGym --plot
```

Describe and rank every dataset, writing an Excel workbook, a text report, six figures into
`results/`, and the dashboard's `site/summary.json`:

```bash
python processing/datasetCharacteristics.py
```

Test the domain and population differences in the quality index:

```bash
python processing/qualityStatistics.py
```

Render every figure to `results/figures/` without opening a window:

```bash
python visualization/makeFigures.py
```

Check the release before publishing it — structure, key agreement, channels, labels, and that
the tools actually run on the files alone:

```bash
python processing/validate_release.py
```

If you hold the original downloads, prove that every rebuild script reproduces its released
file exactly. Write a `sources.json` mapping each script to your unpacked copy, for example
`{"MyoGym": "C:/Downloads/HAR-for-fitness-data-master", ...}`, then:

```bash
python processing/verify_builds.py --sources sources.json
```

Read a dataset in your own code:

```python
from odra import load, axes, stream_parts

data, reps = load("MyoGym")
for stream, tasks in data.items():
    person, side, trial = stream_parts(stream)
    for task, payload in tasks.items():
        x, y, z = axes(payload)
        n = reps[stream][task]
```

---

## Repository structure

```
ODRA-Harmonization/
├── datasets.yaml              registry: licence, DOI, class, sampling rate, published figures
├── requirements.txt
├── odra/                      the package
│   ├── io.py                  loading, stream parsing, channel resolution
│   ├── metadata.py            access to datasets.yaml
│   └── quality.py             signal descriptors and the data quality index
├── processing/
│   ├── datasetCharacteristics.py   describes and ranks every dataset
│   ├── qualityStatistics.py        domain and population tests on the quality index
│   ├── validate_release.py         checks every pair and that the tools run on them
│   ├── verify_builds.py            proves each build script reproduces its release file
│   ├── harmonize_streams.py        how the released files were produced
│   ├── set_links.py                fills the GitHub username and Zenodo DOI placeholders
│   └── build/                      one rebuild script per non-redistributable dataset
├── visualization/
│   ├── dataVisualizer.py      inspect and plot one dataset, interactively
│   └── makeFigures.py         render every figure to results/figures/ without a window
├── zenodo/
│   ├── prepare_upload.py      package the redistributable datasets for the deposit
│   └── zenodo_template.json   deposition metadata
├── docs/
│   └── dataset-cleaning-instructions.md   every change made to every dataset
├── results/                   generated reports and figures
├── site/                      the GitHub Pages dashboard, served from this folder
│   ├── index.html             the page; no build step, no framework
│   └── summary.json / .js     statistics only, never signal samples
└── data/                      the dataset files (not in git; see Getting the data)
```

---

## What the analysis reports

`processing/datasetCharacteristics.py` computes, per entry, the cadence, amplitude,
periodicity, band signal-to-noise ratio and a composite **data quality index**, then
aggregates them per task, per dataset and per ODRA class.

The quality index is the geometric mean of three things: how strongly the waveform repeats,
whether it repeats at the rate its label implies, and how much power sits in the movement
band. A geometric mean is used so that failing any one of them cannot be hidden by the other
two — a signal that repeats beautifully at twice the labelled rate is not two-thirds good, it
is mislabelled, and the index should say so.

**This is a description of the data, not a benchmark of any method.** No repetitions are
counted anywhere in this repository. A low quality index means a corpus is hard, which is
often exactly why it is worth having.

The analysis covers all twenty-five datasets, including those whose files are not
redistributed here, because the statistics describe data we hold and are not themselves the
data.

---

## Citation

Cite the original authors of every dataset you use; their references are in the table above
and in `datasets.yaml`. If ODRA itself was useful, please also cite this work.

A `CITATION.cff` is included; GitHub renders it as a "Cite this repository" button.

---

## Licence

The **code** in this repository is MIT.

The **data** is not ours to license. Each dataset keeps the licence its authors chose, and
those licences are recorded per dataset in `datasets.yaml` and in the cleaning documentation.
RehabSimUCI, the one dataset introduced with this work, is released CC BY 4.0.
