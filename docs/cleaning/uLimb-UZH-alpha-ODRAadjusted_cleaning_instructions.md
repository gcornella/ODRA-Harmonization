# uLimb-UZH-α: how the data were cleaned for ODRA

**In short:** 20 of the 30 tasks and one participant were removed, and eight labels were corrected.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

uLimb-UZH-α is one part of the U-Limb, UZH folder release.

Files: `uLimb-UZH-alpha-ODRAadjusted_data.json` (sensor signals) and `uLimb-UZH-alpha-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Averta, G., Barontini, F., Catrambone, V., Haddadin, S., Handjaras, G., Held, J. P. O., Hu, T., Jakubowitz, E., Kanzler, C. M., Kühn, J., Lambercy, O., Leo, A., Obermeier, A., Ricciardi, E., Schwarz, A., Valenza, G., Bicchi, A., Bianchi, M. U-Limb: A multi-modal, multi-center database on arm motion control in healthy and post-stroke conditions. GigaScience, Volume 10, Issue 6, June 2021, giab043. https://doi.org/10.1093/gigascience/giab043

Requests and notes from the authors:

- The data deposit should also be cited: Averta G, Barontini F, Catrambone V, et al. U-Limb. Harvard Dataverse. 2020. https://doi.org/10.7910/DVN/FU3QZ9

Where it comes from:

- Original data: <https://dataverse.harvard.edu/citation?persistentId=doi:10.7910/DVN/FU3QZ9>
- Paper: <https://academic.oup.com/gigascience/article/10/6/giab043/6304920>
- DOI: 10.1093/gigascience/giab043 (paper), 10.7910/DVN/FU3QZ9 (data)
- Released: Harvard Dataverse version 4.0, 2020; associated paper published June 2021.

## License

- License: CC0 1.0
- Conditions: As in the license.
- Shared in ODRA: yes

Creative Commons CC0 1.0 Universal Public Domain Dedication.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 20 | 19 |
| Signal streams | 40 | 38 |
| Exercises | 30 | 10 |
| Repetitions | about 3,600 | 1,139 |

Source repetition totals are nominal: the protocol asks for at least 3 repetitions per participant, task and limb, so participants times 30 tasks times 2 limbs times 3 gives about 900 and about 3,600. Actual trial counts vary from 2 to 7.

## What was removed

### Tasks

- **T11; T12; T13; T14; T15; T16; T17; T18; T19; T20.** Object-manipulation tasks done once through, such as reaching for a glass, drinking and putting it back. They contain no cyclic movement to count.
- **T21; T22; T23; T24; T25; T26; T27; T28; T29; T30.** Tasks done with a tool, also once through and in several steps, with no cyclic movement to count.

### Participants

- **P28.** The files are whole untrimmed sessions, not single trials, so no repetition boundary in them can be trusted.

### Recordings

- **P19 left, pointing; P19 right, pointing.** The source has no files for this task.

### Signals

- **gyroscope.** The source has none. Its angular velocity is computed for body segments by the motion-capture software and is not a sensor signal.

## What was changed

- **The forearm sensor of the limb doing the task is used.** It is the site closest to where a wrist-worn device sits. The suit also has a hand sensor, which is not used.
- **All trials of one participant, limb and task are joined into one entry, and the label is the number of trials joined.** Each source file is one execution, so a countable recording has to be assembled from them.
- **Eight labels are not the 3 trials of the protocol: seven are 2 and one is 4.** The source holds fewer or more trials there. The table is under Details, How the files were made.

### Subject names

The source names people by code. The codes of the stroke group start with `P`. The source numbers have gaps, and P28 was removed. ODRA numbers them from 1, as in every other dataset. `left` and `right` are the limb that did the task (`L` and `R` in the source). Codes such as `P02` in the text below are the ones of the source.

| ID in the source | Name in ODRA |
|---|---|
| `P02` | Subject 1 |
| `P03` | Subject 2 |
| `P04` | Subject 3 |
| `P05` | Subject 4 |
| `P06` | Subject 5 |
| `P08` | Subject 6 |
| `P09` | Subject 7 |
| `P10` | Subject 8 |
| `P12` | Subject 9 |
| `P16` | Subject 10 |
| `P17` | Subject 11 |
| `P19` | Subject 12 |
| `P20` | Subject 13 |
| `P21` | Subject 14 |
| `P22` | Subject 15 |
| `P24` | Subject 16 |
| `P25` | Subject 17 |
| `P29` | Subject 18 |
| `P30` | Subject 19 |

### Task names

The source numbers the tasks. ODRA uses the names in the task table of the paper.

| Code in the source | Name in ODRA |
|---|---|
| `T01` | ok gesture |
| `T02` | thumb down |
| `T03` | exultation |
| `T04` | hitchhiking |
| `T05` | block out sun from face |
| `T06` | greet |
| `T07` | military salute |
| `T08` | stop gesture |
| `T09` | pointing |
| `T10` | silence gesture |

## Good to know before using it

- **Gravity is already removed from the acceleration, which is in the global frame.** The source releases it this way, so gravity-based orientation methods behave differently here.
- **Each entry is several short recordings joined together.** The label counts joined trials, not cycles seen in one continuous recording.

## Details

### Sensor and signal

Xsens MVN full-body motion capture at 60 Hz, distributed as one `.mvnx` XML file per trial, named by participant, task `T01` to `T30`, limb `L` or `R`, and repetition. Only the `UZH` folder was used, specifically `ULF_in_ADL`, which holds `Healthies` (5 unimpaired participants, Group C) and `Strokes` (20 post-stroke participants, Group α). The adapted `ax`, `ay`, `az` are the `sensorFreeAcceleration` of the **forearm** sensor on the performing side. No gyroscope channels are provided; see below.

### How the files were made

*Tasks.* Twenty of the 30 tasks were dropped, keeping `T01` to `T10`. Those ten are the intransitive gestures of the SoftPro protocol, which the participant repeats in place: `ok gesture`, `thumb down`, `exultation`, `hitchhiking`, `block out sun from face`, `greet`, `military salute`, `stop gesture`, `pointing`, `silence gesture`. The dropped `T11` to `T20` are transitive object-manipulation tasks and `T21` to `T30` are tool-mediated tasks; both are single-pass multi-step activities of daily living, for example reaching for a glass, drinking and replacing it, which contain no cyclic movement to count.

*Sensor site.* The forearm sensor is used, `LeftForeArm` or `RightForeArm` according to the limb performing the task. The Xsens suit also carries a hand sensor mounted on the back of the hand, but the distal forearm is where a wrist-worn device sits, which keeps this dataset comparable with the forearm and wrist placements used elsewhere in this collection.

*Accelerometer only.* The source contains no gyroscope. Every per-frame channel in the `.mvnx` files was enumerated and none is a rate sensor: the file provides `orientation`, `position`, `velocity`, `acceleration`, `angularVelocity` and `angularAcceleration` for the 23 model segments, `sensorFreeAcceleration`, `sensorMagneticField` and `sensorOrientation` for the 17 sensors, plus joint angles and center of mass. `angularVelocity` is sometimes mistaken for a gyroscope but it is not one: it is the angular velocity of a body *segment*, computed by the Xsens biomechanical engine in the global reference frame, and it exists even for segments carrying no sensor at all, such as L5, L3, T12, Neck and the toes. A gyroscope measures angular rate in its own frame and is a direct measurement. Because the two are not the same signal, no angular channel is exported: the adapted files carry `ax`, `ay` and `az` only. The angular data remain available in the source for anyone who wants them, under their proper name.

*Excluded participant.* One post-stroke participant, `P28`, was excluded. Its trials are not segmented: a single `P28` gesture trial file is about 314 MB against 1 to 3 MB for every other participant, and its folder totals 12.9 GB against 356 to 1,056 MB elsewhere. Reading one confirms it, `P28_T01_L1` holding 40,517 frames, which is 11 minutes at 60 Hz, against 238 frames for the equivalent healthy trial. The files appear to be whole untrimmed sessions rather than per-trial recordings, so no repetition boundary in them can be trusted.

*Missing task.* `P19` has no `T09` files in the source, so there is no `pointing` entry for either limb of that participant.

*Repetition labels.* The protocol asks for three trials of each task. The label of an entry is the number of trials that the source really holds. For example, `P12` has only `P12_T01_L1` and `P12_T01_L3` for the ok gesture, so that label is 2. Eight entries differ from three:

| Participant and task | Protocol | Trials in the source |
|---|---|---|
| `P09 right` silence gesture | 3 | 2 |
| `P12 left` ok gesture | 3 | 2 |
| `P12 left` thumb down | 3 | 2 |
| `P21 left` pointing | 3 | 2 |
| `P24 left` greet | 3 | 2 |
| `P25 right` thumb down | 3 | 2 |
| `P29 right` exultation | 3 | 2 |
| `P21 left` block out sun from face | 3 | 4 |

*Stream identifiers.* All trials of a participant, limb and task are concatenated into a single stream, so no trial index appears in the identifier; the repetition label carries the trial count instead.

*Source naming quirks handled.* Participant `P08` uses lowercase `l` and `r` in its filenames where every other participant uses uppercase, and `P05_T10_L1e.mvnx` carries a stray trailing letter. Both are matched when collecting trials, so no recording is lost to a filename inconsistency.

### How the result was checked

The rebuild was checked against the source. Spot-checking 30 entries per subset against a freshly parsed reconstruction of the forearm `sensorFreeAcceleration`, concatenated over the trials in numeric order, gives a maximum absolute difference of 0, and no length or repetition-label mismatch. Both files share identical keys, all three channels are equal length within every entry, all values are finite, and no entry is empty. Segment lengths run 404 to 951 samples in Group C and 269 to 1,350 in Group α.

The task-number mapping was confirmed by value rather than assumed: `H01_T01_L1.mvnx` reproduces the `ok gesture` entry exactly, and `T01` is `Ok gesture` in the paper's task table, so the adapted names follow the published `T01` to `T10` order.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. Nothing was found.

### Limits of the data

The accelerometer is free acceleration in the global frame, not a raw worn accelerometer. `sensorFreeAcceleration` has gravity removed and is expressed in the global reference frame rather than the sensor's own frame. Every other dataset in this collection carries gravity in the sensor frame, which shows up plainly in the mean signal magnitude: about 1 g for RecoFit and SPAR and about 9.99 m/s² for MM-Fit, against 3.7 to 3.9 m/s² here, a value that reflects motion alone. Any method that estimates orientation or gravity by low-pass filtering the accelerometer, or that applies a threshold calibrated on a gravity-bearing signal, will behave differently on these two subsets. Restoring gravity and rotating into the sensor frame using `sensorOrientation` is possible from the source and has not been done.

The repetition labels count concatenated trials, not cycles observed inside one continuous recording, so as with IMU-Exercise-Prediction these are synthetic bouts assembled from separately recorded executions.

The two limbs of a participant are separate streams of the same person and must be grouped for participant-independent evaluation. For Group α the two limbs are the affected and less-affected arm; the adapted files do not record which is which, and `ParticipantCharacteristics.xlsx` in the source gives the impaired limb per participant if that distinction is needed.

The 20 post-stroke participants here are a subset of the 27 who performed the VPIT protocol in the ETHZ folder of U-Limb, and participant IDs are consistent across the two folders.
