"""Fuel yard at the north end of the lane: three white tanks in a concrete containment, salmon canopy in front of them, cream office with a grey-blue roof and boundary wall.
Bases of the tanks and heights: satellite picture of 2026 (lean of each cylinder) and video of 22 December 2026, second 281. Posts of the canopy and stair: supposed."""
import math

from aptkit import pieces as pc
from aptkit.mesh import Mesh

import common as c
import hangares as h

F0, YARD = pc.FOUNDATION, 1.25


def tank(m, t, s, r, z0, z1, rail=0.0):
    """Upright tank: ring beam, plate courses, low cone, ladder on the lane side, railing on the roof."""
    n = 28
    m.tube((t, s, z0 - .06), (t, s, z0 + .16), r + .18, "concrete_light", n)
    m.tube((t, s, z0 + .15), (t, s, z1), r, "hg_tank", n)
    m.tube((t, s, z1 - .02), (t, s, z1 + .22), r + .03, "hg_tank", n, .12)
    for i in range(1, round((z1 - z0) / 1.55)):
        z = z0 + .15 + 1.55 * i
        m.tube((t, s, z - .02), (t, s, z + .02), r + .014, "hg_tank_seam", n)
    m.tube((t, s, z1 + .15), (t, s, z1 + .45), .09, "hg_yellow", 8)
    for k in (-.22, .22):                                                       # ladder
        m.tube((t + r + .20, s + k, z0 - .02), (t + r + .20, s + k, z1 + (.95 if rail else .3)), .024, "hg_yellow", 5)
        for z in (z0 + 1.2, z0 + 3.6, z1 - .4):
            m.tube((t + r - .03, s + k, z), (t + r + .20, s + k, z), .016, "hg_yellow", 4, caps=False)
    for i in range(round((z1 - z0) / .38)):
        z = z0 + .30 + .38 * i
        m.tube((t + r + .20, s - .22, z), (t + r + .20, s + .22, z), .013, "hg_yellow", 4, caps=False)
    if rail:
        q = [(t + (r - .06) * math.cos(2 * math.pi * i / 14 + .22), s + (r - .06) * math.sin(2 * math.pi * i / 14 + .22)) for i in range(14)]
        for i, (a, b) in enumerate(q):
            m.tube((a, b, z1 - .03), (a, b, z1 + rail), .02, "hg_yellow", 4, caps=False)
            if i != 13:
                for z in (z1 + rail * .52, z1 + rail - .02):
                    m.tube((a, b, z), (*q[(i + 1) % 14], z), .017, "hg_yellow", 4, caps=False)


def yard(m):
    t0, t1, s0, s1 = -312.1, -300.6, -284.5, -268.4
    m.box(t0 + .2, t1 - .2, s0 + .2, s1 - .2, F0, YARD, "concrete_old", "slab")
    g0, g1 = s0 + 13.2, s0 + 14.4                                               # opening of the stair in the front wall
    for q in ((t0, t1, s0, s0 + .22), (t0, t1, s1 - .22, s1), (t0, t0 + .22, s0 + .21, s1 - .21), (t1 - .22, t1, s0 + .21, g0), (t1 - .22, t1, g1, s1 - .21)):
        m.box(*q, F0, YARD + .55, "hg_wall_worn", "concrete_light")
    for t, s, r, top, rail in ((-309.8, -282.3, 1.85, 9.35, 1.1), (-308.9, -271.5, 1.85, 9.35, 1.1), (-310.0, -276.9, 1.42, 6.55, 0.0)):
        tank(m, t, s, r, YARD, top, rail)
    # pipes from the tanks to the pump on the front wall
    for s, t in ((-282.3, -308.0), (-276.9, -308.7), (-271.5, -307.1)):
        m.pipe([(t, s, YARD + .45), (-303.2, s, YARD + .45), (-303.2, s, YARD - .02)], .055, "metal_grey", 6)
    m.box(-303.45, -302.95, -283.0, -271.0, YARD - .02, YARD + .12, "concrete_light")
    m.pipe([(-303.2, -282.6, YARD + .30), (-303.2, -271.2, YARD + .30)], .06, "metal_grey", 6)
    m.box(-302.6, -301.9, -277.6, -276.2, YARD - .02, YARD + .12, "concrete_light")
    m.box(-302.5, -302.0, -277.4, -276.7, YARD + .11, YARD + .62, "hg_yellow")
    m.tube((-302.25, -276.75, YARD + .36), (-302.25, -276.35, YARD + .36), .16, "metal_grey", 10)
    f = pc.facade(m, (t1, s0), (t1, s1))                                        # stair and gate towards the lane
    f.box(13.2, 14.4, -.23, .0, F0, YARD, "concrete_old", "concrete_light")
    end = pc.stairs(f, 13.2, 14.4, -.01, 0.0, YARD, going=.28)
    for a in (13.23, 14.37):
        for b, z in ((.14, YARD), (end - .14, YARD / 7)):
            f.tube((a, b, z - .05), (a, b, z + 1.0), .022, "hg_yellow", 5)
        for k in (.52, .99):
            f.tube((a, .14, YARD + k), (a, end - .14, YARD / 7 + k), .02, "hg_yellow", 5)
    for a in (13.26, 14.34):                                                    # leaf that closes the opening
        f.tube((a, -.11, YARD + .06), (a, -.11, YARD + 1.02), .02, "hg_yellow", 5)
    for z in (.08, .55, 1.0):
        f.tube((13.26, -.11, YARD + z), (14.34, -.11, YARD + z), .018, "hg_yellow", 5)
    for a in (13.21, 14.39):
        f.box(a - .03, a + .03, -.13, -.09, YARD + .30, YARD + .40, "hg_yellow")


def canopy(m):
    """Salmon sheet roof with a low ridge along s, on eight steel columns."""
    s0, s1, tr = -282.6, -268.1, -291.8
    e0, e1 = -297.5, -284.65
    f = c.frames(m)[0](0)                                                       # looks to the lane: a = s, b = t
    x = [(e0, 4.20), (tr, 4.62), (e1, 4.20)]
    for (ta, za), (tb, zb) in zip(x, x[1:]):
        m.face([(ta, s0, za), (tb, s0, zb), (tb, s1, zb), (ta, s1, za)], "hg_salmon")
        m.face([(ta, s1, za - .05), (tb, s1, zb - .05), (tb, s0, zb - .05), (ta, s0, za - .05)], "hg_under_light")
        for s, k in ((s0, 1), (s1, -1)):
            q = [(ta, s, za - .05), (tb, s, zb - .05), (tb, s, zb), (ta, s, za)]
            m.face(q[::k], "hg_salmon_edge")
    m.face([(e0, s1, 4.15), (e0, s0, 4.15), (e0, s0, 4.20), (e0, s1, 4.20)], "hg_salmon_edge")
    m.face([(e1, s0, 4.15), (e1, s1, 4.15), (e1, s1, 4.20), (e1, s0, 4.20)], "hg_salmon_edge")
    pc.roof_ribs(f, s0, s1, [(e0, 4.20), (tr, 4.62)], "hg_salmon", .70)
    pc.roof_ribs(f, s0, s1, [(tr, 4.62), (e1, 4.20)], "hg_salmon", .70)
    z = lambda t: 4.62 - .42 * abs(t - tr) / (abs(e1 - tr) if t > tr else abs(e0 - tr))
    rows = [s0 + .5 + (s1 - s0 - 1.0) * i / 3 for i in range(4)]
    for s in rows:
        for t in (-296.3, -286.0):
            m.box(t - .10, t + .10, s - .10, s + .10, F0, z(t) - .20, "hg_tube")
            m.box(t - .24, t + .24, s - .24, s + .24, F0, .14, "concrete")
        for a, b in ((-297.35, tr), (tr, -284.8)):
            c.bar(m, (a, s, z(a) - .19), (b, s, z(b) - .19), .10, .22, "hg_tube")
    for t in (-297.2, -295.4, -293.6, tr, -290.0, -288.2, -286.4, -284.9):
        c.bar(m, (t, s0 + .05, z(t) - .075), (t, s1 - .05, z(t) - .075), .06, .08, "metal_grey")


def office(m):
    """Cream L-shaped office with a grey-blue roof, and the white strip beside it."""
    s0, s1, t0, t1 = -288.9, -286.8, -299.5, -293.0
    q = [(t0, s0), (t1, s0), (t1, s1), (t0, s1)]
    north, front, south, back = pc.facades(m, q)
    w, d = (.55, 1.55, 1.0, 2.05), (1.0, 1.9, F0, 2.10)
    v = (3.2, 4.6, 1.0, 2.05)
    pc.wall(front, 0, front.length, F0, 2.72, "hg_wall_cream", [w], thickness=.15)
    pc.window(front, w, 2, ())
    pc.wall(north, 0, north.length, F0, 2.72, "hg_wall_cream", [v], thickness=.15)
    pc.window(north, v, 2, ())
    pc.wall(south, 0, south.length, F0, 2.72, "hg_wall_cream", [d], thickness=.15)
    pc.door(south, d[0], d[1], 2.10, 1, "metal_grey")
    pc.wall(back, 0, back.length, F0, 2.72, "hg_wall_cream", thickness=.15)
    m.box(t0 + .16, t1 - .16, s0 + .16, s1 - .16, F0, .10, "concrete_old", "floor_tile")
    m.box(t0 + .05, t1 - .05, s0 + .05, s1 - .05, 2.70, 2.80, "soffit")
    h.roof(m, t0 - .25, t1 + .30, [(s0 - .28, 2.84), (s1 + .22, 3.10)], "hg_blue_grey", under="hg_under_light", ribs=.70)
    m.hexa([(t0 + .02, s1 - .16, 2.71), (t1 - .02, s1 - .16, 2.71), (t1 - .02, s1 - .01, 2.71), (t0 + .02, s1 - .01, 2.71)],
           [(t0 + .02, s1 - .16, 3.03), (t1 - .02, s1 - .16, 3.03), (t1 - .02, s1 - .01, 3.045), (t0 + .02, s1 - .01, 3.045)], "hg_wall_cream")
    for t in (t0 + .08, t1 - .08):
        x = [(t - .06, s0 + .02), (t + .06, s0 + .02), (t + .06, s1 - .02), (t - .06, s1 - .02)]
        m.hexa([(*y, 2.71) for y in x], [(y[0], y[1], 2.80 if y[1] == s0 + .02 else 3.045) for y in x], "hg_wall_cream")
    m.box(-299.5, -293.4, -286.1, -284.95, F0, 2.35, "hg_wall", "hg_white")     # white strip: closed store
    f = pc.facade(m, (-293.4, -286.1), (-293.4, -284.95))
    f.box(.12, 1.03, -.01, .04, .04, 2.05, "metal_grey")


def build(ap, b):
    m = Mesh("Combustible_Patio", b["name"])
    yard(m)
    m.box(-299.6, -296.1, -285.0, -268.3, F0, .035, "concrete_old", "paver")     # paved strip between the yard and the canopy
    m.box(-311.5, -286.0, -267.3, -267.1, F0, 2.45, "hg_wall_cream", "concrete_light")
    for i in range(9):
        t = -311.4 + 25.3 * i / 8
        m.box(t - .14, t + .14, -267.42, -266.98, F0, 2.58, "hg_wall_cream", "concrete_light")
    m.done()
    m = Mesh("Combustible_Techo", b["name"])
    canopy(m)
    office(m)
    m.done()
