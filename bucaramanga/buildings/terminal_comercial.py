"""East part of the terminal of SKBG (u > 186.6): two-storey wing over the lower lane, café terrace under the membrane, its stair, building of bridge 5, low roofs, end of the front pavement,
hut of LATAM Cargo. Frame (u, v, z) of common.py.

Sources: Street View Aug 2023 (five solved cameras), V4 (terrace, kiosk, Deprisa), photo sphere of April 2018 (glass front), satellite (roofs, front canopy), photo from the tower (Dec 2025).
What no picture shows is plain and declared in research/evidence.md."""
import math

import numpy as np

from aptkit import pieces as pc
from aptkit.mesh import Mesh
from common import *
from muelle import base, coping, rail_yard

TF, BB, TOP = 3.45, 2.42, 7.00                                                  # floor of terrace and food court; underside of the upper storey; parapet of the wing
DECK = 6.65                                                                     # roof of the wing inside its parapet
VN, VR = -112.85, -112.50                                                       # white bands and recessed ribbon of the road side
VE, VW, VP = -109.78, -109.40, -110.25                                          # ground floor: east part, recessed west part, front of the piers
UE = 223.20                                                                     # wall of the wing over the terrace
A, T, S = (223.2, -112.57), (237.3, -98.5), (225.0, -86.1)                      # corners of the edge of the terrace
NE = lambda m: pc.facade(m, F(*T), F(*A))                                       # its edges; a = distance from T, or from S
SE = lambda m: pc.facade(m, F(*S), F(*T))
WNE = lambda m: pc.facade(m, F(236.946, -98.5), F(225.20, -110.246))            # walls below, .25 behind the edge
WSE = lambda m: pc.facade(m, F(224.8, -86.354), F(236.946, -98.5))
BENT = lambda m: pc.facade(m, F(191.4, -113.2), F(186.6, -118.05))              # wall at 45 degrees that meets the check-in hall


def foot(f, a0, a1, z, mat="base_grey", gaps=()):
    """Painted base of a wall, 1.2 cm proud, interrupted at the openings."""
    x = a0
    for g0, g1 in [*sorted(gaps), (a1, a1)]:
        if g0 > x + .01:
            f.box(x, g0, -.01, .012, F0, z, mat)
        x = max(x, g1)


def solid(m, q, z0, z1, mat, top=None):
    """Solid over an outline [(u, v), ...] in any order; z0 and z1 are heights or functions of (u, v)."""
    h = lambda z: z if callable(z) else (lambda u, v: z)
    t = [(*F(u, v), h(z0)(u, v), h(z1)(u, v)) for u, v in q]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(t, t[1:] + t[:1])) < 0:
        t = t[::-1]
    m.hexa([(x, y, lo) for x, y, lo, hi in t], [(x, y, hi) for x, y, lo, hi in t], mat, top)


def slab(m, q, z0, z1, mat, top, low):
    """Closed roof body over a convex outline [(u, v), ...]; z0 and z1 as in solid()."""
    h = lambda z: z if callable(z) else (lambda u, v: z)
    t = [(*F(u, v), h(z0)(u, v), h(z1)(u, v)) for u, v in q]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(t, t[1:] + t[:1])) < 0:
        t = t[::-1]
    m.face([(x, y, hi) for x, y, lo, hi in t], top)
    m.face([(x, y, lo) for x, y, lo, hi in t[::-1]], low)
    for a, b in zip(t, t[1:] + t[:1]):
        m.face([a[:3], b[:3], (*b[:2], b[3]), (*a[:2], a[3])], mat)


def spot(f, a, z, b=0.0):
    """Small flood light on its bracket, tilted down."""
    f.box(a - .02, a + .02, b - .01, b + .13, z - .02, z + .02, "dark_grey")
    f.box(a - .11, a + .11, b + .11, b + .17, z - .08, z + .08, "dark_grey")
    f.panel(a - .095, a + .095, z - .065, z + .065, b + .172, "lamp_flood")


def chair(f, a, b, z, turn, mat="orange"):
    g = f.at(a, b, z, turn)
    g.box(-.21, .21, -.20, .20, .43, .46, mat)
    g.box(-.21, .21, -.235, -.195, .46, .84, mat)
    for x in (-.17, .17):
        for y in (-.17, .17):
            g.tube((x, y, -.01), (x, y, .44), .013, "steel", 4, None, False)


def table(f, a, b, z, side=.70, round_=False, top="dark_grey"):
    g = f.at(a, b, z)
    if round_:
        g.tube((0, 0, .72), (0, 0, .76), side / 2, top, 18)
    else:
        g.box(-side / 2, side / 2, -side / 2, side / 2, .72, .75, top)
    g.tube((0, 0, 0), (0, 0, .73), .04, "steel", 8)
    g.tube((0, 0, -.01), (0, 0, .025), .22, "steel", 14)


# ---------------------------------------------------------------------------------- upper storey towards the road
def pane(f, a0, a1, z0, z1, kind, b):
    """One bay of the ribbon window: what stands behind its glass in Aug 2023."""
    mid = (a0 + a1) / 2
    glass = {"frost": "panel_frost", "wood": "pane_wood"}.get(kind, "glass_dark")
    f.panel(a0, a1, z0, z1, b - .03, glass)
    if kind in ("pale", "blind"):                                               # light curtains or slats behind the glass
        f.panel(a0 + .05, a1 - .05, z0 + .06, z1 - .06, b - .026, "blind_wing")
        if kind == "blind":
            for i in range(9):
                z = z0 + .12 + i * (z1 - z0 - .2) / 9
                f.panel(a0 + .05, a1 - .05, z, z + .05, b - .023, "dark_grey")
    if kind == "poster":
        f.panel(a0 + .10, a0 + .42, z0 + .55, z0 + .98, b - .026, "white")
        f.panel(mid + .10, mid + .42, z0 + .10, z0 + .34, b - .026, "gate_green")
    if kind == "shelf":
        for i in range(4):
            z = z0 + .22 + .33 * i
            f.panel(a0 + .06, a1 - .06, z, z + .035, b - .026, "spandrel_beige")
            for j in range(4):
                x = a0 + .12 + (a1 - a0 - .3) * j / 3.4
                f.panel(x, x + .13, z + .035, z + .15, b - .0255, ("fascia_red", "blind_wing")[(i + j) % 2])
    for x in ((a0, a1) if kind in ("frost", "wood") else (a0, mid, a1)):        # joinery
        x = min(max(x, a0 + .025), a1 - .025)
        f.box(x - .025, x + .025, b - .06, b, z0, z1, "aluminium")
    for z in (z0 + .025, z1 - .025):
        f.box(a0, a1, b - .06, b - .004, z - .025, z + .025, "aluminium")


def road_side(ap, b):
    m = Mesh("Comercial_fachada", b["name"])
    L = land(m, VN)
    a0, bay, r = -217.96, 1.4957, VN - VR                                       # 14 bays between the two joints, E to W; r = depth of the ribbon behind the bands
    L.box(-218.20, -196.98, r - .02, 0, BB, 3.14, "band_wing")
    L.box(-218.20, -196.98, r - .02, 0, 5.55, 5.95, "band_wing")
    L.panel(a0 - .24, a0 + 14 * bay + .04, 3.12, 4.02, r, "spandrel_beige")
    kinds = "pale frost poster frost dark frost dark2 frost shelf wood blind blind frost pale".split()
    for i, k in enumerate(kinds):
        x = a0 + bay * i
        pane(L, x + .10, x + bay - .10, 4.0, 5.56, k, r)
        L.box(x + .10, x + bay - .10, r - .02, r + .05, 3.96, 4.01, "spandrel_beige")
    for i in range(15):                                                         # fins, flush with the bands
        x = a0 + bay * i
        L.box(x - .10, x + .10, r - .05, -.004, 3.12, 5.57, "spandrel_beige")
    # joints: grey sheets from the roof to under the band, and their elbows
    L.box(-219.22, -218.04, r - .02, r + .012, BB, 5.95, "wall_white")
    for x in (-218.955, -218.445):
        L.box(x - .23, x + .23, r + .05, -.05, 2.27, 7.24, "truss_grey")
        for k in range(30):
            z = 2.36 + .163 * k
            L.box(x - .235, x + .235, r + .06, -.035, z, z + .05, "metal_grey")
        L.box(x - .23, x + .23, -1.35, -.05, 7.10, 7.28, "truss_grey")          # over the parapet
        L.tube((x, r / 2 - .02, 2.32), (x, r - .10, 2.10), .15, "metal_grey", 10)
        L.tube((x, r - .06, 2.12), (x, -1.80, 2.12), .15, "metal_grey", 10)
    L.box(-197.02, -196.68, r - .02, -.10, 2.30, 6.90, "wall_white")
    L.box(-196.98, -196.72, -.12, .02, 2.24, 7.10, "metal_grey")
    # block at the corner of the terrace: high lower band, recessed wall with one window, overhanging top
    uprism(m, [(219.20, VN), (223.75, VN), (223.75, -112.0), (223.22, -112.0), (223.22, VR + .04), (219.20, VR + .04)], BB, 3.94, "band_wing", bottom=True)
    N = land(m, -112.55)
    pc.wall(N, -223.20, -219.20, 3.92, 5.60, "wall_white", [(-220.91, -219.42, 4.07, 5.55)], .20)
    pc.window(N, (-220.91, -219.42, 4.07, 5.55), 2, (), "panel_frost", "aluminium", .06, .05, None)
    N.box(-223.18, -221.18, -.01, .015, 3.96, 5.58, "panel_white")
    X = east(m, UE)
    X.panel(109.55, 112.55, TF, 5.60, 0, "wall_white")
    uprism(m, [(219.20, VN), (223.75, VN), (223.75, -109.60), (219.20, -109.60)], 5.60, 5.95, "band_wing", bottom=True)
    # bent wall over the lane, with two groups of three small panes and the big group with coloured glass
    W1 = pc.facade(m, F(196.72, -113.1), F(191.4, -113.2))
    n1 = W1.length
    g1 = (196.72 - 194.29, 196.72 - 192.63, 4.42, 5.42)
    pc.wall(W1, 0, n1, BB, 5.95, "band_wing", [g1], .30)
    W2 = BENT(m)
    d = lambda u: (191.4 - u) * W2.length / 4.8
    g2, g3 = (.10, d(190.2), 4.42, 5.42), (d(189.8), W2.length - .34, 2.95, 5.40)
    pc.wall(W2, 0, W2.length + .03, BB, 5.95, "band_wing", [g2, g3], .36)
    for f, (x0, x1, z0, z1) in ((W1, g1), (W2, g2)):                            # panes in the upper half, beige below
        f.panel(x0, x1, z0, z1, -.24, "spandrel_beige")
        w = (x1 - x0) / 3
        for i in range(3):
            f.panel(x0 + w * i + .05, x0 + w * (i + 1) - .10, z0 + .46, z1 - .03, -.232, "glass_black")
            f.box(x0 + w * i + .02, x0 + w * (i + 1) - .07, -.24, -.18, z0 + .42, z0 + .46, "aluminium")
            if i:
                f.box(x0 + w * i - .06, x0 + w * i + .04, -.25, -.06, z0 + .01, z1 - .01, "spandrel_beige")
    x0, x1, z0, z1 = g3
    W2.panel(x0, x1, z0, z1, -.33, "spandrel_beige")
    w = (x1 - x0) / 4
    bays = {1: (("pane_blue", "pane_green"), ("pane_red", "pane_violet")), 2: (("pane_violet", "pane_blue"),), 3: (("pane_amber", "pane_violet"), ("pane_red", "pane_red"))}
    W2.box(x0 + .02, x0 + w - .12, -.33, -.29, 4.86, 4.92, "aluminium")
    for i in range(2):
        W2.panel(x0 + .06 + (w - .2) * i / 2, x0 + .02 + (w - .2) * (i + 1) / 2, 4.94, 5.36, -.322, "glass_dark")
    for i, cols in bays.items():
        p, q = x0 + w * i + .10, x0 + w * (i + 1) - .06
        k = (q - p) / len(cols)
        for j, (up, low) in enumerate(cols):
            W2.panel(p + k * j, p + k * (j + 1), 3.78, 4.62, -.318, low)
            W2.panel(p + k * j, p + k * (j + 1), 4.62, 5.38, -.318, up)
        for j in range(len(cols) + 1):
            W2.box(p + k * j - .025, p + k * j + .025, -.33, -.27, 3.76, 5.39, "panel_white")
        W2.box(p, q, -.33, -.27, 3.73, 3.78, "panel_white")
    for i in range(1, 4):
        W2.box(x0 + w * i - .05, x0 + w * i + .07, -.34, -.05, z0 + .01, z1 - .01, "spandrel_beige")
    # white fascia over the end wall of the check-in hall, and the pier at its corner
    p = [(186.602, -123.15), (187.75, -123.15), (187.75, -116.84), (186.602, -118.0)]
    against(m, p, (p[0], p[3]), 5.70, 7.05, "band_wing", "metal_grey", bottom=True)
    p = [(186.602, -123.14), (187.45, -123.14), (187.45, -122.50), (186.602, -122.50)]
    against(m, p, (p[0], p[3]), 2.45, 5.72, "band_wing", bottom=True)
    m.flat(FF((186.62, VW + .02), (223.22, VW + .02), (223.22, -112.55), (222.9, VN + .01), (196.9, VN + .01), (196.7, -113.08), (191.4, -113.18), (186.62, -118.0)), BB + .004, "soffit", up=False)
    m.done(30)


# ---------------------------------------------------------------------------------- ground floor along the lane
def ground_floor(ap, b):
    m = Mesh("Comercial_bajo", b["name"])
    # east part: aluminium and grille door in the front plane
    G, R = land(m, VE), land(m, VW)
    door = (-224.60, -221.35, F0, 2.30)
    pc.wall(G, -224.66, -221.28, F0, BB + .01, "wall_white", [door], .20)
    G.panel(door[0], door[1], F0, 2.30, -.16, "glass_dark")
    for i in range(6):
        x = door[0] + .03 + (door[1] - door[0] - .06) * i / 5
        G.box(x - .025, x + .025, -.17, -.08, F0, 2.30, "aluminium")
    for z in (.03, 1.86, 2.27):
        G.box(door[0], door[1], -.165, -.085, z - .025, z + .025, "aluminium")
    G.box(-221.32, -220.55, VE - VW - .02, .03, .995, BB + .01, "wall_white")   # white pier beside it
    G.box(-221.324, -220.546, VE - VW - .02, .034, F0, 1.0, "base_grey")
    # window between two blue leaves that stand open, square to the wall
    for x0, x1 in ((-219.45, -219.22), (-216.90, -216.67)):
        R.box(x0, x1, -.01, .42, .28, BB + .01, "door_blue")
    # black cabinet on the wall
    R.box(-216.12, -215.72, -.01, .30, 1.36, 1.74, "metal_dark")
    # red board square to the wall, from the white pier to the edge of the storey; its letters cannot be read
    ubox(m, 220.84, 220.96, -112.40, VE - .02, 1.86, 2.26, "fascia_red")
    for v in (-112.0, -110.4):
        ubox(m, 220.88, 220.92, v - .02, v + .02, 2.25, BB + .02, "metal_grey")
    # wall recessed between piers: window, steel double door and ribbon windows
    mid, steel, long1, long2, long3, long4 = (-218.13, -217.07, .58, 1.62), (-214.76, -212.81, F0, 2.10), (-212.70, -209.25, .93, 2.02), (-208.52, -203.38, .90, 2.02), (-202.07, -198.20, .90, 2.02), \
        (-196.60, -192.73, .90, 2.02)
    holes = [mid, steel, long1, long2, long3, long4]
    pc.wall(R, -221.30, -186.62, F0, BB + .01, "wall_white", holes, .24)
    foot(R, -220.56, -186.62, 1.0, "base_grey", [h[:2] for h in holes])
    foot(R, *mid[:2], .52)
    pc.window(R, mid, 2, (), "glass_black", "aluminium", .08, .05)
    for h, n in ((long1, 5), (long2, 8), (long3, 6), (long4, 6)):
        foot(R, h[0], h[1], h[2] - .06)
        pc.window(R, h, n, (), "glass_dark", "aluminium", .08, .05)
    pc.door(R, steel[0], steel[1], 2.10, 2, "metal_grey", "metal_grey")
    for z in (1.18, 1.44):
        R.box(-213.55, -213.20, -.10, -.082, z, z + .20, "gate_yellow")
    for x0, x1 in ((-215.22, -214.84), (-209.52, -209.22), (-203.26, -202.82), (-197.90, -197.45), (-192.20, -191.75)):
        R.box(x0, x1, -.01, VW - VP, .995, BB + .01, "wall_white")
        R.box(x0 - .004, x1 + .004, -.01, VW - VP + .004, F0, 1.0, "base_grey")
    m.tube((*F(208.88, -110.36), F0), (*F(208.88, -110.36), BB + .02), .10, "door_blue", 12)
    # white conduit with its waves, lamps under the storey
    C = land(m, -112.30)
    pts = [(-213.0, 2.10), (-211.4, 2.06), (-210.9, 2.18), (-208.4, 2.15), (-207.9, 2.24), (-203.2, 2.20)]
    for p, q in zip(pts, pts[1:]):
        C.tube((p[0], 0, p[1]), (q[0], 0, q[1]), .04, "white", 6)
    for x in (-212.6, -210.0, -206.6, -203.6):
        C.tube((x, 0, 2.12), (x, 0, BB + .02), .012, "metal_grey", 5)
    for x in (-222.9, -217.0, -211.2, -206.0, -200.4, -194.8, -189.6):
        pc.strip_light(C, x, -.75, BB + .006, 1.2)
    # mouth of the underpass: the lane goes on under the hall, which is closed at these planes
    east(m, 187.62).panel(-VW, 112.72, F0, BB + .01, 0, "void")
    land(m, -112.72).panel(-187.62, -186.72, F0, BB + .01, 0, "void")
    east(m, 186.72).panel(112.72, 122.02, F0, BB + .01, 0, "void")
    # walls under the terrace: deep passage, louvred double door with a dark gap over it, corner with the fire pipes
    K = WNE(m)
    n, way, lou = K.length, (6.25, 12.24, F0, BB - .02), (12.38, 14.54, F0, BB - .02)
    pc.wall(K, 0, n, F0, BB + .01, "wall_white", [way, lou], .24)
    foot(K, 0, n, 1.04, "base_grey", [way[:2], lou[:2]])
    for i in range(2):
        x = lou[0] + .02 + 1.06 * i
        pc.louvre(K, (x, x + 1.05, -.14, 2.16), "louvre_grey", .05, .12)
        K.box(x + .32, x + .72, -.01, .030, 1.70, 1.74, "gate_yellow")
    K.box(lou[0] + .30, lou[0] + .62, -.01, .030, 1.36, 1.62, "gate_yellow")
    K.panel(lou[0], lou[1], 2.10, BB, -.22, "void")
    K.box(lou[0] - .02, lou[1] + .02, -.22, -.004, F0, -.125, "concrete")
    b1, b2, z1 = -11.9, -2.0, BB - .02                                          # the passage goes on 12 m under the food court; its east side is a dark gate after the first 2 m
    K.panel(way[0], way[1], F0, z1, b1, "void")
    side = lambda a, p, q, mat, turn: K.face([(a, p, F0), (a, q, F0), (a, q, z1), (a, p, z1)][::turn], mat)
    side(way[0], -.23, b2, "wall_worn", 1)
    side(way[0], b2, b1, "void", 1)
    side(way[1], -.23, b1, "wall_worn", -1)
    K.face([(way[0], b1, z1), (way[1], b1, z1), (way[1], -.23, z1), (way[0], -.23, z1)], "soffit_metal")
    K.box(way[0], way[1], b1, .02, F0, .02, "concrete")
    K.box(way[0] - .01, way[0] + .02, -2.32, -2.06, 1.42, 1.76, "gate_yellow")
    J = pc.facade(m, F(225.20, -110.246), F(224.66, VE))
    pc.wall(J, 0, J.length, F0, BB + .01, "wall_white", (), .10)
    foot(J, 0, J.length, 1.0)
    K.box(15.85, 16.56, -.01, .22, F0, 1.22, "base_grey")                       # box of the hydrant
    K.box(16.02, 16.38, .21, .235, .82, 1.02, "metal_dark")
    for a in (16.11, 16.29):
        K.tube((a, .23, .92), (a, .30, .92), .06, "metal_dark", 10)
    m.tube((*F(224.80, -110.02), F0), (*F(224.80, -110.02), BB + .02), .06, "red", 10)
    r = [(*F(224.80, -110.02), 1.66), (*F(225.22, -110.42), 1.66), K.p(16.20, .135, 1.66), K.p(16.20, .135, 1.20)]
    for p, q in zip(r, r[1:]):
        m.tube(p, q, .045, "red", 8)
    K.tube((16.20, .135, 1.30), (16.20, .135, 1.42), .075, "metal_dark", 10)
    K.tube((15.98, .10, 1.20), (15.98, .10, BB + .02), .035, "door_blue", 8)
    K.tube((.40, .15, 2.35), (16.20, .15, 2.35), .03, "red", 8)                 # pipe under the edge of the terrace
    m.tube(K.p(16.18, .15, 2.35), (*F(224.80, -110.02), 2.35), .03, "red", 8)
    K.box(15.42, 15.60, -.01, .03, 1.52, 1.70, "metal_dark")
    Q = WSE(m)
    pc.wall(Q, 0, Q.length, F0, BB + .01, "wall_white", (), .24)
    foot(Q, 0, Q.length, 1.04)
    # counter of Deprisa, east side: door, grilled window, awning tube; the company panel stays plain
    E_ = east(m, 224.80)
    d1, w1 = (80.95, 82.45, F0, 2.30), (79.80, 80.70, .90, 1.80)
    pc.wall(E_, 76.20, 86.36, F0, BB + .01, "wall_white", [d1, w1], .24)
    foot(E_, 76.20, 86.36, 1.25, "base_grey", [d1[:2]])
    foot(E_, w1[0], w1[1], .80)
    E_.panel(d1[0], d1[1], F0, 2.30, -1.3, "metal_dark")
    E_.face([(d1[0], -1.3, F0), (d1[0], -.23, F0), (d1[0], -.23, 2.30), (d1[0], -1.3, 2.30)][::-1], "metal_dark")
    E_.face([(d1[1], -.23, F0), (d1[1], -1.3, F0), (d1[1], -1.3, 2.30), (d1[1], -.23, 2.30)][::-1], "metal_dark")
    E_.box(d1[0], d1[1], -1.3, .02, F0, .02, "concrete")
    E_.face([(d1[0], -1.3, 2.30), (d1[1], -1.3, 2.30), (d1[1], -.23, 2.30), (d1[0], -.23, 2.30)], "soffit")
    E_.box(d1[0] + .15, d1[1] - .15, -1.02, -.80, .02, 1.02, "wood")            # counter inside
    for x in (d1[0], d1[1] - .07):
        E_.box(x, x + .07, -.10, .03, 0, 2.30, "panel_white")
    E_.box(d1[0], d1[1], -.10, .03, 2.23, 2.30, "panel_white")
    pc.window(E_, w1, 2, (.5,), "glass_black", "aluminium", .10, .045)
    for i in range(7):
        x = w1[0] + .06 + .13 * i
        E_.box(x - .012, x + .012, -.05, -.03, w1[2], w1[3], "white")
    E_.tube((77.3, .70, 2.36), (85.3, .70, 2.36), .065, "awning_dark", 10)
    for x in (77.5, 81.3, 85.1):
        E_.tube((x, -.02, 2.30), (x, .70, 2.36), .02, "metal_grey", 6)
    south = apron(m, -76.20)
    south.panel(223.0, 224.80, F0, BB + .01, 0, "wall_white")
    foot(south, 223.0, 224.79, 1.25)
    m.done(30)


# ---------------------------------------------------------------------------------- terrace: slab, railings, stair, mast, kiosk
def terrace(ap, b):
    m, g = Mesh("Comercial_terraza", b["name"]), Mesh("Comercial_barandas", b["name"])
    f = NE(m)
    n = f.length
    f.box(0, 1.56, -.16, 0, BB, TF, "band_wing", "tile_terrace")               # edge band; open at the head of the stair
    f.box(1.56, n, -.16, 0, BB, 3.50, "band_wing")
    q = SE(m)
    q.box(0, q.length - .155, -.16, 0, BB, 3.50, "band_wing")
    east(m, 225.0).box(76.0, 86.16, -.16, 0, BB, 3.50, "band_wing")
    apron(m, -76.0).box(223.18, 224.845, -.16, 0, BB, 3.50, "band_wing")
    m.flat(FF((223.1, -112.45), (237.08, -98.5), (224.86, -86.2), (224.86, -76.14), (223.1, -76.14)), TF, "tile_terrace")
    m.flat(FF((223.2, -112.50), (237.2, -98.5), (224.98, -86.1), (224.98, -76.02), (223.2, -76.02)), BB + .005, "soffit", up=False)
    Y = east(m, 225.0)                                                          # Deprisa has its logo straight on this band; it is not in the logo file: the band stays plain
    for x in (77.4, 83.4):
        spot(Y, x, 3.05)
    for x in (8.6, 12.6):
        spot(f, x, 3.05)
    # railings: glass between steel posts, handrail 1 m over the floor
    B = -.08
    glass = dict(height=.98, glass="glass_railing", mat="steel")
    pc.glass_railing(NE(g), (1.62, B, 3.48), (n - .15, B, 3.48), **glass)
    pc.glass_railing(SE(g), (.10, B, 3.48), (SE(g).length - .10, B, 3.48), **glass)
    e = east(g, 225.0)
    pc.glass_railing(e, (78.78, B, 3.48), (86.06, B, 3.48), **glass)
    for x0, x1 in ((76.08, 77.42), (77.44, 78.74)):                             # high tinted panels at the south end
        e.sheet([(x0 + .01, B, 3.56), (x1 - .01, B, 3.56), (x1 - .01, B, 5.62), (x0 + .01, B, 5.62)], "glass_tint")
        for x in (x0, x1):
            e.tube((x, B, 3.46), (x, B, 5.66), .025, "steel", 8)
    s = apron(g, -76.0)
    s.sheet([(223.27, B, 3.56), (224.90, B, 3.56), (224.90, B, 5.62), (223.27, B, 5.62)], "glass_tint")
    s.tube((223.26, B, 3.46), (223.26, B, 5.66), .025, "steel", 8)
    # stair beside the edge: head platform, upper flight on a sloping slab over a small room, landing over a closed box, solid lower flight
    st = Mesh("Comercial_escalera", b["name"])
    R = NE(st).at(0, 0, 0, 90)                                                  # a = -distance from the edge, b = distance from T
    x0, x1, zl = -1.80, -.004, 1.72
    e0, r, e1, e2, r2 = 1.80, .25, 4.05, 5.40, .28                              # noses of the upper flight, landing, noses of the lower flight
    h = (TF - zl) / 10
    up = [(e0, TF)] + [p for i in range(1, 10) for p in ((e0 + r * (i - 1), TF - h * i), (e0 + r * i, TF - h * i))]
    R.extrude([(-.02, 3.20), (1.70, 3.20), (4.15, 1.50), (e2 + .02, 1.50), (e2 + .02, zl), (e1, zl), *up[::-1], (-.02, TF)], x0, x1, "base_grey", "concrete")
    R.box(x0 - .35, x0 + .02, e1 - .02, e2 + .02, 1.50, zl + .002, "base_grey", "concrete")
    h = .168
    low = [(e2, zl)] + [p for i in range(1, 11) for p in ((e2 + r2 * (i - 1), zl - h * i), (e2 + r2 * i, zl - h * i))]
    R.extrude([(e2, F0), *low, (e2 + r2 * 10, F0)], x0 + .003, x1 - .003, "base_grey", "concrete")
    R.box(x0 - .32, x1 - .03, e1 + .06, e2 + .01, F0, 1.52, "base_grey")
    H = NE(st).at(0, 2.12)
    H.box(4.20, 5.08, -.01, .03, F0, 1.30, "metal_grey")
    for i in range(7):
        H.box(4.26 + .11 * i, 4.32 + .11 * i, .03, .042, .10, 1.22, "metal_grey")
    q = lambda e, w: (T[0] - (e + w) * .70711, T[1] - (e - w) * .70711)         # e along the edge from T, w behind it
    under = lambda u, v: 3.24 - .6939 * (((T[0] - u) + (T[1] - v)) * .70711 - 1.70)
    solid(st, ((236.24, -99.602), (236.24, -102.049), q(4.2, -1.76), q(4.2, -.03)), F0, under, "wall_white")                      # small room under the flight, with a window to the east
    solid(st, ((236.252, -99.60), (236.252, -102.054), q(4.2, -1.772), q(4.2, -.04)), F0, 1.08, "base_grey")
    X = east(st, 236.24)
    V_ = NE(st).at(0, 1.76)
    V_.box(3.44, 3.66, -.01, .02, 1.86, 2.10, "metal_grey")
    X.box(100.40, 101.08, -.01, .03, 1.43, 2.22, "aluminium")
    for a0, a1 in ((100.45, 100.72), (100.76, 101.03)):
        X.panel(a0, a1, 1.48, 2.17, .034, "glass_black")
    w = dict(mat="rail_grey", spacing=1.2, rails=(.30, .62))
    out, inn, far = x0 + .07, x1 - .10, x0 - .28
    pc.railing(R, [(inn, .05, TF), (out, .05, TF), (out, e0, TF), (out, e1, zl), (far, e1 + .06, zl), (far, e2 - .06, zl), (out, e2, zl), (out, e2 + 2.75, .05)], 0, .98, **w)
    pc.railing(R, [(inn, 1.62, TF - .02), (inn, e0, TF - .02), (inn, e1, zl), (inn, e2, zl), (inn, e2 + 2.75, .05)], 0, .98, **w)
    # planters, bins
    P = east(g, UE)
    for i in range(6):                                                          # square planters, wider at the top
        u, v, z = UE + .32, -78.31 - .86 * i, TF - .01
        lo, hi = [F(u + x * .20, v + y * .20) for x, y in ((-1, -1), (-1, 1), (1, 1), (1, -1))], [F(u + x * .26, v + y * .26) for x, y in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        g.hexa([(*c, z) for c in lo], [(*c, z + .56) for c in hi], "terracotta", "soil")
    for i in range(3):
        P.tube((85.0 + .55 * i, .42, TF - .01), (85.0 + .55 * i, .42, TF + .84), .20, "steel", 14)
        P.tube((85.0 + .55 * i, .42, TF + .83), (85.0 + .55 * i, .42, TF + .87), .14, "black", 12)
    for q_ in (m, g, st):
        q_.done(30)


def kiosk(ap, b):
    """Bar of the terrace (V4): dark frame, wooden bar, red refrigerators, orange cubes on green turf. Its name changed after 2023: the fascia stays without it."""
    m, g = Mesh("Comercial_kiosco", b["name"]), Mesh("Comercial_muebles", b["name"])
    f = east(m, 229.0, TF)
    a0, a1, d = 93.05, 100.70, -4.5
    z0, z1 = 5.75 - TF, 6.30 - TF
    for x0, x1, y0, y1 in ((a0, a1, -.12, 0), (a0, a1, d, d + .12), (a0, a0 + .12, d + .11, -.11), (a1 - .12, a1, d + .11, -.11)):
        f.box(x0, x1, y0, y1, z0, z1, "kiosk_grey")
    for x in (a0 + .10, 96.9, a1 - .24):
        for y in (-.26, d + .13):
            f.box(x, x + .14, y, y + .14, -.02, z0 + .02, "kiosk_grey")
    for i in range(12):                                                         # wooden slats of the roof on two dark beams
        y = d + .25 + .36 * i
        f.box(a0 + .11, a1 - .11, y, y + .14, z0 + .30, z0 + .36, "wood")
    for x in (95.6, 98.2):
        f.box(x, x + .10, d + .11, -.11, z0 + .12, z0 + .31, "kiosk_grey")
    f.box(a0 + .12, a1 - .12, d + .12, -.10, -.02, .05, "wood")                 # platform
    f.box(a0 + .30, a1 - .30, d + .14, d + .22, .04, z0 + .01, "wood")          # back wall with shelves
    for z in (1.05, 1.45, 1.85):
        f.box(94.4, 100.0, d + .21, d + .46, z, z + .035, "wood")
        for i in range(14):
            x = 94.55 + .39 * i
            f.box(x, x + .08, d + .28, d + .36, z + .03, z + .27, ("gate_green", "pane_amber", "white", "red")[(i * 3 + int(z * 10)) % 4])
    f.box(95.75, 100.1, -1.28, -.72, .04, 1.05, "wood")                         # bar
    f.box(95.70, 100.15, -1.36, -.58, 1.05, 1.10, "wood")
    f.panel(95.85, 100.0, .20, .95, -.712, "black")
    for x, mat in ((93.62, "red"), (94.30, "red"), (94.98, "black")):           # refrigerators
        f.box(x, x + .62, -1.25, -.66, .05, 1.05, mat)
        f.panel(x + .06, x + .56, .26, .92, -.652, "glass_blue")
    for x in (96.4, 97.3, 98.2):                                                # stools
        for i in (0, .30):
            for j in (0, .30):
                f.box(x + i, x + i + .04, -.50 + j, -.46 + j, .04, .74, "wood")
        f.box(x - .01, x + .35, -.51, -.15, .74, .78, "wood")
        f.box(x - .01, x + .35, -.17, -.13, .78, 1.12, "wood")
    t = east(g, 229.0, TF)
    g.flat(FF((224.3, -92.6), (230.7, -92.6), (234.2, -96.1), (234.2, -99.6), (229.9, -103.9), (224.3, -103.9)), TF + .012, "turf")
    for x, y in ((95.9, 1.05), (96.7, 1.12), (98.0, 1.02), (98.9, 1.10), (100.0, 1.5), (100.5, 2.3), (97.5, 3.1), (95.6, 2.5)):
        t.box(x, x + .44, y, y + .44, .0, .43, "orange")
    for x, y in ((97.2, 1.95), (99.6, 2.6), (95.0, 1.75)):
        table(t, x, y, .01, .62, True, "black")
    for x0, x1, y0, y1 in ((93.5, 94.1, .01, 1.40), (101.6, 103.0, .3, .9), (101.6, 103.0, -3.6, -3.0)):                  # orange benches with their backs
        t.box(x0, x1, y0, y1, 0, .43, "orange")
        if x1 - x0 < 1:
            t.box(x0 - .16, x0 + .01, y0, y1, 0, .86, "orange")
        else:
            t.box(x0, x1, y0 - .16, y0 + .01, 0, .86, "orange")
    for q in (m, g):
        q.done(30)


def membrane(ap, b):
    """Tensile roof between the mast, the strut over Deprisa and the wall of the wing: patch with concave free edges, relaxed until it hangs like a stretched cloth."""
    m = Mesh("Comercial_membrana", b["name"])
    M1, M2, M3, M4 = (np.array(p, float) for p in ((239.11, -97.62, 9.00), (231.85, -89.35, 5.50), (223.24, -84.0, 6.62), (223.24, -111.4, 6.42)))
    n = 18
    s = np.linspace(0, 1, n + 1)[:, None]
    centre = (M1 + M2 + M3 + M4) / 4

    def edge(p, q, sag):
        c = centre - (p + q) / 2
        d = (q - p) / np.linalg.norm(q - p)
        c = c - d * (c @ d)
        return p + (q - p) * s + c / np.linalg.norm(c) * np.linalg.norm(q - p) * sag * 4 * s * (1 - s)
    e0, e1, e2, e3 = edge(M1, M2, .10), edge(M4, M3, .0), edge(M1, M4, .11), edge(M2, M3, .10)                          # along x: M1-M2 and M4-M3; along y: M1-M4 and M2-M3
    x, y = s[:, None, :], s[None, :, :]
    G = (1 - y) * e0[:, None] + y * e1[:, None] + (1 - x) * e2[None] + x * e3[None] - ((1 - x) * (1 - y) * M1 + x * (1 - y) * M2 + x * y * M3 + (1 - x) * y * M4)
    for _ in range(900):
        G[1:-1, 1:-1] = (G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:]) / 4
    P = [[(*F(*G[i, j, :2]), G[i, j, 2]) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            a, b_, c, d = P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]
            m.double([a, b_, c], "membrane")
            m.double([a, c, d], "membrane")
    ring = [P[i][0] for i in range(n + 1)], [P[0][j] for j in range(n + 1)], [P[n][j] for j in range(n + 1)]
    for line in ring:                                                           # edge cables and the ridge
        for p, q in zip(line, line[1:]):
            m.tube(p, q, .028, "membrane", 5, None, False)
    ridge = []
    for i in range(n + 1):                                                      # between the two columns of the net that it crosses
        k = min(int(i * .52), n - 1)
        c = G[k, i] + (G[k + 1, i] - G[k, i]) * (i * .52 - k)
        ridge.append((*F(*c[:2]), c[2]))
    for p, q in zip(ridge, ridge[1:]):
        m.tube((*p[:2], p[2] - .02), (*q[:2], q[2] - .02), .022, "spandrel_beige", 5, None, False)
    white, steel = "panel_white", "metal_grey"
    utube(m, (237.56, -97.51, 3.10), (238.42, -97.50, 6.22), .11, white, 12, .16)                                       # mast in two tapering parts
    utube(m, (238.41, -97.50, 6.20), (239.25, -97.49, 9.15), .16, white, 12, .10)
    utube(m, (238.38, -97.50, 6.12), (238.45, -97.50, 6.32), .19, white, 12)
    bar(m, (*F(236.84, -98.22), 3.18), (*F(237.72, -97.35), 3.18), .30, .28, white)                                     # bracket on the edge of the terrace
    for x, y in ((240.28, -97.05), (240.02, -96.55)):                           # ties to the ground; their anchors are supposed
        utube(m, (239.23, -97.49, 9.06), (x, y, .12), .016, steel, 5)
        ubox(m, x - .16, x + .16, y - .16, y + .16, F0, .20, "concrete")
    utube(m, (228.62, -89.62, 3.40), (231.82, -89.36, 5.49), .085, white, 10)                                           # strut of the south corner
    utube(m, (231.74, -89.37, 5.38), (231.90, -89.35, 5.59), .13, steel, 10)
    ubox(m, 228.40, 228.78, -89.80, -89.44, 3.20, 3.48, white)
    for x, y, z in ((227.62, -89.26, 1.75), (228.70, -90.34, 1.25)):
        utube(m, (231.80, -89.36, 5.45), (x, y, z), .014, steel, 5)
        ubox(m, x - .12, x + .06, y - .06, y + .12, z - .08, z + .08, steel)
    m.done(60)


# ---------------------------------------------------------------------------------- food court behind the glass front of the terrace
FRONT = [83.5, 84.65, 85.85, 87.0, 88.3, 90.1, 91.9, 93.7, 94.85, 95.95, 97.1, 98.2, 99.3, 100.4, 102.15, 103.75, 105.4, 106.7]
GATES = ((88.3, 90.1), (91.9, 93.7), (100.4, 102.15))


def food_court(ap, b):
    m, g = Mesh("Comercial_vidriera", b["name"]), Mesh("Comercial_plazoleta", b["name"])
    X = east(m, UE)
    zt, zm = 5.90, 5.55
    pc.wall(X, 77.0, FRONT[0], TF - .02, 5.95, "band_wing", (), .24)
    pc.wall(X, FRONT[-1], 109.62, TF - .02, 5.95, "band_wing", (), .24)
    X.box(FRONT[0], FRONT[-1], -.20, .0, zt, 5.955, "band_wing")
    for a, c in zip(FRONT, FRONT[1:]):
        open_ = (a, c) in GATES
        X.face([(a, -.08, zm if open_ else TF), (c, -.08, zm if open_ else TF), (c, -.08, zt), (a, -.08, zt)], "glass_court")
        X.face([(c, -.082, zm if open_ else TF), (a, -.082, zm if open_ else TF), (a, -.082, zt), (c, -.082, zt)], "glass_court")
        X.box(a, c, -.12, -.04, zm - .03, zm + .03, "aluminium")
        X.box(a, c, -.12, -.04, zt - .05, zt + .01, "aluminium")
        if not open_:
            X.box(a, c, -.12, -.04, TF - .01, TF + .07, "aluminium")
            X.panel(a + .04, c - .04, 4.50, 4.62, -.076, "panel_frost")         # frosted band at eye level
    for a in FRONT:
        X.box(a - .035, a + .035, -.14, .0, TF - .01, zt + .01, "aluminium")
    for a, c in GATES:                                                          # leaves folded outwards
        for x, turn in ((a + .05, 82), (c - .05, 98)):
            D = X.at(x, -.02, TF, turn)
            w = (c - a) / 2 - .06
            D.sheet([(.03, 0, .06), (w, 0, .06), (w, 0, 2.02), (.03, 0, 2.02)], "glass_court")
            for z in (.05, 2.01):
                D.box(.02, w + .01, -.02, .02, z - .045, z + .045, "aluminium")
            for y in (-.05, .05):
                D.tube((w - .10, y, .75), (w - .10, y, 1.55), .014, "steel", 6)
            for z in (.85, 1.45):
                D.tube((w - .10, -.05, z), (w - .10, .05, z), .010, "steel", 5)
    # room: floor, ceiling, back with counters. Its furniture is the one of the pictures: orange chairs, dark square tables, a steel railing behind the doors
    u0 = 213.4
    ubox(g, u0, UE - .02, -108.8, -83.3, TF - .22, TF - .002, "concrete", "terrazzo")
    pc.ceiling(apron(g, 0), u0, UE - .10, -108.8, -83.3, 5.92, 3.2)
    I = east(g, u0)
    I.panel(83.3, 108.8, TF - .02, 5.94, 0, "interior_wall")
    apron(g, -108.8).panel(u0, UE - .20, TF - .02, 5.94, 0, "interior_wall")
    land(g, -83.3).panel(-UE + .20, -u0, TF - .02, 5.94, 0, "interior_wall")
    for i, mat in enumerate(("fascia_red", "gate_green", "orange", "fascia_red", "door_blue")):                        # counters of the shops: names not known, plain
        x = 84.3 + 4.9 * i
        I.box(x, x + 4.3, .9, 1.55, TF - .01, TF + 1.08, "interior_wall")
        I.box(x - .03, x + 4.33, .85, 1.62, TF + 1.07, TF + 1.12, "dark_grey")
        I.box(x, x + 4.3, 1.20, 1.45, 5.35, 5.93, mat)
        I.panel(x + .2, x + 4.1, 4.95, 5.30, .02, "lamp_sign")
        I.box(x + 4.42, x + 4.62, -.01, 1.55, TF - .01, 5.93, "interior_wall")
    for i in range(8):
        for j in range(2):
            x, y = 87.0 + 2.65 * i, 3.4 + 2.3 * j
            table(I, x, y, TF, .72)
            for dx, dy, turn in ((0, -.62, 0), (0, .62, 180), (-.62, 0, 270), (.62, 0, 90)):
                if (i + j) % 2 == 0 or dx == 0:
                    chair(I, x + dx, y + dy, TF, turn)
    pc.railing(X, [(88.5, -1.05, TF), (90.6, -1.05, TF)], 0, 1.0, "steel", 1.0, (.2, .4, .6, .8))
    pc.railing(X, [(91.5, -1.05, TF), (99.5, -1.05, TF)], 0, 1.0, "steel", 1.6, (.2, .4, .6, .8))
    for a in (79.1, 82.1, 85.0):
        spot(X, a, 6.72)
    # camera on its bracket at the corner of the roof
    for p, q in (((77.35, -.20, 6.9), (77.35, -.20, 7.75)), ((77.35, -.20, 7.75), (76.95, .35, 7.80)), ((76.95, .35, 7.82), (76.95, .35, 7.62))):
        X.tube(p, q, .025, "panel_white", 6)
    X.tube((76.95, .35, 7.45), (76.95, .35, 7.64), .10, "white", 12)
    for q in (m, g):
        q.done(30)


# ---------------------------------------------------------------------------------- roof of the wing
def cooling_tower(m, u, v, z0, shoulder, top, w=.90, slot=(7.94, 8.23)):
    """White cooling tower: casing with a dark air slot, chamfered shoulder and a round stack that opens upwards."""
    ubox(m, u - w, u + w, v - w, v + w, z0, slot[0], "panel_white")
    ubox(m, u - w + .05, u + w - .05, v - w + .05, v + w - .05, slot[0] - .01, slot[1] + .01, "void")
    for x0, x1 in ((-w, -w + .11), (-.11, .11), (w - .11, w)):
        for y0, y1 in ((-w, -w + .11), (w - .11, w)):
            ubox(m, u + x0, u + x1, v + y0, v + y1, slot[0] - .01, slot[1] + .01, "panel_white")
    for x0, x1 in ((-w, -w + .10), (w - .10, w)):                               # one slot only on the short faces
        for y0, y1 in ((-w + .10, -.34), (.34, w - .10)):
            ubox(m, u + x0, u + x1, v + y0, v + y1, slot[0] - .01, slot[1] + .01, "panel_white")
    ubox(m, u - w, u + w, v - w, v + w, slot[1], shoulder, "panel_white")
    lo, hi = ([F(u + x * k, v + y * k) for x, y in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for k in (w - .002, w - .16))
    m.hexa([(*c, shoulder - .01) for c in lo], [(*c, shoulder + .15) for c in hi], "panel_white")
    utube(m, (u, v, shoulder + .13), (u, v, top), .60, "panel_white", 20, .675)
    utube(m, (u, v, top - .02), (u, v, top + .010), .635, "void", 20)
    utube(m, (u, v, top - .02), (u, v, top + .035), .12, "metal_grey", 10)


def wing_roof(ap, b):
    m, k = Mesh("Comercial_cubierta", b["name"]), Mesh("Comercial_equipos", b["name"])
    out = [(186.57, -118.02), (191.4, -113.2), (196.72, -113.1), (197.0, VN), (223.75, VN), (223.75, -109.6), (UE, -109.6), (UE, -77.0), (205.42, -77.0), (199.03, -82.12), (187.46, -94.0), (187.46, -112.56), (186.57, -112.56)]
    pc.parapet_roof(m, FF(*out), 5.95, TOP, "band_wing", "roof_membrane", "ceiling", "metal_grey", .20, TOP - DECK)
    # closed south wall, seen by nobody: plain
    s = apron(m, -77.0)
    s.panel(207.88, UE, F0, 5.95, 0, "band_wing")
    foot(s, 207.9, 222.99, 1.04)
    s.box(222.98, UE, -.02, .0, BB, TF, "band_wing")
    # white box with its panel joints, silver pipes at its corner
    z = DECK - .02
    ubox(m, 206.45, 218.35, -107.70, -99.60, z, 10.30, "panel_white", "roof_white")
    L = land(m, -107.70)
    for x in (-213.9, -209.6):
        L.box(x - .012, x + .012, -.01, .008, z, 10.28, "metal_grey")
    L.box(-218.34, -206.46, -.01, .008, 8.89, 8.914, "metal_grey")
    X = east(m, 218.35)
    for x in (102.3, 105.0):
        X.box(x - .012, x + .012, -.01, .008, z, 10.28, "metal_grey")
    for u in (218.52, 218.86):
        utube(k, (u, -107.80, z), (u, -107.80, 10.28), .13, "duct_silver", 12)
        utube(k, (u, -107.80, 10.27), (u, -107.80, 10.42), .16, "metal_grey", 12)
    utube(k, (219.75, -110.0, z), (219.75, -110.0, 7.75), .30, "duct_silver", 16)                                       # ventilator
    utube(k, (219.75, -110.0, 7.74), (219.75, -110.0, 8.30), .38, "duct_silver", 16, .30)
    utube(k, (219.75, -110.0, 8.29), (219.75, -110.0, 8.42), .36, "metal_grey", 16)
    utube(k, (213.9, -110.5, z), (213.9, -110.5, 7.60), .26, "door_blue", 16)                                           # blue tank, white dome with its rod, small vent
    utube(k, (213.9, -110.5, 7.59), (213.9, -110.5, 7.72), .26, "door_blue", 16, .12)
    utube(k, (210.05, -110.0, z), (210.05, -110.0, 7.45), .24, "panel_white", 16)
    utube(k, (210.05, -110.0, 7.44), (210.05, -110.0, 7.80), .30, "panel_white", 16, .10)
    utube(k, (210.05, -110.0, 7.75), (210.05, -110.0, 8.95), .018, "metal_grey", 6)
    utube(k, (215.95, -110.0, z), (215.95, -110.0, 7.72), .12, "metal_grey", 10)
    utube(k, (215.95, -110.0, 7.70), (215.95, -110.0, 7.80), .19, "metal_grey", 10)
    cooling_tower(k, 201.35, -105.10, z, 9.70, 10.65)
    cooling_tower(k, 201.50, -102.60, z, 9.65, 10.60)
    D = apron(k, 0)
    ubox(k, 202.38, 202.92, -103.25, -102.55, z, 9.68, "panel_white")           # white header beside the second tower
    pc.duct(D, [(202.70, -102.9, 9.60), (202.70, -102.9, 10.02), (202.22, -102.9, 10.02), (202.22, -102.9, 9.60)], .05, "metal_dark")
    pc.duct(D, [(202.20, -104.9, 9.45), (204.10, -104.9, 9.45)], .05, "metal_dark")
    utube(k, (204.10, -104.9, z), (204.10, -104.9, 9.42), .06, "panel_white", 8)
    for u in (203.0, 203.5):
        utube(k, (u, -104.9, z), (u, -104.9, 9.42), .03, "metal_grey", 6)
    pc.duct(D, [(202.20, -105.4, 7.75), (204.9, -105.4, 7.75), (204.9, -105.4, z)], .09, "fascia_red", z)
    ubox(k, 205.2, 206.3, -106.4, -105.6, z, 7.70, "metal_grey")
    for u, v, w, d, h in ((192.9, -109.3, 1.5, 1.0, 1.15), (194.8, -109.3, 1.5, 1.0, 1.15), (196.7, -109.3, 1.5, 1.0, 1.15), (195.4, -103.0, 2.3, 1.2, 1.2), (191.2, -101.6, 1.6, 1.0, 1.1)):
        pc.ac_unit(D, u, v, z, w, d, h, 2, "panel_white")
    pc.ac_unit(D, 210.6, -86.4, z, 5.0, 2.7, 1.45, 3, "panel_white")            # packaged unit with three fans (satellite)
    pc.duct(D, [(210.7, -85.0, 7.25), (206.6, -85.0, 7.25), (206.6, -88.4, 7.25)], .26, "duct_silver", z)
    pc.duct(D, [(199.6, -87.4, 7.15), (209.8, -87.4, 7.15)], .14, "duct_silver", z)
    ubox(k, 219.1, 220.2, -96.5, -90.6, z, 7.30, "panel_white")                 # white casings of the strip beside the parapet
    ubox(k, 220.5, 222.6, -99.0, -97.6, z, 7.55, "panel_white")
    ubox(k, 218.9, 219.9, -82.4, -78.2, z, 7.25, "panel_white")
    pc.duct(D, [(219.6, -90.7, 7.10), (219.6, -88.6, 7.10), (221.8, -88.6, 7.10), (221.8, -88.6, z)], .15, "duct_silver", z)
    ubox(k, 212.6, 217.6, -97.6, -92.0, z, 7.10, "roof_white")                  # low white roof south of the white box
    ubox(k, 206.6, 212.4, -96.4, -93.0, z, 6.86, "roof_dark")
    for u, v in ((203.4, -91.6), (201.2, -96.6), (197.6, -90.4), (193.6, -96.8)):
        pc.ac_unit(D, u, v, z, 1.4, .9, 1.05, 2, "panel_white")
    for q in (m, k):
        q.done(30)


# ---------------------------------------------------------------------------------- building of bridge 5 and the white roofs beside it
def bridge5(ap, b):
    """Its plan and height come from the satellite (outline, parapet lines, 1.19 m of shadow = 8.5 m). Façade never seen from the ground: like the blocks of the pier."""
    m, k = Mesh("Comercial_puente5", b["name"]), Mesh("Comercial_puente5_int", b["name"])
    fl, top, dk, v1 = 4.20, 8.50, 7.42, -64.90
    out = [(187.12, -70.62), (192.4, v1), (206.5, v1), (207.9, -66.8), (207.9, -77.02), (205.40, -77.02), (199.03, -82.10)]
    pc.parapet_roof(m, FF(*out), 6.98, top, "wall_white", "roof_grey", "ceiling", "panel_white", .30, top - dk)
    gate = (200.50, 202.90, fl - .022, 6.40)                                    # the floor of the bridge lies over the sill
    f = apron(m, v1)
    pc.wall(f, 192.4, 206.5, BAND5, 6.98, "wall_white", [gate], .24, "interior_wall")
    f.panel(192.4, 206.5, F0, BAND5, 0, "band_olive")
    W = pc.facade(m, F(187.12, -70.62), F(192.4, v1))
    C = pc.facade(m, F(206.5, v1), F(207.9, -66.8))
    E_ = east(m, 207.9)
    for g, a0, a1 in ((W, 0, W.length), (C, 0, C.length), (E_, 66.8, 77.02)):
        g.panel(a0, a1, BAND5, 6.98, 0, "wall_white")
        g.panel(a0, a1, F0, BAND5, 0, "band_olive")
    # roof: two dark strips with a white kerb between them along the front, white slab over the east end, equipment
    z = dk
    ubox(k, 193.6, 205.3, -68.90, -67.50, z - .01, z + .012, "roof_dark")
    ubox(k, 192.9, 205.3, -67.02, -65.22, z - .01, z + .014, "roof_dark")
    ubox(k, 193.0, 205.3, -67.46, -67.02, z - .01, 7.90, "panel_white")
    q = pc.facade(k, F(188.55, -70.65), F(193.08, -67.24))
    q.box(0, q.length, -.20, .20, z - .01, 7.90, "panel_white")
    ubox(k, 205.55, 207.62, -76.70, -67.20, z - .01, 8.44, "panel_white", "roof_white")
    ubox(k, 197.4, 200.1, -67.60, -66.25, z, 8.15, "panel_white")
    ubox(k, 196.3, 197.0, -69.1, -66.0, z, 7.66, "panel_white")
    D = apron(k, 0)
    for u, v, w in ((193.4, -73.2, 1.3), (195.2, -72.4, 1.3), (199.6, -75.0, 1.1), (199.6, -72.8, 1.1), (201.7, -73.0, 1.2), (202.9, -71.2, 1.6)):
        pc.ac_unit(D, u, v, z - .01, w, .85, .95, 1, "panel_white")
    # plain waiting room behind the bridge; it goes on to the terminal through the double door at the back (supposed)
    u0, u1, v0 = 193.0, 206.4, -72.4
    ubox(k, u0, u1, v0, v1 - .20, fl - .25, fl, "concrete", "terrazzo")
    ubox(k, gate[0] - .02, gate[1] + .02, v1 - .22, v1 - .004, fl - .24, fl - .026, "concrete", "terrazzo")
    pc.ceiling(D, u0, u1, v0, v1 - .22, 6.80)
    I = apron(k, v0)
    I.panel(u0, u1, fl - .02, 6.84, 0, "interior_wall")
    I.box(198.9, 200.7, -.02, .05, fl, fl + 2.15, "metal_grey")
    east(k, u0).panel(-v1 + .2, -v0, fl - .02, 6.84, 0, "interior_wall")
    west(k, u1).panel(v0, v1 - .2, fl - .02, 6.84, 0, "interior_wall")
    for u in (194.4, 203.4):
        pc.seats(apron(k, -70.6, fl), u, 0, 4, "seat", True)
    # two white roofs between this building and the east yard: height from their shadow, walls never seen
    for v0, v1_ in ((-75.30, -70.02), (-69.86, -65.95)):
        ubox(m, 207.88, 213.90, v0 + .12, v1_ - .12, F0, 4.45, "wall_white")
        pc.roof_sheet(apron(m, 0), 207.92, 214.10, [(v0, 4.62), (v1_, 4.62)], .20, "roof_white", "soffit_metal", "panel_white", True, .60)
    ubox(m, 207.95, 213.80, -70.15, -69.73, F0, 4.40, "wall_white")
    foot(east(m, 213.90), 66.07, 75.18, 1.04)
    foot(apron(m, -66.07), 207.9, 213.9, 1.04)
    for q in (m, k):
        q.done(30)


BAND5 = 2.00


# ---------------------------------------------------------------------------------- east end of the front pavement
def front_end(ap, b):
    """Balcony and path beside the avenue (Street View, Aug 2023) under the white canopy that only the satellite shows, and the covered pavement beside the taxi lane.
    In 2023 the path went on as a ramp that turned back to a landing at z 0.95; the garden of the satellite picture stands there now. The second sheet of that picture lies exactly between
    the kerb of the lane and the wall of the balcony when it is 2.75 m high: a covered pavement at the level of the lane, to the door of the underpass."""
    m = Mesh("Comercial_anden", b["name"])
    A_ = apron(m, 0)
    u0, u1 = 186.60, 202.40
    zp = lambda u: MAIN + (2.42 - MAIN) * (u - u0) / (u1 - u0)
    # path along the avenue
    solid(m, ((u0 + .002, -125.05), (u0 + .002, -126.45), (u1, -126.45), (u1, -125.05)), F0, lambda u, v: zp(u), "concrete_light", "concrete")
    solid(m, ((u0 + .002, -126.44), (u0 + .002, -126.62), (u1 + .4, -126.62), (u1 + .4, -126.44)), F0, lambda u, v: zp(u) + .24, "concrete_light")
    # balcony: five steps down from the pavement, level floor, white kerb and grey tubes with their top at z 3.51
    v0, v1, zb = -125.06, -123.40, 2.70
    st = pc.Frame(m, F(u0, 0), (-V[0], -V[1]))                                  # looks along +u: a = -v
    p = [(.002, F0), (.002, MAIN)]
    for i in range(5):
        p += [(.34 * (i + 1), MAIN - .18 * i), (.34 * (i + 1), MAIN - .18 * (i + 1))]
    st.extrude([*p, (1.74, zb), (1.74, F0)], -v1, -v0, "concrete", "concrete_light")
    ubox(m, u0 + 1.72, 202.0, v0, v1, F0, zb, "concrete_light", "concrete")
    ubox(m, 201.86, 202.02, v0 + .002, v1 + .02, zb - .02, 2.95, "band_wing")
    ubox(m, u0 + 1.74, 201.88, v1 - .14, v1 + .02, zb - .02, 2.95, "band_wing")
    r = dict(mat="rail_grey", spacing=1.46, rails=(.18, .38))
    pc.railing(A_, [(u0 + .08, v1 - .06, MAIN), (u0 + 1.74, v1 - .06, 2.93), (201.93, v1 - .06, 2.93), (201.93, v0 + .09, 2.93)], 0, .58, **r)
    pc.railing(A_, [(u0 + 1.80, v0 + .09, zb), (201.93, v0 + .09, zb)], 0, .81, "rail_grey", 1.46, (.30,))
    pc.railing(A_, [(u0 + .08, v0 - .06, MAIN), (u1, v0 - .06, zp(u1))], 0, .90, "rail_grey", 1.55, (.45,))
    # covered pavement between the lane and the wall of the balcony; at its east end a low wall holds the bank
    ubox(m, 186.66, 203.62, -123.43, -121.42, F0, .15, "concrete_light", "concrete")
    hold = lambda u, v: .30 + .22 * (-121.42 - v)
    solid(m, ((203.60, -121.43), (203.60, -123.64), (203.80, -123.64), (203.80, -121.43)), F0, hold, "concrete_light")
    solid(m, ((201.98, -123.42), (201.98, -123.62), (203.62, -123.62), (203.62, -123.42)), F0, lambda u, v: hold(0, -123.62) + .008, "concrete_light")
    e = east(m, 186.62)
    p = [(186.60, -123.12), (186.67, -123.12), (186.67, -122.16), (186.60, -122.16)]
    against(m, p, (p[0], p[3]), .13, 2.34, "metal_grey", bottom=True)
    e.box(122.24, 123.04, .03, .07, .16, 2.26, "metal_dark")
    # two flat white sheets on posts that stand on the edges of the paths
    for x0, x1, y0, y1, z, edges in ((185.90, 204.40, -126.90, -124.10, 5.86, (-126.53, -125.045)), (187.47, 203.47, -123.15, -121.53, 2.75, (-121.66,))):
        pc.roof_sheet(A_, x0, x1, [(y0, z), (y1, z)], .09, "roof_white", "soffit_metal", "panel_white", False)
        high = z > 5
        for i in range(5):
            u = 188.3 + (202.2 - 188.3) * i / 4 if high else 188.3 + (201.7 - 188.3) * i / 4
            for v in edges:
                utube(m, (u, v, 1.0 if high else .10), (u, v, z - .10), .05, "panel_white", 8)
            utube(m, (u, y0 + .05 if high else -123.46, z - .13), (u, y1 - .05, z - .13), .035, "panel_white", 6)
    m.done(30)


# ---------------------------------------------------------------------------------- hut of LATAM Cargo and green gate of the yard
def cargo_hut(ap, b):
    m = Mesh("Caseta_latam", b["name"])
    o = [(228.20, -78.25), (234.60, -78.35), (235.60, -74.65), (233.90, -71.85), (229.10, -73.55)]
    i = [(228.90, -77.72), (234.15, -77.80), (235.12, -74.72), (233.72, -72.40), (229.42, -73.90)]
    z0, zt = 2.60, lambda u, v: 2.80 + .24 * (v + 78.30) / 6.45                 # flat underside; the sheet falls towards the front
    m.prism(FF(*i), F0, .06, "concrete", "concrete", False)
    c = [sum(k) / 5 for k in zip(*FF(*i))]
    for k, (p, q) in enumerate(zip(i[1:], i[2:] + i[:1])):                      # four sides; the back one is open above the counter
        n = math.dist(p, q)
        f = pc.facade(m, F(*p), F(*q))
        if math.dist(f.p(n / 2, 1.0)[:2], c) < math.dist(f.p(n / 2, -1.0)[:2], c):
            f = pc.facade(m, F(*q), F(*p))
        pc.wall(f, 0, n, F0, z0 + .01, "wall_pale", [(n / 2 - 1.45, n / 2 + 1.45, .95, 2.25)] if k == 2 else (), .10, "wall_white")
    f = pc.facade(m, F(*i[1]), F(*i[0]))                                        # front: beige pier, opening under the blue fascia, painted brick wall
    n = f.length
    f.box(0, .35, -.38, .02, F0, z0 + .01, "spandrel_beige")
    pc.wall(f, 4.20, n, F0, z0 + .01, "wall_pale", (), .14, "wall_white")
    f.box(.34, 4.21, -.07, .06, 2.27, 2.58, "logo_latam_blue")
    f.art(logo("latam", {"logo_latam_blue": "ink_white"}), .58, 2.27, 2.425, .064)
    f.box(.60, 3.0, -.80, -.40, .05, 1.05, "wall_pale")
    f.box(.55, 3.05, -.85, -.33, 1.05, 1.09, "dark_grey")
    pc.strip_light(f, n / 2, -1.6, z0 - .004, 1.2)
    slab(m, o, z0, zt, "panel_white", "roof_white", "soffit_metal")
    for k in range(15):                                                         # ribs of the sheet, along the slope
        u = 228.60 + .40 * k
        va, vb = -78.24, min((-73.70 + (u - 229.1) * .354 if u > 229.1 else -73.8 - (229.1 - u) * 3.5) - .12, -72.2 - max(0, u - 233.9) * 1.7)
        solid(m, ((u - .04, va), (u + .04, va), (u + .04, vb), (u - .04, vb)), lambda x, y: zt(x, y) - .02, lambda x, y: zt(x, y) + .035, "roof_white")
    # green sheet gate: two leaves between the terminal and the hut, with its posts
    g = Mesh("Porton_verde", b["name"])
    p, q = (225.06, -78.45), (228.88, -77.66)
    f = pc.facade(g, F(*q), F(*p))
    n = f.length
    for x0, x1 in ((.06, n / 2 - .02), (n / 2 + .02, n - .06)):
        f.box(x0, x1, -.025, .025, .08, 2.25, "gate_green")
        for z in (.12, 1.15, 2.20):
            f.box(x0, x1, -.05, .05, z - .03, z + .03, "gate_green")
    for x in (.03, n - .03):
        f.tube((x, 0, F0), (x, 0, 2.38), .05, "gate_green", 8)
    for q_ in (m, g):
        q_.done(30)


def build(ap, b):
    parts = {"Caseta_LATAM": (cargo_hut,), "Anden_Oriental": (front_end,)}
    for part in parts.get(b["name"], (road_side, ground_floor, terrace, kiosk, membrane, food_court, wing_roof, bridge5)):
        part(ap, b)
