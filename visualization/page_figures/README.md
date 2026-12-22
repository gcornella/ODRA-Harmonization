# The moving figures of the ODRA page

The page shows a body that does six movements with a watch on the left wrist, and the signal that
the watch would record. In the last section, the same body does the twelve tasks of RehabSimUCI.
These files make them. You only need them to change a movement.

| File | What it does |
|---|---|
| `body.py` | Poses the MHR body model |
| `movements.py` | Describes the six movements and solves the arms and legs |
| `tasks.py` | Describes the twelve tasks of RehabSimUCI |
| `make_data.py` | Computes the watch signal, selects the real segments and writes `site/figures-data.js` |
| `figures.src.js` | Draws the figures, the signals and the ring of the title; built into `site/figures.js` |
| `lettering.js` | Draws the letters engraved in the ring |

## The simulated signal

The place and the rotation of the watch are read from the animation. Their acceleration is
computed, gravity is added, and the result is turned into the axes of the watch. The noise has two
parts: a slow one from 2 to 9 Hz with a standard deviation of 0.22 m/s², and white noise of
0.13 m/s². The watch sits in the same place in all movements, on the back of the forearm and
3.5 cm from the wrist. No recorded data are used for these signals.

## The tasks of RehabSimUCI

These figures are drawings, not recordings of the participants. The signal next to them is real:
four repetitions of one participant, at real speed. The repetitions are found in the signal, and
the body follows their timing. The figures are mirrored, so the watch is on the right wrist.
`SEGMENTS` in `make_data.py` lists the participant and the repetitions used for each task.

## Run it

1. Download `mhr-assets-v1-common.zip` and `mhr-assets-v1-lod3.zip` from release v1.2.2 of
   [MHR](https://github.com/facebookresearch/MHR). Put `rig.npz` and `lod3.npz` in a folder named
   `assets` here, or set `MHR_ASSETS` to the folder that holds them.
2. `python visualization/page_figures/make_data.py` (it also needs four ODRA datasets in `data/`)
3. In this folder: `npm install`, then `npm run build`

The body model is from Meta and has an Apache 2.0 license.
