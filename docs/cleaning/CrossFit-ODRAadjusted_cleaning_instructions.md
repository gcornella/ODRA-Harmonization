# CrossFit: how the data were cleaned for ODRA

**In short:** The Null class was removed because it is not an exercise.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `CrossFit-ODRAadjusted_data.json` (sensor signals) and `CrossFit-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Soro, A.; Brunner, G.; Tanner, S.; Wattenhofer, R. Recognition and Repetition Counting for Complex Physical Exercises with Deep Learning. Sensors 2019, 19, 714. https://doi.org/10.3390/s19030714

Where it comes from:

- Original data: <https://drive.google.com/drive/folders/16nTxPOIrvc_9mST9FaizMYjh2fhdrt_X>
- Paper: <https://www.mdpi.com/1424-8220/19/3/714>
- DOI: 10.3390/s19030714
- Released: Distributed by the authors through Google Drive; associated paper published February 2019.

## License

- License: Authors' written permission; no license stated
- Conditions: Research use, with citation of the authors' paper.
- Shared in ODRA: yes

The authors agreed in writing in October 2026 to include the ODRA version. The paper is CC BY 4.0, but the data carry no license of their own.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 54 | 54 |
| Signal streams | 453 | 446 |
| Exercises | 10 plus a Null class | 10 |
| Repetitions | 5,470 | 5,461 |

## What was removed

### Tasks

- **Null.** Periods without exercise. Seven recordings and 9 nominal repetitions; without them the total is the 5,461 the paper reports.

### Signals

- **12 of the 18 source rows.** They come from the ankle watch and derived signals. ODRA keeps the wrist watch.

## What was changed

- **Streams are called Recording, not Subject.** There are 446 recordings of 54 people, and the source does not say who did which.
- **Task names were made readable.** Only the writing changed, not the exercise.

### Subject names

The source gives every recording a number, from 133 to 764 with gaps, and does not say who did it. ODRA keeps the number and writes `Recording 133`, because `Subject 133` would suggest hundreds of people. The numbers do not start at 1 in the source either. Seven numbers are missing because they belong to the Null class, which was removed.

### Task names

KB stands for kettlebell.

| Name in the source | Name in ODRA |
|---|---|
| `KB Press` | Kettlebell press |
| `KB Squat press` | Kettlebell squat press |

The other names are the same in the source and in ODRA: Push ups, Burpees, Dead lifts, Box jumps, Squats, Pull ups, Crunches, Wall balls.

## Good to know before using it

- **Each stream is a recording, not a person.** The source publishes no link between recordings and its 54 participants, so results cannot be split by person.

## Details

### Sensor and signal

Wrist smartwatch, rows 0 to 5 of the source `(18, N)` arrays. The watch sensors sample irregularly and the published signals were interpolated and resampled at 100 Hz.

### How the files were made

The `Null` class was removed, deleting 7 entries and 9 nominal repetitions. `Null` marks non-exercise periods rather than a countable exercise; its seven recordings run 36 to 131 seconds and carry only 1 or 2 nominal repetitions. The removal is corroborated by the paper: afterwards the files hold exactly 5,461 repetitions, the total the paper reports.

The remaining 12 of the 18 source rows were not exported; by magnitude they are the ankle watch and additional derived streams, consistent with using wrist sensing only. Nothing else was dropped, renamed or altered.

### How the result was checked

The 453 source recordings correspond one-to-one with the 453 pre-cleaning entries. Every entry was compared channel by channel against its source array; the maximum absolute difference over all 2,718 comparisons is 0. Repetition counts match exactly: for every recording the stored count equals the number of per-repetition files for that recording, with zero mismatches across all 453 recordings and 5,470 repetition files. Rows 6 to 8 hold non-finite values in one recording, but the six exported rows are finite in all 453.

After cleaning, both files share identical keys, every entry has six equal-length channels, and there are no empty, non-finite or all-zero recordings. Segment lengths run 296 to 6,034 samples and cadence spans 1.35 to 5.00 seconds per repetition with a median of 2.83.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. Nothing was found.

### Limits of the data

The numbers are recordings, not participants: they run from 133 to 764 with gaps, 453 distinct values, while the paper reports 54 participants. No participant mapping is published, so participant-independent evaluation is not possible on this dataset and any per-user aggregation is per-recording. The free-workout SQLite databases for five participants were not adapted, having no per-repetition segmentation.
