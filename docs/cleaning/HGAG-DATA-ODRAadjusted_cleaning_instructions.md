# HGAG-DATA: how the data were cleaned for ODRA

**In short:** One of the 43 participants was removed, because all 11 recordings are copies of other participants' recordings.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `HGAG-DATA-ODRAadjusted_data.json` (sensor signals) and `HGAG-DATA-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Abbas, K., Rashid, M., & Fortuna, L. (2025). Hand Gesture Accelerometer and Gyroscope Dataset (HGAG-DATA). Mendeley Data, V3. https://doi.org/10.17632/mkhn7kxjvy.3

Where it comes from:

- Original data: <https://data.mendeley.com/datasets/mkhn7kxjvy/3>
- DOI: 10.17632/mkhn7kxjvy.3
- Released: Version 3, published 24 March 2025 on Mendeley Data.

## License

- License: CC BY 4.0
- Conditions: As in the license.
- Shared in ODRA: yes

CC BY 4.0. The files may be shared, copied and modified provided appropriate credit is given, a link to the license is provided, and changes are indicated, and provided this is not done in a way that suggests the rights holders endorse the use. Further permission may be needed for any third-party content within the dataset. The license permits redistribution, so the adapted HGAG files may be shared as part of ODRA with the citation above and a note that the data were reformatted.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 43 | 42 |
| Signal streams | 473 matrices | 42 |
| Exercises | 11 | 11 |
| Repetitions | 23,648 | 23,098 |

The protocol is 50 instances of every gesture by every participant, which would be 23,650. The source contains 23,648: `Fist Making` for `Subject_23` and for `Subject_24` has 49 rows rather than 50, consistently across all six channels. 23,650 is therefore the nominal figure and 23,648 the released one. ODRA leaves out one participant with 550 gestures, which gives 23,098.

## What was removed

### Participants

- **33.** All 11 recordings (550 gestures) are exact copies of recordings of five other participants, so they do not come from another person. The table shows which ones.

| Recordings of Subject 33 | Same samples as |
|---|---|
| Coin Flipping, Index Thumb Tap | Subject 3 |
| Clapping, Shooting | Subject 6 |
| Finger Snapping, Wrist Extension | Subject 9 |
| Fist Making, Wrist Flexion | Subject 12 |
| Horizontal Wrist Extension, Index Finger Flick, Thumb Up | Subject 15 |

## What was changed

- **The 50 gestures of each person and gesture type are joined into one entry.** The source cuts every gesture into its own 1.25 s window.

### Subject names

`Subject_1` in the source is `Subject 1` in ODRA. ODRA keeps the numbers of the source, so a person can be found again in the original download. They run from 1 to 43 without 33, which was removed.

### Task names

The names of the gestures are the ones of the source: Clapping, Coin Flipping, Finger Snapping, Fist Making, Horizontal Wrist Extension, Index Finger Flick, Index Thumb Tap, Shooting, Thumb Up, Wrist Extension, Wrist Flexion.

## Good to know before using it

- **The authors filtered the signal to 30-90 Hz.** The movement itself is gone. Each gesture shows only as a burst of vibration.
- **The rhythm is artificial, exactly one gesture every 1.25 s.** It comes from the cutting, not from the participant.
- **Fist Making has 49 gestures instead of 50 for Subject 23 and Subject 24.** The source released 49.

## Details

### Sensor and signal

An MPU-92/65 tri-axial accelerometer and gyroscope worn as a watch, read by an ESP32 and transmitted over Wi-Fi to a second ESP32 on a laptop. The authors state a 200 Hz sampling rate, and they state that the released signals are not raw: every channel has been passed through a 4th-order Butterworth band-pass with a 30 to 90 Hz passband, which they describe as isolating muscle activity. Both statements are visible in the data and are treated as facts about this dataset, not as processing choices that can be undone.

### What the original download contains

Two mirrored copies of the same recordings: `HGAG-DATA1` arranged gesture then subject, and `HGAG-DATA2` arranged by subject with the eleven gestures stacked. `HGAG-DATA1` is used here. Each gesture-and-subject folder holds six CSVs, `accel_x`, `accel_y`, `accel_z`, `gyro_x`, `gyro_y`, `gyro_z`, each a matrix of 50 rows by 250 columns: one row per gesture instance, 250 samples being a 1.25 second window at 200 Hz. Alongside the signals the download carries a consent form, a questionnaire and its results, and a document of gesture photographs. 43 participants times 11 gestures gives 473 gesture-and-subject pairs.

### How the files were made

The 50 rows of each matrix are concatenated in order into one continuous stream, giving 12,500 samples, or 62.5 seconds, per gesture and participant, and 12,250 for the two 49-row cases. `accel_x`, `accel_y`, `accel_z` become `ax`, `ay`, `az` and `gyro_x`, `gyro_y`, `gyro_z` become `gx`, `gy`, `gz`. The repetition label of an entry is its number of source rows, 50 everywhere except the two cases above.

### How the result was checked

Before Subject 33 was removed, all 2,838 channels, 473 entries by six, were compared against the source: the maximum absolute difference is exactly 0, and row-major concatenation is confirmed as the layout, column-major disagreeing by up to 63.9. Every repetition label equals the row count of its source matrix, including both 49s. No folder is missing and no channel length disagrees.

The stated 200 Hz rate is confirmed by the data rather than assumed. Expressing the averaged power spectrum as a fraction of Nyquist makes it independent of the assumed rate; converting at 200 Hz places the passband at 24.8 to 94.4 Hz measured at -10 dB and 33.6 to 76.8 Hz at -6 dB, with the floor below 15 Hz and above 95 Hz. That brackets the authors' stated 30 to 90 Hz band as a 4th-order Butterworth would, and no other candidate rate puts the edges anywhere near it.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. This is how the copies of Subject 33 were found. The CSV and MAT files of those recordings are also identical, byte by byte, in the original download, so the copies were already there. Nothing else was found.

### Limits of the data

The released signal contains no movement-band content. Averaged across all eleven gestures, 97.3 to 99.0 percent of the power lies in 30 to 90 Hz and only 0.0 to 0.1 percent lies below 5 Hz, which is the band in which hand gestures actually occur. The consequence for counting is direct: the autocorrelation of the acceleration at the one-gesture lag is 0.01 to 0.07, effectively nothing, so a method that peak-picks or autocorrelates the acceleration has no repetition structure to find. The structure survives only in the energy envelope, whose autocorrelation at the same lag is 0.60 to 0.80, because each gesture appears as a burst of 30 to 90 Hz energy 2.5 to 5.3 times the window mean. Any method reading this dataset is therefore counting bursts of high-frequency energy, not limb kinematics.

Repetition rate here is imposed, not measured. Every instance was cut to the same 250-sample window before release, so concatenating them produces a signal that is exactly periodic at 1.25 seconds by construction. A counter only has to recover a period of 250 samples and divide. Counting accuracy on this dataset consequently reflects the authors' segmentation rather than a participant's cadence, and it should be read separately from datasets recorded as continuous bouts rather than pooled with them.

No other recording was removed. Burst contrast ranges from 1.56 for `Index Thumb Tap` to 2.80 for `Clapping` across gestures, and from 1.73 to 2.43 across participants, with amplitudes between 1.74 and 2.38: no participant and no gesture is an outlier. Exactly one row in 23,648 is constant, in `Wrist Flexion` for `Subject_5`.

The dataset is classified ODRA-ADL, but it fits that class less naturally than the others in it. Its gestures are human-computer interaction commands performed on request, `Coin Flipping`, `Finger Snapping`, `Shooting`, `Thumb Up`, `Index Finger Flick`, rather than household or self-care activities, and `Wrist Extension`, `Horizontal Wrist Extension` and `Wrist Flexion` are range-of-motion movements closer to the rehabilitation datasets. It is grouped with ADL because it is neither training nor therapy and because the movements are small, distal and hand-centered like much of that class, but it is a gesture vocabulary rather than a record of daily living.
