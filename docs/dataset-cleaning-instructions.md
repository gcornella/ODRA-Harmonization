# Dataset Cleaning and Use Instructions

This document records what was changed between each public dataset and the version used in ODRA. It is a change log, not a description of the original datasets: protocols, hardware and study design are in the cited papers and are repeated here only where they are needed to interpret a change or reproduce a check.

## File format

Every dataset is stored as a pair of files, `<name>_data.json` and `<name>_reps.json`, with identical keys.

```
datasetcut[user_id][task]["ax"]      # accelerometer, one list of samples
datasetcut[user_id][task]["ay"]
datasetcut[user_id][task]["az"]
datasetcut[user_id][task]["gx"]      # gyroscope, where the source provides it
datasetcut[user_id][task]["gy"]
datasetcut[user_id][task]["gz"]
reps[user_id][task]                  # a single number
```

Signal units and sampling rates are those of the source dataset and are listed per entry under `Source signal`. Rates are configured in `FS_MAP`, which always holds the **accelerometer** rate, since that is what the counting methods read. Where a dataset samples its gyroscope at a different rate, the rate is recorded in `FS_GYRO_MAP` in `datasets_config.py` and in `FS_GYRO_OVERRIDE` in `main.py`, and the gyroscope channels of an entry are correspondingly longer than its accelerometer channels; SmartLift is the only such dataset here, at 12.5 Hz against 25 Hz. Anything absent from those maps samples both sensors at the same rate. This format is the same for every dataset and is not repeated below.

One dataset does not fit the accelerometer layout. VIDIMU's sensors record orientation only, so its files carry `roll`, `pitch` and `yaw` in degrees in place of `ax`, `ay` and `az`. Rather than mislabel angles as acceleration, the consumers resolve whichever triplet a payload provides:

```
AXIS_TRIPLETS = (("ax", "ay", "az"), ("roll", "pitch", "yaw"))

def resolve_axes(payload):
    for names in AXIS_TRIPLETS:
        if all(n in payload for n in names):
            return payload[names[0]], payload[names[1]], payload[names[2]]
    return None
```

`resolve_axes` is defined in `main.py`, `github Repo/main.py`, `paperReadyMethods/agentic/cache_builder.py` and both copies of `ODRA_creation.py`, and returns `None` when neither triplet is present so that an unusable entry is skipped rather than crashing. Accelerometer datasets are unaffected: `ax`, `ay`, `az` is tried first and always wins where it exists.

## How to read the entries

Datasets are ordered by the date each was released or donated in the form used here, which is not always the date of its paper. Every entry uses the same fields in the same order, omitting any that do not apply: `Local dataset name`, `Released`, `Citation`, `Citations/Acknowledgements`, `Dataset link`, `Paper link`, `DOI`, `Source signal`, `Summary`, `Changes made`, `Verification`, `Caveats`, `License`.

Each `Summary` table has two rows, the source dataset as published and the ODRA version after all changes. The columns mean:

**Participants** — distinct people. This is the only column that bounds statistical independence.

**Signal streams** — top-level keys in the JSON. A stream is one participant seen through one sensor placement, session or trial, so a participant with a watch on each wrist contributes two streams. Streams are not independent samples: any evaluation that holds out subjects must group all streams belonging to one person, or the two arms of the same participant land on opposite sides of a split.

**Exercises** — distinct movements. Several datasets encode variants of one movement as separate task keys, for example a placement scenario or an execution speed; where they do, the entry says so and this column still counts movements.

**Repetitions** — repetitions actually performed. Recording one set of 10 repetitions with two sensors is 10 repetitions, not 20, so where a dataset stores both sides of the same execution the repetition total is **not** doubled, even though the JSON stores the count once per stream. Where the two sides are separate executions, as in SPAR where each shoulder is exercised in turn, both are counted.

---

## REALDISP Activity Recognition Dataset

Local dataset name:
REALDISP

Released:
Donated July 24, 2014.

Citation:
Banos, O., Toth, M., & Amft, O. (2012). REALDISP Activity Recognition Dataset [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5GP6D

Dataset link:
https://archive.ics.uci.edu/dataset/305/realdisp+activity+recognition+dataset

DOI:
10.24432/C5GP6D

Source signal:
Accelerometer and gyroscope, left and right sensors, 50 Hz.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 17 | 17 | 33 | 23,480 |
| ODRA version | 17 | 102 | 27 | 21,860 |

Changes made:
Six duration-based activities were dropped because they carry no repetition count: `Walking`, `Jogging`, `Running`, `Rowing`, `Elliptic bike` and `Cycling`, each specified as one minute. The 27 retained activities are L4-L30, listed in the manual as 20 repetitions each; `Lateral bend` and `Lateral bend with arm up` are given as 10 left plus 10 right and so remain 20.

Left and right sensors were kept as separate streams rather than merged, giving identifiers such as `Subject 1 left`. Repetition-count entries holding several values for one subject and task, such as `[10, 10]`, were split into trial-level streams such as `Subject 1 left trial1`, so that every stream and task pair holds one segment and one number.

Recordings with all three accelerometer channels identically zero were removed: the self-placement tasks of `Subject 6` and `Subject 13`, and the mutual-placement tasks with four sensors displaced for `Subject 15`, on both sides in each case.

Verification:
The 162 task keys in the JSON are the 27 retained exercises crossed with the six sensor-placement scenarios that REALDISP defines: ideal, self, and mutual with four, five, six or seven sensors displaced. The repetition total stored across both sides is 43,720, which is the 21,860 performed repetitions counted once per stream.

Caveats:
Repetition counts are the manual's protocol figures, not per-repetition annotations. Bidirectional activities such as `Jump front and back`, `Jump sideways` and `Arms frontal crossing` can show two prominent signal events per documented repetition on some axes; no source redefines them, so the manual's counts were kept rather than doubled.

License:
Creative Commons Attribution 4.0 International (CC BY 4.0).

---

## MHEALTH Dataset

Local dataset name:
MHealth

Released:
Donated December 6, 2014.

Citation:
Banos, O., Garcia, R., & Saez, A. (2014). MHEALTH [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5TW22

Citations/Acknowledgements:
The authors require both of the following to be cited, and ask that the dataset be called the `MHEALTH dataset` and that use be notified to oresti.bl@gmail.com:

Banos, O., Garcia, R., Holgado, J. A., Damas, M., Pomares, H., Rojas, I., Saez, A., Villalonga, C. "mHealthDroid: a novel framework for agile development of mobile health applications." IWAAL 2014, Belfast, December 2-5, 2014.

Banos, O., Villalonga, C., Garcia, R., Saez, A., Damas, M., Holgado, J. A., Lee, S., Pomares, H., Rojas, I. "Design, implementation and validation of a novel open framework for agile development of mobile health applications." BioMedical Engineering OnLine, vol. 14, no. S2:S6, pp. 1-20, 2015.

Dataset link:
https://archive.ics.uci.edu/dataset/319/mhealth+dataset

DOI:
10.24432/C5TW22

Source signal:
Right lower arm sensor, 50 Hz. Raw columns 15-17 map to `ax`, `ay`, `az` and columns 18-20 to `gx`, `gy`, `gz`.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 10 | 10 | 12 | 800 in the repetition-based activities |
| ODRA version | 10 | 10 | 4 | 800 |

Changes made:
Eight duration-based activities were dropped for having no repetition count, leaving L6 `Waist bends forward`, L7 `Frontal elevation of arms`, L8 `Knees bending` and L12 `Jump front and back`, each documented as 20 repetitions. Chest, ECG, left-ankle, magnetometer and null-label channels were dropped. No subject or retained label was removed.

Verification:
All 40 retained subject and task pairs are present with no key mismatches, and no non-finite, all-zero, constant or length-mismatched entries. Segment lengths vary from 1,024 to 3,430 samples and were left unpadded.

Caveats:
Repetition counts are the README's protocol figures, not per-repetition annotations.

License:
Creative Commons Attribution 4.0 International (CC BY 4.0).

---

## BodyWeight Exercises Dataset

Local dataset name:
BodyWeight

Released:
Repository release 1.0; associated paper published 2017.

Citation:
Ebert, A., Beck, M. T., Mattausch, A., Belzner, L., & Linnhoff-Popien, C. (2017). "Qualitative assessment of recurrent human motion." 25th European Signal Processing Conference (EUSIPCO). doi: 10.23919/EUSIPCO.2017.8081218

Dataset link:
https://github.com/andrebert/body-weight-exercises

Source signal:
Segmented `TL` and `TR` sensors, documented as left and right arm, 40 Hz. The lower-limb `BL` and `BR` sensors were not used.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 26 | 26 | 8 | 11,087 |
| ODRA version | 23 | 138 | 6 | 7,473 |

Changes made:
`Push-Up` and `Russian Twist` were dropped because the repository provides them raw only, with no segmentation, leaving the six segmented exercises. Each workout set became its own stream, for example `Subject 1 left trial1`. Subjects 5, 9 and 23 are excluded because the archive holds no segmented data for them.

Verification:
Each adapted axis exactly matches the first row of the corresponding segmented repetition files concatenated over the set; the second row of each source file is a timestamp row and was correctly omitted. No non-finite, empty or all-zero recordings. The repetition total stored across both arms is 14,946, which is the 7,473 performed repetitions counted once per stream.

Caveats:
The README names participant 19 as unsegmented, but the archive does contain segmented data for subject 19; subject 23 is the unsegmented one. The README and paper state 7,352 segmented repetitions while the archive holds 7,473 segmented `acc-x` files for the six retained exercises, and the count of files present was used. Subject 11 has no segmented `Crunches`; subject 10 has no segmented `Mountain climbers` trial 3; subject 25 has segmented `Mountain climbers` data but no `INFO` files for those sets. Accelerometer and gyroscope stream lengths differ within a trial because the sensors run at different rates; the three accelerometer axes read by the pipeline are internally length-matched.

License:
No licence file is present. The README states: "The dataset is free to use for anyone, so if you use it please cite it :)"

---

## MyoGym Dataset

Local dataset name:
MyoGym

Released:
2017, with the HASCA workshop paper at UbiComp.

Citation:
Koskimäki, H., Siirtola, P., & Röning, J. (2017). MyoGym: introducing an open gym data set for activity recognition collected using myo armband. Proceedings of the 2017 ACM International Joint Conference on Pervasive and Ubiquitous Computing and Proceedings of the 2017 ACM International Symposium on Wearable Computers, 537-546. https://doi.org/10.1145/3123024.3124400

Dataset link:
https://github.com/lok63/HAR-for-fitness-data

DOI:
10.1145/3123024.3124400

Source signal:
A Myo armband on the **right forearm**, positioned with the IMU on top of the forearm and the eight EMG electrodes distributed around it, recording at 50 Hz. Ten participants each performed 30 gym exercises, one set of ten repetitions per exercise. The download also carries `data/gym_data/gym_data1.mat`, a separate wrist-and-chest accelerometer collection from a different study, which is not part of MyoGym and is not used.

Downloaded dataset contents:
`data/MyoGym/MyoGym.mat`, whose `raw_data` is a 2,017,041 by 17 matrix: columns 1, 10 and 14 are timestamps in milliseconds, columns 2 to 9 the eight EMG channels, columns 11 to 13 acceleration and columns 15 to 17 angular velocity. `raw_data_labels` carries the exercise in column 1, numbered 1 to 30 with 99 for NULL, and the participant in column 2, numbered 1 to 10. The file also ships pre-computed feature matrices, `features_acc`, `features_gyro` and `piirteet_emg`, which are not used here; the adaptation is built from `raw_data`.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 10 | 10 | 30 | 3,000 |
| ODRA version | 10 | 10 | 30 | 3,000 |

No participant, exercise or entry was removed. All 30 exercises are cyclic resistance movements of the instrumented arm, none is degenerate in amplitude, and the 10 participants each contributed all 30, giving a complete 10 by 30 grid with no gaps.

Changes made:
Columns 11 to 13 become `ax`, `ay`, `az` and columns 15 to 17 become `gx`, `gy`, `gz`, at the source rate of 50 Hz. The eight EMG channels are not exported, since the format here carries six inertial channels only; the EMG remains available in the source for anyone who wants it. The timestamp columns are not exported either, for the reason given under Caveats.

Rows labelled 99 are the rest between sets, 77.1 percent of the file, and are dropped. Each participant-and-exercise pair then becomes one entry, so streams are the 10 participants, `Subject 1` to `Subject 10`, with no side or trial suffix: the armband is always on the right forearm and the protocol is a single set per exercise.

Two pairs are interrupted by a labelled rest and occupy two runs of rows rather than one, `Subject 3` performing `Hammer Curl`, 2.7 seconds then 27.9, and `Subject 5` performing `Pushups`, 18.8 seconds then 28.3. The runs of a pair are concatenated, because the label of ten repetitions covers the whole set and keeping only one run would drop repetitions the label still counts. Both entries therefore contain one splice, at 2.7 and 18.8 seconds respectively.

Exercises are numbered in the source; the readable names used here are the ones given in the dataset's own read-me table, `Seated Cable Rows` for 1 through `Lying Rear Delt Raise` for 30.

Verification:
Every one of the 300 participant-and-exercise pairs was compared channel by channel against `raw_data`: the maximum absolute difference is exactly 0 across all six channels. The non-NULL row count of the source, 462,239, equals the total sample count of the adaptation. No entry is empty, non-finite or constant, and within every entry the six channels are equal length. The acceleration is gravity-bearing, mean magnitude 1.03.

The repetition label of ten was checked against the signal rather than assumed, which matters because the source read-me marks three exercises as one-arm, `One-Arm Dumbbell Row`, `Tricep Dumbbell Kickback` and `Concentration Curl`, and three as alternating, `Dumbbell Alternate Bicep Curl`, `Hammer Curl` and `Front Dumbbell Raise`. Either could have meant that the right forearm sees only half the labelled repetitions. Counting dominant autocorrelation cycles per set gives a median of 10.0 for the 24 two-arm exercises, 9.8 for the three one-arm and 10.1 for the three alternating, so the one-arm exercises were performed with the instrumented arm and the alternating ones are ten repetitions per arm. The label of ten is correct for all 30.

Caveats:
The timestamp columns are unusable. They begin at zero, are not monotonic, and wrap between plus and minus 2,147,483,648, that is a signed 32-bit overflow, so no sampling interval can be recovered from them. Timing rests entirely on the stated 50 Hz, which `main.py` uses; every duration and cadence quoted here follows from that figure rather than from the file.

Four exercises are weakly periodic even though they are cyclic by definition, measured as the height of the dominant autocorrelation peak: `Bench Dip` at 0.17, `Leverage Chest Press` at 0.19, `Pushups` at 0.21 and `Seated Cable Rows` at 0.27, against 0.4 to 0.7 for the rest. On the first two the dominant period is also wrong, implying 4.2 and 14.2 cycles where the true count is ten. They are retained, because periodicity is close to what several counting methods measure and excluding on it would favour those methods; expect them to be the hard cases rather than treating them as bad data.

Repetition labels are the protocol figure of ten per set, not per-set annotations, so a set in which a participant performed one repetition more or fewer is not visible in the label. Cadence spans 1.27 to 7.39 seconds per repetition, median 2.94, and per participant the medians run 2.20 to 3.71, so no participant stands out.

License:
No licence accompanies either the Mendeley-hosted original or the GitHub repository used here. The dataset's read-me asks only that the paper above be cited. With no explicit grant of redistribution rights, the adapted MyoGym files are not redistributed as part of ODRA; the dataset is used for analysis and the source is cited.

---

## SPAR Shoulder Physiotherapy Activity Recognition Dataset

Local dataset name:
SPAR

Released:
Associated paper published July 2018; repository checked September 7, 2026.

Citation:
Burns, D. M., Leung, N., Hardisty, M., Whyne, C. M., Henry, P., & McLachlin, S. (2018). "Shoulder physiotherapy exercise recognition: machine learning the inertial signals from a smartwatch." Physiological Measurement, 39(7), 075007. doi: 10.1088/1361-6579/aacfd9

Citations/Acknowledgements:
The repository carries an explicit citation request for the manuscript above; its BibTeX key is `burns_shoulder_2018`. Dataset contact: David Burns, d.burns@utoronto.ca.

Dataset link:
https://github.com/dmbee/SPAR-dataset

DOI:
10.1088/1361-6579/aacfd9

Source signal:
Apple Watch 2 and 3 on the exercising arm, 50 Hz. Accelerometer in G, gyroscope in radians per second.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 20 | 40 | 7 | 5,600 |
| ODRA version | 20 | 40 | 7 | 5,600 |

Changes made:
Format conversion only; nothing was removed. The raw gyroscope channels `wx`, `wy`, `wz` were renamed to `gx`, `gy`, `gz` without unit conversion, so they remain in radians per second. Left and right recordings were kept as separate streams, `L_Subject <n>` and `R_Subject <n>`. Activity 6 was renamed from the README's `Bent over row with 3 lb dumbell` to `Bent-over row with 3 lb dumbbell`; the other six names are unchanged.

Repetitions are not halved here even though there are two streams per participant, because each side is a separate execution: every participant performed 20 repetitions with the left shoulder and 20 with the right.

Verification:
All 280 source CSV files correspond one-to-one with the 280 entries, none missing and none extra. Every entry was compared channel by channel against its source file across all six channels; the maximum absolute difference over all 1,680 comparisons is 0. That match also confirms two mappings the filenames leave implicit, since a wrong mapping would not reproduce the values: `L_Subject <n>` and `R_Subject <n>` come from the `_L` and `_R` files of subject `<n>`, and the task names map to activities `E0` through `E6` in README order. The binary `SPAR.npy` independently holds the same 280 records with `X_labels` `ax, ay, az, wx, wy, wz` and `y_labels` `PEN, ABD, FEL, IR, ER, TRAP, ROW`.

Both sides carry active signal. `SPAR_left_right_activity_report.csv` compares the two sides' accelerometer and gyroscope energy for all 140 participant and exercise pairs: the ratio of quieter to more active side has a minimum of 0.538 and a median of 0.893, so no recording has an inert arm.

Caveats:
Repetition counts are the README's protocol figure of 20 per side, not per-repetition annotations. The 40 streams are 40 shoulders from 20 people, so `L_Subject 5` and `R_Subject 5` must be grouped for participant-independent evaluation. Gyroscope units are radians per second, unlike datasets here that publish degrees per second.

The repository also contains an undocumented folder `lbp_csv` holding 62,165 CSV files under a `p/s/e/r` hierarchy, with separate accelerometer, gyroscope and magnetometer files, epoch and elapsed-time columns, and 2021 timestamps. It is a different study and sensor from the 2018 shoulder collection, is not described in the README, and was not used.

License:
GNU General Public License v3.0 (GPL-3.0), a copyleft licence under which redistributing the data or any derived file carries obligations on the distributor.

The SPAR dataset was included in the analysis but was not incorporated into ODRA or publicly redistributed as part of the cohort, in order to preserve the terms and provenance of its original GPL-3.0 licensing. The underlying measurements were not collected by the authors of this study. To reproduce this portion of the analysis, obtain the original dataset from the link above and apply the preprocessing described here.

---

## RecoFit / Exercise Recognition from Wearable Sensors Dataset

Local dataset name:
recofit

Released:
Released through Microsoft Research Open Data and now hosted on GitHub; the released `.mat` files are dated October 2018. The repository was archived read-only in June 2026 and was checked September 7, 2026.

Citation:
D. Morris, T. S. Saponas, A. Guillory, and I. Kelner, "RecoFit: using a wearable sensor to find, recognize, and count repetitive exercises," CHI '14, ACM, April 2014, pp. 3225-3234. doi: 10.1145/2556288.2557116

Citations/Acknowledgements:
The repository asks for the paper above, or alternatively the credit `Data Source: Microsoft Exercise Recognition from Wearable Sensors dataset`. Dataset contact: ssaponas@microsoft.com.

Dataset link:
https://github.com/microsoft/Exercise-Recognition-from-Wearable-Sensors

Paper link:
https://www.microsoft.com/en-us/research/project/workout/

DOI:
10.1145/2556288.2557116

Source signal:
Armband on the right forearm containing a SparkFun Razor IMU, 50 Hz. Accelerometer in g, gyroscope in degrees per second. The per-sample timestamp column of the source matrices was dropped.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 94 | 94 | 73 | 28,807 |
| ODRA version | 94 | 94 | 35 | 20,654 |

Participant count:
The repository README and `readme.html` both claim "over 200 participants". This is contradicted by the released files: `subject_data` has exactly 94 rows in both `.mat` files. The paper reconciles the numbers: 94 participants provided 126 sessions of training data, and a separate 20 participants were recruited for the evaluation study, which is what its abstract totals as 114 participants over 146 sessions. Only the 94-participant training corpus was released. No release corresponds to the 30-participant pilot the paper also describes, and no source supports the figure of 200.

Changes made:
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

Verification:
The release ships `exercise_data.50.0000_singleonly.mat`, 1,562,300,284 bytes, SHA256 `70eea039362555daccb00065e3775ce37fff421f18d533c60933a9d859f33f8a`, and `exercise_data.50.0000_multionly.mat`, 1,571,881,721 bytes, SHA256 `d14a8fa3a6ddb6740ff09f7aa4a3039d3ee5524513a8d4b65ac66e00d14ab509`, both matching the repository's Git LFS pointers. GitHub's "Download ZIP" button does not resolve Git LFS and yields 135-byte pointer stubs instead of data. Both files are MATLAB v5. `subject_data` is 94 by 75 in the single-activity file and 94 by 1 in the multi-activity file, and the stored `Fs` is 50.

The 73 labels in the export map one-to-one onto the 75 columns of `exerciseConstants.activities`, the only two unmatched columns being the placeholders `<Initial Activity>` and `Invalid`. No real label was dropped at export time. The released label list includes non-exercise annotation labels as first-class columns, so their presence does not indicate which of the two source files was used.

After cleaning, both files share identical keys, every entry has six equal-length channels, and there are no empty, non-finite, all-zero or constant recordings. Every retained entry has at least 5 repetitions. Segment lengths run 813 to 8,612 samples, and cadence has a median of 2.35 seconds per repetition with 97.5 percent of entries between 1 and 6.

Caveats:
Each participant and task pair holds one segment and one number, so where the release holds several recordings of one exercise for one participant, the boundaries between them are not preserved. Some entries have counts consistent with concatenated bouts, for example `Subject_11` with 60 `Pushups` in 44.2 seconds and 60 `WalkingLunge`, and `Subject_57` with 62 `Crunch`, against a typical 15 to 30 per bout; 21 of the 948 entries have a cadence faster than one second per repetition. Repetition counts come from column 5 of the source `activityStartMatrix` annotations, so they are annotated counts for the labelled interval rather than per-repetition timestamps. Dropping the timestamp column means any timing jitter or gaps in the release are not visible here.

License:
Community Data License Agreement - Permissive - Version 2.0 (CDLA-Permissive-2.0), reproduced in the appendix.

---

## CrossFit Exercise Recognition and Repetition Counting Dataset

Local dataset name:
crossfit

Released:
Distributed by the authors through Google Drive; associated paper published February 2019.

Citation:
Soro, A.; Brunner, G.; Tanner, S.; Wattenhofer, R. Recognition and Repetition Counting for Complex Physical Exercises with Deep Learning. Sensors 2019, 19, 714. https://doi.org/10.3390/s19030714

Dataset link:
https://drive.google.com/drive/folders/16nTxPOIrvc_9mST9FaizMYjh2fhdrt_X

Paper link:
https://www.mdpi.com/1424-8220/19/3/714

DOI:
10.3390/s19030714

Source signal:
Wrist smartwatch, rows 0 to 5 of the source `(18, N)` arrays. The watch sensors sample irregularly and the published signals were interpolated and resampled at 100 Hz.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 54 | 453 | 10 plus a Null class | 5,470 |
| ODRA version | 54 | 446 | 10 | 5,461 |

Changes made:
The `Null` class was removed, deleting 7 entries and 9 nominal repetitions. `Null` marks non-exercise periods rather than a countable exercise; its seven recordings run 36 to 131 seconds and carry only 1 or 2 nominal repetitions. The removal is corroborated by the paper: afterwards the files hold exactly 5,461 repetitions, the total the paper reports.

The remaining 12 of the 18 source rows were not exported; by magnitude they are the ankle watch and additional derived streams, consistent with using wrist sensing only. Nothing else was dropped, renamed or altered.

Verification:
The 453 source recordings correspond one-to-one with the 453 pre-cleaning entries. Every entry was compared channel by channel against its source array; the maximum absolute difference over all 2,718 comparisons is 0. Repetition counts match exactly: for every recording the stored count equals the number of per-repetition files for that recording, with zero mismatches across all 453 recordings and 5,470 repetition files. Rows 6 to 8 hold non-finite values in one recording, but the six exported rows are finite in all 453.

After cleaning, both files share identical keys, every entry has six equal-length channels, and there are no empty, non-finite or all-zero recordings. Segment lengths run 296 to 6,034 samples and cadence spans 1.35 to 5.00 seconds per repetition with a median of 2.83.

Caveats:
The `Subject_<n>` identifiers are recordings, not participants: they run from 133 to 764 with gaps, 453 distinct values, while the paper reports 54 participants. No participant mapping is published, so participant-independent evaluation is not possible on this dataset and any per-user aggregation is per-recording. The free-workout SQLite databases for five participants were not adapted, having no per-repetition segmentation.

License:
No licence file accompanies the data. The paper is published by MDPI under CC BY 4.0 and the dataset is shared by the authors without a separate statement, so use follows the paper's CC BY 4.0 terms with the citation above.

---

## MM-Fit Dataset

Local dataset name:
mmfit

Released:
Distributed by the authors at https://mmfit.github.io, with the RGB video component deposited separately on Zenodo; associated paper published December 2020.

Citation:
D. Strömbäck, S. Huang, and V. Radu, "MM-Fit: Multimodal Deep Learning for Automatic Exercise Logging across Sensing Devices," Proc. ACM Interact. Mob. Wearable Ubiquitous Technol. (IMWUT), vol. 4, no. 4, article 168, December 2020. doi: 10.1145/3432701

Citations/Acknowledgements:
The authors request the citation in the form published on the project page: [IMWUT'20] MM-Fit: Multimodal Deep Learning for Automatic Exercise Logging Across Sensing Devices. David Strömbäck, Sangxia Huang, Valentin Radu. In ACM Interactive, Mobile, Wearable and Ubiquitous Technologies (IMWUT): Volume 4, Issue 4, December 2020. BibTeX at http://vradu.uk/publications/imwut20.bib.

Dataset link:
https://mmfit.github.io

Paper link:
http://vradu.uk/publications/UbiComp2020.pdf

DOI:
10.1145/3432701

Source signal:
Two Mobvoi TicWatch Pro smartwatches, one per wrist, nominally 100 Hz. The earbud, both smartphones, heart rate, and 2D and 3D pose streams were not used.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 10 | 21 sessions | 10 | 6,160 |
| ODRA version | 10 | 42 | 9 | 5,238 |

Changes made:
`lunges` was removed, deleting one entry per session per wrist and 624 performed repetitions. No participant or session was lost.

`bicep_curls` counts are half the summed source labels in every session, for example 15 against 30, with odd totals rounded up so 31 becomes 16. This is correct, not an error: the paper specifies "bicep curls (alternating arms)", so a watch on one wrist sees one movement cycle per two annotated repetitions. This accounts for 298 of the difference between the source total and the ODRA total; after removing `lunges` the performed count would be 5,536, and the alternating-arms correction brings the counted-at-the-wrist total to 5,238. The remaining nine exercises match their summed source labels exactly.

Verification:
Each entry was reconstructed from the source arrays by selecting rows whose frame number falls inside each labelled start-to-end window inclusively, concatenating windows of the same exercise in file order, and taking columns 3 to 5 of the accelerometer and gyroscope arrays. Comparing that reconstruction against all 408 pre-cleaning entries and all six channels gives a maximum absolute difference of 0, so the extraction rule is confirmed rather than assumed. The source label files independently reproduce the paper's totals of 616 sets and 6,160 repetitions.

The alternating-arms halving was checked against the signals: band-pass filtered autocorrelation of the wrist accelerometer magnitude gives a dominant cycle period near 3.2 seconds for `w00L`, `w00R`, `w01L` and `w14L` bicep curls, implying about 15 observed cycles against a stored 15 and a source label of 30, while the same estimator reproduces the unmodified labels for the other exercises.

Measured rates sit slightly above nominal: the left watch runs at 103.2 Hz in 20 of 21 sessions and 99.9 Hz in `w07`, the right watch between 103.7 and 104.2 Hz. Sampling is not uniform within a session, timestamps being whole milliseconds with bursty delivery, so in `w00` the mean interval is 9.69 ms with individual intervals from about 3 to 78 ms and no gap over one second. The pipeline uses the nominal 100 Hz, within about 4 percent of delivered.

Caveats:
The 42 streams are 21 sessions from 10 people seen from two wrists. Two participants contributed six sessions each and one contributed two, so a large share of the data comes from few individuals. The paper's own session splits are the safe basis for partitioning: train (1, 2, 3, 4, 6, 7, 8, 16, 17, 18), validation (14, 15, 19), seen-subject test (9, 10, 11) and cross-subject test (0, 5, 12, 13, 20), the last being the only split that holds out participants entirely.

In 18 of 21 sessions the `bicep_curls` label total is even and the halving is exact for both wrists. In `w05`, `w08` and `w17` the total is 31, so the true split between arms must be 16 and 15; both wrists are assigned 16, leaving one wrist in each of those sessions over by a single repetition. Which arm started cannot be determined from the labels, so this is documented rather than guessed.

Unlike the other datasets here, the six channels of an entry are not all the same length: the three accelerometer channels always agree with each other and the three gyroscope channels always agree with each other, but the two differ by one or two samples in 126 of the 366 entries. This follows from the extraction rule, since the streams are logged independently and a frame window can capture one extra sample of one of them. Code reading only `ax`, `ay` and `az` is unaffected; code stacking all six must trim to the shorter length.

Repetition counts are per-set annotations summed over the sets of an exercise within a session. The gaps between sets are excluded, since only labelled windows are retained, so set boundaries are not preserved.

License:
The dataset site states no licence for the inertial sensor data. The Zenodo deposit holding the RGB video component, record 7672767, is CC BY 4.0; that covers the files in that deposit and does not extend automatically to the sensor data, whose licence status is unstated. The authors publish the dataset openly for research and ask only that the paper be cited, so it is used here on that basis with the citation above. Anyone redistributing the sensor data, as opposed to using and citing it, should confirm the position with the authors first.

---

## U-Limb UZH Dataset

Local dataset name:
`uLimb-UZH-C` for the unimpaired group and `uLimb-UZH-alpha` for the post-stroke group. They are two subsets of one dataset and share every processing decision below.

Released:
Harvard Dataverse version 4.0, 2020; associated paper published June 2021.

Citation:
Averta, G., Barontini, F., Catrambone, V., Haddadin, S., Handjaras, G., Held, J. P. O., Hu, T., Jakubowitz, E., Kanzler, C. M., Kühn, J., Lambercy, O., Leo, A., Obermeier, A., Ricciardi, E., Schwarz, A., Valenza, G., Bicchi, A., Bianchi, M. U-Limb: A multi-modal, multi-center database on arm motion control in healthy and post-stroke conditions. GigaScience, Volume 10, Issue 6, June 2021, giab043. https://doi.org/10.1093/gigascience/giab043

Citations/Acknowledgements:
The data deposit should also be cited: Averta G, Barontini F, Catrambone V, et al. U-Limb. Harvard Dataverse. 2020. https://doi.org/10.7910/DVN/FU3QZ9

Dataset link:
https://dataverse.harvard.edu/citation?persistentId=doi:10.7910/DVN/FU3QZ9

Paper link:
https://academic.oup.com/gigascience/article/10/6/giab043/6304920

DOI:
10.1093/gigascience/giab043 (paper), 10.7910/DVN/FU3QZ9 (data)

Source signal:
Xsens MVN full-body motion capture at 60 Hz, distributed as one `.mvnx` XML file per trial, named by participant, task `T01` to `T30`, limb `L` or `R`, and repetition. Only the `UZH` folder was used, specifically `ULF_in_ADL`, which holds `Healthies` (5 unimpaired participants, Group C) and `Strokes` (20 post-stroke participants, Group α). The adapted `ax`, `ay`, `az` are the `sensorFreeAcceleration` of the **forearm** sensor on the performing side. No gyroscope channels are provided; see below.

Summary:

Group C, unimpaired:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 5 | 10 | 30 | about 900 |
| ODRA version | 5 | 10 | 10 | 302 |

Group α, post-stroke:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 20 | 40 | 30 | about 3,600 |
| ODRA version | 19 | 38 | 10 | 1,139 |

Source repetition totals are nominal: the protocol asks for at least 3 repetitions per participant, task and limb, so participants times 30 tasks times 2 limbs times 3 gives about 900 and about 3,600. Actual trial counts vary from 2 to 7.

Changes made:

*Tasks.* Twenty of the 30 tasks were dropped, keeping `T01` to `T10`. Those ten are the intransitive gestures of the SoftPro protocol, which the participant repeats in place: `ok gesture`, `thumb down`, `exultation`, `hitchhiking`, `block out sun from face`, `greet`, `military salute`, `stop gesture`, `pointing`, `silence gesture`. The dropped `T11` to `T20` are transitive object-manipulation tasks and `T21` to `T30` are tool-mediated tasks; both are single-pass multi-step activities of daily living, for example reaching for a glass, drinking and replacing it, which contain no cyclic movement to count.

*Sensor site.* The forearm sensor is used, `LeftForeArm` or `RightForeArm` according to the limb performing the task. The Xsens suit also carries a hand sensor mounted on the back of the hand, but the distal forearm is where a wrist-worn device sits, which keeps this dataset comparable with the forearm and wrist placements used elsewhere in this collection.

*Accelerometer only.* The source contains no gyroscope. Every per-frame channel in the `.mvnx` files was enumerated and none is a rate sensor: the file provides `orientation`, `position`, `velocity`, `acceleration`, `angularVelocity` and `angularAcceleration` for the 23 model segments, `sensorFreeAcceleration`, `sensorMagneticField` and `sensorOrientation` for the 17 sensors, plus joint angles and centre of mass. `angularVelocity` is sometimes mistaken for a gyroscope but it is not one: it is the angular velocity of a body *segment*, computed by the Xsens biomechanical engine in the global reference frame, and it exists even for segments carrying no sensor at all, such as L5, L3, T12, Neck and the toes. A gyroscope measures angular rate in its own frame and is a direct measurement. Because the two are not the same signal, no angular channel is exported: the adapted files carry `ax`, `ay` and `az` only. The angular data remain available in the source for anyone who wants them, under their proper name.

*Excluded participant.* One post-stroke participant, `P28`, was excluded. Its trials are not segmented: a single `P28` gesture trial file is about 314 MB against 1 to 3 MB for every other participant, and its folder totals 12.9 GB against 356 to 1,056 MB elsewhere. Reading one confirms it, `P28_T01_L1` holding 40,517 frames, which is 11 minutes at 60 Hz, against 238 frames for the equivalent healthy trial. The files appear to be whole untrimmed sessions rather than per-trial recordings, so no repetition boundary in them can be trusted.

*Missing task.* `P19` has no `T09` files in the source at all. The previous version nevertheless contained a `pointing` entry for both of that participant's limbs, each holding an empty signal with a label of 3 repetitions. Both entries were dropped, taking Group α from 380 to 378 entries.

*Repetition labels corrected.* Each entry concatenates the individual trial recordings of one participant, limb and task, so its repetition label should be the number of trials concatenated. In the previous version that label was fixed at 3 rather than counted, which was wrong wherever the source holds a different number of trials. For example `P12_1 ok gesture` was labelled 3, but the source contains only `P12_T01_L1` and `P12_T01_L3`, the second trial being absent, so the concatenated signal holds two gestures. A counter returning the correct answer of 2 was being scored as an error of one repetition. Every label is now the number of trials actually concatenated, which changed eight Group α entries:

| Stream and task | Old label | Corrected |
|---|---|---|
| `P09 right` silence gesture | 3 | 2 |
| `P12 left` ok gesture | 3 | 2 |
| `P12 left` thumb down | 3 | 2 |
| `P21 left` pointing | 3 | 2 |
| `P24 left` greet | 3 | 2 |
| `P25 right` thumb down | 3 | 2 |
| `P29 right` exultation | 3 | 2 |
| `P21 left` block out sun from face | 3 | 4 |

Together with the two dropped `P19` entries this removes 12 phantom repetitions, taking Group α from 1,151 to 1,139. Group C needed no correction: its 100 labels already equalled its 302 trial files exactly.

*Stream identifiers.* Streams are now named `<participant> <side>`, for example `H01 left` or `P02 right`, replacing the previous `H01_1` and `H01_2` in which the numeric suffix silently encoded the limb. All trials of a participant, limb and task are concatenated into a single stream, so no trial index appears in the identifier; the repetition label carries the trial count instead.

*Source naming quirks handled.* Participant `P08` uses lowercase `l` and `r` in its filenames where every other participant uses uppercase, and `P05_T10_L1e.mvnx` carries a stray trailing letter. Both are matched when collecting trials, so no recording is lost to a filename inconsistency.

Verification:
The rebuild was checked against the source. Spot-checking 30 entries per subset against a freshly parsed reconstruction of the forearm `sensorFreeAcceleration`, concatenated over the trials in numeric order, gives a maximum absolute difference of 0, and no length or repetition-label mismatch. Both files share identical keys, all three channels are equal length within every entry, all values are finite, and no entry is empty. Segment lengths run 404 to 951 samples in Group C and 269 to 1,350 in Group α.

The task-number mapping was confirmed by value rather than assumed: `H01_T01_L1.mvnx` reproduces the `ok gesture` entry exactly, and `T01` is `Ok gesture` in the paper's task table, so the adapted names follow the published `T01` to `T10` order.

Caveats:
The accelerometer is free acceleration in the global frame, not a raw worn accelerometer. `sensorFreeAcceleration` has gravity removed and is expressed in the global reference frame rather than the sensor's own frame. Every other dataset in this collection carries gravity in the sensor frame, which shows up plainly in the mean signal magnitude: about 1 g for RecoFit and SPAR and about 9.99 m/s² for MM-Fit, against 3.7 to 3.9 m/s² here, a value that reflects motion alone. Any method that estimates orientation or gravity by low-pass filtering the accelerometer, or that applies a threshold calibrated on a gravity-bearing signal, will behave differently on these two subsets. Restoring gravity and rotating into the sensor frame using `sensorOrientation` is possible from the source and has not been done.

The repetition labels count concatenated trials, not cycles observed inside one continuous recording, so as with IMU-Exercise-Prediction these are synthetic bouts assembled from separately recorded executions.

The two limbs of a participant are separate streams of the same person and must be grouped for participant-independent evaluation. For Group α the two limbs are the affected and less-affected arm; the adapted files do not record which is which, and `ParticipantCharacteristics.xlsx` in the source gives the impaired limb per participant if that distinction is needed.

The 20 post-stroke participants here are a subset of the 27 who performed the VPIT protocol in the ETHZ folder of U-Limb, and participant IDs are consistent across the two folders.

License:
Creative Commons CC0 1.0 Universal Public Domain Dedication.

---

## Physical Therapy Exercises Dataset

Local dataset name:
PTExercises

Released:
Donated May 7, 2022.

Citation:
Yurtman, A. & Barshan, B. (2014). Physical Therapy Exercises [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5JK60

Citations/Acknowledgements:
A. Yurtman and B. Barshan, "Automated evaluation of physical therapy exercises using multi-template dynamic time warping on wearable sensor signals," Computer Methods and Programs in Biomedicine, 117(2):189-207, November 2014. doi: 10.1016/j.cmpb.2014.07.003

Dataset link:
https://archive.ics.uci.edu/dataset/730/physical+therapy+exercises+dataset

DOI:
10.24432/C5JK60

Source signal:
Sensor unit `u2`, 25 Hz. The raw time index and magnetometer channels were dropped.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 5 | 5 | 8 | 1,200 |
| ODRA version | 5 | 5 | 8 | 1,200 |

Changes made:
No participant, exercise or execution type was removed. The raw `test.txt` sessions were split into the three execution types documented for each exercise, `correct`, `fast` and `low amplitude`, each carrying the documented 10 repetitions, which is why the JSON holds 24 task keys for 8 exercises. Template recordings were not included, the test sessions being the ones used for evaluation.

The data file was corrected from a list-wrapped segment format to the project standard, changing each entry from `[{"ax": ...}]` to `{"ax": ...}` with the numbers unchanged.

Verification:
The adapted values match the corresponding raw `u2/test.txt` files exactly for all 120 entries.

Caveats:
The raw test data contain the same 1,200 human executions recorded simultaneously by five sensor units; counting each unit separately would give 6,000 stream observations. One unit is used, so the figure is 1,200.

License:
Creative Commons Attribution 4.0 International (CC BY 4.0).

---

## VIDIMU Dataset

Local dataset name:
VIDIMU

Released:
Zenodo version v2.0.0, 22 September 2023.

Citation:
Martínez-Zarzuela, M., González-Alonso, J., Antón-Rodríguez, M., Díaz-Pernas, F. J., Müller, H., & Simón-Martínez, C. Multimodal video and IMU kinematic dataset on daily life activities using affordable devices. Scientific Data 10, 648 (2023). https://doi.org/10.1038/s41597-023-02554-9

Citations/Acknowledgements:
The data deposit should also be cited: Martínez-Zarzuela, M., et al. (2023). VIDIMU [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.8210563

Dataset link:
https://zenodo.org/records/15075076

Paper link:
https://www.nature.com/articles/s41597-023-02554-9

DOI:
10.1038/s41597-023-02554-9 (paper), 10.5281/zenodo.8210563 (data)

Source signal:
Five inertial units recording **quaternion orientation only**, wirelessly at 50 Hz in a right-handed ENU frame. There is no accelerometer and no gyroscope anywhere in the release. Placement follows the activity: lower-limb activities use pelvis, both thighs and both shanks; upper-limb activities use back, both upper arms and both forearms, exposed in the `.sto` files as `torso_imu, humerus_r_imu, radius_r_imu, humerus_l_imu, radius_l_imu`. The adaptation uses the forearm unit, `radius_r_imu` or `radius_l_imu`, the placement closest to a wrist-worn device.

Only `videoandimus` is used. `videoandimusync` is subsampled to 30 Hz for video alignment, and `videonly` holds 37 further subjects with no inertial data.

Downloaded dataset contents:
54 subjects recorded on video, of whom 16 (`S40`–`S57`) also wore the inertial units. Each performed 13 activities, exactly one trial per subject and activity, so the source recording is uniquely determined by subject and activity code even though the retained trial number varies between `T01`, `T02`, `T03` and `T05`. Repetitions are the protocol figures from Table 1 of the paper.

| ID | Activity | Region | Reps | Used |
|---|---|---|---|---|
| A01 | walk forward | lower | 3 | no |
| A02 | walk backward | lower | 3 | no |
| A03 | walk along a line | lower | 3 | no |
| A04 | sit to stand | lower | 5 | no |
| A05 | move a bottle side to side, right hand | upper | 5 | yes |
| A06 | move a bottle side to side, left hand | upper | 5 | yes |
| A07 | drink from a bottle, right hand | upper | 5 | yes |
| A08 | drink from a bottle, left hand | upper | 5 | yes |
| A09 | assemble and disassemble a LEGO tower | upper, bimanual | 1 | no |
| A10 | throw a ball up and catch it | upper, bimanual | 10 | yes |
| A11 | reach up a bottle from a high position, right hand | upper | 5 | yes |
| A12 | reach up a bottle from a high position, left hand | upper | 5 | yes |
| A13 | tear a paper, make a ball and throw it | upper, bimanual | not read | no |

The `A11`/`A12` and `A13` rows wrap in the published table and did not extract cleanly; the 5 shown follows the other unimanual bottle activities.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset, inertial subset | 16 | 16 | 13 | about 880 |
| ODRA version | 16 | 32 | 7 | 640 |

The source figure is the protocol total for the 16 subjects who wore the sensors, 55 repetitions each over activities `A01` to `A12`, with `A13` not read. Counting all 54 video subjects instead would give about 3,000, but only 16 have inertial data. The ODRA figure counts repetitions performed: the files store 800 labels, of which the bimanual `A10` accounts for 320 because its 160 throws appear in both arm streams; counted once, as everywhere in this document, the total is 640.

Changes made:

*Activities.* Seven kept: `A05`–`A08` and `A10`–`A12`. The four lower-limb activities are dropped because the sensors sit on the legs for them, leaving no upper-limb signal. `A09` and `A13` are dropped as one-off composite manipulations with no countable cyclic structure.

*Signal.* The quaternion of the performing arm's forearm unit, converted to Euler angles in degrees, ZYX convention, rounded to six decimals. For a quaternion `(w, x, y, z)`:

```
roll  = degrees(atan2(2(wx + yz), 1 - 2(x² + y²)))
pitch = degrees(asin(clip(2(wy - zx), -1, 1)))
yaw   = degrees(atan2(2(wz + xy), 1 - 2(y² + z²)))
```

Euler angles were chosen over the OpenSim joint angles in the `ik_*.mot` files because the quaternion is what the sensor recorded, whereas the joint angles are the output of an inverse-kinematics model fit.

*Channel names.* Stored as `roll`, `pitch`, `yaw`, not `ax`, `ay`, `az`, because the source contains no acceleration to put in those fields. The consumers were changed to match the data rather than the reverse: they call the shared `resolve_axes` helper described in "How to read the entries". Note that `merge_VIDIMU_data.py` in the project root is superseded and must not be run; it wrote these angles under accelerometer names.

*Only the performing arm is kept.* Every recording contains both forearm sensors, so each unimanual activity could be exported twice, once from the arm doing the work and once from the idle arm. Only the performing arm is kept: `radius_r_imu` for `A05`, `A07` and `A11`, `radius_l_imu` for `A06`, `A08` and `A12`. Exporting the idle arm as well would double the entry count to 224 and attach repetition labels to a forearm that never performed the movement. The bimanual `A10` is the exception and is emitted for both arms, since both perform it.

This gives 8 entries per subject, 3 right-arm plus 3 left-arm activities and the throw seen from each arm, so 128 entries across the 16 subjects.

*Stream identifiers.* `<subject> <side>`, for example `S40 right`, keeping the original subject codes. No trial index is needed because only one trial per subject and activity exists.

Verification:
25 randomly chosen entries were re-derived from their `.sto` files and the Euler conversion recomputed; the maximum absolute difference is 5e-07, which is the rounding. Both files share identical keys, all three channels are equal length within every entry, every value is finite, and each of the 32 streams holds exactly four tasks. Segment lengths run 687 to 2,180 samples, 14 to 44 seconds at 50 Hz, giving 1.8 to 8.7 seconds per repetition with a median of 4.5.

Caveats:
This is a kinematic-angle dataset, not an inertial one in the sense used by the other entries, so its numbers are not directly comparable with the accelerometer datasets and a method tuned on acceleration will behave differently on an angle signal.

Euler angles wrap at plus or minus 180 degrees, and a wrap is a step of about 360 degrees that a peak detector can read as a repetition. Any method applied to `yaw` in particular should unwrap first or work on a wrap-free derivative. That is the cost of staying close to the recorded quaternion rather than using a model-fitted joint angle.

Repetition labels are protocol figures, not per-repetition annotations. The two arms of a subject are separate streams of the same person and must be grouped for participant-independent evaluation, and both carry the same bimanual `A10` recording seen from the two forearms.

License:
Creative Commons Attribution 4.0 International (CC BY 4.0).

---

## SmartLift Barbell Exercise Dataset

Local dataset name:
SmartLift

Released: 2023. The repository gives no release version; GitHub reported the last commit as three years before the September 2026 download.

Citation:
The recordings are not original to the SmartLift repository. Its README states that the project is "inspired by Dave Ebbelaar and his classmates at Vrije Universiteit Amsterdam", and the raw folder is the MetaMotion dataset from Ebbelaar's mini master project, which in turn follows the processing pipeline of the book below. Cite the data source and the method source alongside the repository actually used:

Ebbelaar, D. Tracking Barbell Exercises. Mini Master Project, Vrije Universiteit Amsterdam. https://github.com/daveebbelaar/tracking-barbell-exercises

Hoogendoorn, M. & Funk, B. Machine Learning for the Quantified Self: On the Art of Learning from Sensory Data. Springer, 2017.

Vlahos, E. SmartLift Analysis Project. https://github.com/EfthimiosVlahos/SmartLift-Analysis-Project

Dataset link:
https://github.com/EfthimiosVlahos/SmartLift-Analysis-Project

Source signal:
An MbientLab MetaMotion wristband. The accelerometer records at 12.5 Hz and the gyroscope at 25 Hz, each written to its own CSV per set in `data/raw/MetaMotion`. Five participants, `A` to `E`, performed five barbell exercises at two intensities, heavy at 5 repetitions and medium at 10, plus non-exercise `rest` recordings.

Downloaded dataset contents:
187 raw CSV files, of which 23 are duplicate exports differing only by a firmware-version suffix in the filename, `1.4.41` against `1.4.4`. The repository also ships its processed pipeline output in `data/interim/01_data_processed.pkl`, which merges the two sensors onto a common 200 ms grid, that is 5 Hz, and labels every row with participant, exercise, intensity and set number. That file contains 91 sets, of which 85 are exercise sets and the remainder are `rest`.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 5 | 78 recordings | 10 | 560 |
| ODRA version | 5 | 19 | 10 | 560 |

The repository's own processed output, `data/interim/01_data_processed.pkl`, reports 91 sets of which 85 are exercise sets, but that count is inflated. Seven of those sets are the same recording entered twice with the date shifted by one day: in `C-row-heavy`, sets 85 and 19 both run 14:05:37.400 to 14:05:46 with 44 rows, on 14 and 15 January, and sets 37 and 48 likewise; `C-row-medium`, `E-row-heavy` and `E-row-medium` repeat the pattern. The raw exports hold 78 exercise recordings, and that is what is used here.

Exercises are counted as the five movements crossed with the two intensities, since the intensity determines the repetition count. Repetitions are the protocol figures, 5 per heavy set and 10 per medium set, giving 48 heavy and 37 medium sets.

Changes made:

*Rest excluded.* The six `rest` sets, recorded sitting and standing, are not exported, leaving the 85 exercise sets.

*Native sampling rates kept.* The adaptation does not use the repository's 5 Hz merged pickle. It keeps the accelerometer at its native 12.5 Hz, which preserves two and a half times more temporal detail for repetition counting; set durations run 8.3 to 34.7 seconds and cadence 1.39 to 4.16 seconds per repetition, median 2.69.

*Naming and trial-level streams.* Participants become `Subject A` to `Subject E`, and the six-character source labels become readable task names combining movement and intensity, for example `Bench press - heavy (5 repetitions)`. A participant performs several sets of the same exercise, so each set becomes its own stream, `Subject A trial1` to `Subject A trial6`, following the convention used for REALDISP and BodyWeight. Every stream and task pair then holds one signal and one scalar repetition count. The five participants yield 21 streams: 6, 3, 4, 3 and 5 for `A` to `E`, the count being the largest number of sets that participant performed of any one exercise.

Verification:
The 78 entries correspond one-to-one with the 78 distinct exercise recordings in `data/raw/MetaMotion`, counted after collapsing the re-exports that differ only by a firmware suffix in the filename, `1.4.41` against `1.4.4`. Set counts per participant, exercise and intensity agree with the repository's processed output in every group except the four row-exercise groups affected by the date-shifted duplication described above. No set is empty, and no channel is constant or non-finite.

Caveats:
The accelerometer and gyroscope are stored at their own native rates in the same entry, so `gx`, `gy` and `gz` are about twice as long as `ax`, `ay` and `az` in all 85 entries, 12.5 Hz against 25 Hz. This is deliberate: resampling the gyroscope down to the accelerometer's rate would discard half of it, and the counting methods read the accelerometer only. The two sensors are therefore not sample-aligned and cannot be stacked without resampling one of them. The rates are registered in `FS_GYRO_MAP` and `FS_GYRO_OVERRIDE` as described in "File format".

Nothing needs removing for signal quality. All 78 entries carry a plausible cadence, none is empty, and no participant or exercise stands out as unusable.

Participant `E` should be treated with care. Twenty-five of the raw files carrying `A-` or `D-` labels have an `E-` twin with the same exercise, intensity, device and timestamp, and all twenty-five hold numerically identical accelerometer samples. Whether `E` is a fifth participant or a relabelled copy of `A` and `D` cannot be settled from the release, so the files are kept as the source presents them; an analysis that treats participants as independent should be aware that `E` may not be.

Repetition labels are the protocol figures implied by the intensity rather than per-set annotations, so a set in which the participant performed one repetition more or fewer is not visible in the label.

License:
No licence file accompanies the repository. The recordings originate from Dave Ebbelaar's project rather than from the SmartLift repository, so attribution belongs to that work and to the book whose pipeline it follows; both are listed under Citation above. With no explicit grant of redistribution rights at either level, the adapted SmartLift files are not redistributed as part of ODRA.

## JU-IMU-ROM Dataset

Local dataset name:
`JU-IMU-ROM-ND` for the non-disabled group and `JU-IMU-ROM-Stroke` for the hemiparetic stroke group. They are two subsets of one dataset and share every processing decision below.

Released:
Distributed by the authors through GitHub, with the ROM and ADL task archives on Google Drive; associated paper published 27 December 2023.

Citation:
Oh, Y.; Choi, S.-A.; Shin, Y.; Jeong, Y.; Lim, J.; Kim, S. Investigating Activity Recognition for Hemiparetic Stroke Patients Using Wearable Sensors: A Deep Learning Approach with Data Augmentation. Sensors 2024, 24, 210. https://doi.org/10.3390/s24010210

Dataset link:
https://github.com/youngminoh7/JU-IMU

DOI:
10.3390/s24010210

Source signal:
Five inertial units, each providing accelerometer, gyroscope and magnetometer, at a mean sampling rate of 80 Hz, giving 45 channels per file. The paper states the placements exactly: sensor 1 on the right wrist, sensor 2 on the left wrist, sensor 3 on the trunk, sensor 4 on the right upper arm and sensor 5 on the left upper arm.

The adaptation keeps the accelerometer and gyroscope of the **wrist of the limb being tested**, mapped to `ax, ay, az, gx, gy, gz`. The magnetometer, the trunk sensor and both upper-arm sensors are dropped.

Downloaded dataset contents:
The ROM archive holds 574 CSV files named `ROM_<participantID>_<movementID>.csv`, one file per participant and movement, each containing one segment in which that movement is repeated five times. It covers 27 non-disabled participants (`ND4` to `ND33`, with gaps) and 14 stroke participants (`Stroke2` to `Stroke16`, with gaps), each performing all 14 ROM movements: `ElbFlex`, `FrontSupPro`, `FrontWrstExt`, `FrontWrstFlex`, `PickCup`, `Scaption90`, `ShAbd90`, `ShExt`, `ShFlex90`, `ShHorAdd`, `ShRot`, `SupPro`, `WrstExt`, `WrstFlex`.

The repository README describes a study cohort of 29 non-disabled and 15 stroke participants. The ROM release contains 27 and 14 respectively, so two non-disabled and one stroke participant contributed no ROM data. That gap is in the published archive, not in the cleaning: every participant, movement and file present in the download is used.

Summary:

Non-disabled group:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 27 | 27 | 14 | 1,890 |
| ODRA version | 27 | 27 | 14 | 1,890 |

Stroke group:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 14 | 14 | 14 | 980 |
| ODRA version | 14 | 14 | 14 | 980 |

Nothing was removed from either subset. Repetition counts are the protocol figure: the paper states that participants performed each movement five times, so every entry carries 5, giving 27 x 14 x 5 and 14 x 14 x 5. Measured against the study cohort of 29 and 15 the protocol totals would be 2,030 and 1,050, but those participants have no ROM files to use.

Changes made:

*ROM task rather than ADL.* The same release also provides an ADL archive of 56 movements. ROM is used here because its movements are the ones that produce a countable cyclic wrist signal: simple single-joint motions at the shoulder, elbow and wrist, such as elbow flexion, scaption and wrist extension. It is worth being precise about why, because the obvious reason is not the correct one. Both tasks were repeated five times per movement, so ADL is not less repetitive in that sense. The differences that matter are that an ADL movement such as combing hair or opening a door is a compound sequence of unlike sub-movements rather than one repeated cycle, and that ROM comprises only unimanual movements while ADL also contains bimanual asymmetric and bimanual symmetric ones, in which the instrumented wrist may be playing a supporting rather than a leading role.

*Limb selection.* ROM is performed with the affected limb for stroke participants and the dominant limb for non-disabled participants, so the wrist to read differs by participant. The `side` column of `ROM_participants.csv` in the repository gives it: all 27 non-disabled participants are `R`, and of the 14 stroke participants nine are `R` (`Stroke2`, `3`, `4`, `5`, `9`, `12`, `13`, `14`, `16`) and five are `L` (`Stroke6`, `7`, `8`, `10`, `15`). The adaptation follows this, reading sensor 1 for the `R` participants and sensor 2 for the `L` participants.

*Channels.* Accelerometer and gyroscope of that wrist only. The magnetometer is dropped, as elsewhere in this collection, and so are the trunk and upper-arm units.

Verification:
Every one of the 574 files was compared against its JSON entry, channel by channel. The 378 non-disabled and 196 stroke entries correspond one-to-one with the archive, with no file missing and none extra, and every signal length equals its source file's row count. The maximum absolute difference across all 3,444 channel comparisons is 7.1e-15, which is float64 round-trip noise.

The limb selection was confirmed rather than assumed. For each entry the JSON was matched against all five sensors in its source file, and the sensor that reproduces it was recorded. Every non-disabled participant resolves to sensor 1 and every stroke participant resolves to sensor 1 or sensor 2, and the resulting per-participant assignment matches the `side` column of the published participant list exactly, for all 41 participants.

No data-quality problems were found: no all-zero channel, no constant channel, no non-finite value, no length mismatch between channels of an entry, and no participant-movement pair present in one file but absent from the other. Segment lengths run 240 to 2,814 samples for the non-disabled group and 427 to 3,715 for the stroke group. At 80 Hz this gives a cadence of 0.60 to 7.03 seconds per repetition for the non-disabled group, median 2.24, and 1.07 to 9.29 for the stroke group, median 2.40. The stroke group being slower throughout is the clinically expected direction.

Caveats:
Fifteen non-disabled entries have a cadence faster than one second per repetition, all of them wrist flexion, extension or supination-pronation movements for which that speed is plausible; the fastest is `ND19` at 0.60 seconds per repetition. Nothing about them looks defective, but they sit near the resolution limit of a period-based counter at 80 Hz.

Repetition labels are the protocol figure of five, not per-repetition annotations, so a participant who performed four or six repetitions in a given segment would not be visible in the label.

The 80 Hz rate is described by the paper as a mean; the files carry no timestamp column, so the adaptation treats sampling as uniform at 80 Hz and any jitter in the original acquisition is not visible.

Only one segment exists per participant and movement, so there is no trial index and no concatenation.

License:
Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0), canonical URL https://creativecommons.org/licenses/by-nc-nd/4.0/. The licence allows the material to be copied and redistributed in any medium or format, under three conditions: attribution, with a link to the licence and an indication of whether changes were made; non-commercial use only, a commercial use being one primarily intended for commercial advantage or monetary compensation; and no derivatives, meaning that if the material is remixed, transformed or built upon, the modified material may not be distributed. The deed notes that merely changing the format does not by itself create a derivative. This is the most restrictive licence of any dataset in this collection.

The JU-IMU dataset was included in the analysis but was not incorporated into ODRA or publicly redistributed as part of the cohort, in order to preserve the terms and provenance of its original CC BY-NC-ND 4.0 licensing. The underlying measurements were not collected by the authors of this study. To reproduce this portion of the analysis, obtain the ROM archive from the repository above and apply the preprocessing described here.

---

## uLift Anaerobic Workout Dataset

Local dataset name:
uLift

Released:
Published on GitHub alongside the paper; associated paper published 6 February 2024.

Citation:
Lim, J.; Oh, Y.; Choi, Y. uLift: Adaptive Workout Tracker Using a Single Wrist-Worn Accelerometer. IEEE Access, vol. 12, pp. 21710-21722, 2024. doi: 10.1109/ACCESS.2024.3363437

Citations/Acknowledgements:
The dataset carries no licence file, so it is used on the authors' stated terms: the repository asks that the paper above be cited when the dataset is used in research. The data were collected and released by Jongkuk Lim, Youngmin Oh and Younggeun Choi, and none of the recordings were made by the authors of the present study.

Dataset link:
https://github.com/JeiKeiLim/uLift-dataset

DOI:
10.1109/ACCESS.2024.3363437

Source signal:
A single wrist-worn 3-axis accelerometer, a custom device built on a BNO055 IMU with BLE transmission. The paper states that because of the wireless link "the sampling rate varied and averaged around 60 Hz". There is no gyroscope.

Downloaded dataset contents:
35 participants, 158 sessions, one folder per participant. Each workout segment is a pair of files, `Subject<N>_<date>_<time>_segment<NN>_<class>.csv` and the matching `.info`. The CSV columns are sample index, timestamp in milliseconds, `ax`, `ay`, `az`; the second line of the `.info` file is `segment_index,CLASS_NAME,repetitions`. Rest segments carry `_rest` in place of a class number, and each session also has a `_whole.csv` of the uninterrupted recording. The 15 classes are numbered 00 to 14 in the repository README.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 35 | 158 sessions | 15 | 23,738 |
| ODRA version | 35 | 159 | 15 | 23,738 |

No participant, exercise or repetition was removed.

Changes made:

*Structure.* One stream per session, `Subject<N>_<session index>`; one task per workout class, named as in the repository README; the repetition label is the third field of the segment's `.info` file. Rest segments and whole-session recordings are not exported.

*Duplicate timestamps removed.* The CSVs repeat millisecond timestamps because BLE delivers samples in bursts, so a 3,088-row segment can hold only 2,006 distinct stamps. The adaptation keeps the last row of each repeated timestamp. This is the only transformation applied to the values, and it brings the effective rate to about 60 Hz, the average the paper reports.

*False starts excluded.* The archive holds 2,394 segments and 23,777 repetitions, but 39 are one-repetition segments immediately preceding a full set of the same class in the same session, for example `PUSH_PRESS` as segment 7 with 1 repetition and segment 8 with 10. Excluding these aborted starts gives 2,355 segments and 23,738 repetitions, exactly the repository README's totals.

Verification:
Applying the deduplication rule to the source CSVs reproduces all 2,355 adapted entries exactly, with none unmatched and no two entries sharing a signal. Both files share identical keys, the three channels are equal length within every entry, and no entry is empty or non-finite.

Caveats:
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

`PUSH_UP` moves the wrist very little because it is planted on the floor, but that is the exercise rather than the dataset: CrossFit's push-ups have a still lower amplitude and are counted correctly 86 percent of the time. `BURPEE` is a compound squat, plank, push-up and jump sequence, so one repetition contains unlike sub-movements rather than one cycle. Both are retained; removing them while other datasets here keep them would bias the benchmark.

`JUMPING_JACK` is the real outlier: near-perfect elsewhere, 27 percent here, with a median period ratio of 0.53, so the dominant wrist cycle is about half the annotated repetition period and a period-based counter will tend to report roughly double the label. Since the exercise behaves normally in the other datasets the cause is specific to this one, most likely the annotation convention. It is retained unchanged, but results on it carry that bias, and the convention is worth confirming with the authors.

Repetition labels are per-segment annotations ranging from 6 to 20, not a fixed protocol figure.

Streams are session-level analysis units rather than pointers to specific published sessions: two sessions with a genuinely repeated class spill their surplus copy into a single-task stream, `Subject147_05` and `Subject602_07`, and two back-to-back partial sessions of `Subject890` are merged into one. The stream count is therefore 159 against 158 published sessions.

License:
No licence file accompanies the dataset. The repository states only that the paper should be cited when the dataset is used in research, so the position is use with attribution and no explicit grant of redistribution rights. The adapted uLift files are therefore not redistributed as part of ODRA; reproducing this portion of the analysis means obtaining the archive from the repository above and applying the steps described here.

---

## IMU-Exercise-Prediction Dataset

Local dataset name:
IMU-Exercise-Prediction

Released:
Associated paper published 2024; repository documentation states it is under active cleaning and update, checked September 7, 2026.

Citation:
Phan V, Song K, Silva RS, Silbernagel KG, Baxter JR, Halilaj E. Seven Things to Know About Exercise Classification With Inertial Sensing Wearables. IEEE J Biomed Health Inform. 2024 Jun;28(6):3411-3421. doi: 10.1109/JBHI.2024.3368042

Dataset link:
https://simtk.org/projects/imu-exercise

Paper link:
https://github.com/CMU-MBL/IMU_Exercise_Prediction

Source signal:
`LeftWrist` and `RightWrist` IMUs, 100 Hz. Time, orientation, magnetometer, non-wrist IMU columns and joint-angle files were dropped.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 19 | 19 | 37 | 3,212 |
| ODRA version | 19 | 46 | 37 | 3,212 |

Changes made:
Nothing was removed. Subject identifiers were renamed from `SUB01` style to `Subject 1` style with the arm side carried in the stream identifier. The two participant and exercise pairs holding several sessions, `SUB01/FwHop` and `SUB05/RunDec`, were split into trial-level streams so every entry holds one segment and one number.

Verification:
Each adapted axis exactly matches the corresponding raw wrist accelerometer and gyroscope columns concatenated over the repetition files in that participant, exercise and session. No participant, exercise or non-empty wrist repetition file was removed, and no empty, non-finite, all-zero, constant or length-mismatched entries were found. The repetition total stored across both wrists is 6,424, which is the 3,212 performed repetitions counted once per stream. Eight participant and exercise pairs are absent at source: `SUB08/FwJumpFast`, `SUB09/SpainSq`, `SUB10/DropJumpDL`, `SUB10/Pose`, `SUB10/StepDnH`, `SUB12/LatJumpFast`, `SUB13/StepDnL` and `SUB14/StepDnH`.

Caveats:
This is primarily a classification dataset in which each source file is already one segmented repetition, so the counting version builds synthetic bouts by concatenating them: the labels are counts of source repetition files rather than observed counts from one continuous recording. `Pose`, `Run`, `Walk`, `RunCut` and `RunDec` are not conventional stationary cyclic repetitions and should be interpreted cautiously.

License:
MIT. Copyright (c) 2023 University of Pennsylvania, University of Delaware, Carnegie Mellon University. Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

---

## DWC Dataset

Local dataset name:
Split into `DWC-Fitness`, `DWC-Rehab` and `DWC-ADL`. The three are subsets of one dataset and share every processing decision below. A combined `DWC` pair is also kept.

Released:
Version `DWC_v1`, distributed through Google Drive from the project repository; associated paper published 2024.

Citation:
Huang, Y., Nguyen, D. D., Nguyen, L., Pham, C., & Hoai, M. (2024). Count What You Want: Exemplar Identification and Few-Shot Counting of Human Actions in the Wild. Proceedings of the AAAI Conference on Artificial Intelligence, 38(9), 10057-10065. https://doi.org/10.1609/aaai.v38i9.28869

Dataset link:
https://github.com/cvlab-stonybrook/ExRAC

DOI:
10.1609/aaai.v38i9.28869

Source signal:
Wrist-worn accelerometer and gyroscope at 100 Hz. The download holds `real_data`, one folder per subject plus a set of metadata and split files, and `syn_data`, a synthetic `action_plus` set that is not used here.

Downloaded dataset contents:
`metadata_v1.json` describes 1,502 recordings from 37 subjects across 50 action categories, totalling 49,258 repetitions and 28.8 hours. Actions are identified by number in the source; the readable names used here were assigned during adaptation.

Changes made to all three subsets:
Both files were rebuilt directly from `real_data/<subject>/<path_index>/sensor.csv`, whose columns `acc_x`, `acc_y`, `acc_z` become `ax`, `ay`, `az` and `gryo_x`, `gryo_y`, `gryo_z` become `gx`, `gy`, `gz`, at the source rate of 100 Hz. The source holds 1,502 recordings but only 1,379 distinct subject-and-action pairs; 31 pairs were recorded more than once, up to ten times. Each pair becomes one entry, concatenating its recordings in ascending `path_index` order, with the repetition label the sum of their `count` fields from `metadata_v1.json`. The synthetic `syn_data` set is not used.

Actions are numbered rather than named in the source, so the readable task names were assigned during adaptation. They are written in lower case in both the data and the repetition file of every subset, so the two are always key-identical. The 50 actions are then divided by domain into the three subsets below, a strict partition that shares no action and covers all 50.

Actions were kept or removed on a definitional criterion applied to this dataset. An action is kept when one repetition is a discrete, cyclic movement of the instrumented limb, and removed when (i) it is a single or compound act rather than a cycle, (ii) it is a continuous manipulation whose repetition boundary is set by the object rather than by the movement, or (iii) the wrist is not the primary moving segment. The criterion is applied from the definition of each action, not from its recorded signal, so that the exclusions do not favour any counting method.

Summary:

DWC-Fitness:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source subset | 37 | 37 | 13 | 9,384 |
| ODRA version | 37 | 37 | 11 | 8,671 |

Two of the thirteen exercises were removed, costing 33 entries and 713 repetitions. `throwing ball` fails (i): each throw is a discrete act, and the interval between throws is not a movement cycle. `step` fails (iii): the movement is led by the legs while the sensor is on the wrist. No participant was lost. The data and repetition files agree on every entry in this subset.

DWC-Rehab:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source subset | 31 | 31 | 5 | 4,035 |
| ODRA version | 31 | 31 | 5 | 4,035 |

Nothing was removed. All five actions, `hip rotation`, `shoulder abduction`, `shoulder extension`, `shoulder scaption` and `wrist rotation`, are discrete cyclic limb movements. Only 31 of the 37 participants performed rehabilitation actions, which is a property of the source rather than a cleaning decision.

DWC-ADL:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source subset | 37 | 37 | 32 | 35,839 |
| ODRA version | 34 | 34 | 26 | 29,506 |

Six of the thirty-two actions were removed, costing 189 entries and 6,333 repetitions. `pick up` and `drinking/eating` fail (i), being a single act and a compound one. `flipping pages`, `pealing`, `slicing` and `grating` fail (ii): a repetition in each is delimited by the page, the peel, the slice or the grated item rather than by a movement cycle. Three participants, `33`, `35` and `37`, drop out because they contributed only `drinking/eating`, `pick up` and `slicing`.

A signal-level check corroborates the selection: by the height of the dominant autocorrelation peak, the two removed fitness actions are the second and third least periodic of thirteen, and three of the six removed ADL actions are the three least periodic of thirty-two. That measure is corroboration only, not the selection rule, since periodicity is close to what several counting methods measure and selecting on it would favour those methods. Retained actions that score low on it, notably `squat` and `stirring`, are kept because they are cyclic by definition.

Verification:
Before the action selection above, the conversion reproduces the source exactly: 1,379 entries equalling the 1,379 distinct subject-and-action pairs in `metadata_v1.json`, and 49,258 repetitions equalling the source total. Every one of the 50 task names maps one-to-one onto a source action category when matched by its signature of entry count and repetition total, so the naming is a verified bijection rather than an assumed one. The three-way split sums exactly, 318 + 140 + 921 = 1,379 entries and 9,384 + 4,035 + 35,839 = 49,258 repetitions.


Repetition labels are per-recording annotations summed over the recordings of a pair, not protocol figures.

License:
No licence file accompanies the dataset or the repository, and no terms of use are stated in either. The authors distribute the archive openly from the project page and ask that the AAAI paper be cited. With no explicit grant of redistribution rights, the adapted DWC files are not redistributed as part of ODRA; reproducing this portion of the analysis means obtaining `DWC_v1` from the link above and applying the steps described here. Questions about terms should go to the contact address given in the repository, yifehuang@cs.stonybrook.edu.

---

## HGAG-DATA Hand Gesture Accelerometer and Gyroscope Dataset

Local dataset name:
HGAG

Released:
Version 3, published 24 March 2025 on Mendeley Data.

Citation:
Abbas, K., Rashid, M., & Fortuna, L. (2025). Hand Gesture Accelerometer and Gyroscope Dataset (HGAG-DATA). Mendeley Data, V3. https://doi.org/10.17632/mkhn7kxjvy.3

Dataset link:
https://data.mendeley.com/datasets/mkhn7kxjvy/3

DOI:
10.17632/mkhn7kxjvy.3

Source signal:
An MPU-92/65 tri-axial accelerometer and gyroscope worn as a watch, read by an ESP32 and transmitted over Wi-Fi to a second ESP32 on a laptop. The authors state a 200 Hz sampling rate, and they state that the released signals are not raw: every channel has been passed through a 4th-order Butterworth band-pass with a 30 to 90 Hz passband, which they describe as isolating muscle activity. Both statements are visible in the data and are treated as facts about this dataset, not as processing choices that can be undone. See Caveats.

Downloaded dataset contents:
Two mirrored copies of the same recordings: `HGAG-DATA1` arranged gesture then subject, and `HGAG-DATA2` arranged by subject with the eleven gestures stacked. `HGAG-DATA1` is used here. Each gesture-and-subject folder holds six CSVs, `accel_x`, `accel_y`, `accel_z`, `gyro_x`, `gyro_y`, `gyro_z`, each a matrix of 50 rows by 250 columns: one row per gesture instance, 250 samples being a 1.25 second window at 200 Hz. Alongside the signals the download carries a consent form, a questionnaire and its results, and a document of gesture photographs. 43 participants times 11 gestures gives 473 gesture-and-subject pairs.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 43 | 473 matrices | 11 | 23,648 |
| ODRA version | 43 | 43 | 11 | 23,648 |

The protocol is 50 instances of every gesture by every participant, which would be 23,650. The source contains 23,648: `Fist Making` for `Subject_23` and for `Subject_24` has 49 rows rather than 50, consistently across all six channels. 23,650 is therefore the nominal figure and 23,648 the released one; nothing was removed to reach it.

Changes made:
Nothing was removed, and no participant or gesture is excluded. The 50 rows of each matrix are concatenated in order into one continuous stream, giving 12,500 samples, or 62.5 seconds, per gesture and participant, and 12,250 for the two 49-row cases. `accel_x`, `accel_y`, `accel_z` become `ax`, `ay`, `az` and `gyro_x`, `gyro_y`, `gyro_z` become `gx`, `gy`, `gz`. Streams are the 43 participants under their source names, `Subject_1` to `Subject_43`, and gestures keep their source names. The repetition label of an entry is its number of source rows, 50 everywhere except the two cases above.

Verification:
All 2,838 channels, 473 entries by six, were compared against the source: the maximum absolute difference is exactly 0, and row-major concatenation is confirmed as the layout, column-major disagreeing by up to 63.9. Every repetition label equals the row count of its source matrix, including both 49s. No folder is missing and no channel length disagrees.

The stated 200 Hz rate is confirmed by the data rather than assumed. Expressing the averaged power spectrum as a fraction of Nyquist makes it independent of the assumed rate; converting at 200 Hz places the passband at 24.8 to 94.4 Hz measured at -10 dB and 33.6 to 76.8 Hz at -6 dB, with the floor below 15 Hz and above 95 Hz. That brackets the authors' stated 30 to 90 Hz band as a 4th-order Butterworth would, and no other candidate rate puts the edges anywhere near it. `main.py` uses 200 Hz for this dataset.

Caveats:
The released signal contains no movement-band content. Averaged across all eleven gestures, 97.3 to 99.0 percent of the power lies in 30 to 90 Hz and only 0.0 to 0.1 percent lies below 5 Hz, which is the band in which hand gestures actually occur. The consequence for counting is direct: the autocorrelation of the acceleration at the one-gesture lag is 0.01 to 0.07, effectively nothing, so a method that peak-picks or autocorrelates the acceleration has no repetition structure to find. The structure survives only in the energy envelope, whose autocorrelation at the same lag is 0.60 to 0.80, because each gesture appears as a burst of 30 to 90 Hz energy 2.5 to 5.3 times the window mean. Any method reading this dataset is therefore counting bursts of high-frequency energy, not limb kinematics.

Repetition rate here is imposed, not measured. Every instance was cut to the same 250-sample window before release, so concatenating them produces a signal that is exactly periodic at 1.25 seconds by construction. A counter only has to recover a period of 250 samples and divide. Counting accuracy on this dataset consequently reflects the authors' segmentation rather than a participant's cadence, and it should be read separately from datasets recorded as continuous bouts rather than pooled with them.

Nothing warrants removal on signal quality. Burst contrast ranges from 1.56 for `Index Thumb Tap` to 2.80 for `Clapping` across gestures, and from 1.73 to 2.43 across participants, with amplitudes between 1.74 and 2.38: no participant and no gesture is an outlier. Exactly one row in 23,648 is constant, in `Wrist Flexion` for `Subject_5`.

The dataset is classified ODRA-ADL, but it fits that class less naturally than the others in it. Its gestures are human-computer interaction commands performed on request, `Coin Flipping`, `Finger Snapping`, `Shooting`, `Thumb Up`, `Index Finger Flick`, rather than household or self-care activities, and `Wrist Extension`, `Horizontal Wrist Extension` and `Wrist Flexion` are range-of-motion movements closer to the rehabilitation datasets. It is grouped with ADL because it is neither training nor therapy and because the movements are small, distal and hand-centred like much of that class, but it is a gesture vocabulary rather than a record of daily living.

License:
CC BY 4.0. The files may be shared, copied and modified provided appropriate credit is given, a link to the licence is provided, and changes are indicated, and provided this is not done in a way that suggests the rights holders endorse the use. Further permission may be needed for any third-party content within the dataset. The licence permits redistribution, so the adapted HGAG files may be shared as part of ODRA with the citation above and a note that the data were reformatted.

## GymRep-IMU Gym Workout Dataset

Local dataset name:
GymRep-IMU

Released:
2025. Published on Kaggle by Shakthi Sairam, who is listed as the sole collaborator and owner; the page states a quarterly update frequency, so the contents may grow. The recordings run from 23 November 2024 to 13 January 2025 across 14 sessions, so the release cannot predate 2025; the dataset is dated by release here, as everywhere in this document, not by the first recording.

Citation:
Sairam, S. Gym Workout IMU Dataset. Kaggle. https://www.kaggle.com/datasets/shakthisairam123/gym-workout-imu-dataset

Dataset link:
https://www.kaggle.com/datasets/shakthisairam123/gym-workout-imu-dataset

Source signal:
A wrist-worn device at 100 Hz, one CSV per set in `Whales1and2_Raw_Labelled`. Each file holds `wristMotion_acceleration`, `wristMotion_rotationRate`, `wristMotion_gravity` and `wristMotion_quaternion` triplets plus `weight`, `set`, `reps`, `activity` and `activityEncoded` columns. Filenames encode session date, exercise abbreviation, weight, set number and repetition count, as in `011224_APULL_W61_S1_R12`.

Downloaded dataset contents:
164 CSV files covering 21 exercises and 1,896 repetitions. Files open with a run of rows in which the motion columns are blank before the sensor starts reporting, from none up to 202 rows, median 16.

The dataset defines a larger exercise vocabulary than it currently realises. The `activityEncoded` column runs from 1 to 39, so the label space is 39 classes, but only 21 codes occur anywhere in the released files; codes 4, 7, 8, 9, 10, 15, 16, 17, 19, 20, 21, 23, 24, 25, 26, 30, 31 and 35 have no recordings. A description quoting 39 exercises is describing that vocabulary, not the contents. The tables below count the 21 exercises that have data, and the quarterly update frequency stated on the page suggests the remaining 18 may be filled in later.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 1, see caveat | 164 sets | 21 | 1,896 |
| ODRA version | 1, see caveat | 26 | 21 | 1,896 |

Changes made:
Nothing was removed. `wristMotion_acceleration` becomes `ax`, `ay`, `az` and `wristMotion_rotationRate` becomes `gx`, `gy`, `gz`, at the source rate of 100 Hz. The gravity and quaternion triplets are not exported. The blank leading rows are dropped, so each of the 164 source files becomes one entry.

*Exercise names.* The source identifies exercises by abbreviation, in both the filename and the `activity` column. Each is expanded to its full name, a one-to-one mapping across all 21, for example `SBLP` to `Straight-bar Lat Pulldown` and `APULL` to `Assisted Pull-up`. Note that the source abbreviation `DWC` here is `Dumbbell Wrist Curl` and is unrelated to the DWC dataset above.

*Stream identifiers.* The source records several sets of each exercise, up to 26 for `Assisted Pull-up`. Each set becomes its own stream, `Subject 1 trial1` to `Subject 1 trial26`, following the convention used for REALDISP and BodyWeight. A stream holds one set of every exercise performed at least that many times, so `Subject 1 trial1` carries all 21 exercises and `Subject 1 trial26` only the one.

Verification:
The 164 source files correspond one-to-one with the 164 entries, and every entry was compared channel by channel against its source file: the maximum absolute difference is exactly 0 on all six channels. Every repetition label equals the `R` field of its source filename, with no mismatches. No entry is empty, non-finite or constant, and within every entry the six channels are equal length.

Caveats:
The participant count is uncertain and is most likely one. The source folder is named `Whales1and2_Raw_Labelled`, which suggests two, but no filename field, column or file identifies a subject, so the recordings cannot be attributed. The adaptation labels everything `Subject 1`. Results from this dataset should be read as coming from a single participant, or at most two who cannot be separated, and the 26 streams are sets rather than people.

Acceleration is gravity-free. `wristMotion_acceleration` is user acceleration with gravity already removed into the separate unit-norm `wristMotion_gravity` triplet, so `ax`, `ay`, `az` here carry a mean magnitude of 0.17 rather than about 1 g as in most datasets in this collection. Adding the gravity triplet back was tested and made the signal less periodic, so the stored gravity-free form is kept.

Sets are long and slow relative to the rest of this collection. Durations run 32.8 to 460.7 seconds, median 67.8, and cadence 2.01 to 37.62 seconds per repetition, median 6.19, against roughly 2 seconds per repetition in the other fitness datasets. A 461-second file for a single set indicates that recordings span setup and rest as well as the working repetitions, since the `activity` column labels every row with the exercise and never marks rest. The practical consequence is that the repetition frequency is around 0.16 Hz, so any band-pass or period search assuming the 0.25 to 3 Hz range typical of the other datasets will miss the repetition period on 152 of the 164 entries.

`Assisted Pull-up` is the most recorded exercise here, 26 of the 164 sets, and it is the one to watch. Its motion amplitude is high, 1.19 times the dataset median and nineteenth of the 21 exercises, but its periodicity is low, a dominant autocorrelation peak of 0.215 against a dataset median of 0.288, fifth-lowest of 21. The two measures disagree, so there is no consistent case for removing it and it is retained; an assisted pull-up is a discrete cyclic arm movement, and the exercises scoring below it on periodicity were each recorded in only two or three sets. Treat it as a hard case rather than as bad data.

Repetition labels are the annotations carried in the filename and the `reps` column, one figure per set.

License:
MIT, as stated on the dataset page. Copyright (c) 2013 Mark Otto and copyright (c) 2017 Andrew Fong. Permission is granted free of charge to any person obtaining a copy to use, copy, modify, merge, publish, distribute, sublicense and sell copies, subject to the copyright notice and this permission notice being included in all copies or substantial portions; the software is provided as is, without warranty of any kind. The MIT licence permits redistribution, so the adapted GymRep-IMU files may be shared as part of ODRA provided the notice travels with them.

## CaRa Dataset

Local dataset name:
Split into `CaRa-Fitness` and `CaRa-ADL`. The two are subsets of one dataset and share every processing decision below.

Released:
2025, with the CaRaCount paper, IEEE TPAMI volume 47 number 6. The recordings themselves are timestamped October and November 2021.

Citation:
Nguyen, D. D., Nguyen, L. T., Huang, Y., Pham, C., & Hoai, M. (2025). Class-Agnostic Repetitive Action Counting Using Wearable Devices. IEEE Transactions on Pattern Analysis and Machine Intelligence, 47(6).

Huang, Y., Nguyen, D. D., Nguyen, L., Pham, C., & Hoai, M. (2024). Count What You Want: Exemplar Identification and Few-Shot Counting of Human Actions in the Wild. Proceedings of the AAAI Conference on Artificial Intelligence.

Dataset link:
https://github.com/bbvisual/CaRaCount

Paper link:
https://ieeexplore.ieee.org/document/10912748

Source signal:
A smartwatch accelerometer and gyroscope. One CSV per recording, laid out as `<split>/<action>/<P n>/<Session k>/<epoch_ms>_<P n>_<action>_<reps>.csv`, with columns timestamp in milliseconds, then `ax`, `ay`, `az`, `gx`, `gy`, `gz`, and no header row. The repetition count is the last field of the filename. Each participant recorded a short Session 1 exemplar and two or more longer Session 2 recordings per action.

Downloaded dataset contents:
50 action categories, 10 participants `P1` to `P10`, 1,696 CSV files and 35,522 repetitions. The actions are pre-divided into a `train` folder of 35 and a `val` folder of 15. That division is a modelling split over action classes, not a quality split, so both are used here. The action name in the filename differs from its folder name for seven actions; the filename form is the more specific and is used as the task id, so `Wrenching` is written `Usingawrench`, `Hammering` is `Usingahammer`, `Grating` is `Gratingcucumber`, `Peeling` is `Peelingcucumber`, `Slicing` is `Slicingcucumber`, `Puttingclothes` is `Puttingclothesinawashingmachine` and `Puttingdishes` is `Puttingdishesintoakitchencabinet`.

Changes made to both subsets:
`ax` to `gz` are taken unchanged from columns 2 to 7; the timestamp column is not exported. Each source file becomes one entry. A participant records the same action several times, so each recording becomes its own stream, `Subject 1 trial1` to `Subject 10 trial6`, ordered by the file's epoch timestamp within a participant-and-action pair, following the convention used for REALDISP and BodyWeight. `trial1` is therefore always the short Session 1 recording. The repetition label is the count in the source filename.

Three files were not used. `train/Swinging` contains a folder named after a person rather than a participant number, holding three recordings and 79 repetitions. It cannot be attributed to any of `P1` to `P10`, and its name is a personal identifier that should not be propagated, so it is excluded and the released 10 participants are unaffected.

The 50 actions are divided by domain into the two subsets, a strict partition covering all 50. `CaRa-Fitness` takes the 11 physical training and sport actions; `CaRa-ADL` takes the other 39. ODRA has no third bucket, so music, kitchen, office, tool-use and locomotion actions all fall to ADL, `Walking` among them, which also keeps it consistent with DWC-ADL.

Actions were then kept or removed on the same definitional criterion used for DWC. An action is kept when one repetition is a discrete, cyclic movement of the instrumented limb, and removed when (i) it is a single or compound act rather than a cycle, (ii) it is a continuous manipulation whose repetition boundary is set by the object rather than by the movement, or (iii) the wrist is not the primary moving segment. The criterion is applied from the definition of each action, not from its recorded signal, so the exclusions do not favour any counting method.

Summary:

CaRa-Fitness:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source subset | 10 | 359 recordings | 11 | 6,336 |
| ODRA version | 10 | 41 | 11 | 6,321 |

No action was removed from this subset: all 11 physical training and sport actions are discrete cyclic movements. One entry was removed because its label implies a physically impossible rate, above 3.3 repetitions per second, which no whole-body movement sustains: `Subject 10 trial4` performing `Squat`, 4.02 seconds labelled 15 repetitions. It reproduces its source file exactly, so this is a source labelling error rather than a conversion fault. No participant was lost; the stream count falls by one only because `Squat` was the sole entry under `Subject 10 trial4`.

CaRa-ADL:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source subset | 10 | 1,334 recordings | 39 | 29,107 |
| ODRA version | 10 | 42 | 24 | 19,460 |

Fifteen of the thirty-nine actions were removed, costing 513 entries and 9,607 repetitions. Under (i), as single or compound acts rather than cycles: `Drinkingwater`, `Pickingup`, `Pouringwater`, `Packing`, `Hanginglaundry`, `Usingchopsticks`, `Puttingclothesinawashingmachine`, `Puttingdishesintoakitchencabinet`. Under (ii), the repetition being delimited by the object rather than by the movement: `Gratingcucumber`, `Peelingcucumber`, `Slicingcucumber`, `Spreading`, `Readingnewspaper`, `Writing`. Under (iii), the wrist not being the primary moving segment: `Typing`, which is a finger action. One further entry was removed for the impossible-rate reason given above, `Subject 1 trial2` performing `Waving`, 5.20 seconds labelled 40 repetitions. No participant was lost, and no other entry in either subset is faster than 0.4 seconds per repetition.

Verification:
Every one of the 1,180 entries produced by the conversion was matched to its source file by action, participant and trial index and compared channel by channel: the maximum absolute difference is exactly 0 across all six channels, and every repetition label equals the count in its source filename. The totals reconcile: 1,693 attributable source files less the 513 removed by the criterion and the 2 removed for impossible cadence leaves 1,178 entries, and 35,443 repetitions less 9,607 and 55 leaves 25,781, which is 6,321 plus 19,460. No entry is empty, non-finite or constant, and within every entry the six channels are equal length.

The action selection is corroborated at signal level without being driven by it. After the removals every retained action has a median cadence between 0.81 and 3.74 seconds per repetition, whereas the four slowest actions in the source, `Hanginglaundry` at 9.24, `Puttingdishesintoakitchencabinet` at 4.71, `Drinkingwater` at 4.47 and `Packing` at 4.05, were all removed by the definitional criterion alone. Cadence was not used to select them; that the two agree is a check on the criterion, not the rule behind it.

Caveats:
The watch samples irregularly. Consecutive timestamps differ by 2 milliseconds at the 5th percentile and 26 at the 95th, and the effective rate per file, its row count over its time span, has a median of 104.1 Hz with 98 percent of files within 5 percent of 100 Hz. `main.py` reads this dataset at 100 Hz, which is the nominal rate; treat derived durations as approximate to within a few percent, and note that the samples are not evenly spaced in time even though they are stored as if they were.


Repetition labels are per-recording annotations carried in the filename, not protocol figures.

License:
The repository states no licence. The authors ask that the two papers above be cited by anyone using the code or data, and provide a contact address for questions. With no explicit grant of redistribution rights, the adapted CaRa files are not redistributed as part of ODRA; the dataset is used for analysis and the source is cited.

---

## RehabSimUCI Dataset

Local dataset name:
RehabSimUCI

Released:
2026, introduced with this work. This is the one dataset in ODRA that is not a harmonisation of somebody else's release; every other entry in this document belongs to the group that collected it.

Citation:
Cite this work.

Source signal:
A Samsung Galaxy Watch4 on the dominant wrist, sampling at approximately 50 Hz through a custom Wear OS application built in Android Studio for Android 13. Twenty healthy young adults, 25.5 ± 2.2 years, 6 female, 1 left-handed, with no neurological deficits, simulated structured upper-limb rehabilitation tasks. The study met UC Irvine's Self-Determined Exemption criteria and all participants gave informed consent.

Downloaded dataset contents:
Sixteen tasks in three blocks, ordered by block randomisation with the tasks randomised within each block. Ten computer-guided FitMi activities delivered through RehabStudio using FitMi pucks, six arm, `A2`, `A4`, `A6`, `A7`, `A9`, `A10`, and four hand, `H1`, `H4`, `H7`, `H10`; plus six exercises commonly prescribed by occupational therapists, `C1` to `C6`. Together they span reaching, forearm pronation and supination, wrist flexion and extension, shoulder abduction and rotation, and functional hand actions.

Each recording opens and closes with the forearm resting on a table for two to three seconds, which gives a stationary baseline at both ends and makes the active segment easy to delimit. Repetition counts were randomised per task and were not shown on the watch. Ground truth for the arm and hand blocks was annotated automatically by RehabStudio; for the clinical exercises it was annotated by the experimenter.

Summary:

| | Participants | Signal streams | Exercises | Repetitions |
|---|---|---|---|---|
| Source dataset | 20 | 20 | 16 | see below |
| ODRA version | 20 | 20 | 12 | 6,310 |

Changes made:

*Hand tasks excluded.* The four hand activities, `H1`, `H4`, `H7` and `H10`, were recorded but are not released. A wrist-worn IMU is barely sensitive to fine finger movement, so those recordings are dominated by noise and no repetition is resolvable in them. `C10` is withheld for the same reason. The release is therefore six `A` activities and six `C`.

*A10 labels rounded to whole cycles.* RehabStudio's counter registers each border of the movement rather than each completed cycle, so its raw `A10` counts are odd multiples of fifteen, which halve to fractions such as 22.5 or 37.5. A repetition of a shoulder rotation is a movement out and back, so the halved figure is the right unit, and the fourteen fractional labels are rounded up to the nearest whole cycle: 7.5 to 8, 22.5 to 23, 37.5 to 38, 52.5 to 53. Rounding was preferred to keeping the border count, because a border is half a repetition and would make `A10` mean something different from every other task in ODRA.

The halved figure is also the one the signal supports. Measuring the dominant movement period in each `A10` recording gives roughly two seconds per cycle, and duration divided by that period matches the halved label: `Subject 22`, 57.0 seconds at 1.88 seconds per cycle, gives 30.3 against a label of 30; `Subject 15`, 49.2 seconds at 2.18, gives 22.6 against 22.5. Where the autocorrelation locks onto the half cycle instead, near one second, it returns twice the label, which is the border count.

Verification:
The two files are key-identical across all 238 entries. No entry is empty, non-finite or constant, the six channels of every entry are equal length, and every repetition label is a positive whole number.

Caveats:
All twenty participants are healthy young adults simulating rehabilitation movements, not patients. Cadence, smoothness and range of motion in a simulated task differ from those of someone with a genuine impairment, so results here should not be read as clinical performance. The dataset is designed to provide clean, densely labelled examples of rehabilitation movement patterns, not to represent a patient population.

Ground truth comes from two different processes: RehabStudio annotated the `A` tasks automatically, while the experimenter annotated `C1` to `C6` by hand. The `A10` rounding described above affects fourteen entries by half a repetition each.

License:
Creative Commons Attribution 4.0 International (CC BY 4.0). This dataset may be shared and adapted with attribution, and it is redistributed as part of ODRA.

---

## Appendix: Community Data License Agreement - Permissive - Version 2.0

Applies to the RecoFit dataset.

This is the Community Data License Agreement - Permissive, Version 2.0 (the "agreement"). Data Provider(s) and Data Recipient(s) agree as follows:

### 1. Provision of the Data

1.1. A Data Recipient may use, modify, and share the Data made available by Data Provider(s) under this agreement if that Data Recipient follows the terms of this agreement.

1.2. This agreement does not impose any restriction on a Data Recipient's use, modification, or sharing of any portions of the Data that are in the public domain or that may be used, modified, or shared under any other legal exception or limitation.

### 2. Conditions for Sharing Data

2.1. A Data Recipient may share Data, with or without modifications, so long as the Data Recipient makes available the text of this agreement with the shared Data.

### 3. No Restrictions on Results

3.1. This agreement does not impose any restriction or obligations with respect to the use, modification, or sharing of Results.

### 4. No Warranty; Limitation of Liability

4.1. All Data Recipients receive the Data subject to the following terms:

THE DATA IS PROVIDED ON AN "AS IS" BASIS, WITHOUT REPRESENTATIONS, WARRANTIES OR CONDITIONS OF ANY KIND, EITHER EXPRESS OR IMPLIED INCLUDING, WITHOUT LIMITATION, ANY WARRANTIES OR CONDITIONS OF TITLE, NON-INFRINGEMENT, MERCHANTABILITY OR FITNESS FOR A PARTICULAR PURPOSE.

NO DATA PROVIDER SHALL HAVE ANY LIABILITY FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING WITHOUT LIMITATION LOST PROFITS), HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE DATA OR RESULTS, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.

### 5. Definitions

5.1. "Data" means the material received by a Data Recipient under this agreement.

5.2. "Data Provider" means any person who is the source of Data provided under this agreement and in reliance on a Data Recipient's agreement to its terms.

5.3. "Data Recipient" means any person who receives Data directly or indirectly from a Data Provider and agrees to the terms of this agreement.

5.4. "Results" means any outcome obtained by computational analysis of Data, including for example machine learning models and models' insights.
