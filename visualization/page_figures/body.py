"""Pose the MHR body model (Momentum Human Rig, Meta, Apache-2.0) with numpy.

Units are centimeters. y points up, z points forward and +x is the left side of the person.
The two asset files are not part of this repository; see README.md for where to get them.
"""
import os

import numpy as np

ASSETS = os.environ.get("MHR_ASSETS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets"))
rig = np.load(os.path.join(ASSETS, "rig.npz"))
mesh = np.load(os.path.join(ASSETS, "lod3.npz"))

JOINTS = [str(n) for n in rig["joint_names"]]
JOINT = {n: i for i, n in enumerate(JOINTS)}
PARENTS = rig["joint_parents"]
PARAMETERS = [str(n) for n in rig["parameter_names"]]
PARAMETER = {n: i for i, n in enumerate(PARAMETERS)}
TRANSFORM = rig["parameter_transform"].astype(float)
LIMITS = {PARAMETERS[i]: (float(a), float(b)) for i, a, b in
          zip(rig["limit_parameter_index"], rig["limit_min"], rig["limit_max"])}

FACES = mesh["faces"]
SKIN_INDEX = mesh["skin_indices"]
SKIN_WEIGHT = mesh["skin_weights"].astype(float)
# The mean body, changed a little along the first two shape directions.
VERTICES = mesh["base_shape"].astype(float) - 1.0 * mesh["shape_vectors"][0] - 0.5 * mesh["shape_vectors"][1]


def quaternion_matrix(q):
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w),
                     2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
                     2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
                    -1).reshape(q.shape[:-1] + (3, 3))


def euler_matrix(r):
    """Rotation about x, then y, then z, for an array of angles (n, 3) in radians."""
    (cx, cy, cz), (sx, sy, sz) = np.cos(r.T), np.sin(r.T)
    return np.stack([cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx,
                     sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx,
                     -sy, cy * sx, cy * cx], -1).reshape(-1, 3, 3)


OFFSETS = rig["joint_offsets"].astype(float)
PREROTATION = quaternion_matrix(rig["joint_prerotations"].astype(float))
_bind = rig["inverse_bind_pose"].astype(float)
BIND_ROTATION = quaternion_matrix(_bind[:, 3:7]) * _bind[:, 7, None, None]
BIND_POSITION = _bind[:, :3]

# Pose corrections: a sparse layer from the joint rotations to 3000 shapes that fix the skin.
_corrective = np.zeros((3000, 750), np.float32)
_corrective[tuple(rig["0.sparse_indices"])] = rig["0.sparse_weight"]
_shapes = mesh["corrective_blendshapes"].reshape(3000, -1)


def joint_parameters(pose):
    v = np.zeros(len(PARAMETERS))
    for name, value in pose.items():
        v[PARAMETER[name]] = value
    return (TRANSFORM @ v).reshape(-1, 7)


def joints(pose):
    """Global rotation (127, 3, 3) and position (127, 3) of every joint for {parameter: value}."""
    p = joint_parameters(pose)
    local = PREROTATION @ euler_matrix(p[:, 3:6]) * (2.0 ** p[:, 6])[:, None, None]
    offset = OFFSETS + p[:, :3]
    rotation, position = np.empty_like(local), np.empty_like(offset)
    for i, a in enumerate(PARENTS):
        if a < 0:
            rotation[i], position[i] = local[i], offset[i]
        else:
            rotation[i], position[i] = rotation[a] @ local[i], rotation[a] @ offset[i] + position[a]
    return rotation, position


def correction(pose):
    """How far each vertex moves in the rest pose to keep the skin natural in this pose."""
    r = euler_matrix(joint_parameters(pose)[2:, 3:6])
    x = np.concatenate([r[:, :, 0], r[:, :, 1]], 1)
    x[:, 0] -= 1
    x[:, 4] -= 1
    return (np.maximum(_corrective @ x.ravel().astype(np.float32), 0) @ _shapes).reshape(-1, 3)
