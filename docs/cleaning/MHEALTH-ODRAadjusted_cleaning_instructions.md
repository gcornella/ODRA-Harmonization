# MHEALTH: how the data were cleaned for ODRA

**In short:** Eight tasks timed in minutes were removed because they have no repetition count.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `MHEALTH-ODRAadjusted_data.json` (sensor signals) and `MHEALTH-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Banos, O., Garcia, R., & Saez, A. (2014). MHEALTH [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TW22

Requests and notes from the authors:

- The authors require both of the following to be cited, and ask that the dataset be called the `MHEALTH dataset` and that use be notified to oresti.bl@gmail.com:
- Banos, O., Garcia, R., Holgado, J. A., Damas, M., Pomares, H., Rojas, I., Saez, A., Villalonga, C. "mHealthDroid: a novel framework for agile development of mobile health applications." IWAAL 2014, Belfast, December 2-5, 2014.
- Banos, O., Villalonga, C., Garcia, R., Saez, A., Damas, M., Holgado, J. A., Lee, S., Pomares, H., Rojas, I. "Design, implementation and validation of a novel open framework for agile development of mobile health applications." BioMedical Engineering OnLine, vol. 14, no. S2:S6, pp. 1-20, 2015.

Where it comes from:

- Original data: <https://archive.ics.uci.edu/dataset/319/mhealth+dataset>
- DOI: 10.24432/C5TW22
- Released: Donated December 6, 2014.

## License

- License: CC BY 4.0
- Conditions: As in the license.
- Shared in ODRA: yes

Creative Commons Attribution 4.0 International (CC BY 4.0).

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 10 | 10 |
| Signal streams | 10 | 10 |
| Exercises | 12 | 4 |
| Repetitions | 800 in the repetition-based activities | 800 |

## What was removed

### Tasks

- **Standing still; Sitting and relaxing; Lying down; Walking; Climbing stairs; Cycling; Jogging; Running.** Duration-based activities with no repetition count.

### Signals

- **chest sensor; ECG; left-ankle sensor; magnetometer.** ODRA keeps the accelerometer and gyroscope of the right lower arm only.

## What was changed

The signals and labels are the ones of the source. Only the file format changed.

### Subject names

`mHealth_subject1.log` in the source is `Subject 1` in ODRA, and so on up to 10.

### Task names

The source labels every sample with a number. ODRA uses the name that the source gives to each number.

| Label in the source | Name in ODRA |
|---|---|
| `6` | Waist bends forward |
| `7` | Frontal elevation of arms |
| `8` | Knees bending (crouching) |
| `12` | Jump front & back |

## Good to know before using it

- **About 72% of the gyroscope samples repeat the sample before.** The signal moves in small steps.
- **Labels are the protocol figure of 20, not counts per recording.** The source gives no per-recording count.

## Details

### Sensor and signal

Right lower arm sensor, 50 Hz. Raw columns 15-17 map to `ax`, `ay`, `az` and columns 18-20 to `gx`, `gy`, `gz`.

### How the files were made

Eight duration-based activities were dropped for having no repetition count, leaving L6 `Waist bends forward`, L7 `Frontal elevation of arms`, L8 `Knees bending` and L12 `Jump front and back`, each documented as 20 repetitions. Chest, ECG, left-ankle, magnetometer and null-label channels were dropped. No subject or retained label was removed.

### How the result was checked

All 40 retained subject and task pairs are present with no key mismatches, and no non-finite, all-zero, constant or length-mismatched entries. Segment lengths vary from 1,024 to 3,430 samples and were left unpadded.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. No recording was removed. The repeated gyroscope samples were found here.

### Limits of the data

Repetition counts are the README's protocol figures, not per-repetition annotations.
