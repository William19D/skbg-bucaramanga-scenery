"""Slabs of the main apron of SKBG, read on the captures: the joints of its two grids and the tone of every slab. Writes research/losas.json (ground.slabs).

  <python with numpy> bucaramanga/tools/losas.py FOLDER_OF_TRACE        (research/trace with the captures as raw .rgb; run it only when a newer capture arrives)

The apron was built in two parts, and each one has slabs of its own size (u along the terminal, v across it, metres of the apron frame):
- north, up to u = 53.5 (stand 1, the northern service road, the helicopter stands): 4.35 x 4.035 m;
- south, from there on (stands 2 to 5): about 6.1 x 6.16 m. Its columns are not all alike: 6.07 up to stand 4 and 6.15 beyond.
Joints measured on the satellite capture by windows, and checked on the photo from the tower (December 2025) and on two videos of December 2026.
Tones: the satellite, and beside stand 1 its mean with that photo (research/losas_torre.json: tone of each slab against its surroundings). On the photo
one slab differs from the next by 5 % (one standard deviation), on the satellite by 3.6 %; here about 3 %.
New slabs: eight of newer, greyer concrete beside the lead-in lines of stands 2 and 3 (videos of 22 and 24 December 2026; the satellite capture is older than them)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, sys.argv[1])
from trace import sample  # noqa: E402

O, U, V = np.array((-245.6, -8.1)), np.array((-.85477, .51902)), np.array((.51902, .85477))
at = lambda u, v: O + U * u + V * v
END = lambda v: 53.6 - .004 * v                                                 # the joint between both parts, a hair out of square

NORTH = dict(u=[lambda v: 5.5] + [lambda v, k=k: END(v) + 4.35 * k for k in range(-10, 1)], first=-11,
             v=[lambda u, m=m: 5.81 + 4.035 * m for m in range(-17, 19)], row=-17, limits=(-62.4, 77.2))
SOUTH = dict(u=[END] + [lambda v, k=k: 53.6 + 6.07 * k for k in range(1, 21)]
             + [lambda v, x=x: x for x in (181.15, 187.35, 193.5, 199.65, 205.8, 212.0, 218.1, 224.25, 230.4, 236.5, 242.7, 248.85, 251.2)], first=0,
             v=[lambda u, m=m: 4.0 + 6.16 * m - .003 * (u - 150) for m in range(-11, 4)], row=-11, limits=(-62.4, 22.6))


NEW = [(108.25, -26.8, 120.4, -20.6), (108.25, -14.5, 120.4, -8.3), (65.75, -26.8, 71.8, -8.3), (71.8, -14.5, 77.9, -8.3)]        # in u and v
NEW_COLOR = [177, 169, 166, .6]                                                 # against the slabs beside them on the video: red x1.01, green x1.06, blue x1.12


def cells_of(part):
    """(column, row, its four corners in u and v with the count of slabs) for every slab of one part, cut at its edges."""
    lo, hi = part["limits"]
    snap = lambda v: lo if v < lo + .45 else hi if v > hi - .45 else v          # no slivers along the edge
    for i, (ua, ub) in enumerate(zip(part["u"], part["u"][1:])):
        for j, (va, vb) in enumerate(zip(part["v"], part["v"][1:])):
            corner, whole = [], []
            for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                f, g = (ua, ub)[du], (va, vb)[dv]
                v = g(f(0))
                u = f(v)
                corner.append((u, snap(v)))
                whole.append(v)
            if corner[3][1] - corner[0][1] < .3:
                continue
            count = [(part["first"] + i + d[0], part["row"] + j + (c[1] - w0) / (w1 - w0))
                     for d, c, w0, w1 in zip(((0, 0), (1, 0), (1, 1), (0, 1)), corner, (whole[0], whole[1], whole[1], whole[0]), (whole[3], whole[2], whole[2], whole[3]))]
            yield i, j, corner, count


def read(part):
    """Tone of every slab of a part: median of the satellite without lines, letters, shadows and aircraft; nan where they cover it."""
    tone, hue = np.full((len(part["u"]) - 1, len(part["v"]) - 1), np.nan), []
    for i, j, c, _ in cells_of(part):
        u0, v0, u1, v1 = c[0][0], c[0][1], c[2][0], c[2][1]
        a, b = np.meshgrid(np.linspace(u0 + .4, u1 - .4, 34), np.linspace(v0 + min(.4, (v1 - v0) / 3), v1 - min(.4, (v1 - v0) / 3), 34))
        q = sample(O[0] + U[0] * a + V[0] * b, O[1] + U[1] * a + V[1] * b).reshape(-1, 3)
        light, chroma = q.mean(-1), q.max(-1) - q.min(-1)
        ok = (light > .36) & (light < .86) & (chroma < .20)
        if ok.mean() < .45:
            continue
        c = np.median(q[ok], 0)
        if c[0] - c[1] > .07 or c[2] - c[0] > .03:
            continue
        tone[i, j] = c.mean()
        hue.append(c)
    return tone, hue


def level(part, tone, mid):
    """Tone of every slab against the whole apron: the broad stains and, on top, how much each slab differs from its surroundings."""
    known, full = np.argwhere(np.isfinite(tone)), tone.copy()
    for i, j in np.argwhere(np.isnan(tone)):
        n = known[np.argsort(((known - (i, j)) ** 2).sum(1))[:4]]
        full[i, j] = tone[n[:, 0], n[:, 1]].mean()
    w = np.exp(-np.arange(-3, 4) ** 2 / 3.0)
    soft = np.pad(full, 3, "edge")
    for ax in (0, 1):
        soft = np.apply_along_axis(lambda x: np.convolve(x, w / w.sum(), "valid"), ax, soft)
    own = (full - soft) / mid
    for i, j, c, _ in cells_of(part):
        u, v = np.mean(c, 0)
        near = [t for a, b, t in PHOTO if abs(a - u) < 1.6 and abs(b - v) < 1.6]
        if near:
            own[i, j] = .5 * own[i, j] + .5 * near[0]
    return np.clip(.55 * (soft - mid) / mid + .80 * own, -.11, .07)


with open(os.path.join(HERE, "research", "losas_torre.json")) as f:
    PHOTO = json.load(f)["slabs"]
parts = [(p, *read(p)) for p in (NORTH, SOUTH)]
mid = np.nanmedian(np.concatenate([t.ravel() for _, t, _ in parts]))
cells, spread = [], []
for part, tone, hue in parts:
    light = level(part, tone, mid)
    print("slabs read:", len(hue), "; colour", (np.median(hue, 0) * 255).round(), "; luminance", np.nanpercentile(tone, [5, 25, 50, 75, 95]).round(3))
    for i, j, corner, count in cells_of(part):
        q = [[*np.round(at(*c), 3).tolist(), round(n[0], 4), round(n[1], 4)] for c, n in zip(corner, count)]
        u, v = np.mean(corner, 0)
        cells.append([round(float(light[i, j]), 3), q] + [NEW_COLOR] * any(a < u < c and b < v < d for a, b, c, d in NEW))
        spread.append(light[i, j])
with open(os.path.join(HERE, "research", "losas.json"), "w") as f:
    json.dump({"color": [164, 156, 140], "size": [6.1, 6.16], "cells": cells}, f, separators=(",", ":"))
print(sum(len(c) > 2 for c in cells), "new slabs;", len(cells), "cells; tone from", np.min(spread).round(3), "to", np.max(spread).round(3), "; spread", np.std(spread).round(3))
