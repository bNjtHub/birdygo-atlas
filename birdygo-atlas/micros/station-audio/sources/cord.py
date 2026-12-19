"""Nominal Micverve cable path, in millimetres. The TPU bore is a separate setting."""

import numpy as np
from scipy.interpolate import CubicSpline


def curve(points):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    return CubicSpline(d, points)(np.linspace(0, d[-1], int(d[-1] * 4) + 1))


def route():
    p = [
        [1, -31, 14.6],
        [2.78, -36.29, 15.7],
        [5.48, -38.49, 16.98],
        [11.43, -38.29, 19.42],
        [15.2, -32.97, 21.3],
        [15.17, -25.77, 23.69],
        [20.1, -16.34, 25.93],
    ]

    def lane(i):
        a = np.deg2rad(240 - i * 60)
        return 23.6 + 4.5 * np.cos(a), 29.77 + 4.4 * np.sin(a)

    levels = [lane(i) for i in range(6)]
    for i, (r, z) in enumerate(levels):
        r2 = [21, 21, 21, 25.8, 25.8, 25.8][i]
        z2 = [25, 29.3, 33.6, 33.6, 29.3, 25][i] + 0.37
        p.extend([[r, -7.5, z], [r2, 4, z2]])
        p.extend([[r2 * np.cos(t), 18 + r2 * np.sin(t), z2] for t in np.linspace(0, np.pi, 13)])
        p.extend([[-r2, 4, z2], [-r, -7.5, z]])
        if i < 5:
            for t in np.linspace(0, np.pi, 13)[1:-1]:
                rr, h = lane(i + t / np.pi)
                p.append([-rr * np.cos(t), -7.5 - rr * np.sin(t), h])
    p.extend(
        [
            [-23.71, -19.81, 24.95],
            [-17.76, -26.12, 24.92],
            [-11.54, -32.01, 22.37],
            [-6.47, -36.25, 17.35],
            [-3.46, -42.04, 15.23],
            [-3, -48, 14.6],
            [-3, -55, 14.6],
            [-3, -65, 14.6],
        ]
    )
    dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    sp = CubicSpline(dist, p)
    samples = np.linspace(0, dist[-1], 16000)
    radius = np.linalg.norm(sp(samples, 1), axis=1) ** 3 / np.maximum(
        np.linalg.norm(np.cross(sp(samples, 1), sp(samples, 2)), axis=1), 1e-10
    )
    assert radius.min() > 6.6
    wire = curve(p)
    wire[wire[:, 1] < -51, ::2] = [-3, 14.6]
    d = np.linalg.norm(np.diff(wire, axis=0), axis=1).sum()
    low = (1500 - d + 65 + 58 - 9 * np.pi / 2 - 15.2 * np.pi - 4) / 2

    points = [[-3, -65, 14.6], [-3, -95, 14.6], [-3, -low + 7, 14.6], [-3, -low, 14.6]]
    points.extend(
        [
            [-3 + 3 * t / np.pi, -low - 15.2 * np.sin(t), 29.8 - 15.2 * np.cos(t)]
            for t in np.linspace(0, np.pi, 19)[1:]
        ]
    )
    points.extend([[0, -low + 7, 45], [0, -90, 45]])
    points.extend(
        [[0, -58 + 9 * np.sin(t), 54 - 9 * np.cos(t)] for t in np.linspace(0, np.pi / 2, 9)]
    )
    points.append([0, -49, 58])
    outer = curve(points)
    return wire, outer


def tube(wire):
    # Frames follow the tangent and avoid twisting on the straight portions.
    path = wire[::12]
    if not np.allclose(path[-1], wire[-1]):
        path = np.vstack((path, wire[-1]))
    tangents = np.gradient(path, axis=0)
    tangents /= np.linalg.norm(tangents, axis=1)[:, None]
    right = np.array([1.0, 0, 0])
    angles = np.arange(12) * np.pi / 6
    rings = []
    for pos, tangent in zip(path, tangents):
        up = np.cross(tangent, right)
        up /= np.linalg.norm(up)
        right = np.cross(up, tangent)
        rings.append(pos + 1.15 * (np.outer(np.cos(angles), right) + np.outer(np.sin(angles), up)))
    a = np.asarray(rings)
    b = np.roll(a, -1, axis=1)
    return np.stack((a[:-1], b[:-1], a[1:], a[1:], b[:-1], b[1:]), axis=2).reshape(-1, 3, 3)
