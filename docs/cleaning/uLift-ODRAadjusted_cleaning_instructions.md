# uLift: how the data were cleaned for ODRA

**In short:** 39 false starts were removed. All participants and exercises were kept.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `uLift-ODRAadjusted_data.json` (sensor signals) and `uLift-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Lim, J.; Oh, Y.; Choi, Y. uLift: Adaptive Workout Tracker Using a Single Wrist-Worn Accelerometer. IEEE Access, vol. 12, pp. 21710-21722, 2024. doi: 10.1109/ACCESS.2024.3363437

Requests and notes from the authors:

- The dataset carries no license file, so it is used on the authors' stated terms: the repository asks that the paper above be cited when the dataset is used in research. The data were collected and released by Jongkuk Lim, Youngmin Oh and Younggeun Choi, and none of the recordings were made by the authors of the present study.

Where it comes from:

- Original data: <https://github.com/JeiKeiLim/uLift-dataset>
- DOI: 10.1109/ACCESS.2024.3363437
- Released: Published on GitHub alongside the paper; associated paper published 6 February 2024.

## License

- License: none stated
- Conditions: Not redistributed. Rebuild it from the original with the script in processing/build/.
- Shared in ODRA: no

No license file accompanies the dataset. The repository states only that the paper should be cited when the dataset is used in research, so the position is use with attribution and no explicit grant of redistribution rights. The adapted uLift files are therefore not redistributed as part of ODRA; reproducing this portion of the analysis means obtaining the archive from the repository above and applying the steps described here.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 35 | 35 |
| Signal streams | 158 sessions | 160 |
| Exercises | 15 | 15 |
| Repetitions | 23,738 | 23,738 |

No participant, exercise or repetition was removed.

## What was removed

### Recordings

- **39 segments of one repetition.** Each comes right before a full set of the same exercise in the same session, so it is an aborted start. Without them the totals match the source's own.
- **rest segments; whole-session recordings.** They are not labeled exercise sets.

## What was changed

- **Where a timestamp repeats, only the last sample is kept.** The wireless link sends samples in bursts. This brings the rate to the 60 Hz the paper reports.
- **Task names were made readable.** Only the writing changed, not the exercise.

### Subject names

The source names its 35 participants with three-digit numbers between 105 and 969, not in sequence. ODRA numbers them from 1. `trial1`, `trial2` and so on are the workout sessions of that person. Three-digit participant numbers in the text below are the ones of the source.

| ID in the source | Name in ODRA |
|---|---|
| `105` | Subject 1 |
| `132` | Subject 2 |
| `139` | Subject 3 |
| `147` | Subject 4 |
| `226` | Subject 5 |
| `232` | Subject 6 |
| `267` | Subject 7 |
| `274` | Subject 8 |
| `303` | Subject 9 |
| `352` | Subject 10 |
| `353` | Subject 11 |
| `354` | Subject 12 |
| `376` | Subject 13 |
| `424` | Subject 14 |
| `455` | Subject 15 |
| `494` | Subject 16 |
| `504` | Subject 17 |
| `516` | Subject 18 |
| `561` | Subject 19 |
| `571` | Subject 20 |
| `580` | Subject 21 |
| `602` | Subject 22 |
| `611` | Subject 23 |
| `711` | Subject 24 |
| `729` | Subject 25 |
| `731` | Subject 26 |
| `741` | Subject 27 |
| `819` | Subject 28 |
| `843` | Subject 29 |
| `867` | Subject 30 |
| `877` | Subject 31 |
| `890` | Subject 32 |
| `912` | Subject 33 |
| `946` | Subject 34 |
| `969` | Subject 35 |

### Task names

The source writes the names in capitals with underscores. `BB` stands for barbell.

| Name in the source | Name in ODRA |
|---|---|
| `ARM_CURL` | Arm curl |
| `BACK_SQUAT` | Back squat |
| `BB_BENT_OVER_ROW` | Barbell bent-over row |
| `BB_MILITARY_PRESS` | Barbell military press |
| `BENCH_PRESS` | Bench press |
| `BURPEE` | Burpee |
| `DEADLIFT` | Deadlift |
| `GOOD_MORNING` | Good morning |
| `JUMPING_JACK` | Jumping jack |
| `LATERAL_RAISE` | Lateral raise |
| `LEG_RAISED_CRUNCH` | Leg-raised crunch |
| `LUNGE` | Lunge |
| `PUSH_PRESS` | Push press |
| `PUSH_UP` | Push-up |
| `SQUAT` | Squat |

## Good to know before using it

- **Jumping jack labels are about half of the cycles seen at the wrist.** Only 27% of recordings match the label, against 94 to 100% in other datasets. The source probably counts differently.
- **Push-up moves the wrist very little and Burpee combines several movements.** Both were kept because other datasets keep them too.
- **This is the noisiest dataset in ODRA.** Probably due to the wireless link and the light instructions given to participants.

## Details

### Sensor and signal

A single wrist-worn 3-axis accelerometer, a custom device built on a BNO055 IMU with BLE transmission. The paper states that because of the wireless link "the sampling rate varied and averaged around 60 Hz". There is no gyroscope.

### What the original download contains

35 participants, 158 sessions, one folder per participant. Each workout segment is a pair of files, `Subject<N>_<date>_<time>_segment<NN>_<class>.csv` and the matching `.info`. The CSV columns are sample index, timestamp in milliseconds, `ax`, `ay`, `az`; the second line of the `.info` file is `segment_index,CLASS_NAME,repetitions`. Rest segments carry `_rest` in place of a class number, and each session also has a `_whole.csv` of the uninterrupted recording. The 15 classes are numbered 00 to 14 in the repository README.

### How the files were made

*Structure.* One stream per session; one task per workout class, named as in the repository README; the repetition label is the third field of the segment's `.info` file. Rest segments and whole-session recordings are not exported.

*Duplicate timestamps removed.* The CSVs repeat millisecond timestamps because BLE delivers samples in bursts, so a 3,088-row segment can hold only 2,006 distinct stamps. The adaptation keeps the last row of each repeated timestamp. This is the only transformation applied to the values, and it brings the effective rate to about 60 Hz, the average the paper reports.

*False starts excluded.* The archive holds 2,394 segments and 23,777 repetitions, but 39 are one-repetition segments immediately preceding a full set of the same class in the same session, for example `PUSH_PRESS` as segment 7 with 1 repetition and segment 8 with 10. Excluding these aborted starts gives 2,355 segments and 23,738 repetitions, exactly the repository README's totals.

### How the result was checked

Applying the deduplication rule to the source CSVs reproduces all 2,355 adapted entries exactly, with none unmatched and no two entries sharing a signal. Both files share identical keys, the three channels are equal length within every entry, and no entry is empty or non-finite.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. No further recording was removed.

### Limits of the data

uLift is the noisiest dataset here, systematically rather than in isolated recordings: on a dominant-autocorrelation-peak measure its classes score 0.29 to 0.59 against 0.52 to 0.90 for RecoFit. The BLE burst delivery and the deliberately minimal-instruction protocol are the likely causes.

Three classes compared against the same exercises elsewhere in this collection, using motion amplitude as a multiple of each dataset's own median task amplitude, and the fraction of segments whose dominant cycle length falls within 25 percent of the annotated repetition period:

| Exercise | Dataset | Amplitude vs median | Cycle matches annotation |
|---|---|---|---|
| push-up | uLift | 0.08 | 60% |
| push-up | RecoFit | 0.34 | 88% |
| push-up | MM-Fit | 0.09 | 88% |
| push-up | CrossFit | 0.02 | 86% |
| burpee | uLift | 3.10 | 70% |
| burpee | CrossFit | 2.19 | 87% |
| jumping jack | uLift | 4.65 | **27%** |
| jumping jack | RecoFit | 5.00 | 100% |
| jumping jack | MM-Fit | 5.27 | 94% |
| jumping jack | BodyWeight | 6.58 | 100% |

`PUSH_UP` moves the wrist very little because it is planted on the floor, but that is the exercise rather than the dataset: CrossFit's push-ups have a still lower amplitude and are counted correctly 86 percent of the time. `BURPEE` is a compound squat, plank, push-up and jump sequence, so one repetition contains unlike sub-movements rather than one cycle. Both are retained; other ODRA datasets keep the same exercises.

`JUMPING_JACK` is the real outlier: near-perfect elsewhere, 27 percent here, with a median period ratio of 0.53, so the dominant wrist cycle is about half the annotated repetition period and a period-based counter will tend to report roughly double the label. Since the exercise behaves normally in the other datasets the cause is specific to this one, most likely the annotation convention. It is retained unchanged, but results on it carry that bias.

Repetition labels are per-segment annotations ranging from 6 to 20, not a fixed protocol figure.

Streams are session-level analysis units rather than pointers to specific published sessions: two sessions with a genuinely repeated class spill their surplus copy into an extra stream, one for participant 147 and one for participant 602. The stream count is therefore 160 against 158 published sessions.
