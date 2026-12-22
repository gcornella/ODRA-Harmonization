# DWC-ADL: how the data were cleaned for ODRA

**In short:** Six of the 32 actions were removed because one repetition is not a cyclic movement of the arm. Three participants went with them.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

DWC-ADL is one part of the DWC release.

Files: `DWC-ADL-ODRAadjusted_data.json` (sensor signals) and `DWC-ADL-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Huang, Y., Nguyen, D. D., Nguyen, L., Pham, C., & Hoai, M. (2024). Count What You Want: Exemplar Identification and Few-Shot Counting of Human Actions in the Wild. Proceedings of the AAAI Conference on Artificial Intelligence, 38(9), 10057-10065. https://doi.org/10.1609/aaai.v38i9.28869
- Nguyen, D. D., Nguyen, L. T., Huang, Y., Pham, C., & Hoai, M. (2025). Class-Agnostic Repetitive Action Counting Using Wearable Devices. IEEE Transactions on Pattern Analysis and Machine Intelligence, 47(6).

Where it comes from:

- Original data: <https://github.com/cvlab-stonybrook/ExRAC>
- DOI: 10.1609/aaai.v38i9.28869
- Released: Version `DWC_v1`, distributed through Google Drive from the project repository; associated paper published 2024.

## License

- License: Authors' written permission; no license stated
- Conditions: For non-commercial research purposes only, with citation of both of the authors' papers.
- Shared in ODRA: yes

The authors agreed in writing in October 2026 to include the ODRA version and share it with other researchers.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 37 | 34 |
| Signal streams | 37 | 34 |
| Exercises | 32 | 26 |
| Repetitions | 35,839 | 29,506 |

Six of the thirty-two actions were removed, costing 189 entries and 6,333 repetitions. `pick up` and `drinking/eating` fail (i), being a single act and a compound one. `flipping pages`, `pealing`, `slicing` and `grating` fail (ii): a repetition in each is delimited by the page, the peel, the slice or the grated item rather than by a movement cycle. Three participants, `33`, `35` and `37`, drop out because they contributed only `drinking/eating`, `pick up` and `slicing`.

A signal-level check corroborates the selection: by the height of the dominant autocorrelation peak, the two removed fitness actions are the second and third least periodic of thirteen, and three of the six removed ADL actions are the three least periodic of thirty-two. That measure is corroboration only, not the selection rule, since periodicity is close to what several counting methods measure and selecting on it would favor those methods. Retained actions that score low on it, notably `squat` and `stirring`, are kept because they are cyclic by definition.

## What was removed

### Tasks

- **pick up.** A single act, not a cycle.
- **drinking/eating.** Several different movements in a row, not a cycle.
- **flipping pages; pealing; slicing; grating.** One repetition is set by the object, such as a page, a peel or a slice, and not by the movement.

### Participants

- **33; 35; 37.** They only recorded actions that were removed.

## What was changed

- **Repeated recordings of the same person and action are joined into one entry, and their repetition counts are added.** 31 person-and-action pairs were recorded more than once; one entry per pair keeps one signal and one label together.
- **Actions have readable names instead of the source's numbers.** The source identifies its 50 actions by number only.
- **The 50 actions are divided into DWC-Fitness, DWC-Rehab and DWC-ADL.** ODRA groups tasks by domain. Every action belongs to exactly one subset.

### Subject names

The source names people by number, one folder each. ODRA keeps the numbers of the source, so a person can be found again in the original download. The same number is the same person in DWC-Fitness, DWC-Rehab and DWC-ADL. 33, 35 and 37 are not here because they only recorded actions that were removed.

### Task names

The source gives every action a number (`action_category`). ODRA uses names, because a number says nothing about the movement.

| Number in the source | Name in ODRA |
|---|---|
| `1` | tapping pen |
| `2` | waving hand |
| `3` | clapping hand |
| `6` | walking |
| `7` | watering |
| `8` | brushing teeth |
| `9` | brushing hair |
| `11` | scanning |
| `12` | parade |
| `27` | stirring |
| `30` | rolling flour |
| `31` | cleaning dishes |
| `32` | sweeping |
| `33` | mopping |
| `34` | wiping table |
| `35` | wiping window |
| `36` | ironing |
| `37` | nailing |
| `38` | sawing |
| `39` | painting |
| `40` | flipping |
| `41` | cutting |
| `42` | shaking clothes |
| `43` | playing ukulele |
| `44` | playing drum |
| `45` | playing cajon |

## Good to know before using it

- **Recordings can contain other movements and pauses between the counted repetitions.** The label counts only the named action. A counter that counts every movement will find more. The most affected are Subject 17 (24 recordings) and Subject 18 (26). Others are Subject 2 (clapping hand), Subject 9 (brushing teeth, brushing hair), Subject 13 (shaking clothes, playing ukulele), Subject 15 (walking, cleaning dishes, shaking clothes), Subject 28 (ironing) and Subjects 32, 34 and 36 (shaking clothes). They were kept because the labels are correct for the named action.
- **stirring repeats weakly in the signal.** It is a cyclic action, so it was kept.

## Details

### Sensor and signal

Wrist-worn accelerometer and gyroscope at 100 Hz. The download holds `real_data`, one folder per subject plus a set of metadata and split files, and `syn_data`, a synthetic `action_plus` set that is not used here.

### What the original download contains

`metadata_v1.json` describes 1,502 recordings from 37 subjects across 50 action categories, totaling 49,258 repetitions and 28.8 hours. Actions are identified by number in the source; the names used in ODRA are in the table under Task names.

### How the files were made

Both files were rebuilt directly from `real_data/<subject>/<path_index>/sensor.csv`, whose columns `acc_x`, `acc_y`, `acc_z` become `ax`, `ay`, `az` and `gryo_x`, `gryo_y`, `gryo_z` become `gx`, `gy`, `gz`, at the source rate of 100 Hz. The source holds 1,502 recordings but only 1,379 distinct subject-and-action pairs; 31 pairs were recorded more than once, up to ten times. Each pair becomes one entry, concatenating its recordings in ascending `path_index` order, with the repetition label the sum of their `count` fields from `metadata_v1.json`. The synthetic `syn_data` set is not used.

Actions are numbered rather than named in the source, so ODRA gives them names, written in lower case. The 50 actions are then divided by domain into three datasets, DWC-Fitness, DWC-Rehab and DWC-ADL, a strict partition that shares no action and covers all 50.

Actions were kept or removed on a definitional criterion applied to this dataset. An action is kept when one repetition is a discrete, cyclic movement of the instrumented limb, and removed when (i) it is a single or compound act rather than a cycle, (ii) it is a continuous manipulation whose repetition boundary is set by the object rather than by the movement, or (iii) the wrist is not the primary moving segment. The criterion is applied from the definition of each action, not from its recorded signal, so that the exclusions do not favor any counting method.

### How the result was checked

Before the action selection above, the conversion reproduces the source exactly: 1,379 entries equalling the 1,379 distinct subject-and-action pairs in `metadata_v1.json`, and 49,258 repetitions equalling the source total. Every one of the 50 task names maps one-to-one onto a source action category when matched by its signature of entry count and repetition total, so the naming is a verified bijection rather than an assumed one. The three-way split sums exactly, 318 + 140 + 921 = 1,379 entries and 9,384 + 4,035 + 35,839 = 49,258 repetitions.

Repetition labels are per-recording annotations summed over the recordings of a pair, not protocol figures.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. No copies and no dead channels were found. The recordings with other movements between the repetitions are listed under Good to know.
