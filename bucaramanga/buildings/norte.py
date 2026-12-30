"""North of the avenue: roof of the taxi yard, blue shelter of the transport companies, restaurant Meson de Palonegro, base with the big ribbed roof and the huts beside it; and north of the CGAB,
the walled yard of the generators and the white block beside it.
Plans and roof colours: satellite picture of 2026 (second photo, tilt .07/.20 per metre of height); faces: Street View of March and August 2023. The faces that no picture shows are
plain and supposed. See research/notes_hangares.md."""
import math

from aptkit import geom
from aptkit import pieces as pc
from aptkit.mesh import Mesh

import common as c
import hangares as h


class Axis:
    """Oblique building: origin and two directions in (u, v). P(a, d) = point a metres along the front, d metres behind it (negative: in front)."""

    def __init__(self, m, o, end, back):
        self.m, self.o = m, o
        k, q = math.dist(o, end), math.dist(o, back)
        self.w, self.e = ((end[0] - o[0]) / k, (end[1] - o[1]) / k), ((back[0] - o[0]) / q, (back[1] - o[1]) / q)
        self.length, self.depth = k, q

    def P(self, a, d):
        return self.o[0] + self.w[0] * a + self.e[0] * d, self.o[1] + self.w[1] * a + self.e[1] * d

    def side(self, a0, d0, a1, d1, away):
        """Frame of the wall between two points; `away` = a point (a, d) on its inner side. a = 0 at the end that is on the left seen from outside."""
        p, q, i = c.F(*self.P(a0, d0)), c.F(*self.P(a1, d1)), c.F(*self.P(*away))
        if (q[0] - p[0]) * (i[1] - p[1]) - (q[1] - p[1]) * (i[0] - p[0]) < 0:
            p, q = q, p
        return pc.facade(self.m, p, q)

    def outline(self, a0, a1, d0, d1):
        return geom.ccw([c.F(*self.P(*q)) for q in ((a0, d0), (a1, d0), (a1, d1), (a0, d1))])

    def box(self, a0, a1, d0, d1, z0, z1, mat, top=None):
        self.m.prism(self.outline(a0, a1, d0, d1), z0, z1, mat, top, bottom=True)

    def at(self, a, d, z):
        return (*c.F(*self.P(a, d)), z)


def look(m, pts, mat, way):
    """Face with its outer side towards `way` (t, s, z), whatever the order of its points."""
    n = [0.0, 0.0, 0.0]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        n[0] += (p[1] - q[1]) * (p[2] + q[2])
        n[1] += (p[2] - q[2]) * (p[0] + q[0])
        n[2] += (p[0] - q[0]) * (p[1] + q[1])
    m.face(pts if sum(x * y for x, y in zip(n, way)) > 0 else pts[::-1], mat)


UP, DOWN = (0, 0, 1), (0, 0, -1)


def slab_roof(ax, quad, z, t, mat, under, edge):
    """Roof plane over four points (a, d) with a height each."""
    p = [ax.at(a, d, k) for (a, d), k in zip(quad, z)]
    lo = [(x, y, k - t) for x, y, k in p]
    look(ax.m, p, mat, UP)
    look(ax.m, lo, under, DOWN)
    cx, cy = sum(q[0] for q in p) / 4, sum(q[1] for q in p) / 4
    for i in range(4):
        j = (i + 1) % 4
        look(ax.m, [lo[i], lo[j], p[j], p[i]], edge, ((p[i][0] + p[j][0]) / 2 - cx, (p[i][1] + p[j][1]) / 2 - cy, 0))


def ribs(ax, a0, a1, line, pitch, height, width, mat, across=True):
    """Ribs of a sheet roof. across: they run along d over line = [(d, z), ...], one every `pitch` along a; otherwise the other way round."""
    n = max(1, round((a1 - a0) / pitch))
    q = (lambda s, d, z: ax.at(s, d, z)) if across else (lambda s, d, z: ax.at(d, s, z))
    e, b = q(0, line[-1][0], 0), q(0, line[0][0], 0)
    way = (e[0] - b[0], e[1] - b[1], 0)
    for i in range(n):
        x = a0 + (i + .5) * (a1 - a0) / n
        cut = [(x - width / 2, 0), (x - width * .30, height), (x + width * .30, height), (x + width / 2, 0)]
        for (d0, z0), (d1, z1) in zip(line, line[1:]):
            for (s0, k0), (s1, k1) in zip(cut, cut[1:]):
                look(ax.m, [q(s0, d0, z0 + k0), q(s1, d0, z0 + k1), q(s1, d1, z1 + k1), q(s0, d1, z1 + k0)], mat, UP)
        look(ax.m, [q(s, line[0][0], line[0][1] + k) for s, k in cut], mat, (-way[0], -way[1], 0))
        look(ax.m, [q(s, line[-1][0], line[-1][1] + k) for s, k in cut], mat, way)


# --------------------------------------------------------------------------------------------------------------- taxi yard
def taxis(m):
    """Long shelter: salmon sheets, thick red fascia, slim posts and dark red boards at the back of its east half."""
    g = 1.9
    ax = Axis(m, (210.65, -236.8), (224.75, -233.4), (211.55, -242.5))           # front = towards the yard
    L, D = ax.length, ax.depth
    zf, zb = g + 2.75, g + 2.98
    slab_roof(ax, [(0, 0), (L, 0), (L, D), (0, D)], [zf, zf, zb, zb], .05, "hg_taxi_roof", "hg_under_light", "hg_taxi_edge")
    ribs(ax, .05, L - .05, [(0, zf), (D, zb)], .50, .035, .12, "hg_taxi_roof")
    for a0, d0, a1, d1 in ((0, 0, L, 0), (0, D, L, D), (0, 0, 0, D), (L, 0, L, D)):   # fascia
        f = ax.side(a0, d0, a1, d1, (L / 2, D / 2))
        top = max(zf, zb) if d0 == d1 == D or a0 == a1 else zf
        lo = min(zf, zb) - .30
        if a0 == a1:
            f.box(0, f.length, .0, .05, lo, zf + .04, "hg_taxi_edge")
        else:
            f.box(-.05, f.length + .05, .0, .05, lo, top + .04, "hg_taxi_edge")
    for i in range(5):
        a = .35 + (L - .7) * i / 4
        for d in (.40, D - .35):
            z = zf + (zb - zf) * d / D
            ax.box(a - .045, a + .045, d - .045, d + .045, g - .95, z - .14, "hg_taxi_edge")
        c.bar(m, ax.at(a, .10, zf - .10), ax.at(a, D - .10, zb - .10), .07, .12, "hg_taxi_edge")
    for d in (.9, D / 2, D - .9):
        z = zf + (zb - zf) * d / D
        c.bar(m, ax.at(.06, d, z - .065), ax.at(L - .06, d, z - .065), .05, .05, "metal_grey")
    ax.box(L * .46, L - .28, D - .32, D - .28, g + .10, g + 1.95, "hg_taxi_board")
    ax.box(L - .37, L - .33, D * .45, D - .33, g + .10, g + 1.95, "hg_taxi_board")
    for z in (g + .10, g + 1.90):
        ax.box(L * .46, L - .28, D - .36, D - .315, z, z + .05, "hg_taxi_edge")
    ax.box(.1, L - .1, .1, D - .1, g - .5, g + .04, "concrete_old", "concrete_light")


def azul(m):
    """Worn blue and white sheets on tubes, in two parts."""
    ax = Axis(m, (185.6, -209.2), (197.1, -206.3), (186.0, -214.4))
    L, D = ax.length, ax.depth
    zf, zb = 4.95, 5.12
    for a0, a1, mat in ((0, 6.35, "hg_blue_worn"), (7.1, L, "hg_blue_worn")):
        n = max(1, round((a1 - a0) / 1.05))
        for i in range(n):                                                      # one sheet in three has faded to white
            x, y = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            col = "hg_white_worn" if i % 3 == 1 else mat
            slab_roof(ax, [(x, 0), (y, 0), (y, D), (x, D)], [zf, zf, zb, zb], .04, col, "hg_under_light", "metal_grey")
            ribs(ax, x + .02, y - .02, [(.0, zf), (D, zb)], .34, .03, .10, col)
        k = 3
        for i in range(k):
            a = a0 + .12 + (a1 - a0 - .24) * i / (k - 1)
            for d in (.25, D - .25):
                z = zf + (zb - zf) * d / D
                ax.box(a - .04, a + .04, d - .04, d + .04, c.ground_uv(*ax.P(a, d)) - 1.0, z - .10, "metal_grey")
            c.bar(m, ax.at(a, .06, zf - .08), ax.at(a, D - .06, zb - .08), .06, .10, "metal_grey")
        for d in (.3, D / 2, D - .3):
            z = zf + (zb - zf) * d / D
            c.bar(m, ax.at(a0 + .03, d, z - .055), ax.at(a1 - .03, d, z - .055), .05, .05, "metal_grey")


# -------------------------------------------------------------------------------------------------------------- restaurant
def meson(m):
    """Two floors: open dining room on columns, terrace with a white parapet and red coping under a sheet roof on posts, white rooms in the north-west third, outside stair towards the
    road and white block behind it. a runs along the front from its south corner."""
    ax = Axis(m, (33.4, -240.9), (16.5, -255.7), (39.2, -246.8))
    L, D, g, low = ax.length, 8.6, 5.3, 4.1
    deck, para, eave = 7.78, 8.62, 10.05
    A0, A1, D0, D1 = .35, 21.75, .40, 8.2                                       # terrace
    mid = ((A0 + A1) / 2, (D0 + D1) / 2)
    # ground floor
    ax.box(A0 + .2, A1 - .1, D0 + .2, D1 - .1, low, g + .04, "concrete_old", "floor_tile")
    cols = [.95, 5.0, 9.1, 13.3]
    for a in cols:
        for d in (1.02, 4.3, 7.6):
            ax.box(a - .17, a + .17, d - .17, d + .17, low, 7.36, "hg_wall")
            ax.box(a - .42, a + .42, d - .18, d + .18, 7.34, 7.52, "hg_wall")
    for d in (1.02, 4.3, 7.6):                                                  # beams under the slab
        ax.box(A0 + .1, 17.3, d - .12, d + .12, 7.40, 7.52, "hg_wall")
    for a0, a1 in ((1.12, 4.83), (5.17, 8.93)):                                  # low wall of black tiles with a red band
        for z0, z1, mat in ((low, 5.44, "hg_tile_black"), (5.44, 5.55, "hg_stripe_red"), (5.55, 5.90, "hg_tile_black")):
            ax.box(a0, a1, .90, 1.02, z0, z1, mat, "hg_wall" if z1 == 5.90 else None)
    ax.box(.88, 1.0, 1.19, 7.43, low, 5.95, "hg_wall")
    ax.box(1.12, 13.1, 7.55, 7.67, low, 5.95, "hg_wall")
    # closed part of the ground floor: kitchen, white front with a doorway, recess with two doors
    f = ax.side(13.5, 3.1, 17.4, 3.1, (15, 6))
    pc.wall(f, 0, f.length, low, 7.5, "hg_wall", [(.5, 1.4, low, 7.35), (2.2, 3.1, low, 7.35)], thickness=.15)
    for q in ((.5, 1.4), (2.2, 3.1)):
        f.box(q[0], q[1], -.10, -.04, low, 7.35, "metal_dark")
    f = ax.side(17.4, .85, 17.4, 3.1, (19, 2))
    pc.wall(f, 0, f.length, low, 7.5, "hg_wall", thickness=.15)
    f = ax.side(13.5, 3.1, 13.5, D1 - .3, (15, 5))                               # red counter wall towards the dining room
    pc.wall(f, 0, f.length, low, 7.5, "hg_wall", thickness=.15)
    f.box(.4, f.length - .4, .0, .06, 6.35, 7.15, "hg_stripe_red")
    f.box(.4, f.length - .4, .0, .55, low, 6.30, "hg_tile_black", "hg_wall")
    f = ax.side(17.25, .85, A1 - .05, .85, (19, 3))
    n = f.length
    door = (n - 1.35, n - .50, low, 7.3)
    pc.wall(f, 0, n, low, 7.5, "hg_wall", [door], thickness=.15)
    f.box(door[0], door[1], -.12, -.06, low, 7.3, "metal_dark")
    for p, q, i in (((A1 - .05, .85), (A1 - .05, D1 - .3), (18, 4)), ((13.5, D1 - .3), (A1 - .05, D1 - .3), (17, 4))):
        f = ax.side(*p, *q, i)
        w = (f.length * .55, f.length * .55 + 1.2, 6.3, 7.2)
        pc.wall(f, 0, f.length, low, 7.5, "hg_wall", [w], thickness=.15)
        pc.window(f, w, 2, ())
    # terrace: slab and parapet with its red coping
    ax.box(A0, A1, D0, D1, 7.50, deck, "hg_wall", "concrete_light")
    for a0, d0, a1, d1 in ((A0, D0, A1, D0), (A0, D0, A0, D1), (A0, D1, A1, D1), (A1, D0, A1, D1)):
        f = ax.side(a0, d0, a1, d1, mid)
        n = f.length
        e0, e1 = (1.35 if d0 == D0 else 0, n) if d0 == d1 else (.13, n - .13)    # the front leaves the opening of the stair, at its north-west end
        f.box(e0, e1, -.13, 0, deck - .02, para, "hg_wall")
        f.box(e0, e1, -.16, .03, para, para + .05, "hg_coping")
    # rooms of the upper floor
    r0, r1, q0, q1 = 12.5, 20.2, 1.7, 7.6
    f = ax.side(r0, q0, r1, q0, (16, 4))                                         # a' = r1 - a
    n = f.length
    d1, d2 = (r1 - 16.95, r1 - 16.15, deck - .05, 9.80), (r1 - 15.0, r1 - 14.2, deck - .05, 9.80)
    zr = lambda d: 10.05 + .52 * (1 - abs(d - D / 2) / (D / 2)) - .045             # underside of the roof
    pc.wall(f, 0, n, deck - .05, zr(q0), "hg_wall", [d1, d2], thickness=.14)
    for q in (d1, d2):
        f.box(q[0], q[1], -.11, -.06, deck, 9.80, "metal_dark")
    f.box(d2[0] - .82, d2[0] - .02, .01, .05, deck + .02, 9.76, "hg_wall")          # leaf that stands open against the wall
    for p, q in (((r0, q0), (r0, q1)), ((r1, q0), (r1, q1)), ((r0, q1), (r1, q1))):
        f = ax.side(*p, *q, (16, 4))
        pc.wall(f, 0, f.length, deck - .05, zr(q1) if p[1] == q[1] else zr(q0) - .02, "hg_wall", thickness=.14)
    for a in (r0 + .01, r1 - .01):
        m.double([ax.at(a, q0, zr(q0) - .03), ax.at(a, q1, zr(q0) - .03), ax.at(a, q1, zr(q1)), ax.at(a, D / 2, zr(D / 2)), ax.at(a, q0, zr(q0))], "hg_wall")
    # roof: salmon sheets, ridge along the building, hip at the south-east end; beams and posts
    rise, R0, W0, W1 = .52, 5.4, 0.0, D
    ridge = eave + rise
    mid_d = (W0 + W1) / 2
    for q in ([ax.at(0, W0, eave), ax.at(L, W0, eave), ax.at(L, mid_d, ridge), ax.at(R0, mid_d, ridge)],
              [ax.at(L, W1, eave), ax.at(0, W1, eave), ax.at(R0, mid_d, ridge), ax.at(L, mid_d, ridge)], [ax.at(0, W1, eave), ax.at(0, W0, eave), ax.at(R0, mid_d, ridge)]):
        look(m, q, "hg_meson", UP)
        look(m, [(x, y, z - .05) for x, y, z in q], "hg_under_mid", DOWN)
    o = ax.outline(0, L, W0, W1)
    for i in range(4):
        p, q = o[i], o[(i + 1) % 4]
        m.face([(*p, eave - .05), (*q, eave - .05), (*q, eave), (*p, eave)], "hg_wall")
    g1 = [ax.at(L, W0, eave - .05), ax.at(L, W1, eave - .05), ax.at(L, mid_d, ridge)]   # gable at the north-west end
    m.double(g1, "hg_wall")
    for a in [R0 + .5 + (L - R0 - .5) * i / 24 for i in range(25)]:              # standing ribs down both slopes
        for d0, d1 in ((mid_d, W0), (mid_d, W1)):
            c.bar(m, ax.at(min(a, L - .04), d0, ridge + .012), ax.at(min(a, L - .04), d1, eave + .012), .05, .04, "hg_meson")
    for d in (W0, W1):                                                          # pale gutter
        f = ax.side(0, d, L, d, mid)
        f.box(-.02, f.length + .02, .0, .10, eave - .13, eave + .01, "hg_wall")
    f = ax.side(0, W0, 0, W1, mid)
    f.box(0, f.length, .0, .06, eave - .13, eave + .01, "hg_wall")
    posts = [(.6, .55), (5.25, .55), (9.75, .55), (14.1, .55), (18.6, .55), (21.685, .64), (.6, 3.2), (.6, 5.7), (.6, 8.0), (5.25, 8.0), (9.75, 8.0), (14.1, 8.0), (18.6, 8.0), (21.55, 8.0)]
    under = lambda a, d: min(eave + rise * (1 - abs(d - mid_d) / mid_d), eave + rise * a / R0) - .05
    for a, d in posts:
        ax.box(a - .04, a + .04, d - .04, d + .04, deck - .02, under(a, d) + .02, "metal_white")
    for a in (5.25, 9.75):                                                       # rafters
        c.bar(m, ax.at(a, .1, eave - .11), ax.at(a, mid_d, ridge - .11), .06, .12, "metal_grey")
        c.bar(m, ax.at(a, mid_d, ridge - .11), ax.at(a, D - .1, eave - .11), .06, .12, "metal_grey")
    for d in (.55, 2.4, 6.2, 8.0):                                               # purlins along the building
        z = eave + rise * (1 - abs(d - mid_d) / mid_d) - .09
        a0 = max(.1, R0 * (1 - abs(d - mid_d) / mid_d) + .1)
        c.bar(m, ax.at(a0, d, z), ax.at(12.45, d, z), .05, .08, "metal_grey")
    # old gable of clay tiles that rises over the sheets
    k0, k1, zr, zl = 17.5, 22.3, 11.65, 10.80
    km = (k0 + k1) / 2
    for a0, a1, z0, z1 in ((k0 - .3, km, zl - .06, zr), (km, k1 + .3, zr, zl - .06)):
        slab_roof(ax, [(a0, 2.2), (a1, 2.2), (a1, 7.2), (a0, 7.2)], [z0, z1, z1, z0], .10, "hg_clay_old", "hg_clay_old", "hg_clay")
        ribs(ax, 2.25, 7.15, [(a0, z0), (a1, z1)], .28, .05, .17, "hg_clay_old", across=False)
    for d in (2.45, 6.95):
        f = ax.side(k0, d, k1, d, (20, 4.5))
        n = f.length
        f.extrude([(0, 9.95), (-.12, 9.95), (-.12, zl - .1), (0, zl - .1)], 0, n, "hg_wall")
        tri = [(0, .0, zl - .1), (n, .0, zl - .1), (n / 2, .0, zr - .08)]
        f.face(tri, "hg_wall")
        f.face([(x, -.12, z) for x, _, z in tri][::-1], "hg_wall")
    for a in (k0 + .06, k1 - .06):
        ax.box(a - .06, a + .06, 2.45, 6.95, 9.95, zl - .02, "hg_wall")
    # stair towards the road between two white parapets; black tiles with the red band at its foot
    s0, s1, foot = 20.45, 21.70, 5.28
    f = ax.side(s0, D0, s1, D0, mid)
    n = f.length
    end = pc.stairs(f, .0, n, .0, foot, deck, going=.255, mat="hg_wall", tread="concrete_light")
    for a0, a1 in ((-.14, .01), (n - .01, n + .14)):
        f.extrude([(0, low), (end + .05, low), (end + .05, foot + .86), (end - .25, foot + .92), (0, para)], a0, a1, "hg_wall")
    for z0, z1, mat in ((foot - .3, 5.52, "hg_tile_black"), (5.52, 5.61, "hg_stripe_red"), (5.61, 5.96, "hg_tile_black")):
        f.box(n + .14, n + .165, end - 1.75, end + .02, z0, z1, mat)
    # lean-to with a small tiled roof beside the stair
    t0, t1 = 17.7, 20.1
    zt = lambda d: 6.72 + .42 * (d + .60)
    f = ax.side(t0, -.25, t1, -.25, (19, 2))
    n = f.length
    dr = (n - 1.0, n - .2, low, 6.68)
    pc.wall(f, 0, n, low, zt(-.25) - .07, "hg_wall", [dr], thickness=.12)
    f.box(dr[0], dr[1], -.10, -.05, low, 6.68, "metal_grey")
    for a in (t0, t1):
        g2 = ax.side(a, -.25, a, .86, ((t0 + t1) / 2, .3))
        g2.box(0, g2.length, -.12, 0, low, zt(-.25) - .07, "hg_wall")
        m.double([ax.at(a, -.24, zt(-.25) - .08), ax.at(a, .86, zt(-.25) - .08), ax.at(a, .86, zt(.86) - .06), ax.at(a, -.24, zt(-.24) - .06)], "hg_wall")
    slab_roof(ax, [(t0 - .2, -.60), (t1 + .2, -.60), (t1 + .2, .40), (t0 - .2, .40)], [zt(-.60)] * 2 + [zt(.40)] * 2, .08, "hg_clay", "hg_clay", "hg_clay_old")
    slab_roof(ax, [(t0 + .01, .39), (t1 - .01, .39), (t1 - .01, .87), (t0 + .01, .87)], [zt(.39) - .01] * 2 + [zt(.87) - .01] * 2, .06, "hg_clay", "hg_clay", "hg_clay_old")
    ribs(ax, t0 - .2, t1 + .2, [(-.60, zt(-.60)), (.40, zt(.40))], .24, .05, .15, "hg_clay")
    # white block behind the stair
    b0, b1, e0, e1, zt, lo = 24.8, 28.3, -2.4, .6, 9.45, 4.2
    w = (1.0, 2.6, 6.9, 7.85)
    for p, q in (((b0, e0), (b1, e0)), ((b0, e0), (b0, e1)), ((b1, e0), (b1, e1)), ((b0, e1), (b1, e1))):
        f = ax.side(*p, *q, (26.5, -1))
        hole = [w] if p == (b0, e0) and q == (b0, e1) else []
        pc.wall(f, 0, f.length, lo, zt, "hg_wall_worn", hole, thickness=.15)
        if hole:
            f.panel(w[0], w[1], w[2], w[3], -.14, "void")
    ax.box(b0 + .14, b1 - .14, e0 + .14, e1 - .14, zt - .45, zt - .30, "concrete_old", "concrete_light")
    # dish on the south corner of the parapet
    f = ax.side(A0, D0, A1, D0, mid)
    f.tube((f.length - .55, -.01, 8.25), (f.length - .55, .28, 8.30), .025, "metal_dark", 6)
    f.tube((f.length - .55, .27, 8.27), (f.length - .55, .27, 8.62), .025, "metal_dark", 6)
    h.dish(f, f.length - .55, .27, 8.02, .40, .5)


# -------------------------------------------------------------------------------------------------------------------- base
def base(m):
    """Low L-shaped building under wide channel sheets that run across it; white walls. Doors and windows are supposed."""
    g, low, split = 3.2, 2.1, 11.45                                              # split: where the east side of the main body comes out of the wing
    A = Axis(m, (9.25, -188.5), (.35, -219.4), (.7, -185.8))                      # a from the south end to the north, d towards the west
    E = Axis(m, (9.0, -189.3), (6.1, -200.1), (19.4, -192.4))                    # east wing: d towards the east
    for x, L, D, top, mat, z0, z1, d0 in ((A, A.length, A.depth, 6.05, "hg_canaleta", 6.15, 6.25, 0.0), (E, E.length, E.depth, 5.72, "hg_canaleta_rust", 5.86, 5.76, -.30)):
        a0, a1, b0, b1, cen = .45, L - .45, (.45 if x is A else .0), D - .45, (L / 2, D / 2)
        walls = [((a0, b1), (a1, b1)), ((a0, b0), (a0, b1)), ((a1, b0), (a1, b1))] + ([((split, b0), (a1, b0)), ((a0, b0), (1.4, b0))] if x is A else [])
        for p, q in walls:
            f = x.side(*p, *q, cen)
            n, cut = f.length, []
            k = int((n - 1.0) // 3.6)
            for i in range(k):
                s = n * (i + .5) / k
                cut.append((s - .45, s + .45, low, g + 2.1) if i % 4 == 1 else (s - .75, s + .75, g + 1.05, g + 2.1))
            pc.wall(f, 0, n, low, top - .02, "hg_wall", cut, thickness=.16)
            e = 0
            for z in cut:
                if z[2] == low:
                    f.box(z[0], z[1], -.11, -.05, low, z[3], "metal_grey")
                    f.box(z[1] - .16, z[1] - .08, -.055, .0, g + .95, g + 1.1, "metal_dark")
                    f.box(e, z[0], -.01, .02, low, g + .30, "hg_dado")
                    e = z[1]
                else:
                    pc.window(f, z, 2, ())
            f.box(e, n, -.01, .02, low, g + .30, "hg_dado")
        x.box(a0 + .17, a1 - .17, b0 + .17, b1 - .17, low, g + .03, "concrete_old", "floor_tile")
        slab_roof(x, [(0, d0), (L, d0), (L, D), (0, D)], [z0, z0, z1, z1], .05, mat, "hg_under", mat)
        ribs(x, .02, L - .02, [(d0, z0), (D, z1)], .94, .20, .56, mat)
        zu = lambda d: z0 + (z1 - z0) * (d - d0) / (D - d0) - .04
        for a in (a0, a1 - .10):                                                 # closes the walls up to the sheets
            look(m, [x.at(a, b0, top - .05), x.at(a, b1, top - .05), x.at(a, b1, zu(b1)), x.at(a, b0, zu(b0))], "hg_wall", tuple(p - q for p, q in zip(x.at(0, 0, 0), x.at(1, 0, 0))))
            look(m, [x.at(a + .10, b0, top - .05), x.at(a + .10, b1, top - .05), x.at(a + .10, b1, zu(b1)), x.at(a + .10, b0, zu(b0))], "hg_wall", tuple(p - q for p, q in zip(x.at(1, 0, 0), x.at(0, 0, 0))))
        x.box(a0 + .11, a1 - .11, b1 - .10, b1, top - .05, zu(b1 - .05), "hg_wall")
        if x is A:
            x.box(split, a1 - .11, b0, b0 + .10, top - .05, zu(b0 + .05), "hg_wall")
        for a, w in ((0, -1), (L, 1)):                                           # fascia boards at both ends
            f = x.side(a, max(d0, 0), a, D, cen)
            f.box(0, f.length, -.05, -.005, min(z0, z1) - .22, min(z0, z1) - .045, "hg_wall")


# ------------------------------------------------------------------------------------------------------------------- huts
def hut(m, q, g, top, mat, under="hg_under_light", wall="hg_wall_worn", doors=1, over=.25, slope=.18, pitch=.30, height=.03, front=0):
    """Hut of sheet or block over four corners of its roof (u, v): front = first side. Blue door leaves on the front."""
    ax = Axis(m, q[0], q[1], q[3])
    L, D = ax.length, ax.depth
    low = min(c.ground_uv(*p) for p in q) - .95
    zf, zb = top, top - slope
    slab_roof(ax, [(0, 0), (L, 0), (L, D), (0, D)], [zf, zf, zb, zb], .05, mat, under, mat)
    ribs(ax, .02, L - .02, [(0, zf), (D, zb)], pitch, height, pitch * .45, mat)
    a0, a1, d0, d1 = over, L - over, over, D - over
    cen = (L / 2, D / 2)
    lid = zb - .05
    for p, r, kind in (((a0, d0), (a1, d0), "front"), ((a0, d1), (a1, d1), "back"), ((a0, d0), (a0, d1), "side"), ((a1, d0), (a1, d1), "side")):
        f = ax.side(*p, *r, cen)
        n, cut = f.length, []
        if kind == "front":
            for i in range(doors):
                s = n * (i + .5) / doors
                cut.append((s - .55, s + .55, low, g + 2.05))
        pc.wall(f, 0, n, low, lid - .02, wall, cut, thickness=.10)
        for z in cut:
            f.box(z[0], z[1], -.07, -.02, low, z[3], "hg_door_blue")
            for x in (z[0] + .28, z[0] + .55, z[0] + .82):
                f.box(x - .02, x + .02, -.03, .0, g + .1, z[3] - .06, "hg_door_blue")
            f.box(z[1] - .16, z[1] - .10, -.03, .03, g + .95, g + 1.12, "metal_dark")
    for d, k in ((d0, 1), (d1 - .06, 1)):                                          # strips that close the walls up to the sheets
        z = zf + (zb - zf) * (d + .03) / D
        ax.box(a0 + .005, a1 - .005, d + .004, d + .056, lid - .04, z - .03, wall)
    for a in (a0 + .004, a1 - .064):
        f = ax.side(a, d0 + .07, a, d1 - .07, cen) if a < L / 2 else ax.side(a + .06, d0 + .07, a + .06, d1 - .07, cen)
        z0, z1 = zf + (zb - zf) * (d0 + .07) / D - .045, zf + (zb - zf) * (d1 - .07) / D - .045
        first = c.F(*ax.P(a if a < L / 2 else a + .06, d0 + .07))
        near = math.dist(f.p(0, 0, 0)[:2], first) < .05
        x0, x1 = (z0, z1) if near else (z1, z0)
        n = f.length
        f.face([(0, 0, lid - .04), (n, 0, lid - .04), (n, 0, x1), (0, 0, x0)], wall)
        f.face([(n, -.05, lid - .04), (0, -.05, lid - .04), (0, -.05, x0), (n, -.05, x1)], wall)
    ax.box(a0 + .11, a1 - .11, d0 + .11, d1 - .11, low, g + .04, "concrete_old", "concrete_light")


def casetas(m):
    # floors: the ground of the yard in front of their doors (tools/relieve.py); heights of the roofs over it: from their shadows
    hut(m, [(55.7, -193.1), (63.9, -194.8), (60.9, -203.0), (54.2, -199.9)], 2.58, 5.48, "hg_brown", "hg_under", "hg_wall_worn", 2, .3, .25, .42, .05)
    hut(m, [(50.4, -195.0), (53.7, -195.2), (53.5, -199.4), (50.0, -199.6)], 2.60, 5.17, "hg_white", doors=1, slope=.15)
    hut(m, [(68.4, -194.2), (74.6, -194.8), (74.2, -198.9), (68.2, -198.4)], 2.06, 4.64, "hg_beige_roof", doors=2, slope=.15)
    hut(m, [(47.3, -203.1), (48.8, -203.0), (48.7, -205.3), (47.2, -205.4)], 4.35, 6.95, "hg_vault_pale", doors=1, over=.10, slope=.08)


# ------------------------------------------------------------------------------------------- beside the road of the CGAB (first photo, tilt .354/-.221)
def turned(m, u, v, w, d, deg):
    """Axis of a box w x d centred on (u, v), its length at `deg` from +u towards +v."""
    x, y = (math.cos(math.radians(deg)), math.sin(math.radians(deg))), (math.sin(math.radians(deg)), -math.cos(math.radians(deg)))
    o = (u - x[0] * w / 2 - y[0] * d / 2, v - x[1] * w / 2 - y[1] * d / 2)
    return Axis(m, o, (o[0] + x[0] * w, o[1] + x[1] * w), (o[0] + y[0] * d, o[1] + y[1] * d))


def planta_cgab(m):
    """Walled yard with two white generator housings, each with its exhaust on the roof, and a brown tank between them. Only the satellite shows it: plan, roofs and exhausts are measured,
    heights come from the shadows; the gate and the louvres are supposed."""
    q = [(-122.3, -319.2), (-112.8, -332.1), (-104.3, -326.2), (-113.7, -313.6)]
    ax = Axis(m, q[3], q[2], q[0])                                               # a along the side of the car park, d towards the road
    L, D = ax.length, ax.depth
    low, top, k = min(c.ground_uv(*p) for p in q) - .95, 16.1, .16
    gate = (L / 2 - 1.6, L / 2 + 1.6)
    for a0, a1, d0, d1 in ((0, gate[0], 0, k), (gate[1], L, 0, k), (0, L, D - k, D), (0, k, k, D - k), (L - k, L, k, D - k)):
        ax.box(a0, a1, d0, d1, low, top, "hg_wall_worn")
        i, j = (.07, 0) if a1 - a0 > 1 else (0, .07)                             # coping: dark line on the satellite
        ax.box(a0 - (j or (.05 if a0 in (0, gate[1]) else 0)), a1 + (j or (.05 if a1 in (L, gate[0]) else 0)), d0 - i, d1 + i, top - .02, top + .07 - (.01 if j else 0), "hg_brown")
    f = ax.side(gate[0], 0, gate[1], 0, (L / 2, D / 2))
    g = max(c.ground_uv(*ax.P(x, y)) for x in gate for y in (-.3, .3)) + .05
    for x0, x1, hinge in ((.02, 1.58, 0), (1.62, 3.18, 3.2)):
        f.box(x0, x1, -.10, -.06, g, top - .15, "metal_grey")
        for x in (x0, x1 - .06):
            f.box(x, x + .06, -.12, -.04, g, top - .13, "metal_dark")
        for z in (g, g + .95, top - .19):
            f.box(x0 + .05, x1 - .05, -.12, -.04, z, z + .06, "metal_dark")
        for z in (g + .25, top - .55):                                            # hinges into the wall
            f.box(min(hinge, x0) - .04 if hinge == 0 else x1 - .02, x0 + .02 if hinge == 0 else hinge + .04, -.10, -.06, z, z + .12, "metal_dark")
    for u, v, w, x in ((-109.9, -325.65, 7.4, 1.6), (-115.8, -317.7, 7.0, 1.9)):
        b = turned(m, u, v, w, 1.85, 37)
        zs = [c.ground_uv(*b.P(*p)) for p in ((0, 0), (w, 0), (w, 1.85), (0, 1.85), (w / 2, .9))]
        z = max(zs) + .16
        b.box(-.15, w + .15, -.15, 2.0, min(zs) - .9, z, "concrete_old", "concrete")
        b.box(0, w, 0, 1.85, z - .02, z + 2.05, "hg_white")
        b.box(-.04, w + .04, -.04, 1.89, z + 2.04, z + 2.12, "hg_white")
        for d, away in ((0, (w / 2, 1)), (1.85, (w / 2, 0))):
            h_ = b.side(0, d, w, d, away)
            for i in range(4):
                a = .35 + i * (w - .7) / 4
                h_.box(a + .06, a + (w - .7) / 4 - .06, -.02, .025, z + .18, z + 1.92, "light_grey")
                h_.box(a + .16, a + .24, .02, .055, z + .98, z + 1.12, "metal_dark")
        for a, away in ((0, (1, .9)), (w, (0, .9))):
            b.side(a, .25, a, 1.6, away).box(0, 1.35, -.02, .03, z + .35, z + 1.75, "hg_louvre")
        p = b.at(w / 2 + x, 1.35, 0)
        m.tube((p[0], p[1], z + 2.08), (p[0], p[1], z + 2.55), .13, "hg_stack", 10)
    b = turned(m, -112.5, -323.0, 2.6, 1.5, 37)
    z = max(c.ground_uv(*b.P(*p)) for p in ((0, 0), (2.6, 0), (2.6, 1.5), (0, 1.5))) + .14
    b.box(-.6, 3.2, -.5, 2.0, z - 1.2, z, "concrete_old", "concrete")
    m.tube(b.at(0, .75, z + 1.0), b.at(2.6, .75, z + 1.0), .72, "hg_brown", 18)
    for a in (.35, 2.05):
        b.box(a, a + .2, .15, 1.35, z - .02, z + .62, "concrete_old")


def bloque_cgab(m):
    """Flat-roofed white block north of the CGAB. Measured on the satellite: plan, grey roof, white walls, small dark openings on the side away from the road; door and front windows are supposed."""
    q = [(-124.3, -322.2), (-132.7, -328.4), (-127.5, -334.8), (-119.1, -328.6)]
    ax = Axis(m, q[0], q[1], q[3])                                               # front = side of the CGAB road
    L, D = ax.length, ax.depth
    g, low, top, cen = 14.3, min(c.ground_uv(*p) for p in q) - .95, 17.1, (L / 2, D / 2)
    for p, r, kind in (((0, 0), (L, 0), "front"), ((0, D), (L, D), "back"), ((0, 0), (0, D), "side"), ((L, 0), (L, D), "side")):
        f = ax.side(*p, *r, cen)
        n, cut = f.length, []
        if kind == "front":
            cut = [(1.2, 2.7, g + 1.0, g + 2.1), (n / 2 - .5, n / 2 + .5, low, g + 2.1), (n - 2.7, n - 1.2, g + 1.0, g + 2.1)]
        if kind == "back":
            cut = [(n * i / 4 - .45, n * i / 4 + .45, g + 1.55, g + 2.15) for i in (1, 2, 3)]
        pc.wall(f, 0, n, low, top, "hg_wall", cut, thickness=.18)
        for w in cut:
            if w[2] == low:
                f.box(w[0], w[1], -.12, -.06, low, w[3], "metal_grey")
                f.box(w[0] - .5, w[1] + .5, -.05, .7, low, g + .04, "concrete_old", "concrete")
                f.box(w[1] - .17, w[1] - .09, -.07, .0, g + .95, g + 1.1, "metal_dark")
            else:
                pc.window(f, w, 2, ())
    pc.parapet_roof(m, ax.outline(0, L, 0, D), top - .02, top + .28, "hg_wall", "hg_deck_pale", "soffit", "hg_cream_edge", width=.2, sunk=.2)
    ax.box(.19, L - .19, .19, D - .19, low, g + .02, "concrete_old", "floor_tile")


def disc(r, x=0.0, y=0.0, n=28):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def stroke(x0, y0, x1, y1, w):
    k = math.hypot(x1 - x0, y1 - y0)
    p, q = -(y1 - y0) / k * w / 2, (x1 - x0) / k * w / 2
    return [(x0 + p, y0 + q), (x0 - p, y0 - q), (x1 - p, y1 - q), (x1 + p, y1 + q)]


def letters(f, body, cap, width, a, z, mat, b, bold=.012):
    """Line of letters with the height of its capitals and the length that the photo shows."""
    import bpy
    k = bpy.data.curves.new("measure", "FONT")
    k.body, k.size, k.offset = body, cap * 1.4, bold * cap * 1.4
    o = bpy.data.objects.new("measure", k)
    g = bpy.data.meshes.new_from_object(o)
    x = [v.co.x for v in g.vertices]
    f.text(body, cap * 1.4, a, z, mat, b, stretch=width / (max(x) - min(x)), bold=bold)
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(k)
    bpy.data.meshes.remove(g)


def aerocivil(f, a, z, r, b, crescent=True):
    """Emblem of Aerocivil traced on the yellow board of the gate (Street View, August 2023): white A on a blue disc over a red crescent."""
    arc = lambda y, R, g0, g1, n=22: [(R * math.cos(math.radians(g0 + (g1 - g0) * i / n)), y + R * math.sin(math.radians(g0 + (g1 - g0) * i / n))) for i in range(n + 1)]
    A = [(-.27, .87), (.13, .87), (.29, .30), (.52, .27), (.36, .06), (.60, -.58), (.36, -.62), (.17, -.12), (-.22, -.24), (-.42, -.62), (-.66, -.62)]
    red, gap = [("ink_red", [arc(-.35, 1.31, 34.4, -214.4) + arc(.10, 1.12, -195, 15)[1:-1]])], [("hg_ink_pale", [arc(.10, 1.12, 15, -195)])]
    f.art((red + gap if crescent else []) + [("ink_blue", [disc(1.0)]), ("ink_white", [A, [(-.06, .44), (.03, .20), (-.15, .20)]])], r, a, z, b)


def porteria_cgab(m):
    """Gate of the CGAB road, solved on two panoramas of Street View (August 2023) and the satellite picture of 2026. Axes: a along the lane, positive towards the public road (east); d across it,
    positive to the north; origin = foot of the south-east column. Portal of slim white columns and beams without a ceiling, sheet roof on rafters, cabin on the north side, raised boom, two-leaf
    gate of green tubes (closed), pedestrian gate and small vaulted canopy over the sidewalk. Heights: those of the photo + .20 (ground of the scenery). Supposed: west and north sides of the
    cabin, purlins, length of the boom."""
    o, A, D = (-56.81, -275.37), (.9648, .2630), (.2630, -.9648)
    ax = Axis(m, o, (o[0] + A[0] * 5, o[1] + A[1] * 5), (o[0] + D[0] * 10, o[1] + D[1] * 10))
    g = lambda a, d: c.ground_uv(*ax.P(a, d))
    W, L, D0, D1, low = .36, 4.52, 6.34, 9.67, 8.3
    under = lambda a: 14.30 + .069 * (.60 - a)                                   # underside of the sheets: they rise to the west

    def prism(a0, a1, d0, d1, z0, z1, mat, cap=None):                            # box whose ends have their own heights: z0, z1 = functions of a
        q = [(a0, d0), (a1, d0), (a1, d1), (a0, d1)]
        m.hexa([ax.at(a, d, z0(a)) for a, d in q], [ax.at(a, d, z1(a)) for a, d in q], mat, cap)

    # portal: two columns, beams on three sides that end in the cabin
    for a in (-W, -L):
        ax.box(a, a + W, 0, W, low, 13.58, "hg_wall")
    e = .012
    m.prism(geom.ccw([c.F(*ax.P(*q)) for q in ((-L - e, D0 + .02), (-L - e, -e), (e, -e), (e, D0 + .02), (-.25, D0 + .02), (-.25, .25), (-L + .25, .25), (-L + .25, D0 + .02))]),
            13.56, 14.04, "hg_wall", bottom=True)
    # roof: rafters on the beams (short posts over the west one), purlins, ribbed sheet
    for d in (.13, 3.29, 6.14):
        prism(-5.85, .46, d, d + .14, lambda a: under(a) - .33, lambda a: under(a) - .08, "hg_wall")
        ax.box(-4.48, -4.31, d + .01, d + .13, 14.02, under(-4.4) - .30, "hg_wall")
    for a in (.44, -1.15, -2.75, -4.35, -5.80):
        ax.box(a, a + .10, -.34, 6.41, under(a) - .12, under(a + .10) + .012, "hg_portal")
    line = [(.60, under(.60) + .05), (-5.90, under(-5.90) + .05)]
    slab_roof(ax, [(.60, -.38), (.60, 6.45), (-5.90, 6.45), (-5.90, -.38)], (line[0][1], line[0][1], line[1][1], line[1][1]), .05, "hg_white", "hg_under_light", "hg_dark")
    ribs(ax, -.38, 6.45, line, .245, .04, .06, "hg_white", across=False)
    ax.box(-2.45, -2.15, 3.22, 3.50, under(-2.3) - .41, under(-2.3) - .31, "lamp_white")          # the gate is lit in the evening
    # board on the front beam: white plate with the emblem, blue band with a concave end
    f = ax.side(0, 0, 0, D0, (-1, 3))                                            # its a = d
    f.box(1.62, 5.07, -.01, .022, 13.565, 13.865, "hg_white")
    z = 13.715
    f.art([("ink_blue", [[(2.09, -.145), (5.05, -.145), (5.05, .145), (2.09, .145), (2.118, .075), (2.128, 0), (2.118, -.075)]])], 1.0, 0, z, .026)
    letters(f, "CGAB - CENTRO DE GESTIÓN AERONÁUTICO DE BUCARAMANGA", .105, 2.76, 3.60, z, "ink_white", .031)
    aerocivil(f, 1.855, z + .055, .08, .027, crescent=False)
    f.art([("hg_dark", [stroke(1.70, 0, 2.01, 0, .014)])], 1.0, 0, z - .075, .026)
    # cabin on its kerbed platform
    mid = (-L / 2, (D0 + D1) / 2)
    east, lane = ax.side(0, D0, 0, D1, mid), ax.side(-L, D0, 0, D0, mid)
    west, north = ax.side(-L, D0, -L, D1, mid), ax.side(-L, D1, 0, D1, mid)
    n, top, floor = D1 - D0, 13.98, 9.82
    cuts = {id(east): [(.89, 2.96, 10.30, 11.80)], id(lane): [(L - 2.32, L - .36, 10.32, 11.76)], id(north): [(1.90, 3.50, 10.32, 11.76)], id(west): [(n - 1.35, n - .45, floor, floor + 2.05)]}
    for h_, a0, a1 in ((east, 0, n), (west, 0, n), (lane, .15, L - .15), (north, .15, L - .15)):
        pc.wall(h_, a0, a1, low, top, "hg_wall", cuts[id(h_)], thickness=.15)
        for w in cuts[id(h_)]:
            if h_ is west:
                h_.box(w[0], w[1], -.11, -.06, w[2] - .01, w[3], "metal_grey")
                h_.box(w[1] - .16, w[1] - .08, -.07, .0, floor + .95, floor + 1.08, "metal_dark")
            else:
                pc.window(h_, w, 2, (), frame="hg_louvre", depth=.08)
    ax.box(-L + .13, -.13, D0 + .13, D1 - .13, 9.2, floor, "concrete_old", "floor_tile")
    pc.parapet_roof(m, ax.outline(-L, 0, D0, D1), top - .02, 14.26, "hg_wall", "hg_deck_pale", "soffit", "hg_wall", width=.15, sunk=.18)
    east.box(0, n, -.01, .015, 9.2, 9.50, "hg_dado")                              # grey foot of the front
    kerb = lambda a: max(g(a, d) for d in (5.4, 6.4, 7.6, 8.8, 9.9)) + .11
    x = (-5.60, -3.6, -1.4, .90, 2.8, 4.66)                                      # the kerb goes on to the post of the gate
    side = lambda a: 5.30 + .58 * max(0, (a - .9) / 3.76) ** 1.3
    for a0, a1 in zip(x, x[1:]):
        far = 9.95 if a1 < 1 else 7.6
        for d0, d1, up, mat in ((.16, None, 0, "hg_concrete_old"), (0, .18, .012, "hg_concrete_wall")):
            q = [(a0, side(a0) + d0), (a1, side(a1) + d0), (a1, side(a1) + d1 if d1 else far), (a0, side(a0) + d1 if d1 else far)]
            m.hexa([ax.at(a, d, kerb(a) - .75) for a, d in q], [ax.at(a, d, kerb(a) + up) for a, d in q], mat)
    m.pipe([ax.at(-.55, D0 + .02, 13.42), ax.at(-.55, D0 - .30, 13.42), ax.at(-.55, D0 - .34, 13.36), ax.at(-.55, D0 - .34, 13.24)], .016, "hg_galv")      # small camera over the window
    m.tube(ax.at(-.55, D0 - .34, 13.12), ax.at(-.55, D0 - .34, 13.25), .055, "dark_grey", 10, .06)
    # boom: cabinet beside the west end of the cabin, arm raised
    k = kerb(-4.9)
    ax.box(-5.08, -4.73, 6.02, 6.37, k - .05, k + 1.03, "hg_cabinet")
    ax.box(-5.09, -4.72, 6.01, 6.38, k + 1.02, k + 1.06, "hg_cabinet")
    ax.box(-4.95, -4.86, 6.15, 6.25, k + 1.05, k + 1.22, "hg_oxide")
    b, z = 11, k + 1.14
    for i in range(b):
        h0, h1 = z + (14.28 - z) * i / b, z + (14.28 - z) * (i + 1) / b
        ax.box(-4.93, -4.88, 6.16, 6.24, h0, h1, "white" if i % 2 else "red")
    # sidewalk on the south side of the lane, with a kerb; it dies in the ground at both ends
    walk = lambda a: max(g(a, d) for d in (-1.6, -.8, 0, .7)) + (.014 if a in (-4.1, 10.3) else .15)
    x = (-4.1, -3.1, -1.3, .5, 2.3, 4.1, 5.9, 7.7, 9.3, 10.3)
    for a0, a1 in zip(x, x[1:]):
        prism(a0, a1, -1.60, .58, lambda a: walk(a) - .75, walk, "hg_concrete_old")
        prism(a0, a1, .56, .72, lambda a: walk(a) - .75, lambda a: walk(a) + .012, "hg_concrete_wall")
    # gate across the lane: two leaves with mesh and a diagonal, closed
    s0 = -1.90
    f = ax.side(4.79, s0, 4.79, 6.10, (0, 3))                                    # its a = d - s0
    X = lambda d: d - s0
    box = lambda d0, d1, z0, z1, b, mat="hg_gate_dark": f.box(X(d0), X(d1), -b, b, z0, z1, mat)
    mesh = lambda d0, d1, z0, z1: f.sheet([(X(d0), 0, z0), (X(d1), 0, z0), (X(d1), 0, z1), (X(d0), 0, z1)], "hg_mesh")
    z0, z1 = 9.05, 11.18
    for d in (1.02, 5.93):
        box(d, d + .15, low, 11.30, .075)
        box(d - .01, d + .16, 11.29, 11.31, .085)
    for a, b, k in ((1.21, 3.61, 0), (3.63, 5.91, 1)):
        for d in (a, b - .10):
            box(d, d + .10, z0, z1, .034)
        for z in (z0, z1 - .08):
            box(a + .08, b - .08, z, z + .08, .029)
        p, q = (a + .08, b - .08) if k == 0 else (b - .08, a + .08)              # from the top of the hinge side to the foot of the other one
        f.tube((X(p), 0, z1 - .06), (X(q), 0, z0 + .06), .020, "hg_gate_dark", 6, caps=False)
        mesh(a + .05, b - .05, z0 + .03, z1 - .03)
        hinge = 1.17 if k == 0 else 5.905
        for z in (z0 + .35, z1 - .40):
            box(hinge - .012, hinge + .052, z, z + .10, .020)
    f.tube((X(3.56), .045, 8.90), (X(3.56), .045, 9.30), .011, "hg_gate_dark", 6)      # drop bolt and latch
    f.box(X(3.42), X(3.72), .030, .052, 10.10, 10.15, "hg_gate_dark")
    # yellow board on the south leaf
    f.box(X(2.00), X(2.88), .028, .044, 10.43, 11.11, "hg_dark")
    f.box(X(2.012), X(2.868), .040, .048, 10.442, 11.098, "hg_board")
    a, t = X(2.44), 11.10
    letters(f, "AREA RESTRINGIDA", .083, .80, a, t - .078, "ink_black", .054, .035)
    aerocivil(f, a, t - .325, .165, .052)
    letters(f, "CGAB", .055, .25, a, t - .612, "ink_black", .062, .035)
    f.art([("hg_dark", [stroke(q, 0, q + w, 0, .012)]) for q, w in ((-.36, .17), (.19, .15))], 1.0, a, t - .555, .054)
    # white board on the north leaf: a sign that forbids, five lines that cannot be read
    f.box(X(3.71), X(4.44), .028, .044, 10.58, 11.09, "hg_white")
    a, t = X(4.075), 11.09
    beast = [(-.50, .16), (-.38, .12), (-.28, .02), (.20, .04), (.30, .24), (.43, .27), (.41, .06), (.50, -.05), (.43, -.36), (.25, -.36), (.20, -.15), (-.20, -.15), (-.28, -.38), (-.43, -.36), (-.40, -.08)]
    f.art([("ink_black", [beast]), ("ink_red", [disc(1.0), disc(.84)]), ("ink_red", [stroke(-.64, .64, .64, -.64, .13)])], .095, a, t - .135, .049)
    f.art([("hg_blue_grey", [stroke(q - w / 2, -y, q + w / 2, -y, .011)]) for q, w, y in ((0, .52, .280), (.01, .16, .312), (0, .59, .343), (.01, .29, .374), (0, .35, .458))], 1.0, a, t, .049)
    # pedestrian gate on the sidewalk, fixed panels on both sides of it
    z0, z1, w = 9.31, 11.34, 9.0
    for d, h_ in ((-1.88, 11.42), (-1.00, 11.37), (.28, 11.37)):
        box(d, d + .07, w - .7, h_, .035)
    for a, b in ((-.91, .26),):
        for d in (a, b - .05):
            box(d, d + .05, z0, z1, .024)
        for z in (z0, z1 - .06):
            box(a + .04, b - .04, z, z + .06, .020)
        f.tube((X(a + .04), 0, z0 + .04), (X(b - .04), 0, z1 - .04), .015, "hg_gate_dark", 6, caps=False)
        mesh(a + .03, b - .03, z0 + .03, z1 - .03)
        for z in (z0 + .3, z1 - .4):
            box(a - .032, a + .012, z, z + .09, .014)
        f.box(X(b - .042), X(b + .06), .018, .060, 10.28, 10.42, "metal_dark")
    for a, b in ((-1.82, -.99), (.34, 1.03)):
        for z in (z0 + .02, z1 - .05):
            box(a, b, z, z + .045, .018)
        mesh(a, b, z0 + .04, z1 - .03)
    f.box(X(.41), X(1.01), .020, .034, 10.65, 11.26, "hg_white")
    a, t = X(.71), 11.26
    f.art([("ink_red", [[(.0, -.225), (.29, -.225), (.29, -.012), (.0, -.012)]])], 1.0, a - .005, t, .039)
    letters(f, "AREA", .055, .13, a + .14, t - .072, "ink_white", .044)
    letters(f, "RESTRINGIDA", .045, .26, a + .14, t - .165, "ink_white", .044)
    for body, q, y in (("SOLO", .13, .315), ("PERSONAL", .24, .425), ("AUTORIZADO", .27, .540)):
        letters(f, body, .045, q, a + .145, t - y, "ink_black", .039, .035)
    man = [(-.13, .28), (.13, .28), (.26, -.10), (.15, -.14), (.10, .02), (.16, -.72), (.03, -.72), (0, -.25), (-.03, -.72), (-.16, -.72), (-.10, .02), (-.15, -.14), (-.26, -.10)]
    f.art([("ink_black", [man, disc(.13, 0, .45, 10)]), ("ink_red", [disc(1.0), disc(.83)]), ("ink_red", [stroke(-.64, .64, .64, -.64, .13)])], .125, a - .155, t - .345, .039)
    # small vaulted canopy over the sidewalk, behind the pedestrian gate
    d0, d1, zs, rise, a0, a1 = -.88, .64, 11.44, .16, .90, 4.05
    arch = lambda d: zs + rise * (1 - ((d - (d0 + d1) / 2) / ((d1 - d0) / 2)) ** 2)
    s = [d0 + (d1 - d0) * i / 8 for i in range(9)]
    for p, q in zip(s, s[1:]):
        c4 = [(a0, p), (a1, p), (a1, q), (a0, q)]
        m.hexa([ax.at(a, d, arch(d)) for a, d in c4], [ax.at(a, d, arch(d) + .025) for a, d in c4], "hg_white", "hg_cream_edge")
        for a in (a0 - .02, a1 - .03):                                           # band along both ends
            c4 = [(a, p), (a + .05, p), (a + .05, q), (a, q)]
            m.hexa([ax.at(x_, d, arch(d) - .10) for x_, d in c4], [ax.at(x_, d, arch(d) + .045) for x_, d in c4], "hg_cream_edge")
    for d in (d0 + .03, d1 - .03):
        m.tube(ax.at(a0, d, zs - .015), ax.at(a1, d, zs - .015), .032, "hg_wall", 8)
    for a in (1.80, 3.10):
        for d in (d0 + .03, d1 - .03):
            m.tube(ax.at(a, d, walk(a) - .3), ax.at(a, d, zs - .01), .028, "hg_wall", 8)
    m.tube(ax.at(a0 - .05, d1 + .035, zs + .02), ax.at(a1 + .05, d1 + .035, zs + .02), .045, "hg_white", 8)       # gutter on the lane side


def build(ap, b):
    n = b["name"]
    m = Mesh(n, n)
    {"Cubierta_Taxis": taxis, "Cubierta_Azul_Norte": azul, "Meson": meson, "Base_Militar": base, "Casetas_Norte": casetas, "CGAB_Norte": planta_cgab, "Bloque_CGAB": bloque_cgab,
     "Porteria_CGAB": porteria_cgab}[n](m)
    m.done()
