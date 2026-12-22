# RecoFit: how the data were cleaned for ODRA

**In short:** 38 of the 73 labels were removed: 24 have no repetition count at all, 8 describe the arm without the sensor, and 6 are compound movements whose count does not match the forearm signal.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `RecoFit-ODRAadjusted_data.json` (sensor signals) and `RecoFit-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- D. Morris, T. S. Saponas, A. Guillory, and I. Kelner, "RecoFit: using a wearable sensor to find, recognize, and count repetitive exercises," CHI '14, ACM, April 2014, pp. 3225-3234. doi: 10.1145/2556288.2557116

Requests and notes from the authors:

- The repository asks for the paper above, or alternatively the credit `Data Source: Microsoft Exercise Recognition from Wearable Sensors dataset`. Dataset contact: ssaponas@microsoft.com.

Where it comes from:

- Original data: <https://github.com/microsoft/Exercise-Recognition-from-Wearable-Sensors>
- Paper: <https://www.microsoft.com/en-us/research/project/workout/>
- DOI: 10.1145/2556288.2557116
- Released: Released through Microsoft Research Open Data and now hosted on GitHub; the released `.mat` files are dated October 2018. The repository was archived read-only in June 2026 and was checked September 7, 2026.

## License

- License: CDLA-Permissive-2.0
- Conditions: As in the license.
- Shared in ODRA: yes

Community Data License Agreement - Permissive - Version 2.0 (CDLA-Permissive-2.0), reproduced in CDLA-Permissive-2.0.md, which comes with the data.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 94 | 94 |
| Signal streams | 94 | 94 |
| Exercises | 73 | 35 |
| Repetitions | 28,807 | 20,654 |

The repository README and `readme.html` both claim "over 200 participants". This is contradicted by the released files: `subject_data` has exactly 94 rows in both `.mat` files. The paper reconciles the numbers: 94 participants provided 126 sessions of training data, and a separate 20 participants were recruited for the evaluation study, which is what its abstract totals as 114 participants over 146 sessions. Only the 94-participant training corpus was released. No release corresponds to the 30-participant pilot the paper also describes, and no source supports the figure of 200.

## What was removed

### Tasks

- **ArmBandAdjustment; DeviceOnTable; Non_Exercise; Note; Rest; TapIMUDevice; TapLeftDevice; TapRightDevice; UnlistedExercise.** Notes about the recording, not exercises. Every repetition count is zero.
- **ArmStraightUp; DynamicStretch_atYourOwnPace_; Plank; PowerBoatPose; RepetitiveStretching; SidePlankLeftSide; SidePlankRightSide; StaticStretch; StaticStretch_atYourOwnPace_; WallSquat.** Holds and stretches. Every repetition count is zero.
- **EllipticalMachine; JumpRope; RowingMachine; Running_treadmill_; Walk.** Continuous activities. Every repetition count is zero.
- **DumbbellRow_kneeOnBench__leftArm_; DumbbellRow_kneeOnBench__labelSpansBothArms_; Lawnmower_leftArm_; Lawnmower_labelSpansBothArms_; OverheadTricepsExtension_labelSpansBothArms_; TricepsExtension_lyingDown__leftArm_; TricepsKickback_kneeOnBench__leftArm_; TricepsKickback_kneeOnBench__labelSpansBothArms_.** The sensor is on the right forearm. These labels count the left arm, or both arms together.
- **BoxJump_onBench_; Burpee; ButterflySit_up; Dip; FastAlternatingPunches; RussianTwist.** Compound or alternating movements whose label does not match the movement seen at the right forearm on visual inspection.

## What was changed

- **Task names were made readable.** Only the writing changed, not the exercise.

### Subject names

The release holds 94 participants, one per row of `subject_data`. ODRA numbers them `Subject 1` to `Subject 94`.

### Task names

The source writes the names without spaces and with underscores. ODRA writes them as normal text.

| Name in the source | Name in ODRA |
|---|---|
| `AlternatingDumbbellCurl` | Alternating dumbbell curl |
| `BandPull_DownRow` | Band pull-down row |
| `BicepCurl` | Bicep curl |
| `BicepsCurl_band_` | Biceps curl (band) |
| `ChestPress_rack_` | Chest press (rack) |
| `DumbbellDeadliftRow` | Dumbbell deadlift row |
| `DumbbellRow_kneeOnBench__rightArm_` | Dumbbell row (knee on bench) (right arm) |
| `DumbbellSquat_handsAtSide_` | Dumbbell squat (hands at side) |
| `JumpingJacks` | Jumping jacks |
| `KettlebellSwing` | Kettlebell swing |
| `LateralRaise` | Lateral raise |
| `Lawnmower_rightArm_` | Lawnmower (right arm) |
| `Lunge_alternatingBothLegs_WeightOptional_` | Lunge (alternating both legs, weight optional) |
| `MedicineBallSlam` | Medicine ball slam |
| `OverheadTricepsExtension` | Overhead triceps extension |
| `Pushup_kneeOrFootVariation_` | Push-up (knee or foot variation) |
| `Pushups` | Push-ups |
| `SeatedBackFly` | Seated back fly |
| `ShoulderPress_dumbbell_` | Shoulder press (dumbbell) |
| `Sit_up_handsPositionedBehindHead_` | Sit-up (hands positioned behind head) |
| `Sit_ups` | Sit-ups |
| `SquatJump` | Squat jump |
| `SquatRackShoulderPress` | Squat rack shoulder press |
| `Squat_armsInFrontOfBody_ParallelToGround_` | Squat (arms in front of body, parallel to ground) |
| `Squat_handsBehindHead_` | Squat (hands behind head) |
| `Squat_kettlebell_Goblet_` | Squat (kettlebell, goblet) |
| `TricepsExtension_lyingDown_` | Triceps extension (lying down) |
| `TricepsExtension_lyingDown__rightArm_` | Triceps extension (lying down) (right arm) |
| `TricepsKickback_kneeOnBench__rightArm_` | Triceps kickback (knee on bench) (right arm) |
| `Two_armDumbbellCurl_bothArms_NotAlternating_` | Two-arm dumbbell curl (both arms, not alternating) |
| `V_up` | V-up |
| `WalkingLunge` | Walking lunge |
| `WallBall` | Wall ball |

The other names are the same in the source and in ODRA: Crunch, Squat.

## Good to know before using it

- **Several bouts of one exercise can be joined in one entry.** The source's bout boundaries are not kept.
- **The source page says over 200 participants, but the released files hold 94.** Only the training part of the study was released.

## Details

### Sensor and signal

Armband on the right forearm containing a SparkFun Razor IMU, 50 Hz. Accelerometer in g, gyroscope in degrees per second. The per-sample timestamp column of the source matrices was dropped.

### How the files were made

38 labels were removed after visual inspection of the signals, for showing large systematic counting errors, excessive noise, no usable data, or repetition labels that do not match the movement visible in the right-forearm signal. 821 of the 1,108 removed entries carried a repetition count of zero at source. Grouped by what inspection found:

- Instrumentation and annotation labels, every entry zero: `ArmBandAdjustment`, `DeviceOnTable`, `Non_Exercise`, `Note`, `Rest`, `TapIMUDevice`, `TapLeftDevice`, `TapRightDevice`, `UnlistedExercise`.
- Isometric holds and stretch periods, every entry zero: `ArmStraightUp`, `DynamicStretch_atYourOwnPace_`, `Plank`, `PowerBoatPose`, `RepetitiveStretching`, `SidePlankLeftSide`, `SidePlankRightSide`, `StaticStretch`, `StaticStretch_atYourOwnPace_`, `WallSquat`.
- Continuous locomotor and machine activities, every entry zero: `EllipticalMachine`, `JumpRope`, `RowingMachine`, `Running_treadmill_`, `Walk`.
- Labels that do not describe the sensed arm: `DumbbellRow_kneeOnBench__leftArm_`, `DumbbellRow_kneeOnBench__labelSpansBothArms_`, `Lawnmower_leftArm_`, `Lawnmower_labelSpansBothArms_`, `OverheadTricepsExtension_labelSpansBothArms_`, `TricepsExtension_lyingDown__leftArm_`, `TricepsKickback_kneeOnBench__leftArm_`, `TricepsKickback_kneeOnBench__labelSpansBothArms_`.
- Compound, multi-phase or alternating movements: `BoxJump_onBench_`, `Burpee`, `ButterflySit_up`, `Dip`, `FastAlternatingPunches`, `RussianTwist`.

The zero-count property of the first three groups was verified exhaustively: across those 24 labels and all 812 of their entries, every repetition count is zero. Several of them, notably `RepetitiveStretching`, `JumpRope`, `EllipticalMachine` and `RowingMachine`, are genuinely repetitive movements, removed not because the movement lacks repetitions but because the release provides no count for them.

The two arm-label groups fail differently. For a left-arm label the sensed right forearm is largely stationary; for a label spanning both arms the count aggregates both sides while the sensor observes one. Neither is detectable from cadence, and these labels sit at 1.75 to 2.91 seconds per repetition, indistinguishable from the retained median of 2.35. Right-arm counterparts were retained where the release provides one: `DumbbellRow_kneeOnBench__rightArm_`, `Lawnmower_rightArm_`, `TricepsKickback_kneeOnBench__rightArm_` and `TricepsExtension_lyingDown__rightArm_`. `Overhead Triceps Extension` has no arm-specific variants, so the unsuffixed `OverheadTricepsExtension` was retained instead of the both-arms one.

Only two of the last group show a measurable cadence anomaly against the retained distribution, whose median is 2.35 seconds per repetition with a 5th percentile of 1.22: `FastAlternatingPunches` at a median of 0.47 with 9 of its 30 entries also carrying a zero count, and `RussianTwist` at 1.26. Both are consistent with the annotation counting each side while the forearm completes one cycle per two repetitions. `BoxJump_onBench_` with 3 entries, `Burpee`, `ButterflySit_up` and `Dip` sit at 1.86 to 5.99 seconds per repetition, within or above the normal range, so their removal rests on the visual inspection alone; that the forearm is not the primary moving segment in those movements is the interpretation of that inspection, not an independently measured property.

Four removed labels had very thin coverage regardless: `TricepsExtension_lyingDown__leftArm_` with 1 entry, `OverheadTricepsExtension_labelSpansBothArms_` with 2, and `BoxJump_onBench_` and `Lawnmower_labelSpansBothArms_` with 3 each.

### How the result was checked

The release ships `exercise_data.50.0000_singleonly.mat`, 1,562,300,284 bytes, SHA256 `70eea039362555daccb00065e3775ce37fff421f18d533c60933a9d859f33f8a`, and `exercise_data.50.0000_multionly.mat`, 1,571,881,721 bytes, SHA256 `d14a8fa3a6ddb6740ff09f7aa4a3039d3ee5524513a8d4b65ac66e00d14ab509`, both matching the repository's Git LFS pointers. GitHub's "Download ZIP" button does not resolve Git LFS and yields 135-byte pointer stubs instead of data. Both files are MATLAB v5. `subject_data` is 94 by 75 in the single-activity file and 94 by 1 in the multi-activity file, and the stored `Fs` is 50.

The 73 labels in the export map one-to-one onto the 75 columns of `exerciseConstants.activities`, the only two unmatched columns being the placeholders `<Initial Activity>` and `Invalid`. No real label was dropped at export time. The released label list includes non-exercise annotation labels as first-class columns, so their presence does not indicate which of the two source files was used.

After cleaning, both files share identical keys, every entry has six equal-length channels, and there are no empty, non-finite, all-zero or constant recordings. Every retained entry has at least 5 repetitions. Segment lengths run 813 to 8,612 samples, and cadence has a median of 2.35 seconds per repetition with 97.5 percent of entries between 1 and 6.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. No further recording was removed.

### Limits of the data

Each participant and task pair holds one segment and one number, so where the release holds several recordings of one exercise for one participant, the boundaries between them are not preserved. Some entries have counts consistent with concatenated bouts, for example `Subject 11` with 60 `Pushups` in 44.2 seconds and 60 `WalkingLunge`, and `Subject 57` with 62 `Crunch`, against a typical 15 to 30 per bout; 21 of the 948 entries have a cadence faster than one second per repetition. Repetition counts come from column 5 of the source `activityStartMatrix` annotations, so they are annotated counts for the labeled interval rather than per-repetition timestamps. Dropping the timestamp column means any timing jitter or gaps in the release are not visible here.
