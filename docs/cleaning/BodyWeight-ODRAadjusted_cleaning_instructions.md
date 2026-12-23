# BodyWeight: how the data were cleaned for ODRA

**In short:** Two exercises and three participants were removed because the source has no segmented data for them.

This is a cleaned copy of a dataset published by other researchers. It does not replace the original release. **Please cite the original authors.**

Files: `BodyWeight-ODRAadjusted_data.json` (sensor signals) and `BodyWeight-ODRAadjusted_reps.json` (number of repetitions).

## Citation

- Ebert, A., Marouane, C., Ungnadner, C., & Klein, A. (2018). "An Open, Labeled Dataset for Analysis and Assessment of Human Motion." Wireless Mobile Communication and Healthcare (MobiHealth 2017), 99-106. doi: 10.1007/978-3-319-98551-0_12
- Ebert, A., Beck, M. T., Mattausch, A., Belzner, L., & Linnhoff-Popien, C. (2017). "Qualitative assessment of recurrent human motion." 25th European Signal Processing Conference (EUSIPCO). doi: 10.23919/EUSIPCO.2017.8081218

Where it comes from:

- Original data: <https://github.com/andrebert/body-weight-exercises>
- DOI: 10.1007/978-3-319-98551-0_12 (paper)
- Released: On GitHub in 2017, last changed 13 November 2017; dataset paper published 2018.

## License

- License: none stated
- Conditions: Not redistributed. Rebuild it from the original with the script in processing/build/.
- Shared in ODRA: no

No license file is present. The README states: "The dataset is free to use for anyone, so if you use it please cite it :)"

## Before and after cleaning

| | Original release | ODRA |
|---|---|---|
| Participants | 26 | 23 |
| Signal streams | 26 | 138 |
| Exercises | 8 | 6 |
| Repetitions | 11,087 | 7,473 |

## What was removed

### Tasks

- **Push-Up; Russian Twist.** The source gives them as raw recordings only, with no segmentation, so no repetitions are marked.

### Participants

- **5; 9; 23.** The archive holds no segmented data for them.

### Signals

- **BL and BR, the lower-limb sensors.** ODRA keeps the arm sensors only.

## What was changed

- **Each workout set is its own stream, such as Subject 1 left trial1.** A participant did several sets of the same exercise.

### Subject names

ODRA keeps the numbers of the source, so a person can be found again in the original download. They run from 1 to 26 without 5, 9 and 23, which have no segmented data. The source writes the arm as `TL` and `TR`; ODRA writes `left` and `right`. `trial1`, `trial2` and `trial3` are the sets of one exercise.

### Task names

The source uses two-letter codes in its folders and files.

| Code in the source | Name in ODRA |
|---|---|
| `bi` | Bicycle crunch |
| `cr` | Crunches |
| `ha` | Jumping jack |
| `kn` | Squats |
| `lu` | Lunges |
| `mo` | Mountain climbers |
| `li` | Push-Up (removed) |
| `ru` | Russian Twist (removed) |

## Good to know before using it

- **In Lunges, one labeled repetition holds two movements.** The source cuts the signal so that one repetition holds two peaks, probably one step with each leg. A counter will usually find about twice the label (38 to 40 instead of 20). The labels of the source were kept.
- **Subjects 13 and 14 share about 6% of the signal in Crunches trial2 and trial3.** The source holds them as different sets, so they were kept.
- **The archive holds 7,473 segmented repetitions, but the paper states 7,352.** The number of files present was used.
- **Accelerometer and gyroscope lengths differ within an entry.** The two sensors run at different rates.

## Details

### Sensor and signal

Segmented `TL` and `TR` sensors, documented as left and right arm, 40 Hz. The lower-limb `BL` and `BR` sensors were not used.

### How the files were made

`Push-Up` and `Russian Twist` were dropped because the repository provides them raw only, with no segmentation, leaving the six segmented exercises. Each workout set became its own stream, for example `Subject 1 left trial1`. Subjects 5, 9 and 23 are excluded because the archive holds no segmented data for them.

### How the result was checked

Each adapted axis exactly matches the first row of the corresponding segmented repetition files concatenated over the set; the second row of each source file is a timestamp row and was correctly omitted. No non-finite, empty or all-zero recordings. The repetition total stored across both arms is 14,946, which is the 7,473 performed repetitions counted once per stream.

Every recording was also compared with every other recording at any shift in time to find copies. It was checked for channels that never change, long still periods, movement much smaller than in the same task or in the other arm, and a time per repetition far from the usual one for the task. No recording was removed. The short shared parts in Crunches were found here.

### Limits of the data

The README names participant 19 as unsegmented, but the archive does contain segmented data for subject 19; subject 23 is the unsegmented one. The README and paper state 7,352 segmented repetitions while the archive holds 7,473 segmented `acc-x` files for the six retained exercises, and the count of files present was used. Subject 11 has no segmented `Crunches`; subject 10 has no segmented `Mountain climbers` trial 3; subject 25 has segmented `Mountain climbers` data but no `INFO` files for those sets. Accelerometer and gyroscope stream lengths differ within a trial because the sensors run at different rates; the three accelerometer axes of an entry always have the same length.
