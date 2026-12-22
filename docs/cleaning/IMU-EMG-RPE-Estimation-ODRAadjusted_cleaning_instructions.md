# IMU-EMG-RPE-Estimation: how the data were cleaned for ODRA

**In short:** Four of the 69 sets were left out because their files are empty in the release. All other sets were kept.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `IMU-EMG-RPE-Estimation-ODRAadjusted_data.json` (sensor signals) and `IMU-EMG-RPE-Estimation-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- james. (2025). j-tom03/IMU-EMG-RPE-Estimation: v1.1 (Version v1.1) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.17259404
- Thomas, J., & Wahlström, J. (2025). Estimation of Resistance Training RPE using Inertial Sensors and Electromyography. arXiv:2510.03197. https://doi.org/10.48550/arXiv.2510.03197

Where it comes from:

- Original data: <https://doi.org/10.5281/zenodo.17259404>
- Paper: <https://arxiv.org/abs/2510.03197>
- DOI: 10.48550/arXiv.2510.03197 (paper), 10.5281/zenodo.17259404 (data)
- Released: Zenodo version v1.1, 3 October 2025. The recordings carry dates from January and February 2025.

## License

- License: CC BY 4.0
- Conditions: As in the license.
- Shared in ODRA: yes

Creative Commons Attribution 4.0 International (CC BY 4.0), as stated on the Zenodo record.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 5 | 5 |
| Signal streams | 69 sets | 36 |
| Exercises | 1 | 1 |
| Repetitions | 1,003 | 925 |

There is one exercise, a single-arm dumbbell bicep curl, at 5, 10 and 15 kg. The load is part of the task name, so the files hold three task names for one movement.

## What was removed

### Recordings

- **P714_10_6; P714_10_7; P714_5_4; P714_5_5.** The files are empty in the release: they hold one blank line and no signal. They stand for 78 repetitions.

### Signals

- **electromyography of the biceps.** ODRA keeps wrist motion only.

## What was changed

- **Each set is its own trial, and the load is in the task name.** The source names each file by person, load and set number, so `A321_10_6` is `Subject 1 trial6`, `Bicep curl - 10 kg`.
- **The count of a set is the number of effort ratings in rpes.csv, not the count written above them.** Each repetition was rated once. The ratings agree with the authors' repetition marks and with the total of 1,003 in the paper. That count is one lower in two sets, T417_10_1 (17, not 18) and T417_10_2 (16, not 17).

### Subject names

The source gives each person a random code. ODRA numbers them from 1. File names in the text below use the codes of the source.

| ID in the source | Name in ODRA |
|---|---|
| `A321` | Subject 1 |
| `T417` | Subject 2 |
| `T456` | Subject 3 |
| `P714` | Subject 4 |
| `G998` | Subject 5 |

### Task names

There is one exercise, a bicep curl with a dumbbell. The source writes only the load.

| Load in the source file name | Name in ODRA |
|---|---|
| `5` | Bicep curl - 5 kg |
| `10` | Bicep curl - 10 kg |
| `15` | Bicep curl - 15 kg |

## Good to know before using it

- **The last counted repetition is only partly completed in four sets: T417_5_1, T417_10_1, T417_10_2 and T417_15_2.** The authors count it. A counter that needs a full curl may find one repetition fewer.
- **One person, Subject 1 (A321), did 36 of the 65 sets.** The release is unbalanced: the other four people did 4 to 10 sets each.
- **Lifting and putting down the dumbbell are inside the recordings.** The recordings were not trimmed. A short burst can appear after the last repetition.

## Details

### Sensor and signal

A Delsys Trigno sensor on the outside of the wrist, midway between the ends of the ulna and the radius. Acceleration is in g and rotation rate in degrees per second, both at 370.37 Hz. A second sensor on the biceps recorded electromyography at 2148.15 Hz. Five men aged 18 to 25, each with at least two years of resistance training, rated their effort aloud after every repetition.

### What the original download contains

69 CSV files in `Data/Raw Data`, one per set, named `<person>_<kg>_<set>`, although the data notes in the release speak of 70. `Code/Preprocessing/rpes.csv` holds a count and one effort rating per repetition for every set. `Code/Preprocessing/rep_indexes_corrected.txt` holds the start and the middle of every repetition as marked by the authors.

### How the files were made

No sample was filtered, resampled or trimmed. Ten files of participant T417 were saved again in the release with an extra index column; columns are found by name, so this has no effect.

### How the result was checked

For every set the number of ratings equals the number of repetition marks and the number of rows in the authors' `rep_dataset.csv`. The total over 69 sets is 1,003, as in the paper. Every wrist channel reads 370.3704 Hz in the file header, no wrist signal has a gap, and no recording appears twice.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. Nothing was found.

### Limits of the data

The person codes are the random codes given by the authors.

The authors' marks give the time of each repetition. ODRA stores the count only; the marks are in the original release.
