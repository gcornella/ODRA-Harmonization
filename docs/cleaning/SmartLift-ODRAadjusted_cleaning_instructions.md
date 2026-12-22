# SmartLift: how the data were cleaned for ODRA

**In short:** The six rest recordings were removed, and so was participant E, whose 21 exercise recordings are copies of recordings of A and D.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `SmartLift-ODRAadjusted_data.json` (sensor signals) and `SmartLift-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Ebbelaar, D. Tracking Barbell Exercises. Mini Master Project, Vrije Universiteit Amsterdam. https://github.com/daveebbelaar/tracking-barbell-exercises
- Hoogendoorn, M. & Funk, B. Machine Learning for the Quantified Self: On the Art of Learning from Sensory Data. Springer, 2017.
- Vlahos, E. SmartLift Analysis Project. https://github.com/EfthimiosVlahos/SmartLift-Analysis-Project

Requests and notes from the authors:

- The recordings are not original to the SmartLift repository. Its README states that the project is "inspired by Dave Ebbelaar and his classmates at Vrije Universiteit Amsterdam", and the raw folder is the MetaMotion dataset from Ebbelaar's mini master project, which in turn follows the processing pipeline of the book below. Cite the data source and the method source alongside the repository actually used.

Where it comes from:

- Original data: <https://github.com/EfthimiosVlahos/SmartLift-Analysis-Project>
- Released: 2023. The repository gives no release version; GitHub reported the last commit as three years before the September 2026 download.

## License

- License: none stated
- Conditions: Not redistributed. Rebuild it from the original with the script in processing/build/.
- Shared in ODRA: no

No license file accompanies the repository. The recordings originate from Dave Ebbelaar's project rather than from the SmartLift repository, so attribution belongs to that work and to the book whose pipeline it follows; both are listed under Citation above. With no explicit grant of redistribution rights at either level, the adapted SmartLift files are not redistributed as part of ODRA.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 5 | 4 |
| Signal streams | 78 recordings | 15 |
| Exercises | 10 | 10 |
| Repetitions | 560 | 410 |

The repository's own processed output, `data/interim/01_data_processed.pkl`, reports 91 sets of which 85 are exercise sets, but that count is inflated. Seven of those sets are the same recording entered twice with the date shifted by one day: in `C-row-heavy`, sets 85 and 19 both run 14:05:37.400 to 14:05:46 with 44 rows, on 14 and 15 January, and sets 37 and 48 likewise; `C-row-medium`, `E-row-heavy` and `E-row-medium` repeat the pattern. The raw exports hold 78 exercise recordings. ODRA starts from those and keeps 57.

Exercises are counted as the five movements crossed with the two intensities, since the intensity determines the repetition count. Repetitions are the protocol figures, 5 per heavy set and 10 per medium set, giving 44 heavy and 34 medium sets in the source.

## What was removed

### Participants

- **E.** All 21 exercise recordings (150 repetitions) hold exactly the same samples as recordings of participant A (15) or participant D (6), with the same exercise and time stamp. They are not a fifth person.

### Recordings

- **six rest recordings, sitting and standing.** No exercise is performed.
- **repeated exports of the same recording.** 23 files were exported twice under two firmware names.

## What was changed

- **The raw 12.5 Hz accelerometer and 25 Hz gyroscope are used, not the source's merged 5 Hz file.** The raw files keep more detail. The merged file also lists seven sets twice.
- **Each set is its own trial, and heavy and medium sets are separate tasks.** The load sets the repetition count, 5 or 10.

### Subject names

The source uses the letters A to E. ODRA uses numbers, as in every other dataset. E was removed.

| ID in the source | Name in ODRA |
|---|---|
| `A` | Subject 1 |
| `B` | Subject 2 |
| `C` | Subject 3 |
| `D` | Subject 4 |

### Task names

The source writes the exercise and the load as codes in the file name, for example `A-bench-heavy`. ODRA writes them out and adds the repetition count that the load stands for.

| Codes in the source | Name in ODRA |
|---|---|
| `bench`, `heavy` | Bench press - heavy (5 repetitions) |
| `bench`, `medium` | Bench press - medium (10 repetitions) |
| `ohp`, `heavy` | Overhead press - heavy (5 repetitions) |
| `ohp`, `medium` | Overhead press - medium (10 repetitions) |
| `squat`, `heavy` | Squat - heavy (5 repetitions) |
| `squat`, `medium` | Squat - medium (10 repetitions) |
| `dead`, `heavy` | Deadlift - heavy (5 repetitions) |
| `dead`, `medium` | Deadlift - medium (10 repetitions) |
| `row`, `heavy` | Bent-over row - heavy (5 repetitions) |
| `row`, `medium` | Bent-over row - medium (10 repetitions) |

## Good to know before using it

- **The gyroscope is about twice as long as the accelerometer.** Each sensor keeps its own rate.
- **Labels are the protocol figures of 5 and 10.** The source gives no per-set count.

## Details

### Sensor and signal

An MbientLab MetaMotion wristband. The accelerometer records at 12.5 Hz and the gyroscope at 25 Hz, each written to its own CSV per set in `data/raw/MetaMotion`. Five participants, `A` to `E`, performed five barbell exercises at two intensities, heavy at 5 repetitions and medium at 10, plus non-exercise `rest` recordings.

### What the original download contains

187 raw CSV files, of which 23 are duplicate exports differing only by a firmware-version suffix in the filename, `1.4.41` against `1.4.4`. The repository also ships its processed pipeline output in `data/interim/01_data_processed.pkl`, which merges the two sensors onto a common 200 ms grid, that is 5 Hz, and labels every row with participant, exercise, intensity and set number. That file contains 91 sets, of which 85 are exercise sets and the remainder are `rest`.

### How the files were made

*Rest excluded.* The six `rest` sets, recorded sitting and standing, are not exported, leaving the 78 exercise recordings.

*Native sampling rates kept.* The adaptation does not use the repository's 5 Hz merged pickle. It keeps the accelerometer at its native 12.5 Hz, which preserves two and a half times more temporal detail for repetition counting; set durations run 8.3 to 34.7 seconds and cadence 1.39 to 4.16 seconds per repetition, median 2.69.

*Trial-level streams.* A participant performs several sets of the same exercise, so each set becomes its own stream, `Subject 1 trial1` to `Subject 1 trial6`. Every stream and task pair then holds one signal and one repetition count. The four participants yield 15 streams: 6, 3, 3 and 3, the count being the largest number of sets that participant performed of any one exercise.

### How the result was checked

Before participant E was removed, the 78 entries corresponded one-to-one with the 78 distinct exercise recordings in `data/raw/MetaMotion`, counted after collapsing the re-exports that differ only by a firmware suffix in the filename, `1.4.41` against `1.4.4`. Set counts per participant, exercise and intensity agree with the repository's processed output in every group except the four row-exercise groups affected by the date-shifted duplication described above. No set is empty, and no channel is constant or non-finite.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. This is how the copies filed under participant E were found: 15 match a recording of A and 6 a recording of D, sample by sample. Nothing else was found.

### Limits of the data

The accelerometer and gyroscope are stored at their own native rates in the same entry, so `gx`, `gy` and `gz` are about twice as long as `ax`, `ay` and `az` in every entry, 12.5 Hz against 25 Hz. This is deliberate: resampling the gyroscope down to the accelerometer's rate would discard half of it. The two sensors are therefore not sample-aligned and cannot be stacked without resampling one of them.

Repetition labels are the protocol figures implied by the intensity rather than per-set annotations, so a set in which the participant performed one repetition more or fewer is not visible in the label.
