"""Covered walks of the east apron of SKBG: the white canopy from the building of bridge 5 to the edge of the yard, and the one across the east yard. Frame (u, v, z) of common.py.

Sources: satellite (outline, ribs, posts seen beside the sheets), V4 from the terrace (arched sheets and their heights), photo from the tower (Dec 2025). Posts and beams are plain."""
import math

from aptkit import pieces as pc
from aptkit.mesh import Mesh
from common import *


def walk(m, f, a0, a1, b0, b1, edge, crown, posts, inset=.18, ribs=.50):
    """White ribbed sheet, arched when crown > edge, on pairs of posts with a beam under it."""
    mid, w = (b0 + b1) / 2, (b1 - b0) / 2
    n = 6 if crown > edge + .02 else 1
    profile = [(b0 + (b1 - b0) * i / n, crown - (crown - edge) * ((b0 + (b1 - b0) * i / n - mid) / w) ** 2) for i in range(n + 1)]
    pc.roof_sheet(f, a0, a1, profile, .07, "roof_white", "soffit_metal", "panel_white", True, ribs)
    h = edge - .07
    for a in posts:
        for b in (b0 + inset, b1 - inset):
            f.box(a - .05, a + .05, b - .05, b + .05, F0, h + .015, "panel_white")
            f.box(a - .13, a + .13, b - .13, b + .13, F0, .035, "concrete")
        f.box(a - .035, a + .035, b0 + .04, b1 - .04, h - .13, h + .012, "panel_white")
        if n > 1:                                                               # king post up to the crown
            f.box(a - .03, a + .03, mid - .03, mid + .03, h, crown - .075, "panel_white")
    for b in (b0 + inset, b1 - inset):                                          # purlins from end to end
        f.box(a0 + .05, a1 - .05, b - .03, b + .03, h - .10, h + .008, "panel_white")
    for a, c in zip(posts, posts[1:]):
        pc.strip_light(f, (a + c) / 2, mid, h - .005 if n == 1 else h + (crown - edge) - .02, 1.2)


def build(ap, b):
    if b["name"] == "Cubierta_Patio":                                           # across the east yard: a = -v, b = u
        m = Mesh("Cubierta_patio", b["name"])
        walk(m, east(m, 0), 22.20, 50.60, 250.30, 253.70, 2.95, 2.95, [22.7 + 4.57 * i for i in range(7)])
        m.done(30)
        return
    m = Mesh("Oriental_cubierta", b["name"])
    A = apron(m, 0)
    walk(m, A, 208.50, 229.80, -65.40, -62.10, 3.82, 4.17, (208.9, 213.9, 218.9, 223.86, 228.8))
    walk(m, A, 229.62, 253.10, -65.60, -62.30, 3.02, 3.32, [230.0 + 5.65 * i for i in range(5)])
    m.done(30)
