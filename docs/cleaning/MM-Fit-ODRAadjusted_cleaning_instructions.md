# MM-Fit: how the data were cleaned for ODRA

**In short:** All ten exercises were kept, and biceps curl counts were halved because the arms alternate.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `MM-Fit-ODRAadjusted_data.json` (sensor signals) and `MM-Fit-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- D. Strömbäck, S. Huang, and V. Radu, "MM-Fit: Multimodal Deep Learning for Automatic Exercise Logging across Sensing Devices," Proc. ACM Interact. Mob. Wearable Ubiquitous Technol. (IMWUT), vol. 4, no. 4, article 168, December 2020. doi: 10.1145/3432701

Requests and notes from the authors:

- The authors request the citation in the form published on the project page: [IMWUT'20] MM-Fit: Multimodal Deep Learning for Automatic Exercise Logging Across Sensing Devices. David Strömbäck, Sangxia Huang, Valentin Radu. In ACM Interactive, Mobile, Wearable and Ubiquitous Technologies (IMWUT): Volume 4, Issue 4, December 2020. BibTeX at http://vradu.uk/publications/imwut20.bib.

Where it comes from:

- Original data: <https://mmfit.github.io>
- Paper: <http://vradu.uk/publications/UbiComp2020.pdf>
- DOI: 10.1145/3432701
- Released: Distributed by the authors at https://mmfit.github.io, with the RGB video component deposited separately on Zenodo; associated paper published December 2020.

## License

- License: Authors' written permission; no license stated for the sensor data
- Conditions: For research purposes, with citation of the authors' paper.
- Shared in ODRA: yes

The authors agreed in writing in October 2026 to include the ODRA version and share it with other researchers. The video part of MM-Fit, which ODRA does not use, is CC BY 4.0.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 10 | 10 |
| Signal streams | 21 sessions | 42 |
| Exercises | 10 | 10 |
| Repetitions | 6,160 | 5,862 |

The 298 repetitions of difference come from the biceps curls, as explained below. No repetition was deleted.

## What was removed

### Signals

- **earbud; both smartphones; heart rate; 2D and 3D pose.** ODRA keeps the two wrist watches only.

## What was changed

- **Bicep curls labels are half of the source's.** The arms alternate, so each wrist makes one movement for every two counted curls. Odd totals are rounded up.
- **Streams are called Workout, not Subject.** There are 21 workouts of 10 people, and the files do not say who did which.
- **Task names were made readable.** Only the writing changed, not the exercise.

### Subject names

The source names its folders `w00` to `w20`. Each one is a workout, not a person. ODRA keeps the code and writes `Workout w00 left` and `Workout w00 right` for the two wrists.

### Task names

The source writes the names with underscores.

| Name in the source | Name in ODRA |
|---|---|
| `bicep_curls` | Bicep curls |
| `dumbbell_rows` | Dumbbell rows |
| `dumbbell_shoulder_press` | Dumbbell shoulder press |
| `jumping_jacks` | Jumping jacks |
| `lateral_shoulder_raises` | Lateral shoulder raises |
| `lunges` | Lunges |
| `pushups` | Push-ups |
| `situps` | Sit-ups |
| `squats` | Squats |
| `tricep_extensions` | Tricep extensions |

## Good to know before using it

- **The streams are 21 sessions from 10 people.** The files do not say who did which session. The paper's own split is the safe one to use.
- **Accelerometer and gyroscope differ by one or two samples in 141 of 408 entries.** The two were logged separately.
- **In lunges the legs lead and the wrist follows.** The cycle is still clear in the wrist signal, as in push-ups and squats, so lunges were kept. It is weakest in Workout w19.

## Details

### Sensor and signal

Two Mobvoi TicWatch Pro smartwatches, one per wrist, nominally 100 Hz. The earbud, both smartphones, heart rate, and 2D and 3D pose streams were not used.

### How the files were made

Every exercise, session and wrist of the source is included.

`bicep_curls` counts are half the summed source labels in every session, for example 15 against 30, with odd totals rounded up so 31 becomes 16. This is correct, not an error: the paper specifies "bicep curls (alternating arms)", so a watch on one wrist sees one movement cycle per two annotated repetitions. This accounts for the whole difference of 298 between the source total of 6,160 and the ODRA total of 5,862. The other nine exercises match their summed source labels exactly.

### How the result was checked

Each entry was reconstructed from the source arrays by selecting rows whose frame number falls inside each labeled start-to-end window inclusively, concatenating windows of the same exercise in file order, and taking columns 3 to 5 of the accelerometer and gyroscope arrays. Comparing that reconstruction against all 408 entries and all six channels gives a maximum absolute difference of 0, so the extraction rule is confirmed rather than assumed. The source label files independently reproduce the paper's totals of 616 sets and 6,160 repetitions.

The alternating-arms halving was checked against the signals: band-pass filtered autocorrelation of the wrist accelerometer magnitude gives a dominant cycle period near 3.2 seconds for `w00L`, `w00R`, `w01L` and `w14L` bicep curls, implying about 15 observed cycles against a stored 15 and a source label of 30, while the same estimator reproduces the unmodified labels for the other exercises.

Measured rates sit slightly above nominal: the left watch runs at 103.2 Hz in 20 of 21 sessions and 99.9 Hz in `w07`, the right watch between 103.7 and 104.2 Hz. Sampling is not uniform within a session, timestamps being whole milliseconds with bursty delivery, so in `w00` the mean interval is 9.69 ms with individual intervals from about 3 to 78 ms and no gap over one second. The pipeline uses the nominal 100 Hz, within about 4 percent of delivered.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. Nothing was found.

### Limits of the data

The 42 streams are 21 sessions from 10 people seen from two wrists. Two participants contributed six sessions each and one contributed two, so a large share of the data comes from few individuals. The paper's own session splits are the safe basis for partitioning: train (1, 2, 3, 4, 6, 7, 8, 16, 17, 18), validation (14, 15, 19), seen-subject test (9, 10, 11) and cross-subject test (0, 5, 12, 13, 20), the last being the only split that holds out participants entirely.

In 18 of 21 sessions the `bicep_curls` label total is even and the halving is exact for both wrists. In `w05`, `w08` and `w17` the total is 31, so the true split between arms must be 16 and 15; both wrists are assigned 16, leaving one wrist in each of those sessions over by a single repetition. Which arm started cannot be determined from the labels, so this is documented rather than guessed.

Unlike the other datasets here, the six channels of an entry are not all the same length: the three accelerometer channels always agree with each other and the three gyroscope channels always agree with each other, but the two differ by one or two samples in 141 of the 408 entries. This follows from the extraction rule, since the streams are logged independently and a frame window can capture one extra sample of one of them. Code reading only `ax`, `ay` and `az` is unaffected; code stacking all six must trim to the shorter length.

Repetition counts are per-set annotations summed over the sets of an exercise within a session. The gaps between sets are excluded, since only labeled windows are retained, so set boundaries are not preserved.
