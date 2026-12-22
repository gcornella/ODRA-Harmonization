"""Write site/figures-data.js: the body, six movements, what a watch would record in each one,
three real ODRA recordings, and the twelve tasks of RehabSimUCI with a real signal each.

    python visualization/page_figures/make_data.py

The accelerometer is computed from the animation. The place and the orientation of the watch give
its acceleration, gravity is added, everything is turned into the axes of the watch, and a little
noise is added. The watch sits in the same place in all movements: on the back of the left
forearm, 3.5 cm from the wrist, with x toward the hand and z out of the screen.

The tasks of RehabSimUCI have no simulated signal. Each one shows four repetitions of a real
recording, and the animation follows their timing.
"""
import base64
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.signal import butter, filtfilt, find_peaks
from scipy.spatial.transform import Rotation

import body
from body import BIND_POSITION, BIND_ROTATION, JOINT, SKIN_INDEX, SKIN_WEIGHT, VERTICES
from movements import MOVEMENTS, hand_frame, solve
from tasks import TASKS, solve_task

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RATE = 50            # Hz
GRAVITY = 9.81       # m/s2
FINE = 8             # the acceleration is computed at 8 times the rate
SHAPES = 14          # number of shared shapes that carry the skin corrections
TRANSLATION = 250    # cm, full scale of the stored positions

# dataset, recording, task, channel used to find the repetitions, its sign, unit
RECORDINGS = (("IMU-EMG-RPE-Estimation", "Subject 1 trial5", "Bicep curl - 5 kg", "ax", -1, "g"),
              ("RehabSimUCI", "Subject 15", "C2 - Shoulder scaption", "ax", -1, "m/s²"),
              ("CaRa-ADL", "Subject 7 trial3", "Vacuuming", "ax", 1, "m/s²"))

# RehabSimUCI task: subject, channel used to find the repetitions, its sign, first of the four
# repetitions, and where the peak falls in the animation (0: start, .5: end of the way out).
# The last value was found by comparing the recording with the signal computed from the animation.
SEGMENTS = dict(
    a2=("Subject 18", "az", 1, 48, 0),
    a4=("Subject 18", "ax", 1, 28, 0.5),
    a6=("Subject 5", "az", 1, 17, 0),
    a7=("Subject 18", "ax", -1, 12, 0.5),
    a9=("Subject 5", "ax", -1, 2, 0.5),
    a10=("Subject 6", "az", -1, 29, 0.5),
    c1=("Subject 6", "ax", -1, 1, 0.5),
    c2=("Subject 19", "ax", -1, 12, 0.5),
    c3=("Subject 2", "ax", -1, 23, 0.5),
    c4=("Subject 22", "ax", -1, 9, 0.5),
    c5=("Subject 19", "ay", -1, 7, 0.5),
    c6=("Subject 2", "ax", -1, 11, 0))


class Binary:
    """All numbers of the figures in one block; every array is stored as [first byte, length]."""
    def __init__(self):
        self.data = b""

    def add(self, a):
        self.data += b"\0" * (-len(self.data) % 4)
        start = len(self.data)
        self.data += a.tobytes()
        return [start, int(a.size)]


def reduced_skin():
    """Four bones per vertex, with the joints of the face joined to the head."""
    face = {i for n, i in JOINT.items() if n.startswith("c_tongue") or n in (
        "c_jaw", "c_teeth", "c_jaw_null", "r_eye", "l_eye", "r_eye_null", "l_eye_null", "c_head_null")}
    index = np.where(np.isin(SKIN_INDEX, list(face)), JOINT["c_head"], SKIN_INDEX)
    weight = np.zeros((len(VERTICES), 127))
    np.add.at(weight, (np.arange(len(VERTICES))[:, None], index), SKIN_WEIGHT)
    top = np.argsort(-weight, 1)[:, :4]
    w = np.take_along_axis(weight, top, 1)
    w /= w.sum(1, keepdims=True)
    keep = w > 1 / 510
    used = np.unique(np.r_[top[keep], [JOINT[n] for n in ("l_lowarm_twist4_proc", "l_wrist", "r_wrist")]])
    new = np.zeros(127, int)
    new[used] = np.arange(len(used))
    w = np.round(w * 255).astype(int)
    w[:, 0] += 255 - w.sum(1)
    return used, new, new[np.where(keep, top, used[0])], w


def watch_place():
    rest = body.joints({})[1]
    elbow, wrist = rest[JOINT["l_lowarm"]], rest[JOINT["l_wrist"]]
    x = (wrist - elbow) / np.linalg.norm(wrist - elbow)
    z = -hand_frame(rest, "l")["N"]
    z -= z @ x * x
    z /= np.linalg.norm(z)
    y = np.cross(z, x)
    c = wrist - 3.5 * x
    ring = VERTICES[(np.abs((VERTICES - c) @ x) < 1.6) &
                    (np.linalg.norm(np.cross(VERTICES - c, x), axis=1) < 7)] - c
    a, b = ring @ y, ring @ z
    return dict(center=c + y * (a.max() + a.min()) / 2 + z * (b.max() + b.min()) / 2, x=x, y=y, z=z,
                ry=np.ptp(a) / 2, rz=np.ptp(b) / 2)


def grip(side, bone):
    """Where an object sits in the hand, in the rest pose."""
    rest = body.joints({})[1]
    f = hand_frame(rest, side)
    middle = (rest[JOINT[side + "_middle1"]] + rest[JOINT[side + "_ring1"]]) / 2
    return dict(bone=int(bone), o=(middle + f["N"] * 3.2 + f["H"] * 1.2).round(3).tolist(),
                **{k.lower(): f[k].round(4).tolist() for k in "HTN"})


def same_sign(q):
    """q and -q are the same rotation; choose the one next to the previous pose."""
    for i in range(1, len(q)):
        q[i][(q[i] * q[i - 1]).sum(-1) < 0] *= -1
    return q


def simulate(number, name, rotation, position, place, rng):
    """Time course and accelerometer of one movement. Every repetition differs a little in speed
    and size, and the end joins the start so that the animation can run without a stop."""
    _, n, circle, seconds, reps = MOVEMENTS[name]
    t = np.arange(int(round(reps * seconds * RATE))) / RATE
    length = len(t) / RATE
    w = 2 * np.pi / length

    def phase(t):      # counts repetitions: 0, 1, 2, ...
        return (reps * t / length + .10 * (np.sin(2 * w * t + number) - np.sin(number))
                + .06 * (np.sin(3 * w * t + 2 * number) - np.sin(2 * number)))

    def progress(t):   # q of the movement
        if circle:
            return phase(t) % 1
        size = 1 - .06 * (1 + np.sin(3 * w * t + number)) / 2
        return size * (1 - np.cos(2 * np.pi * phase(t))) / 2

    def smooth(v):
        if circle:
            return CubicSpline(np.arange(n + 1) / n, np.r_[v, v[:1]], bc_type="periodic")
        return CubicSpline(np.arange(n) / (n - 1), v)

    axes = np.stack([place["x"], place["y"], place["z"]], 1)
    sensor = place["center"] + place["z"] * (place["rz"] + .5)
    where = np.einsum("fij,j->fi", rotation, sensor) + position
    turn = Rotation.from_matrix(rotation @ axes).as_quat()
    for i in range(1, n):
        turn[i] *= np.sign(turn[i] @ turn[i - 1])

    edge = 40 * FINE
    step = 1 / (FINE * RATE)
    q = progress(np.arange(-edge, len(t) * FINE + edge) * step)
    acceleration = np.gradient(np.gradient(smooth(where)(q) / 100, step, axis=0), step, axis=0)
    to_world = Rotation.from_quat(smooth(turn)(q)).as_matrix()
    signal = np.einsum("fji,fj->fi", to_world, acceleration + [0, GRAVITY, 0])
    signal = filtfilt(*butter(2, 12 / (FINE * RATE / 2)), signal, axis=0)[edge:-edge:FINE]

    tremor = filtfilt(*butter(2, [2 / (RATE / 2), 9 / (RATE / 2)], "band"),
                      rng.normal(size=(3 * len(t), 3)), axis=0)[len(t):2 * len(t)]
    signal = signal + tremor / tremor.std(0) * .22 + rng.normal(size=signal.shape) * .13

    fine = np.linspace(0, length, 4000)
    marks = np.interp(np.arange(reps + 1), phase(fine), fine)
    return length, marks, progress(t) * (n if circle else n - 1), signal


def recording(dataset, stream, task, channel, sign, unit, summary):
    """One real recording at 50 Hz, with the peaks of its repetitions."""
    path = os.path.join(ROOT, "data", dataset + "-ODRAadjusted_%s.json")
    with open(path % "data", encoding="utf-8") as fh:
        d = json.load(fh)[stream][task]
    with open(path % "reps", encoding="utf-8") as fh:
        reps = json.load(fh)[stream][task]
    info = next(s for s in summary if s["key"] == dataset)
    fs = info["fs_hz"]
    v = np.array([d["ax"], d["ay"], d["az"]], float)
    n = v.shape[1]
    period = n / fs / reps
    m = sign * filtfilt(*butter(2, min(1.8 / period, .4 * fs) / (fs / 2)), v[("ax", "ay", "az").index(channel)])
    peaks, _ = find_peaks(m, distance=int(.5 * period * fs), prominence=.45 * np.ptp(np.percentile(m, [5, 95])))
    assert len(peaks) == reps, (dataset, stream, task, len(peaks), reps)
    if fs > 60:
        v = filtfilt(*butter(3, 20 / (fs / 2)), v)
    x = np.arange(0, n / fs, 1 / RATE)
    out = dict(dataset=dataset, cls=info["odra_class"], stream=stream, task=task, reps=reps, unit=unit, fs=round(fs),
               dur=round(n / fs, 2), peaks=[round(float(p / fs), 2) for p in peaks], axis=channel)
    return {**out, **{a: np.interp(x, np.arange(n) / fs, v[i]).round(3).tolist() for i, a in
                      enumerate(("ax", "ay", "az"))}}


def segment(name, data, labels):
    """Four repetitions of a real recording and the position of the animation at every sample."""
    subject, channel, sign, first, at = SEGMENTS[name]
    task = TASKS[name][0]
    d, reps = data[subject][task], labels[subject][task]
    v = np.array([d["ax"], d["ay"], d["az"]], float)
    n = v.shape[1]
    period = n / reps
    nyquist = RATE / 2
    m = sign * filtfilt(*butter(2, min(1.8 * RATE / period, 20) / nyquist), v[("ax", "ay", "az").index(channel)])
    peaks, _ = find_peaks(m, distance=int(.5 * period), prominence=.4 * np.ptp(np.percentile(m, [5, 95])))
    assert len(peaks) == reps, (task, subject, len(peaks), reps)
    ends = peaks[first:first + 6].astype(float)
    if name in ("a2", "a4"):   # the hand touches a puck twice in each repetition: use the two impacts
        hit = [int(p) - 8 + int(np.argmin(v[1, int(p) - 8:int(p) + 9])) for p in ends]
        half = []
        for a, b in zip(hit[:-1], hit[1:]):
            c = a + int(.3 * (b - a))
            half.append(c + int(np.argmin(v[1, c:a + int(.7 * (b - a))])))
        start, turn = (hit, half) if at == 0 else (half, hit[1:])
    else:
        start = [a + at * (b - a) for a, b in zip(ends[:-1], ends[1:])]
        turn = [(a + b) / 2 for a, b in zip(start[:-1], start[1:])]
    start, turn = np.array(start[:5], float), np.array(turn[:4], float)
    assert all(start[:-1] < turn) and all(turn < start[1:]), (name, start, turn)
    x = np.arange(int(round(start[0])), int(round(start[4])) + 1)
    knots = np.r_[np.c_[start[:-1], turn].ravel(), start[-1]]
    q = (1 - np.cos(np.pi * np.interp(x, knots, np.arange(9)))) / 2
    return dict(task=task, stream=subject, total=reps, whole=round(n / RATE, 1), reps=4, dur=round((len(x) - 1) / RATE, 2),
                marks=((start - start[0]) / RATE).round(3).tolist()), q, v[:, x].T


def solve_one(name):
    return solve_task(name) if name in TASKS else solve(*MOVEMENTS[name][:3])


def main():
    with ProcessPoolExecutor(6) as pool:
        names = [*MOVEMENTS, *TASKS]
        poses = dict(zip(names, pool.map(solve_one, names)))
    used, new, bone, weight = reduced_skin()
    place = watch_place()
    forearm = JOINT["l_lowarm_twist4_proc"]
    rng = np.random.default_rng(7)
    binary, clips = Binary(), {}

    # The skin corrections of all poses, written as a sum of a few shared shapes.
    moved = np.array([body.correction(p).ravel() for ps in poses.values() for p in ps])
    u, s, shapes = np.linalg.svd(moved, full_matrices=False)
    size = np.abs(shapes[:SHAPES]).max(1)
    amount = u[:, :SHAPES] * s[:SHAPES] * size / 127

    base = os.path.join(ROOT, "data", "RehabSimUCI-ODRAadjusted_%s.json")
    with open(base % "data", encoding="utf-8") as fh, open(base % "reps", encoding="utf-8") as fg:
        rehab, labels = json.load(fh), json.load(fg)

    first = 0
    for number, (name, ps) in enumerate(poses.items()):
        n = len(ps)
        rotation, position = (np.array(a) for a in zip(*(body.joints(p) for p in ps)))
        skin = rotation @ BIND_ROTATION
        shift = np.einsum("fnij,nj->fni", rotation, BIND_POSITION) + position
        turn = same_sign(Rotation.from_matrix(skin[:, used].reshape(-1, 3, 3)).as_quat().reshape(n, -1, 4))
        if name in TASKS:
            info, q, signal = segment(name, rehab, labels)
            info.update(loop=0, real=1)
            frame = q * (n - 1)
        else:
            _, _, circle, _, reps = MOVEMENTS[name]
            length, marks, frame, signal = simulate(number, name, skin[:, forearm], shift[:, forearm], place, rng)
            info = dict(loop=int(circle), dur=length, reps=reps, marks=marks.round(3).tolist())
        frames = np.concatenate([turn * 32767, shift[:, used] / TRANSLATION * 32767], -1)
        clips[name] = dict(n=n, **info,
                           frames=binary.add(np.round(frames).astype("<i2")),
                           morph=binary.add(amount[first:first + n].astype("<f4")),
                           pos=binary.add(np.round(frame * 1000).astype("<u2")),
                           sig=binary.add(np.round(signal * 100).astype("<i2")),
                           lo=round(float(signal.min()), 2), hi=round(float(signal.max()), 2))
        first += n
        print("%-8s %5.1f s, %2d repetitions, %5.1f to %4.1f m/s2" % (name, info["dur"], info["reps"], signal.min(), signal.max()))

    low, extent = VERTICES.min(0), np.ptp(VERTICES, 0).max()
    out = dict(
        mesh=dict(nv=len(VERTICES), nb=len(used), min=low.round(4).tolist(), size=float(extent),
                  v=binary.add(np.round((VERTICES - low) / extent * 65535).astype("<u2")),
                  f=binary.add(body.FACES.astype("<u2")), bi=binary.add(bone.astype("u1")),
                  bw=binary.add(weight.astype("u1")), k=SHAPES,
                  basis=binary.add(np.round(shapes[:SHAPES] / size[:, None] * 127).astype(np.int8)),
                  fs=RATE, tscale=TRANSLATION / 32767),
        watch=dict(bone=int(new[forearm]), c=place["center"].round(4).tolist(),
                   **{k: place[k].round(5).tolist() for k in "xyz"},
                   ry=round(float(place["ry"]), 3), rz=round(float(place["rz"]), 3)),
        hands={s: grip(s, new[JOINT[s + "_wrist"]]) for s in "lr"}, clips=clips)
    with open(os.path.join(ROOT, "site", "summary.json"), encoding="utf-8") as fh:
        summary = json.load(fh)["datasets"]
    out["real"] = [recording(*r, summary) for r in RECORDINGS]
    out["bin"] = base64.b64encode(binary.data).decode()
    path = os.path.join(ROOT, "site", "figures-data.js")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("window.ODRA_FIGURES=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print("site/figures-data.js, %.0f KB" % (os.path.getsize(path) / 1000))


if __name__ == "__main__":
    main()
