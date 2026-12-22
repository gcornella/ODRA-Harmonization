# IMU-Exercise-Prediction: how the data were cleaned for ODRA

**In short:** The static pose was removed, because holding still has no repetitions.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `IMU-Exercise-Prediction-ODRAadjusted_data.json` (sensor signals) and `IMU-Exercise-Prediction-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Phan V, Song K, Silva RS, Silbernagel KG, Baxter JR, Halilaj E. Seven Things to Know About Exercise Classification With Inertial Sensing Wearables. IEEE J Biomed Health Inform. 2024 Jun;28(6):3411-3421. doi: 10.1109/JBHI.2024.3368042

Where it comes from:

- Original data: <https://simtk.org/projects/imu-exercise>
- Code: <https://github.com/CMU-MBL/IMU_Exercise_Prediction>
- Released: Associated paper published 2024; repository documentation states it is under active cleaning and update, checked September 7, 2026.

## License

- License: MIT
- Conditions: As in the license.
- Shared in ODRA: yes

MIT. Copyright (c) 2023 University of Pennsylvania, University of Delaware, Carnegie Mellon University. Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 19 | 19 |
| Signal streams | 19 | 46 |
| Exercises | 37 | 36 |
| Repetitions | 3,212 | 3,194 |

## What was removed

### Tasks

- **Static pose.** The person stands still, and the source counts one repetition for it. There is no movement to count. This removes 36 recordings of 18 people (both wrists) and 18 repetitions.

### Signals

- **orientation; magnetometer; sensors not on the wrist; joint angles.** ODRA keeps the accelerometer and gyroscope of both wrists only.

## What was changed

- **One-leg forward hops (regular) of Subject 1 and Run and stop of Subject 5 are split into trials.** They hold several sessions, and each entry should hold one signal and one number.
- **Task names were made readable.** The full names come from Table I of the source paper.

### Subject names

`SUB01` in the source is `Subject 1` in ODRA, and so on up to `SUB19`. `left` and `right` are the source's `LeftWrist` and `RightWrist` sensors.

### Task names

The source uses short codes. ODRA writes them out as in Table I of the paper.

| Name in the source | Name in ODRA |
|---|---|
| `BulgSq` | Bulgarian squat |
| `CMJDL` | Two-leg countermovement jump |
| `CMJSL` | One-leg countermovement hop |
| `DeclineSq` | Decline squat |
| `DropJumpDL` | Two-leg drop and jump |
| `DropJumpSL` | One-leg drop and hop |
| `DropLandDL` | Two-leg drop landing |
| `DropLandSL` | One-leg drop landing |
| `FwHop` | One-leg forward hops (regular) |
| `FwHopFast` | One-leg forward hops (fast) |
| `FwJump` | Two-leg forward jumps (regular) |
| `FwJumpFast` | Two-leg forward jumps (fast) |
| `HeelRaise` | Heel raise |
| `LatHop` | One-leg lateral hops (regular) |
| `LatHopFast` | One-leg lateral hops (fast) |
| `LatJump` | Two-leg lateral jumps (regular) |
| `LatJumpFast` | Two-leg lateral jumps (fast) |
| `MaxHop` | One-leg maximal forward hop |
| `MaxJump` | Two-leg maximal forward jump |
| `Pose` | Static pose (removed) |
| `RunCut` | Run and cut |
| `RunDec` | Run and stop |
| `SpainSq` | Spanish squat |
| `SplitJump` | Alternating split jumps |
| `SportJump` | Sports movement jump |
| `SqDL` | Two-leg squat (full depth) |
| `SqHalfDL` | Two-leg squat (half depth) |
| `SqHalfSL` | One-leg squat (half depth) |
| `SqSL` | One-leg squat (full depth) |
| `StepDnH` | Step down (high step) |
| `StepDnL` | Step down (low step) |
| `StepUpH` | Step up (high step) |
| `StepUpL` | Step up (low step) |
| `SumoSq` | Sumo squat |

The other names are the same in the source and in ODRA: Lunge, Run, Walk.

## Good to know before using it

- **Hops and forward or lateral jumps last only about 0.3 seconds each.** A counter made for slower exercises finds far fewer.
- **Each entry is single repetitions joined together.** The source gives one file per repetition.
- **Run, Walk, Run and cut and Run and stop are not ordinary repeated movements.** The source counts them, so they were kept. Read their results with care.

## Details

### Sensor and signal

`LeftWrist` and `RightWrist` IMUs, 100 Hz. Time, orientation, magnetometer, non-wrist IMU columns and joint-angle files were dropped.

### How the files were made

The two participant and exercise pairs holding several sessions, `SUB01/FwHop` and `SUB05/RunDec`, were split into trial-level streams so every entry holds one segment and one number.

### How the result was checked

Each adapted axis exactly matches the corresponding raw wrist accelerometer and gyroscope columns concatenated over the repetition files in that participant, exercise and session. Compared before the static pose was removed, no non-empty wrist repetition file is missing, and no empty, non-finite, all-zero, constant or length-mismatched entries were found. The repetition total stored across both wrists is 6,388, which is the 3,194 performed repetitions counted once per stream. Eight participant and exercise pairs are absent at source: `SUB08/FwJumpFast`, `SUB09/SpainSq`, `SUB10/DropJumpDL`, `SUB10/Pose`, `SUB10/StepDnH`, `SUB12/LatJumpFast`, `SUB13/StepDnL` and `SUB14/StepDnH`.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. This is how the static pose was found: no periodic movement and one repetition in every recording. Nothing else was found.

### Limits of the data

This is primarily a classification dataset in which each source file is already one segmented repetition, so the counting version builds synthetic bouts by concatenating them: the labels are counts of source repetition files rather than observed counts from one continuous recording. `Run`, `Walk`, `RunCut` and `RunDec` are not conventional stationary cyclic repetitions and should be interpreted cautiously.
