# GymRep-IMU: how the data were cleaned for ODRA

**In short:** Nothing was removed.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `GymRep-IMU-ODRAadjusted_data.json` (sensor signals) and `GymRep-IMU-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Sairam, S. Gym Workout IMU Dataset. Kaggle. https://www.kaggle.com/datasets/shakthisairam123/gym-workout-imu-dataset

Where it comes from:

- Original data: <https://www.kaggle.com/datasets/shakthisairam123/gym-workout-imu-dataset>
- Released: 2025. Published on Kaggle by Shakthi Sairam, who is listed as the sole collaborator and owner; the page states a quarterly update frequency, so the contents may grow. The recordings run from 23 November 2024 to 13 January 2025 across 14 sessions, so the release cannot predate 2025; ODRA dates the dataset by its release, not by the first recording.

## License

- License: MIT
- Conditions: As in the license.
- Shared in ODRA: yes

MIT, as stated on the dataset page. Copyright (c) 2013 Mark Otto and copyright (c) 2017 Andrew Fong. Permission is granted free of charge to any person obtaining a copy to use, copy, modify, merge, publish, distribute, sublicense and sell copies, subject to the copyright notice and this permission notice being included in all copies or substantial portions; the software is provided as is, without warranty of any kind. The MIT license permits redistribution, so the adapted GymRep-IMU files may be shared as part of ODRA provided the notice travels with them.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 1, see caveat | 1, see caveat |
| Signal streams | 164 sets | 26 |
| Exercises | 21 | 21 |
| Repetitions | 1,896 | 1,896 |

## What was removed

### Signals

- **gravity; quaternion.** ODRA keeps acceleration and rotation rate only.
- **blank rows at the start of each file.** The sensor had not started yet.

## What was changed

- **Exercise abbreviations are written out.** For example, `APULL` is Assisted Pull-up.
- **Each set is its own trial.** Each exercise was recorded in several sets.

### Subject names

The source does not name any person, so everything is `Subject 1`. `trial1` to `trial26` are the sets of an exercise.

### Task names

The source uses abbreviations and explains them on its web page. ODRA writes them out.

| Code in the source | Name in ODRA |
|---|---|
| `30BP` | 30° Incline Bench Press |
| `30DBP` | 30° Incline Dumbbell Bench Press |
| `45DBP` | 45° Incline Dumbbell Bench Press |
| `AIDBC` | Alternating Incline Dumbbell Bicep Curl |
| `APULL` | Assisted Pull-up |
| `CGCR` | Close-grip Cable Row |
| `CGOCTE` | Close-grip Overhead Cable Tricep Extension |
| `DLR` | Dumbbell Lateral Raise |
| `DSP` | 75° Dumbbell Shoulder Press |
| `DWC` | Dumbbell Wrist Curl |
| `IDBC` | Incline Dumbbell Bicep Curl |
| `MGTBR` | Mid-grip T-bar Row |
| `MIBP` | Machine Incline Bench Press |
| `MSP` | Machine Shoulder Press |
| `MTE` | Machine Tricep Extension |
| `NGCR` | Neutral-grip Cable Row |
| `PREC` | Preacher Curl |
| `SACLR` | Single-arm Cable Lateral Raise |
| `SAOCTE` | Single-arm Overhead Cable Tricep Extension |
| `SAODTE` | Single-arm Overhead Dumbbell Tricep Extension |
| `SBLP` | Straight-bar Lat Pulldown |

## Good to know before using it

- **In Subject 1 trial2, Single-arm Overhead Cable Tricep Extension, 55% of the samples repeat the sample before.** The signal moves in steps. It was kept, but use it with care.
- **The recordings are most likely from one person.** Nothing in the source identifies participants. A folder name suggests two at most.
- **Gravity is already removed from the acceleration.** The source releases it this way.
- **Recordings are long and include setup and rest.** The source labels every row with the exercise and never marks rest.
- **Assisted Pull-up repeats weakly in the signal.** It is a cyclic arm movement, so it was kept.

## Details

### Sensor and signal

An Apple Watch SE on the left wrist at 100 Hz, one CSV per set in `Whales1and2_Raw_Labelled`. Each file holds `wristMotion_acceleration`, `wristMotion_rotationRate`, `wristMotion_gravity` and `wristMotion_quaternion` triplets plus `weight`, `set`, `reps`, `activity` and `activityEncoded` columns. Filenames encode session date, exercise abbreviation, weight, set number and repetition count, as in `011224_APULL_W61_S1_R12`.

### What the original download contains

164 CSV files covering 21 exercises and 1,896 repetitions. Files open with a run of rows in which the motion columns are blank before the sensor starts reporting, from none up to 202 rows, median 16.

The dataset defines a larger exercise vocabulary than it currently realizes. The `activityEncoded` column runs from 1 to 39, so the label space is 39 classes, but only 21 codes occur anywhere in the released files; codes 4, 7, 8, 9, 10, 15, 16, 17, 19, 20, 21, 23, 24, 25, 26, 30, 31 and 35 have no recordings. A description quoting 39 exercises is describing that vocabulary, not the contents. ODRA counts the 21 exercises that have data. The quarterly update frequency stated on the page suggests the remaining 18 may be filled in later.

### How the files were made

Nothing was removed. `wristMotion_acceleration` becomes `ax`, `ay`, `az` and `wristMotion_rotationRate` becomes `gx`, `gy`, `gz`, at the source rate of 100 Hz. The gravity and quaternion triplets are not exported. The blank leading rows are dropped, so each of the 164 source files becomes one entry.

*Exercise names.* The source identifies exercises by abbreviation, in both the filename and the `activity` column. Each is expanded to its full name, a one-to-one mapping across all 21, for example `SBLP` to `Straight-bar Lat Pulldown` and `APULL` to `Assisted Pull-up`. Note that the source abbreviation `DWC` here is `Dumbbell Wrist Curl` and has nothing to do with the DWC datasets in ODRA.

*Stream identifiers.* The source records several sets of each exercise, up to 26 for `Assisted Pull-up`. Each set becomes its own stream, `Subject 1 trial1` to `Subject 1 trial26`, following the convention used for REALDISP and BodyWeight. A stream holds one set of every exercise performed at least that many times, so `Subject 1 trial1` carries all 21 exercises and `Subject 1 trial26` only the one.

### How the result was checked

The 164 source files correspond one-to-one with the 164 entries, and every entry was compared channel by channel against its source file: the maximum absolute difference is exactly 0 on all six channels. Every repetition label equals the `R` field of its source filename, with no mismatches. No entry is empty, non-finite or constant, and within every entry the six channels are equal length.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. No recording was removed. The repeated samples in one recording were found here.

### Limits of the data

The participant count is uncertain and is most likely one. The source folder is named `Whales1and2_Raw_Labelled`, which suggests two, but no filename field, column or file identifies a subject, so the recordings cannot be attributed. The adaptation labels everything `Subject 1`. Results from this dataset should be read as coming from a single participant, or at most two who cannot be separated, and the 26 streams are sets rather than people.

Acceleration is gravity-free. `wristMotion_acceleration` is user acceleration with gravity already removed into the separate unit-norm `wristMotion_gravity` triplet, so `ax`, `ay`, `az` here carry a mean magnitude of 0.17 rather than about 1 g as in most datasets in this collection. Adding the gravity triplet back was tested and made the signal less periodic, so the stored gravity-free form is kept.

Sets are long and slow relative to the rest of this collection. Durations run 32.8 to 460.7 seconds, median 67.8, and cadence 2.01 to 37.62 seconds per repetition, median 6.19, against roughly 2 seconds per repetition in the other fitness datasets. A 461-second file for a single set indicates that recordings span setup and rest as well as the working repetitions, since the `activity` column labels every row with the exercise and never marks rest. The practical consequence is that the repetition frequency is around 0.16 Hz, so any band-pass or period search assuming the 0.25 to 3 Hz range typical of the other datasets will miss the repetition period on 152 of the 164 entries.

`Assisted Pull-up` is the most recorded exercise here, 26 of the 164 sets, and it is the one to watch. Its motion amplitude is high, 1.19 times the dataset median and nineteenth of the 21 exercises, but its periodicity is low, a dominant autocorrelation peak of 0.215 against a dataset median of 0.288, fifth-lowest of 21. The two measures disagree, so there is no consistent case for removing it and it is retained; an assisted pull-up is a discrete cyclic arm movement, and the exercises scoring below it on periodicity were each recorded in only two or three sets. Treat it as a hard case rather than as bad data.

Repetition labels are the annotations carried in the filename and the `reps` column, one figure per set.
