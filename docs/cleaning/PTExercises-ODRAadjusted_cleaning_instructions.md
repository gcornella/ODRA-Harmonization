# PTExercises: how the data were cleaned for ODRA

**In short:** One of the eight exercises was removed, because the sensor barely moves in it.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `PTExercises-ODRAadjusted_data.json` (sensor signals) and `PTExercises-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Yurtman, A. & Barshan, B. (2014). Physical Therapy Exercises [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5JK60

Requests and notes from the authors:

- A. Yurtman and B. Barshan, "Automated evaluation of physical therapy exercises using multi-template dynamic time warping on wearable sensor signals," Computer Methods and Programs in Biomedicine, 117(2):189-207, November 2014. doi: 10.1016/j.cmpb.2014.07.003

Where it comes from:

- Original data: <https://archive.ics.uci.edu/dataset/730/physical+therapy+exercises+dataset>
- DOI: 10.24432/C5JK60
- Released: Donated May 7, 2022.

## License

- License: CC BY 4.0
- Conditions: As in the license.
- Shared in ODRA: yes

Creative Commons Attribution 4.0 International (CC BY 4.0).

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 5 | 5 |
| Signal streams | 5 | 5 |
| Exercises | 8 | 7 |
| Repetitions | 1,200 | 1,050 |

## What was removed

### Tasks

- **Seated forward trunk bend.** The sensors are on the leg or the arm, and in this exercise only the trunk bends. The recorded movement is about 4% of that in the other exercises, so the repetitions cannot be seen. This removes 15 recordings (5 people, 3 ways of doing it) and 150 repetitions.

### Signals

- **magnetometer; time index.** ODRA keeps the accelerometer and gyroscope only.
- **template recordings.** The test sessions are the ones used for evaluation.
- **the other four sensor units.** All five recorded the same movements. Using one avoids counting them five times.

## What was changed

- **Each session is split into correct, fast and low amplitude, so 7 exercises give 21 task names, for example `Prone elbow extension - fast`.** The source documents ten repetitions of each type.

### Subject names

The source names the folders `s1` to `s5`. ODRA calls them `Subject 1` to `Subject 5`.

### Task names

The source names the exercises by folder number only, `e1` to `e8`. The names in ODRA are short versions of the descriptions in the paper. Each one is followed by the way it was done: `correct`, `fast` or `low amplitude`.

| Folder in the source | What the paper describes | Name in ODRA |
|---|---|---|
| `e1` | Sitting on a high surface, raise the right leg with the knee straight | Seated right knee extension |
| `e2` | Sitting on a stool, bend the upper body 30 degrees forward | Seated forward trunk bend (removed) |
| `e3` | Lying on the back, raise the right leg | Supine right straight-leg raise |
| `e4` | Lying on the left side, raise the right leg | Side-lying right leg raise |
| `e5` | Lying face down, raise the right leg | Prone right leg raise |
| `e6` | Sitting, bend the right elbow with a 1 kg weight | Seated weighted elbow flexion |
| `e7` | Standing, raise the right arm to the side with a 1 kg weight | Standing weighted shoulder abduction |
| `e8` | Lying face down, raise the right forearm | Prone elbow extension |

## Good to know before using it

- **People hold the position for 5 seconds in every repetition, except in the fast ones.** A counter made for fast exercises can miss these slow repetitions.

## Details

### Sensor and signal

Sensor unit `u2`, 25 Hz. The raw time index and magnetometer channels were dropped.

### How the files were made

The raw `test.txt` sessions were split into the three execution types documented for each exercise, `correct`, `fast` and `low amplitude`, each carrying the documented 10 repetitions, so 7 exercises give 21 task names. Template recordings were not included, the test sessions being the ones used for evaluation.

### How the result was checked

The adapted values match the corresponding raw `u2/test.txt` files exactly for all 120 entries, compared before the trunk bend was removed.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. This is how the trunk bend was found: its movement is far below that of the other seven exercises in all five people. Nothing else was found.

### Limits of the data

The raw test data contain the same 1,200 human executions recorded simultaneously by five sensor units; counting each unit separately would give 6,000 stream observations. One unit is used, so the source figure is 1,200.
