# CaRa-ADL: how the data were cleaned for ODRA

**In short:** 15 of the 39 actions were removed because one repetition is not a cyclic movement of the arm, one recording because its label is impossible, and one because it is a copy with a wrong label.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

CaRa-ADL is one part of the CaRa release.

Files: `CaRa-ADL-ODRAadjusted_data.json` (sensor signals) and `CaRa-ADL-ODRAadjusted_reps.json` (number of repetitions).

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
| Signal streams | 1,334 recordings | 42 |
| Exercises | 39 | 24 |
| Repetitions | 29,107 | 19,455 |

Fifteen of the thirty-nine actions were removed, costing 513 entries and 9,607 repetitions. Under (i), as single or compound acts rather than cycles: `Drinkingwater`, `Pickingup`, `Pouringwater`, `Packing`, `Hanginglaundry`, `Usingchopsticks`, `Puttingclothesinawashingmachine`, `Puttingdishesintoakitchencabinet`. Under (ii), the repetition being delimited by the object rather than by the movement: `Gratingcucumber`, `Peelingcucumber`, `Slicingcucumber`, `Spreading`, `Readingnewspaper`, `Writing`. Under (iii), the wrist not being the primary moving segment: `Typing`, which is a finger action. Two single entries were removed: `Subject 1 trial2` performing `Waving`, 5.20 seconds labeled 40 repetitions, and `Subject 10 trial4` performing `Usingahammer`, a copy labeled 5. No participant was lost, and no other entry in either subset is faster than 0.4 seconds per repetition.

## What was removed

### Tasks

- **Drinkingwater; Pickingup; Pouringwater; Packing; Hanginglaundry; Usingchopsticks; Puttingclothesinawashingmachine; Puttingdishesintoakitchencabinet.** A single act or several different movements in a row, not a cycle.
- **Gratingcucumber; Peelingcucumber; Slicingcucumber; Spreading; Readingnewspaper; Writing.** One repetition is set by the object, such as a slice or a page, and not by the movement.
- **Typing.** A finger action. The wrist is not what moves.

### Recordings

- **Subject 1 trial2, Waving.** 40 repetitions in 5.20 seconds is not physically possible. The source file has the same label, so the error is in the source.
- **Subject 10 trial4, Using a hammer.** The source holds the same recording twice, labeled 5 and 15. The signal shows about 15 blows, so the copy labeled 15 (trial5) was kept.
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
| `Brushinghair` | Brushing hair |
| `Brushingteeth` | Brushing teeth |
| `Playingcajon` | Playing cajon |
| `Playingpiano` | Playing piano |
| `Playingukulele` | Playing ukulele |
| `Rollingflour` | Rolling flour |
| `Usingahammer` | Using a hammer |
| `Usingawrench` | Using a wrench |
| `Washingdishes` | Washing dishes |

The other names are the same in the source and in ODRA: Clapping, Cutting, Drumming, Dusting, Grooming, Ironing, Painting, Sawing, Stirring, Sweeping, Swinging, Vacuuming, Walking, Waving, Scooping.

## Good to know before using it

- **Subject 10 trial3, Using a hammer, shares 46% of its signal with trial5.** The source holds it as a separate recording, so it was kept. Do not put one in training and the other in testing.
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

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. This is how the copy of the hammer recording was found. Nothing else was removed.

### Limits of the data

The watch samples irregularly. Consecutive timestamps differ by 2 milliseconds at the 5th percentile and 26 at the 95th, and the effective rate per file, its row count over its time span, has a median of 104.1 Hz with 98 percent of files within 5 percent of 100 Hz. ODRA states 100 Hz, which is the nominal rate; treat derived durations as approximate to within a few percent, and note that the samples are not evenly spaced in time even though they are stored as if they were.

Repetition labels are per-recording annotations carried in the filename, not protocol figures.
