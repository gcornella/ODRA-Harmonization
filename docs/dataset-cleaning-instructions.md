# Dataset Cleaning and Use Instructions

Every dataset has its own cleaning file in [docs/cleaning/](cleaning/), saying what was removed or changed between the original release and the ODRA version, and why. The same file sits next to the dataset's `_data.json` and `_reps.json`. This page explains how to read them and lists them all.

To change one, edit the copy in `docs/cleaning/` and run `python processing/sync_cleaning.py`.

## The datasets

<!-- table: written by processing/sync_cleaning.py -->

| Dataset | What was removed | Shared in ODRA under |
|---|---|---|
| [REALDISP](cleaning/REALDISP-ODRAadjusted_cleaning_instructions.md) | Six tasks timed in minutes were removed because they have no repetition count, and recordings with a dead accelerometer or a sensor that barely moved were removed. | CC BY 4.0 |
| [MHEALTH](cleaning/MHEALTH-ODRAadjusted_cleaning_instructions.md) | Eight tasks timed in minutes were removed because they have no repetition count. | CC BY 4.0 |
| [BodyWeight](cleaning/BodyWeight-ODRAadjusted_cleaning_instructions.md) | Two exercises and three participants were removed because the source has no segmented data for them. | not shared |
| [MyoGym](cleaning/MyoGym-ODRAadjusted_cleaning_instructions.md) | No participant, exercise or set was removed. Only the rest between sets was cut out. | Authors' written permission; no license stated |
| [SPAR](cleaning/SPAR-ODRAadjusted_cleaning_instructions.md) | Nothing was removed. | GPL-3.0 in the source repository, plus the authors' written permission |
| [RecoFit](cleaning/RecoFit-ODRAadjusted_cleaning_instructions.md) | 38 of the 73 labels were removed: 24 have no repetition count at all, 8 describe the arm without the sensor, and 6 are compound movements whose count does not match the forearm signal. | CDLA-Permissive-2.0 |
| [CrossFit](cleaning/CrossFit-ODRAadjusted_cleaning_instructions.md) | The Null class was removed because it is not an exercise. | Authors' written permission; no license stated |
| [MM-Fit](cleaning/MM-Fit-ODRAadjusted_cleaning_instructions.md) | All ten exercises were kept, and biceps curl counts were halved because the arms alternate. | Authors' written permission; no license stated for the sensor data |
| [uLimb-UZH-C](cleaning/uLimb-UZH-C-ODRAadjusted_cleaning_instructions.md) | 20 of the 30 tasks were removed because they are done once through and contain no cycle to count. | CC0 1.0 |
| [uLimb-UZH-alpha](cleaning/uLimb-UZH-alpha-ODRAadjusted_cleaning_instructions.md) | 20 of the 30 tasks and one participant were removed, and eight labels were corrected. | CC0 1.0 |
| [PTExercises](cleaning/PTExercises-ODRAadjusted_cleaning_instructions.md) | One of the eight exercises was removed, because the sensor barely moves in it. | CC BY 4.0 |
| [VIDIMU](cleaning/VIDIMU-ODRAadjusted_cleaning_instructions.md) | Six of the 13 activities were removed: four are leg movements and two have nothing to count. | CC BY 4.0 |
| [SmartLift](cleaning/SmartLift-ODRAadjusted_cleaning_instructions.md) | The six rest recordings were removed, and so was participant E, whose 21 exercise recordings are copies of recordings of A and D. | not shared |
| [JU-IMU-ROM-ND](cleaning/JU-IMU-ROM-ND-ODRAadjusted_cleaning_instructions.md) | Nothing was removed. | not shared |
| [JU-IMU-ROM-Stroke](cleaning/JU-IMU-ROM-Stroke-ODRAadjusted_cleaning_instructions.md) | Nothing was removed. | not shared |
| [uLift](cleaning/uLift-ODRAadjusted_cleaning_instructions.md) | 39 false starts were removed. All participants and exercises were kept. | not shared |
| [IMU-Exercise-Prediction](cleaning/IMU-Exercise-Prediction-ODRAadjusted_cleaning_instructions.md) | The static pose was removed, because holding still has no repetitions. | MIT |
| [DWC-Fitness](cleaning/DWC-Fitness-ODRAadjusted_cleaning_instructions.md) | Two of the 13 exercises were removed because one repetition is not a cyclic movement of the arm. | Authors' written permission; no license stated |
| [DWC-Rehab](cleaning/DWC-Rehab-ODRAadjusted_cleaning_instructions.md) | Nothing was removed. | Authors' written permission; no license stated |
| [DWC-ADL](cleaning/DWC-ADL-ODRAadjusted_cleaning_instructions.md) | Six of the 32 actions were removed because one repetition is not a cyclic movement of the arm. Three participants went with them. | Authors' written permission; no license stated |
| [HGAG-DATA](cleaning/HGAG-DATA-ODRAadjusted_cleaning_instructions.md) | One of the 43 participants was removed, because all 11 recordings are copies of other participants' recordings. | CC BY 4.0 |
| [GymRep-IMU](cleaning/GymRep-IMU-ODRAadjusted_cleaning_instructions.md) | Nothing was removed. | MIT |
| [CaRa-Fitness](cleaning/CaRa-Fitness-ODRAadjusted_cleaning_instructions.md) | No task was removed. One recording was removed because its label is impossible. | CC BY 4.0 |
| [CaRa-ADL](cleaning/CaRa-ADL-ODRAadjusted_cleaning_instructions.md) | 15 of the 39 actions were removed because one repetition is not a cyclic movement of the arm, one recording because its label is impossible, and one because it is a copy with a wrong label. | CC BY 4.0 |
| [IMU-EMG-RPE-Estimation](cleaning/IMU-EMG-RPE-Estimation-ODRAadjusted_cleaning_instructions.md) | Four of the 69 sets were left out because their files are empty in the release. All other sets were kept. | CC BY 4.0 |
| [RehabSimUCI](cleaning/RehabSimUCI-ODRAadjusted_cleaning_instructions.md) | The hand tasks were not released because the wrist sensor barely moves during them. | CC BY 4.0 |

<!-- end of table -->

## What a cleaning file holds

| Section | What it says |
|---|---|
| In short | what was removed, in one or two sentences |
| Citation | the reference of the original dataset, and where to download it |
| License | the license or permission, its conditions, and whether ODRA shares the files |
| Before and after cleaning | participants, streams, exercises and repetitions in the original release and in ODRA |
| What was removed | tasks, participants, recordings and signals that were left out, each with the reason |
| What was changed | anything else that is different from the original, including every subject name and task name |
| Good to know before using it | data that were kept but need care |
| Details | the sensor, the original files, how ODRA's files were made, how they were checked, and their limits |

The table "Before and after cleaning" counts these four things:

- **Participants** are different people.
- **Signal streams** are the first-level names in the files. A stream is one participant seen through one sensor, session or trial, so a person with a watch on each wrist has two streams. Streams of the same person are not independent. If you hold out subjects to test a method, keep all the streams of a person together.
- **Exercises** are different movements. Some datasets store variants of one movement as separate tasks, for example a sensor placement or a speed. They count as one exercise here.
- **Repetitions** are the repetitions that were performed. A set of 10 repetitions recorded with two sensors is 10 repetitions, not 20, although the file stores the number once per stream. Where each side was exercised in turn, as in SPAR, both sides are counted.

## File format

Every dataset has two data files with the same names inside, and its cleaning file:

```
<name>-ODRAadjusted_data.json                  data[stream][task] -> the signals
<name>-ODRAadjusted_reps.json                  reps[stream][task] -> the number of repetitions
<name>-ODRAadjusted_cleaning_instructions.md   what was removed or changed, and why
```

```python
data["Subject 1"]["Squat"]["ax"]    # accelerometer, one list of samples
data["Subject 1"]["Squat"]["gx"]    # gyroscope, where the original has it
reps["Subject 1"]["Squat"]          # one whole number
```

Units and sampling rates are those of the original dataset. The sampling rates are in `datasets.yaml`. In SmartLift the gyroscope was sampled at 25 Hz and the accelerometer at 12.5 Hz, so its gyroscope lists are about twice as long.

VIDIMU recorded orientation only. Its files hold `roll`, `pitch` and `yaw` in degrees instead of `ax`, `ay` and `az`. The function `axes()` in `odra/io.py` returns the right three signals for every dataset.
