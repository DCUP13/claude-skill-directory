"""Curved muscle patches, skin attachment and independent volume deformation."""

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree

from .rig import interpolate, unit
from .rig import smoothstep as s


def cubic(q, values):
    return CubicSpline(np.linspace(0, 1, len(values)), values, bc_type="natural")(q)


def trapchart(u, t):
    # Medial and lateral attachments of a fan over the thoracic surface.
    y0 = cubic(
        u, [0.207, 0.279, 0.349, 0.405, 0.452, 0.486, 0.528, 0.576, 0.622, 0.669, 0.738]
    )
    y1 = cubic(
        u, [0.491, 0.502, 0.511, 0.521, 0.533, 0.548, 0.563, 0.579, 0.594, 0.614, 0.631]
    )
    x1 = cubic(
        u, [0.101, 0.124, 0.139, 0.148, 0.16, 0.18, 0.196, 0.208, 0.205, 0.195, 0.159]
    )
    x0 = 0.0003 + 0.0033 * np.exp(-(((u - 0.85) / 0.13) ** 2)) + 0.0008 * (1 - u)
    bow = cubic(
        u,
        [
            -0.018,
            -0.016,
            -0.012,
            -0.011,
            -0.008,
            -0.006,
            -0.006,
            -0.013,
            -0.019,
            -0.015,
            -0.012,
        ],
    )
    y = y0 * (1 - t) + y1 * t + bow * np.sin(np.pi * t)
    x = x0 + (x1 - x0) * t
    z = cubic(
        np.clip((y - 0.22) / 0.51, 0, 1),
        [
            -0.096,
            -0.107,
            -0.126,
            -0.146,
            -0.165,
            -0.172,
            -0.164,
            -0.137,
            -0.100,
            -0.085,
        ],
    )
    return np.stack([x, y, z + 0.51 * x * x], axis=-1)


def deltchart(u, t):
    # Curved mantle from the scapular spine, over the acromion and around to the clavicle.
    knots = (
        np.array(
            [
                [
                    [102, 492, -168],
                    [132, 515, -169],
                    [168, 536, -161],
                    [196, 564, -151],
                    [203, 597, -115],
                    [200, 618, -66],
                    [190, 615, -15],
                    [179, 594, 32],
                    [148, 563, 65],
                ],
                [
                    [145, 462, -161],
                    [177, 491, -161],
                    [210, 511, -154],
                    [232, 546, -141],
                    [247, 581, -108],
                    [248, 59e1, -66],
                    [242, 582, -10],
                    [219, 554, 20],
                    [183, 521, 51],
                ],
                [
                    [198, 445, -148],
                    [220, 46e1, -15e1],
                    [247, 487, -143],
                    [269, 503, -125],
                    [282, 524, -97],
                    [278, 543, -62],
                    [268, 526, -21],
                    [247, 513, 5],
                    [215, 48e1, 29],
                ],
                [
                    [255, 407, -143],
                    [268, 420, -145],
                    [285, 432, -139],
                    [298, 443, -121],
                    [303, 456, -92],
                    [301, 461, -66],
                    [293, 451, -37],
                    [27e1, 43e1, -10],
                    [248, 417, 0],
                ],
                [
                    [310, 362, -122],
                    [319, 356, -114],
                    [325, 351, -102],
                    [330, 344, -92],
                    [336, 34e1, -83],
                    [334, 345, -74],
                    [333, 35e1, -65],
                    [331, 357, -55],
                    [32e1, 364, -46],
                ],
            ],
            float,
        )
        * 0.001
    )
    profiles = CubicSpline(
        np.linspace(0, 1, knots.shape[1]), knots, axis=1, bc_type="natural"
    )(u[:, 0])
    return CubicSpline(
        np.linspace(0, 1, knots.shape[0]), profiles, axis=0, bc_type="natural"
    )(t[0]).transpose(1, 0, 2)


# Fit a continuous moving least squares cage to the actual mesh; seams are welded.
def cage(points, vertices, tree, indices):
    pts = points.reshape(-1, 3)
    d, i = tree.query(pts, k=22)
    i = indices[i]
    w = np.exp(-((d / 0.022) ** 2))
    # Local linear precision on a tangent patch, regularised in the normal direction.
    delta = (vertices[i] - pts[:, None, :]) / 0.022
    B = np.concatenate([np.ones(d.shape + (1,)), delta], axis=2)
    K = B.swapaxes(1, 2) * w[:, None, :]
    G = K @ B + np.diag([1e-10, 0.016, 0.016, 0.016])
    H = np.linalg.solve(G, K)[:, 0, :]
    H /= H.sum(1, keepdims=True)
    return csr_matrix(
        (H.astype("f").ravel(), (np.repeat(np.arange(len(i)), i.shape[1]), i.ravel())),
        shape=(len(i), len(vertices)),
    )


def faces(n, m):
    a = np.arange(n * m).reshape(n, m)[:-1, :-1].ravel()
    return np.concatenate(
        [
            np.stack((a, a + m, a + 1), axis=1),
            np.stack((a + 1, a + m, a + m + 1), axis=1),
        ]
    ).astype("I")


class Sheet:
    def __init__(self, rig, sign, typ):
        self.rig = rig
        self.sign = sign
        self.typ = typ
        self.side = 0 if sign > 0 else 1
        self.n = 99 if typ == 1 else 113
        self.m = 43 if typ == 1 else 39
        u, t = np.meshgrid(
            np.linspace(0, 1, self.n), np.linspace(0, 1, self.m), indexing="ij"
        )
        self.u, self.t = u.astype("f"), t.astype("f")
        self.fs = faces(*u.shape)
        pts = (deltchart if typ == 1 else trapchart)(u, t) * [sign, 1, 1]
        _, indices = np.unique(rig.vertices.round(5), axis=0, return_index=True)
        self.cage = cage(pts, rig.vertices, cKDTree(rig.vertices[indices]), indices)
        # Seven deltoid bands. Trapezius guides span the three anatomical regions.
        edges = (
            [0, 0.118, 0.24, 0.368, 0.563, 0.712, 0.862, 1]
            if typ == 1
            else [0, 0.177, 0.332, 0.454, 0.576, 0.704, 0.852, 1]
        )
        self.edges = np.array(edges)
        b = np.interp(u, edges, np.arange(8)).clip(0.0001, 6.9999)
        self.seg = b.astype(int)
        self.q = (b - self.seg).astype("f")
        self.taper = (np.sin(np.pi * t) ** 0.72).astype("f")
        self.fade = (
            s(u, 0, 0.05) * s(1 - u, 0, 0.06) * s(t, 0, 0.057) * s(1 - t, 0, 0.063)
        ).astype("f")
        self.rest = pts
        self.length = None

    def skin(self, k, bod):
        n, m = self.n, self.m
        u, t = self.u, self.t
        base = (self.cage @ bod[:, :6]).reshape(n, m, 6)
        normal = unit(base[:, :, 3:6])
        pp = base[:, :, :3].copy()
        arm = 7 + 9 * self.side
        md = interpolate(self.rig.positions, k)
        # The outer tendon slides with the scapular spine. Independently tracked shoulders.
        Q = interpolate(self.rig.scapula, k)[self.side]
        anchor = md[arm]
        c_rest = self.rig.joints[arm]
        shifted = ((self.rest - c_rest) @ Q.T) + anchor
        d = shifted - pp
        d -= normal * (normal * d).sum(2, keepdims=True)
        if self.typ == 2:
            # Blend medial attachments to moving spine and lateral attachments to scapula.
            drift = (0.43 * t**2 * (1.0 - 0.57 * s(u, 0.63, 0.98)))[:, :, None] * d
            pp += drift
        else:
            pp += ((1.0 - t) ** 2 * (1.0 - s(u, 0.31, 0.64)) * 0.36)[:, :, None] * d
        # Reproject offsets on curved shoulder and smooth the transitional fascia.
        pp += (
            normal
            * (
                0.0011
                + np.minimum(0.003, np.sum((pp - base[:, :, :3]) ** 2, axis=2) * 3.5)
            )[:, :, None]
        )
        return pp, normal

    def frame(self, k, bod):
        v, nrm = self.skin(k, bod)
        t, u = self.t, self.u
        d = np.diff(v, axis=1)
        lens = np.sqrt(np.sum(d * d, axis=-1)).sum(1)
        L = np.array([np.average(lens[self.seg[:, 0] == i]) for i in range(7)])
        self.length = L
        if not hasattr(self, "ref"):
            self.ref = L.copy()
        strain = np.clip(np.log(self.ref / L), -0.36, 0.47)
        # Local thickness responds inversely to length. Neighbours share only a thin fascia.
        eps = strain[self.seg].astype("f")
        shared = gaussian_filter1d(eps, 3.2, axis=0)
        bulk = np.exp(0.58 * eps + 0.23 * shared)
        q = self.q
        belly = np.sin(np.pi * q) ** 1.65
        if self.typ == 1:
            A = 0.0038 + 0.0039 * np.sin(np.pi * u) ** 2
            side = 0.0062 + 0.0101 * np.exp(-(((u - 0.51) / 0.27) ** 2))
        else:
            A = 0.0023 + 0.0014 * s(u, 0.51, 0.93)
            side = 0.0039 + 0.009 * s(u, 0.46, 0.91)
        # A change in length shifts the belly towards the centre of its own origin-to-insertion path.
        tau = t + (0.15 * eps + 0.052 * (u - 0.47)) * np.sin(2 * np.pi * t)
        peaking = np.power(np.sin(np.pi * np.clip(tau, 0.001, 0.999)), 0.89)
        radial = (side + A * (0.20 + 0.8 * belly)) * peaking * bulk
        v += ((radial + 0.0013) * self.fade - 0.0008 * (1 - self.fade))[
            :, :, None
        ] * nrm
        # Smoothing at the interfascicular grooves, while retaining discrete volumes.
        v = gaussian_filter(
            v, (1.32, 1.31 if self.typ == 1 else 0.87, 0), mode="nearest"
        )
        du = np.gradient(v, axis=0)
        dt = np.gradient(v, axis=1)
        nv = unit(np.cross(dt, du))
        nv *= np.where((nv * nrm).sum(2, keepdims=True) > 0, 1.0, -1.0)
        nv = unit(nv * 0.75 + nrm * 0.25)
        uv = np.stack((u, t, self.q + self.seg), axis=-1)
        return (
            np.concatenate(
                [v, nv, uv, np.full(u.shape + (1,), self.typ, "f"), eps[:, :, None]],
                axis=2,
            )
            .reshape(-1, 11)
            .astype("f")
        )
