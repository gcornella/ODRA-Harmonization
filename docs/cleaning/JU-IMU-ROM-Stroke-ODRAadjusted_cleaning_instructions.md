# JU-IMU-ROM-Stroke: how the data were cleaned for ODRA

**In short:** Nothing was removed.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

JU-IMU-ROM-Stroke is one part of the JU-IMU release.

Files: `JU-IMU-ROM-Stroke-ODRAadjusted_data.json` (sensor signals) and `JU-IMU-ROM-Stroke-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Oh, Y.; Choi, S.-A.; Shin, Y.; Jeong, Y.; Lim, J.; Kim, S. Investigating Activity Recognition for Hemiparetic Stroke Patients Using Wearable Sensors: A Deep Learning Approach with Data Augmentation. Sensors 2024, 24, 210. https://doi.org/10.3390/s24010210

Where it comes from:

- Original data: <https://github.com/youngminoh7/JU-IMU>
- DOI: 10.3390/s24010210
- Released: Distributed by the authors through GitHub, with the ROM and ADL task archives on Google Drive; associated paper published 27 December 2023.

## License

- License: CC BY-NC-ND 4.0
- Conditions: Not redistributed. Rebuild it from the original with the script in processing/build/.
- Shared in ODRA: no

Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0), canonical URL https://creativecommons.org/licenses/by-nc-nd/4.0/. The license allows the material to be copied and redistributed in any medium or format, under three conditions: attribution, with a link to the license and an indication of whether changes were made; non-commercial use only, a commercial use being one primarily intended for commercial advantage or monetary compensation; and no derivatives, meaning that if the material is remixed, transformed or built upon, the modified material may not be distributed. The deed notes that merely changing the format does not by itself create a derivative. This is the most restrictive license of any dataset in this collection.

The JU-IMU dataset was included in the analysis but was not incorporated into ODRA or publicly redistributed as part of the cohort, in order to preserve the terms and provenance of its original CC BY-NC-ND 4.0 licensing. The underlying measurements were not collected by the authors of this study. To reproduce this portion of the analysis, obtain the ROM archive from the repository above and apply the preprocessing described here.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 14 | 14 |
| Signal streams | 14 | 14 |
| Exercises | 14 | 14 |
| Repetitions | 980 | 980 |

Nothing was removed from either subset. Repetition counts are the protocol figure: the paper states that participants performed each movement five times, so every entry carries 5, giving 27 x 14 x 5 and 14 x 14 x 5. Measured against the study cohort of 29 and 15 the protocol totals would be 2,030 and 1,050, but those participants have no ROM files to use.

## What was removed

### Signals

- **magnetometer; trunk sensor; both upper-arm sensors.** ODRA keeps the accelerometer and gyroscope at the wrist only.

## What was changed

- **The wrist sensor of the tested limb is used: sensor 1 for right, sensor 2 for left.** The tested limb differs by participant and is given in the source's participant list.
- **The range-of-motion (ROM) recordings are used, not the daily-living (ADL) ones.** Each ROM movement is one simple joint motion repeated five times. The ADL movements chain different sub-movements, and some use both hands.
- **Task names were made readable.** The full names come from Table S1 of the source paper.

### Subject names

The source codes start at `Stroke2`, and `Stroke11` is not in the release. ODRA numbers the people from 1. Codes such as `Stroke2` in the text below are the ones of the source.

| ID in the source | Name in ODRA |
|---|---|
| `Stroke2` | Subject 1 |
| `Stroke3` | Subject 2 |
| `Stroke4` | Subject 3 |
| `Stroke5` | Subject 4 |
| `Stroke6` | Subject 5 |
| `Stroke7` | Subject 6 |
| `Stroke8` | Subject 7 |
| `Stroke9` | Subject 8 |
| `Stroke10` | Subject 9 |
| `Stroke12` | Subject 10 |
| `Stroke13` | Subject 11 |
| `Stroke14` | Subject 12 |
| `Stroke15` | Subject 13 |
| `Stroke16` | Subject 14 |

### Task names

The source uses short codes. ODRA uses the full names in Table S1 of the paper.

| Name in the source | Name in ODRA |
|---|---|
| `ElbFlex` | Elbow flexion |
| `FrontSupPro` | Forearm supination and pronation (arm in front) |
| `FrontWrstExt` | Wrist extension (arm in front) |
| `FrontWrstFlex` | Wrist flexion (arm in front) |
| `PickCup` | Pick up a cup |
| `Scaption90` | Scaption to 90 degrees |
| `ShAbd90` | Shoulder abduction to 90 degrees |
| `ShExt` | Shoulder extension |
| `ShFlex90` | Shoulder flexion to 90 degrees |
| `ShHorAdd` | Shoulder horizontal adduction |
| `ShRot` | Shoulder internal and external rotation |
| `SupPro` | Forearm supination and pronation |
| `WrstExt` | Wrist extension |
| `WrstFlex` | Wrist flexion |

## Good to know before using it

- **Labels are the protocol figure of five, not counts per recording.** A participant who did four or six would not show in the label.

## Details

### Sensor and signal

Five inertial units, each providing accelerometer, gyroscope and magnetometer, at a mean sampling rate of 80 Hz, giving 45 channels per file. The paper states the placements exactly: sensor 1 on the right wrist, sensor 2 on the left wrist, sensor 3 on the trunk, sensor 4 on the right upper arm and sensor 5 on the left upper arm.

The adaptation keeps the accelerometer and gyroscope of the **wrist of the limb being tested**, mapped to `ax, ay, az, gx, gy, gz`. The magnetometer, the trunk sensor and both upper-arm sensors are dropped.

### What the original download contains

The ROM archive holds 574 CSV files named `ROM_<participantID>_<movementID>.csv`, one file per participant and movement, each containing one segment in which that movement is repeated five times. It covers 27 non-disabled participants (`ND4` to `ND33`, with gaps) and 14 stroke participants (`Stroke2` to `Stroke16`, with gaps), each performing all 14 ROM movements: `ElbFlex`, `FrontSupPro`, `FrontWrstExt`, `FrontWrstFlex`, `PickCup`, `Scaption90`, `ShAbd90`, `ShExt`, `ShFlex90`, `ShHorAdd`, `ShRot`, `SupPro`, `WrstExt`, `WrstFlex`.

The repository README describes a study cohort of 29 non-disabled and 15 stroke participants. The ROM release contains 27 and 14 respectively, so two non-disabled and one stroke participant contributed no ROM data. That gap is in the published archive, not in the cleaning: every participant, movement and file present in the download is used.

### How the files were made

*ROM task rather than ADL.* The same release also provides an ADL archive of 56 movements. ROM is used here because its movements are the ones that produce a countable cyclic wrist signal: simple single-joint motions at the shoulder, elbow and wrist, such as elbow flexion, scaption and wrist extension. It is worth being precise about why, because the obvious reason is not the correct one. Both tasks were repeated five times per movement, so ADL is not less repetitive in that sense. The differences that matter are that an ADL movement such as combing hair or opening a door is a compound sequence of unlike sub-movements rather than one repeated cycle, and that ROM comprises only unimanual movements while ADL also contains bimanual asymmetric and bimanual symmetric ones, in which the instrumented wrist may be playing a supporting rather than a leading role.

*Limb selection.* ROM is performed with the affected limb for stroke participants and the dominant limb for non-disabled participants, so the wrist to read differs by participant. The `side` column of `ROM_participants.csv` in the repository gives it: all 27 non-disabled participants are `R`, and of the 14 stroke participants nine are `R` (`Stroke2`, `3`, `4`, `5`, `9`, `12`, `13`, `14`, `16`) and five are `L` (`Stroke6`, `7`, `8`, `10`, `15`). The adaptation follows this, reading sensor 1 for the `R` participants and sensor 2 for the `L` participants.

*Channels.* Accelerometer and gyroscope of that wrist only. The magnetometer is dropped, as elsewhere in this collection, and so are the trunk and upper-arm units.

### How the result was checked

Every one of the 574 files was compared against its JSON entry, channel by channel. The 378 non-disabled and 196 stroke entries correspond one-to-one with the archive, with no file missing and none extra, and every signal length equals its source file's row count. The maximum absolute difference across all 3,444 channel comparisons is 7.1e-15, which is float64 round-trip noise.

The limb selection was confirmed rather than assumed. For each entry the JSON was matched against all five sensors in its source file, and the sensor that reproduces it was recorded. Every non-disabled participant resolves to sensor 1 and every stroke participant resolves to sensor 1 or sensor 2, and the resulting per-participant assignment matches the `side` column of the published participant list exactly, for all 41 participants.

No data-quality problems were found: no all-zero channel, no constant channel, no non-finite value, no length mismatch between channels of an entry, and no participant-movement pair present in one file but absent from the other. Segment lengths run 240 to 2,814 samples for the non-disabled group and 427 to 3,715 for the stroke group. At 80 Hz this gives a cadence of 0.60 to 7.03 seconds per repetition for the non-disabled group, median 2.24, and 1.07 to 9.29 for the stroke group, median 2.40. The stroke group being slower throughout is the clinically expected direction.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. Nothing was found.

### Limits of the data

Fifteen non-disabled entries have a cadence faster than one second per repetition, all of them wrist flexion, extension or supination-pronation movements for which that speed is plausible; the fastest is `ND19` at 0.60 seconds per repetition. Nothing about them looks defective, but they sit near the resolution limit of a period-based counter at 80 Hz.

Repetition labels are the protocol figure of five, not per-repetition annotations, so a participant who performed four or six repetitions in a given segment would not be visible in the label.

The 80 Hz rate is described by the paper as a mean; the files carry no timestamp column, so the adaptation treats sampling as uniform at 80 Hz and any jitter in the original acquisition is not visible.

Only one segment exists per participant and movement, so there is no trial index and no concatenation.
