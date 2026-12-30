"""Camera of a capture that shows little more than a taxiway from above: no corners for `camera_solve.py`, only lines.

  python camara_lineas.py <airport-scenery/scripts> airport.json            prints the --shot of capture 108 (needs numpy)

Marks on three lines whose `t` is known fix the distance from them, the height, the heading and the pitch (X-Plane: 60 degrees across). Only the place along them stays free: the marks of an outline
(here the shore of a lake) are slid along until they lie on it. The errors printed say whether to believe it: here .2 m on the lines and 2 m on the shore, with the water at its own height."""
import json
import math
import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
from aptkit import config  # noqa: E402

WIDE, HIGH = 1600, 900                                            # size of the picture on which the marks were read
F = WIDE / 2 / math.tan(math.radians(30))
LINES = {"Borde A oeste 3": [(80, 0), (133, 230), (238, 680), (290, 895)], "Eje A": [(200, 0), (540, 895)], "Borde A este 3": [(325, 0), (560, 465), (680, 700), (785, 895)]}
SHORE = [(1598, 455), (1560, 465), (1540, 480), (1522, 505), (1480, 530), (1450, 550), (1433, 570), (1435, 590), (1455, 625), (1500, 645)]
START = (-115, 300, 45, .45, .77)                                 # t, s, height, heading (0 looks to -s, more turns to -t), pitch down

ap = config.load(sys.argv[2])


def at(points, s):
    """t of a line where it passes s."""
    for a, b in zip(points, points[1:]):
        if min(a[1], b[1]) <= s <= max(a[1], b[1]) and a[1] != b[1]:
            return a[0] + (b[0] - a[0]) * (s - a[1]) / (b[1] - a[1])


def ground(p, x, y, z):
    t, s, h, turn, dip = p
    cx, cy = (x - WIDE / 2) / F, (HIGH / 2 - y) / F
    f, u = math.cos(dip) + cy * math.sin(dip), -math.sin(dip) + cy * math.cos(dip)
    k = (z - h) / u
    return t - (math.cos(turn) * cx + math.sin(turn) * f) * k, s - (-math.sin(turn) * cx + math.cos(turn) * f) * k


raw = json.load(open(sys.argv[2], encoding="utf-8"))
known = {q["name"]: q["points"] for q in raw["paint"] + raw["taxi_lines"] if q.get("points")}
marks = [(x, y, at(known[n], 300)) for n, m in LINES.items() for x, y in m]
level = ap.ground_z()(-108, 250)
off = lambda p: np.array([ground(p, x, y, level)[0] - t for x, y, t in marks])
p = np.array(START, float)
for _ in range(80):
    r = off(p)
    j = np.array([(off(p + np.eye(5)[i] * 1e-4) - r) / 1e-4 for i in range(5)]).T
    p += np.linalg.lstsq(j.T @ j + 1e-3 * np.eye(5), -j.T @ r, rcond=None)[0]
print("lines, m:", np.round(off(p), 2))
lake = json.load(open(sys.argv[2].replace("airport.json", "research/lagos.json"), encoding="utf-8"))["lakes"]["south"]
best = min((np.mean([min(math.dist((t, s - p[1] + k), q) for q in lake) for t, s in (ground(p, x, y, z) for x, y in SHORE)]), k, z) for z in range(-32, -8) for k in range(100, 700))
print("shore: %.1f m, water at %.0f" % (best[0], best[2]))
eye = (p[0], best[1], p[2])
to = (eye[0] - 40 * math.cos(p[4]) * math.sin(p[3]), eye[1] - 40 * math.cos(p[4]) * math.cos(p[3]), eye[2] - 40 * math.sin(p[4]))
print("--shot \"c108;%.2f,%.2f,%.2f;%.2f,%.2f,%.2f;31.18\"" % (*eye, *to))
