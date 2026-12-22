# MyoGym: how the data were cleaned for ODRA

**In short:** No participant, exercise or set was removed. Only the rest between sets was cut out.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `MyoGym-ODRAadjusted_data.json` (sensor signals) and `MyoGym-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Koskimäki, H., Siirtola, P., & Röning, J. (2017). MyoGym: introducing an open gym data set for activity recognition collected using myo armband. Proceedings of the 2017 ACM International Joint Conference on Pervasive and Ubiquitous Computing and Proceedings of the 2017 ACM International Symposium on Wearable Computers, 537-546. https://doi.org/10.1145/3123024.3124400

Where it comes from:

- Original data: <https://github.com/lok63/HAR-for-fitness-data>
- DOI: 10.1145/3123024.3124400
- Released: 2017, with the HASCA workshop paper at UbiComp.

## License

- License: Authors' written permission; no license stated
- Conditions: Research use, with citation of the authors' paper.
- Shared in ODRA: yes

A co-author agreed in writing in October 2026 to the use of MyoGym in ODRA.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 10 | 10 |
| Signal streams | 10 | 10 |
| Exercises | 30 | 30 |
| Repetitions | 3,000 | 3,000 |

No participant, exercise or entry was removed. All 30 exercises are cyclic resistance movements of the instrumented arm, none is degenerate in amplitude, and the 10 participants each contributed all 30, giving a complete 10 by 30 grid with no gaps.

## What was removed

### Signals

- **eight EMG channels.** ODRA carries accelerometer and gyroscope only.
- **timestamps.** They overflow and are unusable, so timing rests on the stated 50 Hz.
- **rest between sets, labeled 99.** No exercise is performed. This is 77.1% of the source file.

## What was changed

- **Subject 3 Hammer Curl and Subject 5 Pushups are two pieces joined together.** A labeled rest interrupts the set, and the label of ten covers both pieces.

### Subject names

The source numbers its participants 1 to 10 and ODRA keeps the numbers.

### Task names

The source labels every sample with the number of the exercise. ODRA uses the name that the source gives to each number in its read-me.

| Label in the source | Name in ODRA |
|---|---|
| `1` | Seated Cable Rows |
| `2` | One-Arm Dumbbell Row |
| `3` | Wide-Grip Pulldown Behind The Neck |
| `4` | Bent Over Barbell Row |
| `5` | Reverse Grip Bent-Over Row |
| `6` | Wide-Grip Front Pulldown |
| `7` | Bench Press |
| `8` | Incline Dumbbell Flyes |
| `9` | Incline Dumbbell Press |
| `10` | Dumbbell Flyes |
| `11` | Pushups |
| `12` | Leverage Chest Press |
| `13` | Close-Grip Barbell Bench Press |
| `14` | Bar Skullcrusher |
| `15` | Triceps Pushdown |
| `16` | Bench Dip |
| `17` | Overhead Triceps Extension |
| `18` | Tricep Dumbbell Kickback |
| `19` | Spider Curl |
| `20` | Dumbbell Alternate Bicep Curl |
| `21` | Incline Hammer Curl |
| `22` | Concentration Curl |
| `23` | Cable Curl |
| `24` | Hammer Curl |
| `25` | Upright Barbell Row |
| `26` | Side Lateral Raise |
| `27` | Front Dumbbell Raise |
| `28` | Seated Dumbbell Shoulder Press |
| `29` | Car Drivers |
| `30` | Lying Rear Delt Raise |

## Good to know before using it

- **Bench Dip, Leverage Chest Press, Pushups and Seated Cable Rows repeat only weakly in the signal.** They are cyclic exercises, so they were kept. Expect them to be hard to count.
- **Labels are the protocol figure of ten per set.** The source gives no per-set count.

## Details

### Sensor and signal

A Myo armband on the **right forearm**, positioned with the IMU on top of the forearm and the eight EMG electrodes distributed around it, recording at 50 Hz. Ten participants each performed 30 gym exercises, one set of ten repetitions per exercise. The download also carries `data/gym_data/gym_data1.mat`, a separate wrist-and-chest accelerometer collection from a different study, which is not part of MyoGym and is not used.

### What the original download contains

`data/MyoGym/MyoGym.mat`, whose `raw_data` is a 2,017,041 by 17 matrix: columns 1, 10 and 14 are timestamps in milliseconds, columns 2 to 9 the eight EMG channels, columns 11 to 13 acceleration and columns 15 to 17 angular velocity. `raw_data_labels` carries the exercise in column 1, numbered 1 to 30 with 99 for NULL, and the participant in column 2, numbered 1 to 10. The file also ships pre-computed feature matrices, `features_acc`, `features_gyro` and `piirteet_emg`, which are not used here; the adaptation is built from `raw_data`.

### How the files were made

Columns 11 to 13 become `ax`, `ay`, `az` and columns 15 to 17 become `gx`, `gy`, `gz`, at the source rate of 50 Hz. The eight EMG channels are not exported, since ODRA files carry six inertial channels only; the EMG remains available in the source for anyone who wants it. The timestamp columns are not exported either, because they are damaged, as explained under Limits of the data.

Rows labeled 99 are the rest between sets, 77.1 percent of the file, and are dropped. Each participant-and-exercise pair then becomes one entry, so streams are the 10 participants, `Subject 1` to `Subject 10`, with no side or trial suffix: the armband is always on the right forearm and the protocol is a single set per exercise.

Two pairs are interrupted by a labeled rest and occupy two runs of rows rather than one, `Subject 3` performing `Hammer Curl`, 2.7 seconds then 27.9, and `Subject 5` performing `Pushups`, 18.8 seconds then 28.3. The runs of a pair are concatenated, because the label of ten repetitions covers the whole set and keeping only one run would drop repetitions the label still counts. Both entries therefore contain one splice, at 2.7 and 18.8 seconds respectively.

Exercises are numbered in the source; the readable names used here are the ones given in the dataset's own read-me table, `Seated Cable Rows` for 1 through `Lying Rear Delt Raise` for 30.

### How the result was checked

Every one of the 300 participant-and-exercise pairs was compared channel by channel against `raw_data`: the maximum absolute difference is exactly 0 across all six channels. The non-NULL row count of the source, 462,239, equals the total sample count of the adaptation. No entry is empty, non-finite or constant, and within every entry the six channels are equal length. The acceleration is gravity-bearing, mean magnitude 1.03.

The repetition label of ten was checked against the signal rather than assumed, which matters because the source read-me marks three exercises as one-arm, `One-Arm Dumbbell Row`, `Tricep Dumbbell Kickback` and `Concentration Curl`, and three as alternating, `Dumbbell Alternate Bicep Curl`, `Hammer Curl` and `Front Dumbbell Raise`. Either could have meant that the right forearm sees only half the labeled repetitions. Counting dominant autocorrelation cycles per set gives a median of 10.0 for the 24 two-arm exercises, 9.8 for the three one-arm and 10.1 for the three alternating, so the one-arm exercises were performed with the instrumented arm and the alternating ones are ten repetitions per arm. The label of ten is correct for all 30.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. Nothing was found.

### Limits of the data

The timestamp columns are unusable. They begin at zero, are not monotonic, and wrap between plus and minus 2,147,483,648, that is a signed 32-bit overflow, so no sampling interval can be recovered from them. Timing rests entirely on the stated 50 Hz, which ODRA uses; every duration and cadence quoted here follows from that figure rather than from the file.

Four exercises are weakly periodic even though they are cyclic by definition, measured as the height of the dominant autocorrelation peak: `Bench Dip` at 0.17, `Leverage Chest Press` at 0.19, `Pushups` at 0.21 and `Seated Cable Rows` at 0.27, against 0.4 to 0.7 for the rest. On the first two the dominant period is also wrong, implying 4.2 and 14.2 cycles where the true count is ten. They are retained, because periodicity is close to what several counting methods measure and excluding on it would favor those methods; expect them to be the hard cases rather than treating them as bad data.

Repetition labels are the protocol figure of ten per set, not per-set annotations, so a set in which a participant performed one repetition more or fewer is not visible in the label. Cadence spans 1.27 to 7.39 seconds per repetition, median 2.94, and per participant the medians run 2.20 to 3.71, so no participant stands out.
