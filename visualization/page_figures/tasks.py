"""The twelve tasks of RehabSimUCI, drawn after Figure 2 of the paper. All are done seated.

They are written for the left arm, like the other movements, and the page mirrors them, because
the watch was on the dominant wrist and 19 of the 20 participants are right-handed. The turn of
the hand and the size of each movement follow the direction of gravity in the recordings.
q goes from 0 (start) to 1 (end of the way out).
"""
import numpy as np

from movements import REST, fingers, mirrored, rad, solve, solve_legs, unit

UP, FRONT = np.array([0, 1, 0]), np.array([0, 0, 1])
SHOULDER = np.array([17.6, 101.4, -4.8])                    # of the seated body, cm
FIST, FLAT = fingers("l", 1.25, .7), fingers("l", .12, .1)
HOLD = fingers("l", .62, .35)                               # around a puck
RELAXED = fingers("r", .25, .2)
THIGH = dict(W=((-14, 62, 17), 5), N=((.1, -1, 0), .5), H=((.2, -.12, 1), .5))    # the other hand


def seated(bend=.02, hand=FIST):
    return {**solve_legs(-40.5, -2, bend, ankle=36), **RELAXED, **hand}


def arm(upper, forearm, thumb):
    """Targets for the directions of the upper arm and the forearm, and for the side of the thumb."""
    return dict(U=(unit(upper), 1.5), F=(unit(forearm), 1.5), H=(unit(forearm), .5), T=(unit(thumb), .8))


def touch(puck, q, bend):
    """Touch one puck and then the other with the side of the hand."""
    a, b = (np.array(p, float) for p in puck)
    place = a + (b - a) * q
    point = unit((place - SHOULDER) * (1, 0, 1)) + (0, -.12, 0)
    wrist = place - 9.5 * unit(point * (1, 0, 1)) + UP * (9.3 + 9 * np.sin(np.pi * q))
    side = unit(np.cross(UP, point))
    return {**seated(bend, fingers("l", .55, .3)), "neck_bend": .15}, \
        dict(W=(wrist, 6), H=(point, .6), N=(unit(-UP - .7 * side), .6)), THIGH


def reach_1(q):
    return touch(((-15, 73.8, 45), (36, 73.8, 45)), q, .22 - .12 * q)


def reach_2(q):
    return touch(((19, 73.8, 38), (21, 73.8, 71)), q, .04 + .44 * q)


def supination(q):
    a = rad(4 + 164 * q)       # 0 is palm down
    return seated(.02, HOLD), dict(U=(unit((.16, -1, .28)), 1.5), F=(unit((.02, .16, 1)), 1.5), H=((0, .16, 1), .5),
                                   N=((-np.sin(a), -np.cos(a), 0), 1.2)), THIGH


def curl(q):
    a = rad(88 + 63 * q)       # from the table up to the shoulder, with the thumb up
    f = np.sin(a) * FRONT - np.cos(a) * UP
    return seated(.02, HOLD), arm((.10, -1, .50), f, np.sin(a) * UP + np.cos(a) * FRONT), THIGH


def raised(angle, forward):
    """Straight arm: angle from hanging down, and turned to the front by so many degrees."""
    a, b = rad(angle), rad(forward)
    out = np.array([np.cos(b), 0, np.sin(b)])
    return arm(*[np.sin(a) * out - np.cos(a) * UP] * 2, np.cos(a) * out + np.sin(a) * UP)


def abduction(q):
    return seated(.0, HOLD), raised(43 + 54 * q, 8), THIGH


def rotation(q):
    b = rad(-46 + 112 * q)     # 0 is straight to the front
    return seated(.0, HOLD), arm((.16, -1, .30), (np.sin(b), .02, np.cos(b)), UP), THIGH


def shrug(q):
    """The arms hang at the sides: in the recordings the forearm points down and the palm faces the body."""
    left = {**arm((.24, -1, -.08), (.16, -1, .30), (-.1, .3, 1)), "S": (SHOULDER + UP * 6.5 * q, 9)}
    return {**seated(.0, fingers("l", .25, .2)), "neck_bend": .05 * q}, left, mirrored(left)


def scaption(q):
    return seated(), raised(26 + 94 * q, 38), THIGH


def horizontal_abduction(q):
    return seated(.0, FLAT), raised(89, 88 - 84 * q), THIGH


def wrist_extension(q):
    a = rad(-58 + 122 * q)
    return seated(.24, FLAT), dict(U=(unit((.10, -.80, .60)), 1.5), F=((0, 0, 1), 2), T=((-1, 0, 0), .8),
                                   H=(np.cos(a) * FRONT + np.sin(a) * UP, 2.5)), THIGH


def overhead(q):
    a, back = rad(102 - 94 * q), np.array([-.6, 0, -.8])
    return seated(.0, FLAT), arm((.14, 1, .06), np.cos(a) * UP + np.sin(a) * back, np.cos(a) * back - np.sin(a) * UP), THIGH


def triceps(q):
    a = rad(44 + 148 * q)
    f = np.cos(a) * UP + np.sin(a) * FRONT + (.12, 0, 0)
    return seated(), arm((.20, -1, -.12), f, np.sin(a) * UP - np.cos(a) * FRONT), THIGH


# name of the clip: (task in ODRA, movement)
TASKS = dict(a2=("A2 - Reach to target 1", reach_1), a4=("A4 - Reach to target 2", reach_2),
             a6=("A6 - Wrist supination", supination), a7=("A7 - Bicep curl", curl),
             a9=("A9 - Shoulder abduction", abduction), a10=("A10 - Shoulder rotation", rotation),
             c1=("C1 - Shoulder shrug", shrug), c2=("C2 - Shoulder scaption", scaption),
             c3=("C3 - Shoulder abduction and adduction", horizontal_abduction),
             c4=("C4 - Wrist extension", wrist_extension), c5=("C5 - Overhead elbow extension", overhead),
             c6=("C6 - Triceps extension", triceps))
POSES = 17
ELBOW = (-.45, 2.05)
START = dict(c5=np.array([.5, -.07, 1.2, 2.0, -.72, 1.41, -.46, .22, -.16]))   # an arm that is already up


def solve_task(name):
    return solve(TASKS[name][1], POSES, start=START.get(name, REST), elbow=ELBOW)
