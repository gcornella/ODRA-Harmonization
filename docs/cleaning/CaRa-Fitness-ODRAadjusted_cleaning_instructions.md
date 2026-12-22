# CaRa-Fitness: how the data were cleaned for ODRA

**In short:** No task was removed. One recording was removed because its label is impossible.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

CaRa-Fitness is one part of the CaRa release.

Files: `CaRa-Fitness-ODRAadjusted_data.json` (sensor signals) and `CaRa-Fitness-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Nguyen, D. D., Nguyen, L. T., Huang, Y., Pham, C., & Hoai, M. (2025). Class-Agnostic Repetitive Action Counting Using Wearable Devices. IEEE Transactions on Pattern Analysis and Machine Intelligence, 47(6).
- Huang, Y., Nguyen, D. D., Nguyen, L., Pham, C., & Hoai, M. (2024). Count What You Want: Exemplar Identification and Few-Shot Counting of Human Actions in the Wild. Proceedings of the AAAI Conference on Artificial Intelligence.

Where it comes from:

- Original data: <https://github.com/bbvisual/CaRaCount>
- Paper: <https://ieeexplore.ieee.org/document/10912748>
- Released: 2025, with the CaRaCount paper, IEEE TPAMI volume 47 number 6. The recordings themselves are timestamped October and November 2021.

## License

- License: CC BY 4.0
- Conditions: Attribution, with citation of both of the authors' papers.
- Shared in ODRA: yes

Creative Commons Attribution 4.0 International. The license is in the source repository since October 2026.

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 10 | 10 |
| Signal streams | 359 recordings | 41 |
| Exercises | 11 | 11 |
| Repetitions | 6,336 | 6,321 |

No action was removed from this subset: all 11 physical training and sport actions are discrete cyclic movements. One entry was removed because its label implies a physically impossible rate, above 3.3 repetitions per second, which no whole-body movement sustains: `Subject 10 trial4` performing `Squat`, 4.02 seconds labeled 15 repetitions. It reproduces its source file exactly, so this is a source labeling error rather than a conversion fault. No participant was lost; the stream count falls by one only because `Squat` was the sole entry under `Subject 10 trial4`.

## What was removed

### Recordings

- **Subject 10 trial4, Squat.** 15 repetitions in 4.02 seconds is not physically possible. The source file has the same label, so the error is in the source.
- **train/Swinging, one folder with three recordings (79 repetitions).** The folder is named after a person, not a participant number, so the recordings cannot be assigned to a participant and the name should not be passed on.

## What was changed

- **Each source file is one entry, and repeated recordings become trial1, trial2 and so on, in time order.** A participant recorded the same action several times. trial1 is always the short first-session recording.
- **The 50 actions are divided into CaRa-Fitness (11) and CaRa-ADL (39). The source's train and val folders are both used.** The source split is a modeling split over actions, not a quality split.
- **Task names follow the file name, not the folder name.** For seven actions the file name is more specific: `Wrenching` is the folder of `Usingawrench`.
- **Task names were made readable.** Only the writing changed, not the exercise.

### Subject names

`P1` to `P10` in the source are `Subject 1` to `Subject 10` in ODRA. The same number is the same person in CaRa-Fitness and CaRa-ADL. `trial1`, `trial2` and so on are the separate recordings of one action, in order of time.

### Task names

The source writes the action as one word. ODRA adds the spaces. Only the writing changed, not the action.

| Name in the source | Name in ODRA |
|---|---|
| `Bouncingball` | Bouncing ball |
| `Jumpingjack` | Jumping jack |
| `Jumpshot` | Jump shot |
| `Playingbadminton` | Playing badminton |
| `Pullup` | Pull-up |
| `Pushup` | Push-up |
| `Skippingrope` | Skipping rope |

The other names are the same in the source and in ODRA: Boxing, Crunch, Lunge, Squat.

## Good to know before using it

- **Some recordings have pauses of 10 to 28 seconds.** The person stops and continues. The count is the one given by the source.
- **Sampling is irregular.** The watch runs at a median of 104 Hz and is read as 100 Hz, so durations are approximate to a few percent.

## Details

### Sensor and signal

A smartwatch accelerometer and gyroscope. One CSV per recording, laid out as `<split>/<action>/<P n>/<Session k>/<epoch_ms>_<P n>_<action>_<reps>.csv`, with columns timestamp in milliseconds, then `ax`, `ay`, `az`, `gx`, `gy`, `gz`, and no header row. The repetition count is the last field of the filename. Each participant recorded a short Session 1 exemplar and two or more longer Session 2 recordings per action.

### What the original download contains

50 action categories, 10 participants `P1` to `P10`, 1,696 CSV files and 35,522 repetitions. The actions are pre-divided into a `train` folder of 35 and a `val` folder of 15. That division is a modeling split over action classes, not a quality split, so both are used here. The action name in the filename differs from its folder name for seven actions; the filename form is the more specific and is used as the task id, so `Wrenching` is written `Usingawrench`, `Hammering` is `Usingahammer`, `Grating` is `Gratingcucumber`, `Peeling` is `Peelingcucumber`, `Slicing` is `Slicingcucumber`, `Puttingclothes` is `Puttingclothesinawashingmachine` and `Puttingdishes` is `Puttingdishesintoakitchencabinet`.

### How the files were made

`ax` to `gz` are taken unchanged from columns 2 to 7; the timestamp column is not exported. Each source file becomes one entry. A participant records the same action several times, so each recording becomes its own stream, `Subject 1 trial1` to `Subject 10 trial6`, ordered by the file's epoch timestamp within a participant-and-action pair, following the convention used for REALDISP and BodyWeight. `trial1` is therefore always the short Session 1 recording. The repetition label is the count in the source filename.

Three files were not used. `train/Swinging` contains a folder named after a person rather than a participant number, holding three recordings and 79 repetitions. It cannot be attributed to any of `P1` to `P10`, and its name is a personal identifier that should not be propagated, so it is excluded and the released 10 participants are unaffected.

The 50 actions are divided by domain into the two subsets, a strict partition covering all 50. `CaRa-Fitness` takes the 11 physical training and sport actions; `CaRa-ADL` takes the other 39. ODRA has no third bucket, so music, kitchen, office, tool-use and locomotion actions all fall to ADL, `Walking` among them, which also keeps it consistent with DWC-ADL.

Actions were then kept or removed on the same definitional criterion used for DWC. An action is kept when one repetition is a discrete, cyclic movement of the instrumented limb, and removed when (i) it is a single or compound act rather than a cycle, (ii) it is a continuous manipulation whose repetition boundary is set by the object rather than by the movement, or (iii) the wrist is not the primary moving segment. The criterion is applied from the definition of each action, not from its recorded signal, so the exclusions do not favor any counting method.

### How the result was checked

Every one of the 1,180 entries produced by the conversion was matched to its source file by action, participant and trial index and compared channel by channel: the maximum absolute difference is exactly 0 across all six channels, and every repetition label equals the count in its source filename. The totals reconcile: 1,693 attributable source files less the 513 removed by the criterion the 2 removed for impossible cadence and the 1 copy leaves 1,177 entries, and 35,443 repetitions less 9,607, 55 and 5 leaves 25,776, which is 6,321 plus 19,455. No entry is empty, non-finite or constant, and within every entry the six channels are equal length.

The action selection is corroborated at signal level without being driven by it. After the removals every retained action has a median cadence between 0.81 and 3.74 seconds per repetition, whereas the four slowest actions in the source, `Hanginglaundry` at 9.24, `Puttingdishesintoakitchencabinet` at 4.71, `Drinkingwater` at 4.47 and `Packing` at 4.05, were all removed by the definitional criterion alone. Cadence was not used to select them; that the two agree is a check on the criterion, not the rule behind it.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. Nothing was removed because of these checks in CaRa-Fitness.

### Limits of the data

The watch samples irregularly. Consecutive timestamps differ by 2 milliseconds at the 5th percentile and 26 at the 95th, and the effective rate per file, its row count over its time span, has a median of 104.1 Hz with 98 percent of files within 5 percent of 100 Hz. ODRA states 100 Hz, which is the nominal rate; treat derived durations as approximate to within a few percent, and note that the samples are not evenly spaced in time even though they are stored as if they were.

Repetition labels are per-recording annotations carried in the filename, not protocol figures.
