# RehabSimUCI: how the data were cleaned for ODRA

**In short:** The hand tasks were not released because the wrist sensor barely moves during them.

This dataset was recorded for ODRA.

Files: `RehabSimUCI-ODRAadjusted_data.json` (sensor signals) and `RehabSimUCI-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Please cite the ODRA paper and the ODRA record on Zenodo.

Where it comes from:

- Released: 2026, introduced with this work. This is the only ODRA dataset recorded by the ODRA authors; all others belong to the groups that collected them.

## License

- License: CC BY 4.0
- Conditions: As in the license.
- Shared in ODRA: yes

Creative Commons Attribution 4.0 International (CC BY 4.0). This dataset may be shared and adapted with attribution, and it is redistributed as part of ODRA.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 20 | 20 |
| Signal streams | 20 | 20 |
| Exercises | 16 | 12 |
| Repetitions | 9,088 in all 16 tasks | 6,310 |

## What was removed

### Tasks

- **H1; H4; H7; H10.** Fine finger movements. A wrist sensor barely moves, so the recordings are mostly noise and no repetition can be seen.

### Recordings

- **Subject 3, A2 (50 repetitions) and Subject 4, C3 (15 repetitions).** There is a count, but no complete sensor recording.

## What was changed

- **Fourteen A10 - Shoulder rotation labels are rounded up to whole cycles, for example 22.5 to 23.** The counter registers each border of the movement, which is half a cycle. One repetition is a movement out and back.
- **Task names were made readable.** The code used in the paper stays in front.

### Subject names

The numbers are the participant numbers of the study. They run from 2 to 22 without 16. There are no released recordings under 1 and 16, so the 20 people are not numbered 1 to 20.

### Task names

The study uses codes. ODRA adds the name of the movement and keeps the code in front, because the paper uses it.

| Name in the source | Name in ODRA |
|---|---|
| `A2` | A2 - Reach to target 1 |
| `A4` | A4 - Reach to target 2 |
| `A6` | A6 - Wrist supination |
| `A7` | A7 - Bicep curl |
| `A9` | A9 - Shoulder abduction |
| `A10` | A10 - Shoulder rotation |
| `C1` | C1 - Shoulder shrug |
| `C2` | C2 - Shoulder scaption |
| `C3` | C3 - Shoulder abduction and adduction |
| `C4` | C4 - Wrist extension |
| `C5` | C5 - Overhead elbow extension |
| `C6` | C6 - Triceps extension |

## Good to know before using it

- **Participants are healthy adults simulating rehabilitation tasks.** The movements do not represent patients.
- **A tasks were counted by RehabStudio, and C1 to C6 by the experimenter.** The two blocks were run differently.

## Details

### Sensor and signal

A Samsung Galaxy Watch4 on the dominant wrist, sampling at approximately 50 Hz through a custom Wear OS application built in Android Studio for Android 13. Twenty healthy young adults, 25.5 ± 2.2 years, 6 female, 1 left-handed, with no neurological deficits, simulated structured upper-limb rehabilitation tasks. The study met UC Irvine's Self-Determined Exemption criteria and all participants gave informed consent.

### What the original download contains

Sixteen tasks in three blocks, ordered by block randomization with the tasks randomized within each block. Ten computer-guided FitMi activities delivered through RehabStudio using FitMi pucks, six arm, `A2`, `A4`, `A6`, `A7`, `A9`, `A10`, and four hand, `H1`, `H4`, `H7`, `H10`; plus six exercises commonly prescribed by occupational therapists, `C1` to `C6`. Together they span reaching, forearm pronation and supination, wrist flexion and extension, shoulder abduction and rotation, and functional hand actions.

Each recording opens and closes with the forearm resting on a table for two to three seconds, which gives a stationary baseline at both ends and makes the active segment easy to delimit. Repetition counts were randomized per task and were not shown on the watch. Ground truth for the arm and hand blocks was annotated automatically by RehabStudio; for the clinical exercises it was annotated by the experimenter.

### How the files were made

*Hand tasks excluded.* The four hand activities, `H1`, `H4`, `H7` and `H10`, were recorded but are not released. A wrist-worn IMU is barely sensitive to fine finger movement, so those recordings are dominated by noise and no repetition is resolvable in them. The release is therefore six `A` activities and six `C`.

*Repetitions before and after.* The 9,088 repetitions are 6,368 in the 12 released tasks and 2,720 in the four hand tasks. The two recordings without sensor data hold 65 of them, and rounding the `A10` labels adds 7, which gives the 6,310 released.

*A10 labels rounded to whole cycles.* RehabStudio's counter registers each border of the movement rather than each completed cycle, so its raw `A10` counts are odd multiples of fifteen, which halve to fractions such as 22.5 or 37.5. A repetition of a shoulder rotation is a movement out and back, so the halved figure is the right unit, and the fourteen fractional labels are rounded up to the nearest whole cycle: 7.5 to 8, 22.5 to 23, 37.5 to 38, 52.5 to 53. Rounding was preferred to keeping the border count, because a border is half a repetition and would make `A10` mean something different from every other task in ODRA.

The halved figure is also the one the signal supports. Measuring the dominant movement period in each `A10` recording gives roughly two seconds per cycle, and duration divided by that period matches the halved label: `Subject 22`, 57.0 seconds at 1.88 seconds per cycle, gives 30.3 against a label of 30; `Subject 15`, 49.2 seconds at 2.18, gives 22.6 against 22.5. Where the autocorrelation locks onto the half cycle instead, near one second, it returns twice the label, which is the border count.

### How the result was checked

The two files are key-identical across all 238 entries. No entry is empty, non-finite or constant, the six channels of every entry are equal length, and every repetition label is a positive whole number.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. Nothing was found.

### Limits of the data

All twenty participants are healthy young adults simulating rehabilitation movements, not patients. Cadence, smoothness and range of motion in a simulated task differ from those of someone with a genuine impairment, so results here should not be read as clinical performance. The dataset is designed to provide clean, densely labeled examples of rehabilitation movement patterns, not to represent a patient population.

Ground truth comes from two different processes: RehabStudio annotated the `A` tasks automatically, while the experimenter annotated `C1` to `C6` by hand. The `A10` rounding described above affects fourteen entries by half a repetition each.
