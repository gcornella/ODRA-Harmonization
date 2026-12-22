# SPAR: how the data were cleaned for ODRA

**In short:** Nothing was removed.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `SPAR-ODRAadjusted_data.json` (sensor signals) and `SPAR-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Burns, D. M., Leung, N., Hardisty, M., Whyne, C. M., Henry, P., & McLachlin, S. (2018). "Shoulder physiotherapy exercise recognition: machine learning the inertial signals from a smartwatch." Physiological Measurement, 39(7), 075007. doi: 10.1088/1361-6579/aacfd9

Requests and notes from the authors:

- The repository carries an explicit citation request for the manuscript above; its BibTeX key is `burns_shoulder_2018`. Dataset contact: David Burns, d.burns@utoronto.ca.

Where it comes from:

- Original data: <https://github.com/dmbee/SPAR-dataset>
- DOI: 10.1088/1361-6579/aacfd9
- Released: Associated paper published July 2018; repository checked September 7, 2026.

## License

- License: GPL-3.0 in the source repository, plus the authors' written permission
- Conditions: For research purposes, with citation of the authors' paper.
- Shared in ODRA: yes

The authors agreed in writing in October 2026 to include the ODRA version and share it with other researchers.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 20 | 20 |
| Signal streams | 40 | 40 |
| Exercises | 7 | 7 |
| Repetitions | 5,600 | 5,600 |

## What was removed

Nothing was removed.

## What was changed

- **Gyroscope channels wx, wy, wz are renamed gx, gy, gz.** ODRA uses one set of channel names. The unit is still radians per second.
- **Left and right shoulders are separate streams and both are counted.** Each shoulder did its own 20 repetitions.

### Subject names

The source numbers its participants 1 to 20 and ends the file name with `_L` or `_R` for the shoulder. ODRA keeps the numbers and writes `Subject 1 left` and `Subject 1 right`.

### Task names

The source numbers the exercises `E0` to `E6` in the file names. ODRA uses the names in its README, with the spelling of dumbbell corrected in the last one.

| Code in the source | Name in ODRA |
|---|---|
| `E0` | Pendulum |
| `E1` | Abduction |
| `E2` | Forward elevation |
| `E3` | Internal rotation with resistance band |
| `E4` | External rotation with resistance band |
| `E5` | Lower trapezius row with resistance band |
| `E6` | Bent-over row with 3 lb dumbbell |

## Good to know before using it

- **The gyroscope is in radians per second.** Most other ODRA datasets use degrees per second.
- **Labels are the protocol figure of 20 per side.** The source gives no per-recording count.

## Details

### Sensor and signal

Apple Watch 2 and 3 on the exercising arm, 50 Hz. Accelerometer in G, gyroscope in radians per second.

### How the files were made

Format conversion only; nothing was removed. The raw gyroscope channels `wx`, `wy`, `wz` were renamed to `gx`, `gy`, `gz` without unit conversion, so they remain in radians per second. Left and right recordings were kept as separate streams. Activity 6 was renamed from the README's `Bent over row with 3 lb dumbell` to `Bent-over row with 3 lb dumbbell`; the other six names are unchanged.

Repetitions are not halved here even though there are two streams per participant, because each side is a separate execution: every participant performed 20 repetitions with the left shoulder and 20 with the right.

### How the result was checked

All 280 source CSV files correspond one-to-one with the 280 entries, none missing and none extra. Every entry was compared channel by channel against its source file across all six channels; the maximum absolute difference over all 1,680 comparisons is 0. That match also confirms two mappings the filenames leave implicit, since a wrong mapping would not reproduce the values: `Subject <n> left` and `Subject <n> right` come from the `_L` and `_R` files of subject `<n>`, and the task names map to activities `E0` through `E6` in README order. The binary `SPAR.npy` independently holds the same 280 records with `X_labels` `ax, ay, az, wx, wy, wz` and `y_labels` `PEN, ABD, FEL, IR, ER, TRAP, ROW`.

Both sides carry active signal. The accelerometer and gyroscope energy of the two sides was compared for all 140 participant and exercise pairs: the ratio of quieter to more active side has a minimum of 0.538 and a median of 0.893, so no recording has an inert arm.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. Nothing was found.

### Limits of the data

Repetition counts are the README's protocol figure of 20 per side, not per-repetition annotations. The 40 streams are 40 shoulders from 20 people, so `Subject 5 left` and `Subject 5 right` must be grouped for participant-independent evaluation. Gyroscope units are radians per second, unlike datasets here that publish degrees per second.

The repository also contains an undocumented folder `lbp_csv` holding 62,165 CSV files under a `p/s/e/r` hierarchy, with separate accelerometer, gyroscope and magnetometer files, epoch and elapsed-time columns, and 2021 timestamps. It is a different study and sensor from the 2018 shoulder collection, is not described in the README, and was not used.
