"""The six movements of the page, written as targets for the arms and legs and solved with
inverse kinematics. The watch arm is the left one.

A movement is a function of q. In the squat, the curl, the flexion, the reach and hanging
clothes, q goes from 0 (start) to 1 (end of the way out). In wiping, q goes once around the circle.
"""
import numpy as np
from scipy.optimize import least_squares

from body import JOINT, LIMITS, joints

rad = np.radians
ARM = ["clavicle_ry", "clavicle_rz", "uparm_ry", "uparm_rz", "uparm_twist", "elbow_bend", "lowarm_twist",
       "wrist_ry", "wrist_rz"]
REST = np.array([0, 0, -.6, 0, 0, .2, 0, 0, 0])
STIFFNESS = np.array([.25, .4, .02, .02, .05, .01, .05, .12, .12])


def unit(v):
    return np.asarray(v, float) / np.linalg.norm(v)


def hand_frame(position, side):
    """Directions of the upper arm (U), forearm (F), fingers (H), thumb side (T) and palm (N),
    and the places of the wrist (W) and the shoulder (S)."""
    at = lambda n: position[JOINT[side + "_" + n]]
    fingers, thumb = unit(at("middle1") - at("wrist")), unit(at("index1") - at("pinky1"))
    palm = np.cross(fingers, thumb) * (1 if side == "l" else -1)
    return dict(U=unit(at("lowarm") - at("uparm")), F=unit(at("wrist") - at("lowarm")),
                H=fingers, T=thumb, N=unit(palm), W=at("wrist"), S=at("uparm"))


def solve_arm(pose, side, target, previous, elbow=(0, 2.45)):
    names = [side + "_" + a for a in ARM]
    low = np.array([LIMITS.get(n, (-3, 3))[0] - 1e-3 for n in names])
    high = np.array([LIMITS.get(n, (-3, 3))[1] + 1e-3 for n in names])
    low[2], low[5], high[5] = -1.15, *elbow

    def error(x):
        frame = hand_frame(joints({**pose, **dict(zip(names, x))})[1], side)
        parts = [STIFFNESS * (x - REST), .03 * (x - previous)]
        for key, (value, weight) in target.items():
            parts.append(weight * (frame[key] - np.asarray(value, float)) / (10 if key in "WS" else 1))
        return np.concatenate(parts)

    x = least_squares(error, np.clip(previous, low + 1e-6, high - 1e-6), bounds=(low, high), max_nfev=25).x
    return dict(zip(names, x)), x


def solve_legs(up, forward, bend, ankle=None):
    """Feet flat on the floor in their rest place, hips moved up and forward by so many cm."""
    rest = joints({})[1]
    names = ["%s_%s" % (s, a) for s in "lr" for a in ("upleg_rz", "upleg_ry", "knee_bend", "foot_bend")]
    pose = {"root_ty": up / 10, "root_tz": forward / 10, "spine_bend0": bend * .6, "spine_bend1": bend * .4}
    foot = {s: rest[JOINT[s + "_foot"]] + (0 if ankle is None else np.array([0, 0, ankle])) for s in "lr"}
    sole = {s: unit(rest[JOINT[s + "_ball"]] - rest[JOINT[s + "_foot"]]) for s in "lr"}

    def error(x):
        p = joints({**pose, **dict(zip(names, x))})[1]
        parts = [.005 * x]
        for s in "lr":
            parts += [(p[JOINT[s + "_foot"]] - foot[s]) / 5,
                      unit(p[JOINT[s + "_ball"]] - p[JOINT[s + "_foot"]]) - sole[s]]
        return np.concatenate(parts)

    start = np.array([-1, 0, 1.5, -.3] * 2) * min(1, abs(up) / 45 + .01)
    return {**pose, **dict(zip(names, least_squares(error, start).x))}


def fingers(side, close, thumb):
    pose = {"%s_%s%d_rz" % (side, f, j): close * k for f in ("index", "middle", "ring", "pinky")
            for j, k in ((1, 1.0), (2, 1.15), (3, .7))}
    return {**pose, side + "_thumb2_rz": thumb * .6, side + "_thumb3_rz": thumb * .6}


def mirrored(target):
    return {k: ((-v[0], v[1], v[2]), w) for k, (v, w) in target.items()}


FIST = {**fingers("l", 1.25, .7), **fingers("r", 1.25, .7)}
OPEN = {**fingers("l", .25, .2), **fingers("r", .25, .2)}
OPEN_R = fingers("r", .25, .2)
HANGING = mirrored(dict(U=((.20, -1, .02), 1), F=((.14, -1, .16), 1), T=((0, 0, 1), .4)))   # beside the body, clear of the thigh


# Each movement returns the body pose, the target of the left arm and the target of the right arm.
def squat(q):
    a = rad(12 + q * 76)
    t = dict(U=((.12, -np.cos(a), np.sin(a)), 1.5), F=((-.05, -np.cos(a), np.sin(a)), 1.5), N=((-.6, -.5, 0), .3))
    return {**solve_legs(-40 * q, -17 * q, .05 + .55 * q), **OPEN, "neck_bend": -.25 * q}, t, mirrored(t)


def curl(q):
    a = rad(35 + q * 77)   # stops before the weights reach the hips
    t = dict(U=(unit((.17, -1, .06)), 1.5), F=(unit((.07, -np.cos(a), np.sin(a))), 1.5), N=((0, np.sin(a), np.cos(a)), .8))
    return FIST, t, mirrored(t)


def flexion(q):
    a, c, s = rad(8 + q * 122), np.cos(rad(88)), np.sin(rad(88))
    d = unit((np.sin(a) * c + .05 + .13 * (1 - q), -np.cos(a), np.sin(a) * s))   # starts clear of the thigh
    return OPEN, dict(U=(d, 1.5), F=(d, 1.5), T=((np.cos(a) * c * .2, np.sin(a), np.cos(a)), .5)), HANGING


def reach(q):
    left = dict(W=((9 + 12 * q, 80 + 9 * np.sin(np.pi * q), 23 + 38 * q), 6), H=((.05, -.18, 1), .6),
                N=((-.15, -1, 0), .6))
    right = dict(W=((-15, 79, 24), 5), N=((.1, -1, 0), .5), H=((.45, -.1, 1), .5))
    return {**solve_legs(-40.5, -2, .02 + .50 * q, ankle=36), **OPEN, "neck_bend": .15}, left, right


def bent_arm(wrist, pole):
    """Directions of the left upper arm and forearm that put the wrist there, with the shoulder
    at rest and the elbow falling toward the pole."""
    p = joints({})[1]
    shoulder, elbow, rest = (p[JOINT["l_" + n]] for n in ("uparm", "lowarm", "wrist"))
    a, b = np.linalg.norm(elbow - shoulder), np.linalg.norm(rest - elbow)
    line = np.asarray(wrist, float) - shoulder
    d = min(np.linalg.norm(line), .985 * (a + b))
    line = unit(line)
    along = (a * a + d * d - b * b) / (2 * d)
    side = unit(np.asarray(pole, float) - line * (line @ np.asarray(pole, float)))
    upper = line * along + side * np.sqrt(max(a * a - along * along, 0))
    return unit(upper), unit(line * d - upper)


def hang(q):
    """Both hands lift a shirt from a basket to a clothesline."""
    wrist = (17 - 2 * q, 104 + 73 * q, 30 + 7 * np.sin(np.pi * q) + 3 * q)
    upper, forearm = bent_arm(wrist, (.5, -1, -.1))
    left = dict(W=(wrist, 6), U=(upper, 1.5), F=(forearm, 1.5), N=((-.45, -.6, .55), .35))
    return {**fingers("l", .8, .6), **fingers("r", .8, .6), "neck_bend": .25 - .55 * q}, left, mirrored(left)


def wipe(q):
    a = 2 * np.pi * q
    wrist = (19 + 10 * np.cos(a), 143 + 8 * np.sin(a), 43)
    upper, forearm = bent_arm(wrist, (.45, -1, -.1))
    left = dict(W=(wrist, 6), U=(upper, 1.5), F=(forearm, 1.5), N=((0, 0, 1), .9),
                H=((-.15 + .12 * np.cos(a), 1, .1), .6))
    return {**fingers("l", .08, .1), **OPEN_R, "spine_twist0": -.04 * np.cos(a)}, left, HANGING


# name: (movement, number of poses, goes around in a circle, seconds per repetition, repetitions)
MOVEMENTS = dict(squat=(squat, 13, False, 2.8, 8), curl=(curl, 17, False, 2.4, 8),
                 flexion=(flexion, 17, False, 3.0, 8), reach=(reach, 15, False, 2.4, 8),
                 hang=(hang, 17, False, 3.0, 8), wipe=(wipe, 24, True, 1.7, 10))


def solve(movement, n, circle=False, start=REST, elbow=(0, 2.45)):
    """Solve one movement and remove the small jumps of the solver. Returns a list of poses.
    start: first guess for the left arm; elbow: limits of its bend (-.45 is a straight arm)."""
    last = {"l": start, "r": REST}
    for _ in range(2 if circle else 1):   # the second round closes the circle
        poses = []
        for i in range(n):
            pose, left, right = movement(i / n if circle else i / (n - 1))
            pose = dict(pose)
            for side, target in (("l", left), ("r", right)):
                arm, last[side] = solve_arm(pose, side, target, last[side], elbow)
                pose.update(arm)
            poses.append(pose)
    names = sorted({k for p in poses for k in p})
    values = np.array([[p.get(k, 0) for k in names] for p in poses])
    if circle:
        f = np.fft.rfft(values, axis=0)
        f[3:] = 0
        values = np.fft.irfft(f, n, axis=0)
    else:
        x = np.linspace(-1, 1, n)
        values = np.polynomial.chebyshev.chebval(x, np.polynomial.chebyshev.chebfit(x, values, 4)).T
    return [dict(zip(names, v)) for v in values]
