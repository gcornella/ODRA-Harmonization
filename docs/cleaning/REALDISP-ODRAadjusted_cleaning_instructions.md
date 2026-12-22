# REALDISP: how the data were cleaned for ODRA

**In short:** Six tasks timed in minutes were removed because they have no repetition count, and recordings with a dead accelerometer or a sensor that barely moved were removed.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `REALDISP-ODRAadjusted_data.json` (sensor signals) and `REALDISP-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Banos, O., Toth, M., & Amft, O. (2012). REALDISP Activity Recognition Dataset [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5GP6D

Where it comes from:

- Original data: <https://archive.ics.uci.edu/dataset/305/realdisp+activity+recognition+dataset>
- DOI: 10.24432/C5GP6D
- Released: Donated July 24, 2014.

## License

- License: CC BY 4.0
- Conditions: As in the license.
- Shared in ODRA: yes

Creative Commons Attribution 4.0 International (CC BY 4.0).

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 17 | 17 |
| Signal streams | 17 | 102 |
| Exercises | 33 | 27 |
| Repetitions | 23,480 | 21,860 |

## What was removed

### Tasks

- **Walking; Jogging; Running; Rowing; Elliptic bike; Cycling.** Each is specified as one minute of activity, so there is no repetition count.

### Recordings

- **Subject 6, self placement, both sides; Subject 13, self placement, both sides; Subject 15, mutual placement with four sensors displaced, both sides.** All three accelerometer channels are exactly zero.
- **Subject 15 right, mutual placement (7 sensors displaced).** The right sensor barely moves: in the arm exercises it records 5 to 14% of the movement of the left sensor in the same recording. This removes 24 recordings of the right side. The left side stays, so no repetition is lost.

## What was changed

- **Left and right sensors are separate streams.** Each wrist is one sensor signal. The repetitions are still counted once per person.
- **Recordings with several counts, such as [10, 10], are split into trial1, trial2 and so on.** Every entry then holds one signal and one number.

### Subject names

The source names its files by person and sensor placement, for example `subject5_mutual6.log`. ODRA keeps the numbers of the source, so a person can be found again in the original download. All 17 people are included. `left` and `right` are the two arm sensors, and `trial1`, `trial2` are separate recordings of the same task.

### Task names

The source labels every sample with the number of the activity. ODRA uses the names from the source's list, with small changes in the wording.

| Label in the source | Name in the source | Name in ODRA |
|---|---|---|
| `4` | Jump up | Jump up |
| `5` | Jump front & back | Jump front and back |
| `6` | Jump sideways | Jump sideways |
| `7` | Jump leg/arms open/closed | Jump legs and arms open and closed |
| `8` | Jump rope | Jump rope |
| `9` | Trunk twist (arms outstretched) | Trunk twist (arms outstretched) |
| `10` | Trunk twist (elbows bent) | Trunk twist (elbows bent) |
| `11` | Waist bends forward | Waist bends forward |
| `12` | Waist rotation | Waist rotation |
| `13` | Waist bends (reach foot with opposite hand) | Waist bends (reach foot with opposite hand) |
| `14` | Reach heels backwards | Reach heels backwards |
| `15` | Lateral bend | Lateral bend |
| `16` | Lateral bend with arm up | Lateral bend with arm up |
| `17` | Repetitive forward stretching | Repetitive forward stretching |
| `18` | Upper trunk and lower body opposite twist | Upper trunk and lower body opposite twist |
| `19` | Lateral elevation of arms | Arms lateral elevation |
| `20` | Frontal elevation of arms | Arms frontal elevation |
| `21` | Frontal hand claps | Frontal hand claps |
| `22` | Frontal crossing of arms | Arms frontal crossing |
| `23` | Shoulders high-amplitude rotation | Shoulders high-amplitude rotation |
| `24` | Shoulders low-amplitude rotation | Shoulders low-amplitude rotation |
| `25` | Arms inner rotation | Arms inner rotation |
| `26` | Knees (alternating) to the breast | Knees alternately to the breast |
| `27` | Heels (alternating) to the backside | Heels alternately to the backside |
| `28` | Knees bending (crouching) | Knees bending (crouching) |
| `29` | Knees (alternating) bending forward | Knees alternately bending forward |
| `30` | Rotation on the knees | Rotation on the knees |

The sensor placement is added after the name: `ideal` is written ` - ideal placement`, `self` is ` - self placement`, and `mutual4` to `mutual7` are ` - mutual placement (4 sensors displaced)` to ` - mutual placement (7 sensors displaced)`. The same exercise was recorded in several placements, and the name keeps them apart.

## Good to know before using it

- **Jump front and back, Jump sideways and Arms frontal crossing can show two peaks per repetition.** The movement goes both ways. The manual's counts were kept.
- **Labels are the manual's protocol figure of 20, not counts per recording.** The source gives no per-recording count.

## Details

### Sensor and signal

Accelerometer and gyroscope, left and right sensors, 50 Hz.

### How the files were made

Six duration-based activities were dropped because they carry no repetition count: `Walking`, `Jogging`, `Running`, `Rowing`, `Elliptic bike` and `Cycling`, each specified as one minute. The 27 retained activities are L4-L30, listed in the manual as 20 repetitions each; `Lateral bend` and `Lateral bend with arm up` are given as 10 left plus 10 right and so remain 20.

Left and right sensors were kept as separate streams rather than merged, giving identifiers such as `Subject 1 left`. Repetition-count entries holding several values for one subject and task, such as `[10, 10]`, were split into trial-level streams such as `Subject 1 left trial1`, so that every stream and task pair holds one segment and one number.

Recordings with all three accelerometer channels identically zero were removed: the self-placement tasks of `Subject 6` and `Subject 13`, and the mutual-placement tasks with four sensors displaced for `Subject 15`, on both sides in each case.

### How the result was checked

The 162 task keys in the JSON are the 27 retained exercises crossed with the six sensor-placement scenarios that REALDISP defines: ideal, self, and mutual with four, five, six or seven sensors displaced. Before the right side of Subject 15 was removed in one placement, the repetition total stored across both sides was 43,720, which is the 21,860 performed repetitions counted once per side.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. This is how the right sensor of Subject 15 was found. Nothing else was found.

### Limits of the data

Repetition counts are the manual's protocol figures, not per-repetition annotations. Bidirectional activities such as `Jump front and back`, `Jump sideways` and `Arms frontal crossing` can show two prominent signal events per documented repetition on some axes; no source redefines them, so the manual's counts were kept rather than doubled.
