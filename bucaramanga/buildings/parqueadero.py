"""Roofs of the car park: two rows of cantilever frames (yellow-orange steel, dark-blue sheets) that rise towards the lane between them, the white hut at the end of the south row
the masonry booth of the way out and the low concrete wall round the west end. The floor climbs from the avenue to the terminal (tools/relieve.py): each block of roof is level and its footings follow the ground.
Plan: satellite picture of 2026. Structure: 360 photo of September 2021 and Street View of August 2023 (west end): posts at the head of the bays, second leg, strut and beam.
See research/notes_hangares.md."""
import math

from aptkit import geom, pieces as pc
from aptkit.mesh import Mesh

import common as c

F0 = pc.FOUNDATION
STEEL, SHEET, EDGE = "hg_yellow", "hg_park_blue", "hg_park_edge"
OUT, BACK = 4.82, -.38                                                          # reach of the sheet from the line of posts
SLOPE = .085
low = lambda b: 3.05 + SLOPE * b                                                # underside of the beam over the car park


def member(f, p, q, w, h, mat=STEEL):
    """Straight member between two points (b, z) of the plane a = p[0] = q[0]; h across it."""
    (a, b0, z0), (_, b1, z1) = p, q
    k = math.hypot(b1 - b0, z1 - z0)
    nb, nz = -(z1 - z0) / k * h / 2, (b1 - b0) / k * h / 2
    f.extrude([(b0 - nb, z0 - nz), (b1 - nb, z1 - nz), (b1 + nb, z1 + nz), (b0 + nb, z0 + nz)], a - w / 2, a + w / 2, mat)


def frame(f, a, g=0.0):
    """One support: footing, post, leg that receives the strut, cantilever beam. g: ground at the post, over the level of the car park."""
    f.box(a - .25, a + .25, -.30, .62, g + F0, g + .24, "hg_yellow_base")
    f.box(a - .10, a + .10, -.10, .10, g + .22, low(0) + .05, STEEL)
    f.box(a - .09, a + .09, .27, .45, g + .22, 1.46, STEEL)
    f.box(a - .07, a + .07, .09, .28, 1.10, 1.24, STEEL)
    member(f, (a, .36, 1.36), (a, 2.62, low(2.62) + .06), .15, .16)
    member(f, (a, .36, 1.36), (a, .08, 2.55), .12, .13)
    f.extrude([(-.34, low(-.34)), (4.72, low(4.72)), (4.72, low(4.72) + .34), (-.34, low(-.34) + .36)], a - .085, a + .085, STEEL)
    f.box(a - .13, a + .13, -.13, .13, low(0) - .06, low(0) + .02, STEEL)


def block(f, a0, a1, frames, z):
    """Roof from a0 to a1 on its frames; the footings follow the ground."""
    for a in frames:
        frame(f, a, min(0.0, min(c.ground_z(*f.p(a, b, 0)[:2]) for b in (-.3, .62)) - z))
    top = lambda b: low(b) + .36
    for i in range(7):                                                          # purlins
        b = -.24 + (4.62 + .24) * i / 6
        f.extrude([(b - .035, top(b - .035) - .02), (b + .035, top(b + .035) - .02), (b + .035, top(b + .035) + .14), (b - .035, top(b - .035) + .14)], a0 + .10, a1 - .10, STEEL)
    f.box(a0 + .06, a1 - .06, -.36, -.30, top(-.3) - .20, top(-.3) + .12, STEEL)  # channel along the posts
    pc.roof_sheet(f, a0, a1, [(BACK, top(BACK) + .175), (OUT, top(OUT) + .175)], .05, SHEET, "hg_under_red", EDGE, True, .66)


def strip(m, line, width, top, foot, mat, cap=None):
    """Concrete wall along a line of points (u, v): top and foot give the height at each point."""
    p = c.FF(*line)
    n = []
    for i in range(len(p)):
        a, b = p[max(i - 1, 0)], p[min(i + 1, len(p) - 1)]
        e = [(q[1][0] - q[0][0], q[1][1] - q[0][1]) for q in ((a, p[i]), (p[i], b)) if q[0] != q[1]]
        e = [(x / math.hypot(x, y), y / math.hypot(x, y)) for x, y in e]
        x, y = sum(q[0] for q in e), sum(q[1] for q in e)
        k = math.hypot(x, y)
        x, y = x / k, y / k
        s = width / 2 / max(.5, x * e[0][0] + y * e[0][1])                       # mitre
        n.append((-y * s, x * s))
    lo, up = [foot(*q) for q in line], [top(*q) for q in line]
    left = [(q[0] + d[0], q[1] + d[1]) for q, d in zip(p, n)]
    right = [(q[0] - d[0], q[1] - d[1]) for q, d in zip(p, n)]
    for i in range(len(p) - 1):
        j = i + 1
        m.face([(*right[i], lo[i]), (*right[j], lo[j]), (*right[j], up[j]), (*right[i], up[i])], mat)
        m.face([(*left[j], lo[j]), (*left[i], lo[i]), (*left[i], up[i]), (*left[j], up[j])], mat)
        m.face([(*right[i], up[i]), (*right[j], up[j]), (*left[j], up[j]), (*left[i], up[i])], cap or mat)
    for i, a, b in ((0, left, right), (len(p) - 1, right, left)):
        m.face([(*a[i], lo[i]), (*b[i], lo[i]), (*b[i], up[i]), (*a[i], up[i])], mat)


# low pale wall round the west end, .45 m over the floor, and the kerb below it (satellite 2026, same points as tools/landside.py; heights: Street View, August 2023)
MURO = [(87.5, -170.7), (84.5, -170.6), (82.7, -170.0), (80.8, -169.0), (79.3, -167.6), (77.7, -166.1), (76.4, -164.6), (75.7, -163.0), (75.4, -161.1), (75.4, -158.4), (75.3, -149.8), (75.25, -146.7), (75.35, -145.0), (76.0, -142.7), (77.25, -141.0), (78.7, -139.6), (80.2, -138.3), (81.8, -137.1), (83.5, -136.6)]
BORDILLO = [(87, -172.7), (84.5, -172.5), (82.1, -172.0), (80, -170.9), (78.2, -169.2), (76.2, -166.2), (75, -163.8), (73.9, -160.5), (73.6, -157), (73.5, -147.6), (74.5, -144.2), (76.2, -140.8), (78.4, -138), (80.9, -136),
            (83.6, -134.9), (87.5, -134.6)]
NORTE, SUR = -170.7, -136.6                                                      # lines of the wall along the avenue (from the way in) and along the front road
TOP_N, TOP_S = [(87.5, 2.72), (104, 2.62), (125, 2.20), (137.3, 2.32)], [(83.5, 3.70), (94.5, 3.78), (109.2, 3.86), (110.0, 3.42)]


def at(table, x):
    for (a, p), (b, q) in zip(table, table[1:]):
        if x <= b:
            return p + (q - p) * max(0.0, x - a) / (b - a)
    return table[-1][1]


def straight(u0, u1, v, step=11.0):
    n = max(1, round(abs(u1 - u0) / step))
    return [(u0 + (u1 - u0) * i / n, v) for i in range(n + 1)]


def walls(m):
    """Low wall round the west end, from the way in to u 110 on the side of the terminal, and the retaining kerb of the road round it, .6 m over that road."""
    foot = lambda u, v: min(c.ground_uv(u + i, v + j) for i in (-.8, 0, .8) for j in (-.8, 0, .8)) - .9
    n = len(MURO) - 1
    line = [(u, v, at(TOP_N, u)) for u, v in straight(137.3, 87.5, NORTE)] + [(*q, 2.72 + .98 * i / n) for i, q in enumerate(MURO)][1:] + [(u, v, at(TOP_S, u)) for u, v in straight(83.5, 109.2, SUR)[1:]] + [(110.0, SUR, 3.42)]
    tops = {(u, v): z for u, v, z in line}
    strip(m, [q[:2] for q in line], .27, lambda u, v: tops[(u, v)], foot, "hg_concrete_wall", "concrete_light")
    side = max((.10, -.10), key=lambda k: -math.dist(geom.offset(BORDILLO, k)[8], (120, -152)))        # its face on the line of the kerb, the body towards the lawn
    line = geom.offset(BORDILLO, side)
    road = lambda q: min(c.ground_uv(q[0] + i, q[1] + j) for i in (-.6, 0, .6) for j in (-.6, 0, .6))
    level = {tuple(q): road(p) for q, p in zip(line, geom.offset(BORDILLO, -4 * side))}
    ends = tuple(line[0]), tuple(line[-1])
    strip(m, [tuple(q) for q in line], .24, lambda u, v: level[(u, v)] + (.18 if (u, v) in ends else .60), lambda u, v: level[(u, v)] - .9, "hg_concrete_old", "concrete_old")


def hut(m):
    """White hut with a dark brown corrugated roof between the last bays and the crossing. Roof: satellite; doors and window: supposed."""
    u0, u1, v0, v1 = 189.6, 192.2, -141.5, -136.4
    zg = max(c.ground_uv(u, v) for u in (u0, u1) for v in (v0, v1)) + .13
    Z0 = zg + .02
    q = c.FF((u0, v0), (u1, v0), (u1, v1), (u0, v1))
    f = c.land(m, v0, zg), c.apron(m, v1, zg), c.west(m, u0, zg), c.east(m, u1, zg)
    w, d = (-191.7, -190.1, 1.0, 2.05), (139.6, 140.5, F0 - Z0 + .6, 2.10)
    pc.wall(f[0], -u1, -u0, F0 - Z0 + .4, 2.62, "hg_wall", [w], thickness=.15)
    pc.window(f[0], w, 2, ())
    pc.wall(f[1], u0, u1, F0 - Z0 + .4, 2.62, "hg_wall", thickness=.15)
    pc.wall(f[2], v0, v1, F0 - Z0 + .4, 2.62, "hg_wall", thickness=.15)
    pc.wall(f[3], -v1, -v0, F0 - Z0 + .4, 2.62, "hg_wall", [d], thickness=.15)
    pc.door(f[3], d[0], d[1], 2.10, 1, "metal_grey")
    c.ubox(m, u0 + .16, u1 - .16, v0 + .16, v1 - .16, Z0 - .9, Z0 + .05, "concrete_old", "floor_tile")
    c.ubox(m, u0 + .02, u1 - .02, v0 + .02, v1 - .02, zg + 2.60, zg + 2.68, "soffit")
    pc.roof_sheet(c.apron(m, 0, zg), u0 - .22, u1 + .22, [(v0 - .25, 2.94), (v1 + .25, 2.74)], .05, "hg_brown", "hg_under_light", None, True, .40)
    for a in (u0 + .05, u1 - .05):                                              # cheeks under the slope
        g = c.apron(m, 0, zg)
        g.extrude([(v0 + .02, 2.66), (v1 - .02, 2.66), (v1 - .02, 2.72), (v0 + .02, 2.90)], a - .05, a + .05, "hg_wall")
    c.ubox(m, u0 + .02, u1 - .02, v0 + .02, v0 + .14, zg + 2.66, zg + 2.895, "hg_wall")


def booth(m):
    """White booth of the way out with its corrugated roof (Street View, August 2023); the door is supposed on the far side."""
    u0, u1, v0, v1 = 199.3, 201.2, -138.0, -136.5
    zg = max(c.ground_uv(u, v) for u in (u0, u1) for v in (v0, v1)) + .13
    f = c.land(m, v0, zg), c.apron(m, v1, zg), c.west(m, u0, zg), c.east(m, u1, zg)
    s, e, d = (199.8, 200.5, .92, 1.95), (136.75, 137.75, .92, 1.95), (-137.6, -136.85, F0 + .5, 1.98)
    pc.wall(f[0], -u1, -u0, F0 + .3, 2.22, "hg_wall", thickness=.12)
    pc.wall(f[1], u0, u1, F0 + .3, 2.22, "hg_wall", [s], thickness=.12)
    pc.window(f[1], s, 2, ())
    pc.wall(f[2], v0, v1, F0 + .3, 2.22, "hg_wall", [d], thickness=.12)
    pc.door(f[2], d[0], d[1], 1.98, 1, "metal_grey")
    pc.wall(f[3], -v1, -v0, F0 + .3, 2.22, "hg_wall", [e], thickness=.12)
    pc.window(f[3], e, 2, ())
    c.ubox(m, u0 + .13, u1 - .13, v0 + .13, v1 - .13, zg - .9, zg + .05, "concrete_old", "floor_tile")
    c.ubox(m, u0 + .02, u1 - .02, v0 + .02, v1 - .02, zg + 2.20, zg + 2.26, "soffit")
    g = c.east(m, 0, zg)
    pc.roof_sheet(g, -v1 - .28, -v0 + .28, [(u0 - .28, 2.60), (u1 + .30, 2.30)], .04, "hg_galv", "hg_under_light", None, True, .18)
    for a in (-v1 + .05, -v0 - .05):
        g.extrude([(u0 + .02, 2.24), (u1 - .02, 2.24), (u1 - .02, 2.30), (u0 + .02, 2.53)], a - .05, a + .05, "hg_wall")
    c.ubox(m, u0 + .02, u0 + .14, v0 + .02, v1 - .02, zg + 2.24, zg + 2.52, "hg_wall")


def build(ap, b):
    if b["name"] == "Techo_Parqueo_1":                                          # row beside the lane: posts at v -152.5, roof towards the terminal
        m = Mesh("Techo_Parqueo_1", b["name"])
        for u0, u1, posts in ((88.0, 104.6, (88.15, 92.74, 97.49, 102.23)), (107.3, 121.1, (110.32, 118.48)), (124.0, 135.2, (127.36, 135.04)), (139.9, 167.0, (143.0, 150.8, 158.6, 166.4)),
                              (168.0, 191.0, (170.7, 178.1, 185.6, 190.6)), (196.8, 205.0, (197.0, 204.8))):
            z = max(c.ground_uv(u, -152.5) for u in posts)
            block(c.apron(m, -152.5, z), u0, u1, posts, z)
        m.done()
        return
    m = Mesh("Techo_Parqueo_2", b["name"])                                      # row beside the front road: posts at v -138.2, roof towards the lane
    for u0, u1, posts in ((83.6, 121.4, (83.75, 89.15, 94.3, 99.45, 104.6, 110.08, 115.04, 120.0)), (122.6, 167.6, (124.99, 132.75, 140.52, 148.28, 156.05, 163.81, 166.4)),
                          (168.5, 189.2, (171.31, 179.46, 187.6)), (199.0, 206.8, (199.2, 206.6))):
        z = max(c.ground_uv(u, -138.2) for u in posts)
        block(c.land(m, -138.2, z), -u1, -u0, [-u for u in posts], z)
    m.done()
    m = Mesh("Parqueo_Muros", b["name"])
    walls(m)
    hut(m)
    booth(m)
    m.done()
