"""Retarget reviewed rear-view shoulder tracks to the demonstration mesh."""

from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import coo_matrix
from scipy.spatial.transform import Rotation

ASSETS = Path(__file__).resolve().parents[2] / "assets" / "shoulder3d"


def smoothstep(x, low, high):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    return v / np.maximum(1e-12, np.linalg.norm(v, axis=-1, keepdims=True))


def rot(z, x=0, y=0):
    angles = np.stack(np.broadcast_arrays(z, x, y), axis=-1)
    return Rotation.from_euler("zxy", angles, degrees=True).as_matrix()


def aim(a, b):
    a, b = np.broadcast_arrays(unit(a), unit(b))
    axis = np.cross(a, b)
    dot = np.sum(a * b, axis=-1)
    # Provide a stable axis for the antiparallel case.
    alternate = np.cross(
        a, np.where((abs(a[..., 0]) < 0.75)[..., None], [1, 0, 0], [0, 1, 0])
    )
    axis = np.where(
        ((np.linalg.norm(axis, axis=-1) < 1e-8) & (dot < 0))[..., None], alternate, axis
    )
    return Rotation.from_rotvec(
        unit(axis) * np.arccos(np.clip(dot, -1, 1))[..., None]
    ).as_matrix()


def interpolate(array, frame):
    low = int(frame)
    fraction = frame - low
    if fraction <= 1e-8 or low >= len(array) - 1:
        return array[low]
    return array[low] * (1 - fraction) + array[low + 1] * fraction


def skin_weights_and_motion(P, F, p, angles):
    """Fit a 24-joint A-pose skeleton and skin weights to the Mint mesh."""
    s = smoothstep
    n = len(p)
    mid = p[:, :2].mean(axis=1)
    pel = p[:, 4:6].mean(axis=1)
    angle = np.rad2deg(np.arctan2(pel[:, 0] - mid[:, 0], pel[:, 1] - mid[:, 1]))
    X, Y, Z = P.T
    A = np.abs(X)
    I = np.broadcast_to(np.eye(3), (n, 3, 3))
    names = []
    parent = []
    xyz = []
    gr = []

    def add(name, q, par=None, g=None):
        i = len(names)
        names.append(name)
        parent.append(par)
        xyz.append(np.array(q, dtype=float))
        h = gr[par] if par is not None else I
        g = g if g is not None else h
        gr.append(g)
        return i

    hips = add("Hips", [0, 0.017, -0.019])
    lo = add("Spine", [0, 0.126, -0.018], hips, rot(-0.23 * angle))
    mi = add("Spine1", [0, 0.273, -0.026], lo, rot(-0.52 * angle))
    thor = add("Spine2", [0, 0.41, -0.034], mi, rot(-angle))
    neck = add("Neck", [0, 0.63, -0.026], thor, rot(-0.78 * angle))
    head = add("Head", [0, 0.721, -0.017], neck, rot(-0.43 * angle))
    W = np.zeros((len(P), 32))
    W[:, hips] = 1.0

    def transition(origin, dest, alpha):
        share = W[:, origin] * alpha
        W[:, origin] -= share
        W[:, dest] += share

    for start, stop, id in [
        (0.076, 0.199, lo),
        (0.192, 0.344, mi),
        (0.327, 0.454, thor),
        (0.591, 0.688, neck),
        (0.67, 0.749, head),
    ]:
        t = s(Y, start, stop)
        if id >= neck:
            t *= 1 - s(A, 0.055, 0.13)
        transition(id - 1, id, t)

    for k, (side, sign) in enumerate([("Left", 1), ("Right", -1)]):
        x = X * sign
        a = np.array([sign * 0.209, 0.519, -0.048])
        e = np.array([sign * 0.332, 0.296, -0.073])
        w = np.array([sign * 0.461, 0.101, -0.008])
        # The rest orientation already includes 29 degrees of shoulder abduction.
        u = angles[:, k]
        height = np.clip((np.degrees(u) - 25.0) / 65.0, -0.24, 1)
        sideRot = rot(-angle + sign * 11.5 * height)
        clav = add(side + "Shoulder", [0.035 * sign, 0.552, -0.018], thor, sideRot)
        direction = np.stack(
            [sign * np.sin(u), -np.cos(u), 0.005 + 0.14 * height], axis=1
        )
        armRot = aim(e - a, direction)
        arm = add(side + "Arm", a, clav, armRot)
        foreRot = armRot @ rot(np.zeros(n), -5 - 3 * height, 0)
        elbow = add(side + "ForeArm", e, arm, foreRot)
        hand = add(side + "Hand", w, elbow)
        add(side + "HandTip", [sign * 0.539, -0.082, 0.022], hand)
        thigh = add(side + "UpLeg", [sign * 0.107, 0.017, -0.013], hips, I)
        knee = add(side + "Leg", [sign * 0.135, -0.396, -0.018], thigh)
        foot = add(side + "Foot", [sign * 0.17, -0.833, -0.049], knee)
        toe = add(side + "ToeBase", [sign * 0.188, -0.919, 0.075], foot)
        # Soft territories based on the arm axis. Extra smoothness at the deltoid and armpit.
        t = (P - a) @ unit(e - a)
        d = (P - e) @ unit(w - e)
        # Gradual load transfer across the posterior axillary fold.
        axilla = np.interp(
            Y,
            [0.15, 0.27, 0.32, 0.356, 0.4, 0.455, 0.58, 0.655],
            [0.217, 0.205, 0.207, 0.21, 0.209, 0.203, 0.207, 0.211],
        )
        width = np.interp(
            Y,
            [0.15, 0.27, 0.33, 0.388, 0.482, 0.637],
            [0.044, 0.048, 0.053, 0.067, 0.085, 0.076],
        )
        armMask = (
            s(x, axilla - width, axilla + width)
            * (1 - s(Y, 0.584, 0.663))
            * s(Y, -0.198, -0.138)
        )
        armMask *= np.maximum(s(Y, 0.219, 0.376), s(x, 0.199, 0.277))
        shoulder = s(x, 0.04, 0.161) * s(Y, 0.354, 0.552) * (1 - s(Y, 0.61, 0.704))
        W[:, :] *= (1.0 - armMask[:, None]) * (1.0 - shoulder[:, None])
        W[:, clav] = shoulder * (1.0 - armMask)
        W[:, arm] = armMask
        transition(arm, elbow, s(t, 0.210, 0.301))
        transition(elbow, hand, s(d, 0.192, 0.275))
        # Shorts and hip are separate from the nearby hand.
        z = s(x, -0.016, 0.016) * (1.0 - s(Y, -0.123, 0.068)) * (1 - s(x, 0.27, 0.35))
        W *= 1.0 - z[:, None]
        W[:, thigh] += z
        transition(thigh, knee, 1 - s(Y, -0.474, -0.346))
        transition(knee, foot, 1 - s(Y, -0.872, -0.795))
        transition(foot, toe, s(Z, 0.051, 0.108))
    # Diffuse over welded adjacency to eliminate seams at UV boundaries.
    _, inv = np.unique(P.round(5), axis=0, return_inverse=True)
    inv = inv.ravel()
    G = inv[F]
    ii, jj = G.ravel(), np.roll(G, 1, axis=1).ravel()
    M = coo_matrix((np.ones(len(ii)), (ii, jj)), shape=(inv.max() + 1,) * 2).tocsr()
    M = M + M.T
    D = coo_matrix((np.ones(len(inv)), (inv, np.arange(len(inv))))).tocsr()
    val = D @ W / np.maximum(1, D.sum(1).A)
    for j in range(3):
        val = 0.60 * val + 0.40 * (M @ val) / np.maximum(1, M.sum(1).A)
    W = val[inv]
    weights = W[:, : len(names)]
    idx = np.argsort(-weights, axis=1)[:, :4]
    wt = np.take_along_axis(weights, idx, axis=1)
    wt /= np.maximum(1.0e-12, wt.sum(1, keepdims=True))
    assert np.isfinite(wt).all() and wt.min() >= 0 and np.allclose(wt.sum(1), 1)
    joints = np.array(xyz)
    g = np.array(gr).transpose(1, 0, 2, 3)
    mov = np.tile(joints[None], (n, 1, 1))
    for j, pr in enumerate(parent):
        if pr is not None:
            mov[:, j] = mov[:, pr] + g[:, pr] @ (joints[j] - joints[pr])
    return joints, g, mov, idx, wt


class ShoulderRig:
    def __init__(self, pose):
        with np.load(ASSETS / "mesh.npz", allow_pickle=False) as asset:
            self.mesh = dict(asset)
        self.vertices = self.mesh["body"]
        self.faces = self.mesh["faces"]
        _, self.welded = np.unique(self.vertices.round(5), axis=0, return_inverse=True)
        self.welded = self.welded.ravel()
        smoothed = gaussian_filter1d(pose, 0.75, axis=0, mode="nearest")
        arms = smoothed[:, 2:4] - smoothed[:, :2]
        angles = np.arctan2(np.abs(arms[:, :, 0]), arms[:, :, 1])
        self.joints, self.rotation, self.positions, self.indices, self.weights = (
            skin_weights_and_motion(
                self.vertices,
                self.faces,
                smoothed,
                angles,
            )
        )
        self.matrix = np.zeros((*self.rotation.shape[:2], 3, 4), dtype=np.float32)
        self.matrix[..., :3] = self.rotation
        self.matrix[..., 3] = (
            self.positions - (self.rotation @ self.joints[..., None])[..., 0]
        )
        tiers = self.mesh["scapula_axes"]
        onset, share, limit = self.mesh["rhythm"]
        elevation = smoothed[:, :2, 1].mean(1, keepdims=True) - smoothed[:, :2, 1]
        scale = np.median(np.linalg.norm(smoothed[:, 1] - smoothed[:, 0], axis=1))
        elevation = np.clip(elevation / scale * 46, -8, 8)
        upward = np.clip((np.degrees(angles) - 10.7 - onset) * share, 0, limit)
        forward = 3.7 * (1 - np.clip(angles / (np.pi / 2), 0, 1))
        scapula = np.broadcast_to(np.eye(3), (*angles.shape, 3, 3)).copy()
        for j, amount in enumerate((upward, elevation, forward)):
            vector = np.radians(amount)[..., None] * tiers[:, j]
            scapula = scapula @ Rotation.from_rotvec(
                vector.reshape(-1, 3)
            ).as_matrix().reshape(scapula.shape)
        self.scapula = self.rotation[:, 3, None] @ scapula

    def body_at(self, frame):
        matrix = (
            interpolate(self.matrix, frame)[self.indices]
            * self.weights[..., None, None]
        ).sum(1)
        points = (matrix[..., :3] @ self.vertices[..., None])[..., 0] + matrix[..., 3]
        a, b, c = points[self.faces].transpose(1, 0, 2)
        face_normals = np.cross(b - a, c - a)
        normals = np.array(
            [
                np.bincount(self.welded[self.faces].ravel(), weights=np.repeat(col, 3))[
                    self.welded
                ]
                for col in face_normals.T
            ]
        ).T
        return np.column_stack(
            [
                points,
                unit(normals),
                self.vertices,
                np.full(len(points), 120.0),
                np.ones(len(points)),
            ]
        ).astype("f")

    def bones_at(self, frame):
        mesh = self.mesh
        rotation = interpolate(self.rotation, frame)
        positions = interpolate(self.positions, frame)
        scapula = interpolate(self.scapula, frame)
        bone = mesh["bones"]
        group = mesh["bone_groups"]
        data = np.zeros((len(bone), 11), dtype="f")
        data[:, 6:9] = bone
        data[:, 9] = group
        data[:, 10] = mesh["bone_tint"]

        def place(ids, transform, origin, target):
            mask = np.isin(group, ids)
            data[mask, :3] = (bone[mask] - origin) @ transform.T + target
            data[mask, 3:6] = mesh["bone_normals"][mask] @ np.linalg.inv(transform)

        torso = rotation[3]
        place(
            [3, 4, 5, 6, 7, 19],
            torso @ np.diag([1.315, 1.131, 1.21]),
            [0.0, 1.315, 0.075],
            positions[3] + torso @ [0.0, 0.109, -0.014],
        )
        for side in (0, 1):
            arm = 7 + side * 9
            origin = mesh["anchors"][side]
            place(
                [12 - side],
                scapula[side] @ np.diag([1.233, 1.22, 1.165]),
                origin,
                positions[arm] + [-0.009 * (1 - 2 * side), 0.0, -0.012],
            )
            place(
                [14 - side],
                rotation[arm - 1] @ np.diag([1.27, 1.05, 1.15]),
                origin,
                positions[arm],
            )
            aim_arm = aim(
                mesh["anchors"][side + 2] - origin, positions[arm + 1] - positions[arm]
            )
            place(
                [16 - side],
                aim_arm @ np.diag([1.15, 0.945, 1.14]),
                origin,
                positions[arm],
            )
        return data
