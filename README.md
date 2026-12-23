# ODRA: a harmonized collection of public wrist-worn wearable IMU datasets containing repetitive tasks

Guillem Cornella-Barba, Shreyas Hingarh, Tobias Kofman, David J. Reinkensmeyer

### 🔗 [gcornella.github.io/ODRA-Harmonization](https://gcornella.github.io/ODRA-Harmonization/)

[![ODRA: fitness, rehabilitation and daily living movements with their wrist signals and counted repetitions](zenodo/ODRA_overview.png)](https://gcornella.github.io/ODRA-Harmonization/)

*The numbers in the figure are for the 21 datasets that ODRA shares. All 26 datasets together have 497 people,
374 tasks and 204,270 repetitions.*

**ODRA is a harmonization of datasets published by other research groups. It is not our data.**

Twenty-five of the twenty-six datasets below were designed, collected, labeled and released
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
| **[Browse all 26 datasets](https://gcornella.github.io/ODRA-Harmonization/)** | The ODRA page. Six moving examples, a wheel to go through all datasets and their tasks, the main numbers, three real recordings, and the twelve tasks of RehabSimUCI, with no download and no install. |
| **[Getting the data](#getting-the-data)** | One dataset at a time, or all 21 shared datasets joined in one zip. The other five are rebuilt locally with a script. |
| **[Rebuilding a dataset](#rebuilding-a-dataset)** | Scripts for the five datasets that are not shared, and for ten of the shared ones. |
| **[What was changed and why](docs/dataset-cleaning-instructions.md)** | Which tasks and recordings were removed or changed, and why. One file per dataset, in [docs/cleaning/](docs/cleaning/). |
| **[Figures and reports](results/)** | The generated workbook, text report and figures, committed so they can be read without running anything. |

Look at a dataset on the page before you decide whether it is worth downloading. The page uses
`site/summary.json`, which holds statistics only and no signals, so the five datasets that ODRA
cannot redistribute can be compared there too.

---

## What ODRA is

Repetition counting from wrist-worn sensors is evaluated on scattered datasets in scattered
formats. Each release has its own directory layout, its own units, its own labeling
convention and its own idea of what a "repetition" is. The cost of adding a second dataset to
an evaluation is high enough that most papers do not, which makes results hard to compare.

ODRA collects the public datasets that meet the criteria below and rewrites them into one
format. The result is that reading twenty-six corpora costs the same as reading one.

### Inclusion criteria

A dataset of repeated movements is included when all four of the following hold.

1. **Public data availability.** The data can be downloaded without an application process or a
   private agreement.
2. **Usable ground truth** at repetition or set level.
3. **Usable time-resolved wearable motion data**, in which individual repetitions are resolvable.
   Eligible signals are raw inertial measurements such as acceleration and angular velocity;
   directly released time-resolved orientation or kinematic representations such as quaternions,
   rotation matrices, Euler angles, or wearable-derived orientation and joint-angle trajectories;
   and band-limited or otherwise derived wearable signals in which repetitions remain individually
   resolvable, whether or not the full movement kinematics are retained.
4. **Sensor placement at or near the wrist.** Sensors elsewhere on the body may be present in the
   source, as long as there is one at or near the wrist.

Criterion 3 is deliberately broad. VIDIMU publishes orientation rather than acceleration and
HGAG-DATA publishes a 30–90 Hz band-passed signal in which the movement band has been filtered
away, yet in both cases repetitions are still resolvable in the released signal. Both are in.

**Licensing is treated separately from inclusion.** A dataset can meet all four criteria and
still not be redistributable. Those datasets are still analyzed here — the figures and
statistics cover all twenty-six — but their files are not shared. See
[Getting the data](#getting-the-data).

---

## The datasets

Every number below is what the harmonized files actually contain, not what the original
release published. Where the two differ, tasks or participants were removed, and the
dataset's file in [docs/cleaning/](docs/cleaning/) says which and why. The source figures are
recorded per dataset in `datasets.yaml` as `n`, `tasks` and `reps`, alongside the `_used`
values shown here.

| Dataset | Year | Participants | Tasks | Repetitions | Class | Data |
|---|---|---|---|---|---|---|
| [REALDISP](https://doi.org/10.24432/C5GP6D) | 2014 | 17 | 27 | 21,860 | Fitness | included |
| [MHEALTH](https://doi.org/10.24432/C5TW22) | 2014 | 10 | 4 | 800 | Fitness | included |
| [“BodyWeight”](https://github.com/andrebert/body-weight-exercises) | 2017 | 23 | 6 | 7,473 | Fitness | script |
| [MyoGym](https://doi.org/10.1145/3123024.3124400) | 2017 | 10 | 30 | 3,000 | Fitness | permission |
| [SPAR](https://doi.org/10.1088/1361-6579/aacfd9) | 2018 | 20 | 7 | 5,600 | Rehab | permission |
| [RecoFit](https://doi.org/10.1145/2556288.2557116) | 2018 | 94 | 35 | 20,654 | Fitness | included |
| [CrossFit](https://doi.org/10.3390/s19030714) | 2019 | 54 | 10 | 5,461 | Fitness | permission |
| [MM-Fit](https://doi.org/10.1145/3432701) | 2020 | 10 | 10 | 5,862 | Fitness | permission |
| [uLimb-UZH-C](https://doi.org/10.7910/DVN/FU3QZ9) | 2021 | 5 | 10 | 302 | ADL | included |
| [uLimb-UZH-α](https://doi.org/10.7910/DVN/FU3QZ9) | 2021 | 19 | 10 | 1,139 | ADL | included |
| [“PTExercises”](https://doi.org/10.24432/C5JK60) | 2022 | 5 | 7 | 1,050 | Rehab | included |
| [VIDIMU](https://doi.org/10.5281/zenodo.7681316) | 2023 | 16 | 7 | 640 | Rehab | included |
| [SmartLift](https://github.com/EfthimiosVlahos/SmartLift-Analysis-Project) | 2023 | 4 | 10 | 410 | Fitness | script |
| [JU-IMU-ROM-ND](https://doi.org/10.3390/s24010210) | 2023 | 27 | 14 | 1,890 | Rehab | prohibited |
| [JU-IMU-ROM-Stroke](https://doi.org/10.3390/s24010210) | 2023 | 14 | 14 | 980 | Rehab | prohibited |
| [uLift](https://doi.org/10.1109/ACCESS.2024.3363437) | 2024 | 35 | 15 | 23,738 | Fitness | script |
| [IMU-Exercise-Prediction](https://simtk.org/projects/imu-exercise) | 2024 | 19 | 36 | 3,194 | Fitness | included |
| [DWC-Fitness](https://doi.org/10.1609/aaai.v38i9.28869) | 2024 | 37 | 11 | 8,671 | Fitness | permission |
| [DWC-Rehab](https://doi.org/10.1609/aaai.v38i9.28869) | 2024 | 31 | 5 | 4,035 | Rehab | permission |
| [DWC-ADL](https://doi.org/10.1609/aaai.v38i9.28869) | 2024 | 34 | 26 | 29,506 | ADL | permission |
| [HGAG-DATA](https://doi.org/10.17632/mkhn7kxjvy.3) | 2025 | 42 | 11 | 23,098 | ADL | included |
| [“GymRep-IMU”](https://www.kaggle.com/datasets/shakthisairam123/gym-workout-imu-dataset) | 2025 | 1 | 21 | 1,896 | Fitness | included |
| [CaRa-Fitness](https://github.com/bbvisual/CaRaCount) | 2025 | 10 | 11 | 6,321 | Fitness | included |
| [CaRa-ADL](https://github.com/bbvisual/CaRaCount) | 2025 | 10 | 24 | 19,455 | ADL | included |
| [IMU-EMG-RPE-Estimation](https://doi.org/10.5281/zenodo.17259404) | 2025 | 5 | 1 | 925 | Fitness | included |
| **RehabSimUCI** *(introduced in this work)* | 2026 | 20 | 12 | 6,310 | Rehab | included |

Together the 26 datasets hold **497 people, 374 tasks and 204,270 repetitions**. The participants
column adds up to 572 because the people in DWC and CaRa appear in more than one subset. The 21
shared datasets are these cleaned versions; they hold 394 people, 315 tasks and 169,779
repetitions.

### Review and cleaning in numbers

- **Review:** 143 datasets from 134 reports were reviewed. 25 of them met the criteria, and
  RehabSimUCI was recorded for this work.
- **People with an impairment:** 2 of the 26 datasets include them, uLimb-UZH-α and
  JU-IMU-ROM-Stroke. They hold 33 people, all after a stroke, and 1.0% of all repetitions.
- **Signal:** 8 of the 26 datasets have a median signal-to-noise ratio below 0 dB. The middle half
  of the quality index overlaps in 80% of dataset pairs.

Cleaning kept most of what the original releases contain:

| | Original releases | ODRA | Kept |
|---|---|---|---|
| Participants, added over datasets | 581 | 572 | 98.5% |
| Tasks | 503 | 374 | 74.4% |
| Repetitions | 241,700 | 204,270 | 84.5% |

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

`<id>` is a number. Where the source used numbers, ODRA keeps them, so a person can be found
again in the original download and some numbers are missing when a participant was removed.
Where the source used codes, such as `H01` or `ND4`, ODRA numbers the participants from 1. The
cleaning file of each dataset lists every old and new name.

Two datasets do not say who made each recording, so their streams are not called Subject:
`Recording <n>` in CrossFit and `Workout <code>` in MM-Fit.

`<side>` appears only where the source distinguishes wrists, and `trial<n>` only where a
participant performed the same task more than once. All three shapes are valid:

```
Subject 1                    MyoGym: one sensor, one session
Subject 1 left               SPAR: each shoulder exercised in turn
Subject 1 left trial2        REALDISP: both wrists, repeated recordings
```

**Streams are not independent samples.** A participant wearing a watch on each wrist
contributes two streams of the same execution, so any evaluation that holds out subjects must
group all streams belonging to one person. `odra.io.stream_parts()` splits a key into
`(participant, side, trial)` for exactly this purpose.

### Task names

Task names are written in plain words, such as `Biceps curl` instead of `bicep_curls` or `e3`.
Where a name differs from the original download, the cleaning file of the dataset lists the old
and the new name. The full lists are in `processing/task_names.yaml` and
`processing/subject_names.yaml`.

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

Sampling rates differ, from 12.5 Hz in SmartLift to 370 Hz in IMU-EMG-RPE-Estimation, and are in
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

<!-- data link: written by processing/set_links.py -->
**Under review.** The paper and the ODRA files are under review, and the link to the files will be
added here afterwards. Until then, you can explore all 26 datasets on the
[ODRA page](https://gcornella.github.io/ODRA-Harmonization/), read what was changed in each one in
[docs/cleaning/](docs/cleaning/), and make the files of 15 datasets yourself with the scripts in
[Rebuilding a dataset](#rebuilding-a-dataset).
<!-- end of data link -->

**GitHub does not host the data.** The twenty-six pairs total about 2.7 GB and nine single
files exceed GitHub's 100 MB per-file limit, so this repository holds only code and
documentation. Nothing under `data/` is committed.

There are two ways to download the 21 shared datasets. The values are the same in both:

| you want | download | you get |
|---|---|---|
| **one dataset** | `<Name>-ODRAadjusted.zip` | the signals, the repetitions and the cleaning instructions of that dataset |
| **the whole shared ODRA** | `ODRA-all-21-datasets.zip` (929 MB) | all signals in one JSON and all repetitions in another |

### One dataset

Each dataset has its data, its repetitions and its cleaning instructions:

```
MyoGym-ODRAadjusted_data.json
MyoGym-ODRAadjusted_reps.json
MyoGym-ODRAadjusted_cleaning_instructions.md
```

The cleaning instructions are a text file to read: the citation and license, what was removed
or changed and why, the old and new names of subjects and tasks, and what to know before using
the data.

### The whole shared ODRA

`ODRA-all-21-datasets.zip` joins the 21 datasets in two files:

```
ODRA_data.json   data[dataset][stream][task] -> {"ax": [...], "ay": [...], "az": [...], ...}
ODRA_reps.json   reps[dataset][stream][task] -> repetitions performed
```

The first key is the name of the dataset, because a name such as `Subject 1` is a different person
in each one. The values are the same as in the separate files. The zip also holds
`datasets.yaml`, with the units and sampling rate of every dataset, the licenses and citations, and the
cleaning instructions.

```python
import json

with open("ODRA_reps.json", encoding="utf-8") as fh:
    reps = json.load(fh)
with open("ODRA_data.json", encoding="utf-8") as fh:   # 2.5 GB
    data = json.load(fh)

for dataset, streams in reps.items():
    for stream, tasks in streams.items():
        for task, count in tasks.items():
            signal = data[dataset][stream][task]       # signal["ax"], signal["ay"], ...
```

`ODRA_data.json` needs about 11 GB of memory to open. On a smaller computer, use the zips of the
separate datasets. Units and sampling rates differ between datasets; both are in `datasets.yaml`.

### The datasets that did not qualify

`landscape_catalogue.csv` lists the other 118 datasets that were reviewed and are not in ODRA, those of
Tables 2–5 of the paper: one row per dataset, with its participants, tasks, sensors, the reason it is
not in ODRA, its reference and its DOI or web address. It comes with the data,
and is in the repository as [docs/landscape_catalogue.csv](docs/landscape_catalogue.csv).

### Which datasets are shared

The datasets fall into four tiers, and the difference is purely legal:

| tier | count | what you do |
|---|---|---|
| **included** | 14 | an open license allows sharing. Download the ODRA version; ready to use |
| **permission** | 7 | the authors agreed in writing that ODRA may share its version. Download the ODRA version and follow the conditions in `LICENSES-AND-CITATIONS.md` there |
| **script** | 3 | the source carries no license and no permission was received. Download the original yourself and run `processing/build/<Dataset>.py` |
| **prohibited** | 2 | the license forbids sharing a modified version. Same procedure: download the original and run the script |

The **script** tier is not a judgment about those datasets. A release with no license file is
"all rights reserved" by default; the authors simply never stated terms, and we will not
assume permission they did not give. The two **JU-IMU-ROM** sets are CC BY-NC-ND, whose
NoDerivatives term forbids sharing a modified version — and a reformatted file is a
modification.

The **permission** tier is MyoGym, SPAR, CrossFit, MM-Fit and the three DWC sets. Their authors
agreed to share the ODRA version for research. The DWC sets are for non-commercial research
only. For any other use, ask the authors.

### Rebuilding a dataset

A script makes the ODRA files of a dataset from its original release. **You need one only for the five
datasets that are not shared.** Ten of the 21 shared datasets have a script too. It is optional: it
gives the same files as the download, and it shows how they were made.

Download the original, unpack it, and give its folder to the script:

```bash
python processing/build/MyoGym.py --source "C:/Downloads/HAR-for-fitness-data-master"
```

| Not shared: use the script | Script | Original release |
|---|---|---|
| BodyWeight | `BodyWeight.py` | https://github.com/andrebert/body-weight-exercises |
| SmartLift | `SmartLift.py` | https://github.com/EfthimiosVlahos/SmartLift-Analysis-Project |
| uLift | `uLift.py` | https://github.com/JeiKeiLim/uLift-dataset |
| JU-IMU-ROM-ND, JU-IMU-ROM-Stroke | `JU_IMU_ROM.py` | https://github.com/youngminoh7/JU-IMU |

| Shared: the script is optional | Script | Original release |
|---|---|---|
| MyoGym | `MyoGym.py` | https://github.com/lok63/HAR-for-fitness-data |
| SPAR | `SPAR.py` | https://github.com/dmbee/SPAR-dataset |
| CrossFit | `CrossFit.py` | https://drive.google.com/drive/folders/16nTxPOIrvc_9mST9FaizMYjh2fhdrt_X |
| MM-Fit | `MM_Fit.py` | https://mmfit.github.io |
| DWC-Fitness, DWC-Rehab, DWC-ADL | `DWC.py` | https://github.com/cvlab-stonybrook/ExRAC |
| CaRa-Fitness, CaRa-ADL | `CaRa.py` | https://github.com/bbvisual/CaRaCount |
| IMU-EMG-RPE-Estimation | `IMU_EMG_RPE.py` | https://doi.org/10.5281/zenodo.17259404 |

`--help` prints the folder layout a script expects. The files are written to `data/`. The other 11
shared datasets have no script; their cleaning files say how they were made.

Every build script reproduces its dataset **exactly**: `processing/verify_builds.py`
rebuilds the fifteen datasets that have a script from their originals and compares stream keys,
task keys, channel names, channel lengths, every sample value and every repetition label against
the released files. The maximum absolute difference is 0 for all fifteen. Results computed from a rebuilt file are
therefore identical to results computed from a shared one. All twenty-six datasets are
included in the figures and statistics in `results/`; only the files differ in how you obtain
them. The full recipe for every dataset is in [docs/cleaning/](docs/cleaning/).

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
`results/figures/`, and the page's `site/summary.json`:

```bash
python processing/datasetCharacteristics.py
```

Test the domain and population differences in the quality index, writing
`results/quality_statistics.txt`. This one produces no figure: it reports Kruskal-Wallis and
Mann-Whitney tests with effect sizes, at both dataset and recording level:

```bash
python processing/qualityStatistics.py
```

Render one representative entry per dataset, plus a contact sheet per class, into
`results/figures/signals/`:

```bash
python visualization/makeFigures.py
```

### Which script makes which figure

Every figure below is committed, so you can look before you run anything. Click one to see it
full size.

| Figure | Run |
|---|---|
| [![](results/figures/odra_class_totals.png)](results/figures/odra_class_totals.png)<br>**`odra_class_totals.png`** — participants, tasks and repetitions split across the three movement domains | `processing/datasetCharacteristics.py` |
| [![](results/figures/odra_population_totals.png)](results/figures/odra_population_totals.png)<br>**`odra_population_totals.png`** — the same quantities split by unimpaired against impaired | `processing/datasetCharacteristics.py` |
| [![](results/figures/quality_index_by_group.png)](results/figures/quality_index_by_group.png)<br>**`quality_index_by_group.png`** — the primary outcome: data quality index by domain and by population | `processing/datasetCharacteristics.py` |
| [![](results/figures/quality_by_dataset.png)](results/figures/quality_by_dataset.png)<br>**`quality_by_dataset.png`** — the full within-dataset distribution of the quality index, all datasets | `processing/datasetCharacteristics.py` |
| [![](results/figures/signal_descriptors.png)](results/figures/signal_descriptors.png)<br>**`signal_descriptors.png`** — supporting descriptors: cadence, excursion, periodicity and in-band SNR | `processing/datasetCharacteristics.py` |
| [![](results/figures/dataset_rankings.png)](results/figures/dataset_rankings.png)<br>**`dataset_rankings.png`** — every dataset ranked on six quantities, three of contribution and three of signal behavior | `processing/datasetCharacteristics.py` |
| [![](results/figures/signals/overview_Fitness.png)](results/figures/signals/overview_Fitness.png)<br>**`signals/overview_<class>.png`** — contact sheet of one representative recording per dataset in a domain | `visualization/makeFigures.py` |
| [![](results/figures/signals/MyoGym.png)](results/figures/signals/MyoGym.png)<br>**`signals/<dataset>.png`** — one representative entry per dataset | `visualization/makeFigures.py` |

Regenerating the six analysis figures re-reads every dataset and recomputes the descriptors
for every recording, so allow a few minutes. The signal previews are much faster.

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
├── datasets.yaml              registry: license, DOI, class, units, sampling rate, published figures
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
│   ├── set_links.py                puts the links to the data and the paper where they belong
│   ├── sync_cleaning.py            copies the cleaning files next to the data
│   ├── task_names.yaml             source task names and their names in ODRA
│   ├── subject_names.yaml          source subject codes and their numbers in ODRA
│   └── build/                      rebuild scripts, one per source release
├── visualization/
│   ├── dataVisualizer.py      inspect one dataset; --browse pages through every recording
│   ├── makeFigures.py         render every figure to results/figures/ without a window
│   └── page_figures/          the moving figures of the page and their simulated signals
├── zenodo/
│   ├── prepare_upload.py      package the datasets that may be shared
│   └── ODRA_overview.png      an overview picture of the 21 shared datasets
├── docs/
│   ├── cleaning/              one .md per dataset: what was removed or changed, and why
│   ├── dataset-cleaning-instructions.md   overview of those files
│   ├── landscape_catalogue.csv            the 118 reviewed datasets that are not in ODRA
│   └── licenses/              license texts that must travel with the data
├── results/                   generated reports and figures
├── site/                      the ODRA page, served from this folder
│   ├── index.html             the page; see site/README.md for the other files
│   └── summary.json / .js     statistics of every dataset, no signals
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
two — a signal that repeats beautifully at twice the labeled rate is not two-thirds good, it
is mislabeled, and the index should say so.

**This is a description of the data, not a benchmark of any method.** No repetitions are
counted anywhere in this repository. A low quality index means a corpus is hard, which is
often exactly why it is worth having.

The analysis covers all twenty-six datasets, including those whose files are not
redistributed here, because the statistics describe data we hold and are not themselves the
data.

---

## Citation

Cite the original authors of every dataset you use; their references are in the table above
and in `datasets.yaml`. If ODRA itself was useful, please also cite this work. The paper is under
review, and its reference will be added here.

A `CITATION.cff` is included; GitHub renders it as a "Cite this repository" button.

---

## License

The **code** in this repository is MIT.

The **data** is not ours to license. Each dataset keeps the license its authors chose, and
those licenses are recorded per dataset in `datasets.yaml` and in the cleaning documentation.
RehabSimUCI, the one dataset introduced with this work, is released CC BY 4.0.
