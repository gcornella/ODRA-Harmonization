# VIDIMU: how the data were cleaned for ODRA

**In short:** Six of the 13 activities were removed: four are leg movements and two have nothing to count.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `VIDIMU-ODRAadjusted_data.json` (sensor signals) and `VIDIMU-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Martínez-Zarzuela, M., González-Alonso, J., Antón-Rodríguez, M., Díaz-Pernas, F. J., Müller, H., & Simón-Martínez, C. Multimodal video and IMU kinematic dataset on daily life activities using affordable devices. Scientific Data 10, 648 (2023). https://doi.org/10.1038/s41597-023-02554-9

Requests and notes from the authors:

- The data deposit should also be cited: Martínez-Zarzuela, M., et al. (2023). VIDIMU (version 2.0.0) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.7681316

Where it comes from:

- Original data: <https://zenodo.org/records/15075076>
- Paper: <https://www.nature.com/articles/s41597-023-02554-9>
- DOI: 10.1038/s41597-023-02554-9 (paper), 10.5281/zenodo.7681316 (data)
- Released: Zenodo version v2.0.0, 22 September 2023.

## License

- License: CC BY 4.0
- Conditions: As in the license.
- Shared in ODRA: yes

Creative Commons Attribution 4.0 International (CC BY 4.0).

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 16 | 16 |
| Signal streams | 16 | 32 |
| Exercises | 13 | 7 |
| Repetitions | about 880 | 640 |

The source figure is the protocol total for the 16 subjects who wore the sensors, 55 repetitions each over activities `A01` to `A12`, with `A13` not read. Counting all 54 video subjects instead would give about 3,000, but only 16 have inertial data. The ODRA figure counts repetitions performed: the files store 800 labels, of which the bimanual `A10` accounts for 320 because its 160 throws appear in both arm streams; counted once, the total is 640.

## What was removed

### Tasks

- **A01 walk forward; A02 walk backward; A03 walk along a line; A04 sit to stand.** The sensors were on the legs for these, so there is no arm signal.
- **A09 assemble and disassemble a LEGO tower; A13 tear a paper, make a ball and throw it.** One-off actions in several steps, with no cycle to count.

### Recordings

- **the idle arm in one-handed activities.** That arm never did the movement the label counts.

## What was changed

- **Orientation is stored as roll, pitch and yaw in degrees.** The source has no accelerometer or gyroscope, only quaternions.

### Subject names

The source numbers all 54 people who were filmed. Only 16 of them, between `S40` and `S57`, also wore the sensors, so the source codes do not start at 1. ODRA numbers these 16 from 1. `left` and `right` are the arm that did the activity. Codes such as `S40` in the text below are the ones of the source.

| ID in the source | Name in ODRA |
|---|---|
| `S40` | Subject 1 |
| `S41` | Subject 2 |
| `S42` | Subject 3 |
| `S44` | Subject 4 |
| `S46` | Subject 5 |
| `S47` | Subject 6 |
| `S48` | Subject 7 |
| `S49` | Subject 8 |
| `S50` | Subject 9 |
| `S51` | Subject 10 |
| `S52` | Subject 11 |
| `S53` | Subject 12 |
| `S54` | Subject 13 |
| `S55` | Subject 14 |
| `S56` | Subject 15 |
| `S57` | Subject 16 |

### Task names

The source uses the codes `A01` to `A13`. ODRA uses names based on Table 1 of the paper, with the hand in brackets.

| Code in the source | Name in ODRA |
|---|---|
| `A05` | Move Bottle Side to Side (Right) |
| `A06` | Move Bottle Side to Side (Left) |
| `A07` | Drink from Bottle (Right) |
| `A08` | Drink from Bottle (Left) |
| `A10` | Throw Ball Up and Catch |
| `A11` | Reach Up to Bottle from High Position (Right) |
| `A12` | Reach Up to Bottle from High Position (Left) |

## Good to know before using it

- **Angles jump by 360 degrees at plus or minus 180.** A peak counter can read a jump as a repetition, so unwrap the angles first.
- **Labels are the paper's protocol figures.** The source gives no per-recording count.

## Details

### Sensor and signal

Five inertial units recording **quaternion orientation only**, wirelessly at 50 Hz in a right-handed ENU frame. There is no accelerometer and no gyroscope anywhere in the release. Placement follows the activity: lower-limb activities use pelvis, both thighs and both shanks; upper-limb activities use back, both upper arms and both forearms, exposed in the `.sto` files as `torso_imu, humerus_r_imu, radius_r_imu, humerus_l_imu, radius_l_imu`. The adaptation uses the forearm unit, `radius_r_imu` or `radius_l_imu`, the placement closest to a wrist-worn device.

Only `videoandimus` is used. `videoandimusync` is subsampled to 30 Hz for video alignment, and `videonly` holds 37 further subjects with no inertial data.

### What the original download contains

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

### How the files were made

*Activities.* Seven kept: `A05`–`A08` and `A10`–`A12`. The four lower-limb activities are dropped because the sensors sit on the legs for them, leaving no upper-limb signal. `A09` and `A13` are dropped as one-off composite manipulations with no countable cyclic structure.

*Signal.* The quaternion of the performing arm's forearm unit, converted to Euler angles in degrees, ZYX convention, rounded to six decimals. For a quaternion `(w, x, y, z)`:

```
roll  = degrees(atan2(2(wx + yz), 1 - 2(x² + y²)))
pitch = degrees(asin(clip(2(wy - zx), -1, 1)))
yaw   = degrees(atan2(2(wz + xy), 1 - 2(y² + z²)))
```

Euler angles were chosen over the OpenSim joint angles in the `ik_*.mot` files because the quaternion is what the sensor recorded, whereas the joint angles are the output of an inverse-kinematics model fit.

*Channel names.* Stored as `roll`, `pitch`, `yaw`, not `ax`, `ay`, `az`, because the source contains no acceleration to put in those fields.

*Only the performing arm is kept.* Every recording contains both forearm sensors, so each unimanual activity could be exported twice, once from the arm doing the work and once from the idle arm. Only the performing arm is kept: `radius_r_imu` for `A05`, `A07` and `A11`, `radius_l_imu` for `A06`, `A08` and `A12`. Exporting the idle arm as well would double the entry count to 224 and attach repetition labels to a forearm that never performed the movement. The bimanual `A10` is the exception and is emitted for both arms, since both perform it.

This gives 8 entries per subject, 3 right-arm plus 3 left-arm activities and the throw seen from each arm, so 128 entries across the 16 subjects.

*Stream identifiers.* One stream per person and arm. No trial index is needed because only one trial per subject and activity exists.

### How the result was checked

25 randomly chosen entries were re-derived from their `.sto` files and the Euler conversion recomputed; the maximum absolute difference is 5e-07, which is the rounding. Both files share identical keys, all three channels are equal length within every entry, every value is finite, and each of the 32 streams holds exactly four tasks. Segment lengths run 687 to 2,180 samples, 14 to 44 seconds at 50 Hz, giving 1.8 to 8.7 seconds per repetition with a median of 4.5.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. Nothing was found.

### Limits of the data

This is a kinematic-angle dataset, not an inertial one in the sense used by the other entries, so its numbers are not directly comparable with the accelerometer datasets and a method tuned on acceleration will behave differently on an angle signal.

Euler angles wrap at plus or minus 180 degrees, and a wrap is a step of about 360 degrees that a peak detector can read as a repetition. Any method applied to `yaw` in particular should unwrap first or work on a wrap-free derivative. That is the cost of staying close to the recorded quaternion rather than using a model-fitted joint angle.

Repetition labels are protocol figures, not per-repetition annotations. The two arms of a subject are separate streams of the same person and must be grouped for participant-independent evaluation, and both carry the same bimanual `A10` recording seen from the two forearms.
