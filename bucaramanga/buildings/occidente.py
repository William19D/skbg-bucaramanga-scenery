"""Houses west of the runway that a pilot sees from it: the restaurants on top of the slope and the farm behind the hill of the weather station.
Plans: satellite picture of 2026. Heights, white building, dark roof with its two chimneys, tents and wooden pergola: video of 24 December 2026 (WlmFC5Kps80, seconds 259 to 264), measured with the
solved camera of second 261.8 (+-1 m at 260 m). The faces that look away from the runway are not visible in any picture: plain walls."""
import math

from aptkit import geom
from aptkit import pieces as pc
from aptkit.mesh import Mesh

import common as c


def box_house(m, q, low, top, wall, deck, parapet=.35, trim=None):
    """Walls and a flat roof behind a parapet."""
    m.prism(q, low, top - .04, wall, wall)
    pc.parapet_roof(m, geom.ccw(q), top - .04, top + parapet, trim or wall, deck, trim or wall, trim or wall, width=.2, sunk=.25)


def pitched(m, q, low, eave, ridge, wall, roof, over=.45):
    """House with a gable roof on a four-cornered plan q; the ridge runs along the first side."""
    q = [tuple(p) for p in q]
    cx, cy = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
    o = [(cx + (p[0] - cx) * (1 + over / math.dist(p, (cx, cy))), cy + (p[1] - cy) * (1 + over / math.dist(p, (cx, cy)))) for p in q]
    drop = eave - .12
    a, b = ((o[0][0] + o[3][0]) / 2, (o[0][1] + o[3][1]) / 2), ((o[1][0] + o[2][0]) / 2, (o[1][1] + o[2][1]) / 2)
    ia, ib = ((q[0][0] + q[3][0]) / 2, (q[0][1] + q[3][1]) / 2), ((q[1][0] + q[2][0]) / 2, (q[1][1] + q[2][1]) / 2)
    side = geom.area2(q) > 0
    fix = lambda p: p if side else p[::-1]
    head = drop - .03 + (ridge - drop) * min(1 - math.dist(q[i], w) / math.dist(o[i], x) for i, w, x in ((0, ia, a), (3, ia, a), (1, ib, b), (2, ib, b)))      # the walls end inside the thickness of the roof
    for i in range(4):
        m.face(fix([(*q[i], low), (*q[(i + 1) % 4], low), (*q[(i + 1) % 4], head), (*q[i], head)]), wall)
    for p0, p1, r1, r0 in ((o[0], o[1], b, a), (o[2], o[3], a, b)):                            # the slopes are slightly twisted: roof and soffit are cut along the same diagonal
        for tri in ((p0, p1, r1), (p0, r1, r0)):
            z = [ridge if p is a or p is b else drop for p in tri]
            m.face(fix([(*p, k) for p, k in zip(tri, z)]), roof)
            m.face(fix([(*p, k - .06) for p, k in zip(tri, z)][::-1]), wall)
    for i, j in ((0, 1), (2, 3)):
        m.face(fix([(*o[i], drop - .06), (*o[j], drop - .06), (*o[j], drop), (*o[i], drop)]), roof)
    for (x0, x1, y) in ((o[1], o[2], b), (o[3], o[0], a)):                                      # edges of the gables
        for p, r in ((x0, y), (y, x1)):
            zp, zr = (drop if p is not y else ridge), (drop if r is not y else ridge)
            m.face(fix([(*p, zp - .06), (*r, zr - .06), (*r, zr), (*p, zp)]), roof)
    for x0, x1, y in ((q[1], q[2], ib), (q[3], q[0], ia)):
        m.face(fix([(*x0, head), (*x1, head), (*y, ridge - .03)]), wall)


def tent(m, t, s, a, b, turn, foot, eave=2.45, peak=4.6):
    """White marquee with a pointed roof on four posts."""
    k, w = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    p = [(t + x * k - y * w, s + x * w + y * k) for x, y in ((-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2))]
    p = geom.ccw(p)
    for i in range(4):
        q, r = p[i], p[(i + 1) % 4]
        m.face([(*q, foot + eave), (*r, foot + eave), (t, s, foot + peak)], "oc_tent")
        m.double([(*q, foot + eave - .3), (*r, foot + eave - .3), (*r, foot + eave), (*q, foot + eave)], "oc_tent")
        m.tube((*q, foot - 1.9), (*q, foot + eave), .05, "oc_tent", 5, caps=False)
    m.flat(p, foot + eave - .02, "oc_tent", up=False)


def restaurantes(m):
    # white building at the edge of the slope: blocks from north to south, (metres from its northern end, top)
    f = pc.facade(m, (256.4, 21.0), (246.2, 43.6))
    f = pc.Frame(m, (246.2, 43.6), (10.2, -22.6), 0)                                           # its outside looks at the runway; a grows to the north
    L = math.dist((246.2, 43.6), (256.4, 21.0))
    low, D = 20.6, 5.6
    at = lambda s: (43.6 - s) / (43.6 - 21.0) * L
    blocks = [(at(36.6), at(31.4), 25.1, ((at(35.4), at(33.2), 22.6, 23.9),)), (at(31.4), at(25.7), 25.7, ((at(29.3), at(27.0), 22.9, 23.95),)), (at(25.7), at(21.2), 24.8, ((at(24.8), at(22.4), 22.9, 23.9),))]
    for a0, a1, top, holes in blocks:
        pc.wall(f, a0, a1, low, top, "oc_white", holes, thickness=.2)
        for h in holes:
            pc.window(f, h, 3, (), frame="metal_white")
        q = [f.p(a, b)[:2] for a, b in ((a0, 0), (a1, 0), (a1, -D), (a0, -D))]
        for p, r in ((1, 2), (2, 3), (3, 0)):
            g = pc.facade(m, q[p], q[r])
            g.panel(0, g.length, low, top, 0, "oc_white")
        m.flat(q, top - .28, "oc_deck")
        for p, r in ((0, 1), (1, 2), (2, 3), (3, 0)):                                            # parapet
            g = pc.facade(m, q[p], q[r])
            g.face([(0, -.18, top), (0, 0, top), (g.length, 0, top), (g.length, -.18, top)], "oc_white")
            g.face([(g.length, -.18, top - .28), (0, -.18, top - .28), (0, -.18, top), (g.length, -.18, top)], "oc_white")
    f.box(at(24.1), at(21.6), -3.4, -1.2, 24.5, 26.3, "oc_white")                                # square block on its roof
    a0, a1 = at(43.6), at(36.6)                                                                  # terrace with a flat white roof on thin posts
    f.box(a0, a1, -4.6, .1, 24.62, 24.84, "oc_white")
    f.box(a0, a1, -4.6, .1, low, 22.5, "oc_white", "oc_deck")
    for a in (a0 + .15, (a0 + a1) / 2, a1 - .15):
        for b in (-.1, -4.4):
            f.box(a - .06, a + .06, b - .06, b + .06, 22.4, 24.7, "oc_white")
    f.box(a0, a1, -.08, -.02, 23.3, 23.36, "metal_white")
    # house with the dark roof and two chimneys
    q = [(285, 21.9), (272.6, 22.5), (264, 39.3), (265.3, 42.6), (272.4, 47.1), (277.2, 39), (283.4, 34.5), (287.7, 27.2)]
    q = geom.ccw(q)
    slope = lambda t, s: 28.4 - (s - 22) * .057
    for p, r in zip(q, q[1:] + q[:1]):
        m.face([(*p, 22.8), (*r, 22.8), (*r, slope(*r) - .3), (*p, slope(*p) - .3)], "oc_white")
    o = geom.offset(q, -.4, True)
    for tri in geom.triangulate(o):
        m.face([(*p, slope(*p)) for p in tri], "oc_slate")
        m.face([(*p, slope(*p) - .3) for p in tri][::-1], "oc_white")
    for p, r in zip(o, o[1:] + o[:1]):
        m.face([(*p, slope(*p) - .3), (*r, slope(*r) - .3), (*r, slope(*r)), (*p, slope(*p))], "oc_slate")
    for t, s, z in ((269.4, 34.6, 29.5), (270.0, 32.4, 30.0)):
        m.tube((t, s, 27.2), (t, s, z), .16, "metal_grey", 8)
        m.tube((t, s, z), (t, s, z + .12), .26, "metal_grey", 8)
    g = pc.facade(m, (264, 39.3), (272.6, 22.5)) if False else pc.Frame(m, (264, 39.3), (8.6, -16.8), 0)
    for a in (3.0, 7.5, 12.0):
        g.panel(a, a + 2.6, 25.0, 26.5, .012, "glass_dark")
    # big restaurant behind: grey roof with a white parapet, and the tiled roofs behind it
    box_house(m, [(308, -5.5), (290, -12.9), (280.7, 7.9), (285.7, 15.4), (296, 21.6), (302.4, 9.1), (307.6, 10.3)], 22.6, 27.9, "oc_front", "oc_deck", .6, "oc_white")
    pitched(m, [(296.6, 21.8), (303.6, 9.6), (320.6, 9.0), (306.8, 25.0)], 21.4, 26.4, 28.2, "oc_white", "oc_clay")
    pitched(m, [(311.1, -20.8), (307.3, -21.6), (303.3, -9.4), (306.6, -7.5)], 22.6, 26.0, 26.9, "oc_white", "oc_clay")
    pitched(m, [(333.2, -5.6), (325.6, -9), (320.8, -2.5), (329.8, 3.9)], 20.4, 25.0, 26.2, "oc_white", "oc_blue")
    pitched(m, [(330.3, -21.8), (325.6, -23.5), (322.8, -19.9), (327.7, -16.1)], 20.4, 24.6, 25.4, "oc_white", "oc_blue")
    # marquees and wooden pergola in front of them
    for t, s, a, b, turn in ((275.5, -13.6, 4.0, 3.0, -8), (275.0, -8.2, 5.4, 3.0, -10), (273.2, -3.4, 4.6, 3.0, -12), (272.0, 1.4, 3.6, 3.0, -28), (276.6, 3.6, 4.2, 3.2, -32), (281.8, 7.6, 5.0, 4.0, -36), (279.6, -20.4, 7.0, 3.0, -4), (285.6, -28.2, 6.0, 3.4, -6),
                            (284.6, -15.8, 3.6, 2.6, -12), (282.4, -10.6, 2.6, 2.6, -14), (281.2, -6.6, 2.6, 2.6, -14), (280.2, -1.6, 2.8, 3.8, -16), (283.2, -.6, 2.4, 3.8, -16), (294.4, -21.6, 4.2, 2.6, -10), (297.4, -28.4, 4.0, 3.0, 40), (302.6, -25.6, 4.0, 3.0, 40), (301.6, -16.4, 4.6, 4.6, 0)):
        tent(m, t, s, a, b, turn, 24.3)
    p, r = (266.6, -20.0), (262.6, 5.0)
    f = pc.Frame(m, r, (p[0] - r[0], p[1] - r[1]), 0)
    n = 10
    L = math.dist(p, r)
    for i in range(n + 1):
        f.box(L * i / n - .07, L * i / n + .07, -.07, .07, 22.8, 26.9, "oc_wood")
    f.box(-.3, L + .3, -.06, .06, 26.72, 26.92, "oc_wood")
    f.box(-.3, L + .3, -.04, .04, 25.2, 25.3, "oc_wood")


def finca(m):
    g = lambda q: min(c.ground_z(*p) for p in q) - 1.2
    for q, h, r, wall, roof in (([(185.6, 952.4), (176.9, 954.5), (177.4, 968.6), (187.3, 963.5)], 2.8, 4.1, "oc_white", "oc_red"), ([(175.3, 980.5), (163.2, 992), (167.7, 997.2), (180.8, 986)], 2.8, 4.0, "oc_cream", "oc_blue"),
                                ([(152.1, 966), (145.0, 967.6), (146.6, 978.2), (155.0, 976.8)], 2.5, 3.6, "oc_cream", "oc_dark"), ([(148.2, 1000.1), (143, 1004), (144.6, 1010.8), (150.4, 1007.8)], 2.4, 3.3, "oc_cream", "oc_dark"),
                                ([(172.6, 966.5), (166.5, 968.0), (167.1, 972.4), (172.0, 971.6)], 2.4, 3.0, "oc_white", "oc_zinc")):
        z = max(c.ground_z(*p) for p in q) + .15
        pitched(m, q, g(q), z + h, z + r, wall, roof)
        f = max((pc.facade(m, a, b) for a, b in zip(geom.ccw(q), geom.ccw(q)[1:] + geom.ccw(q)[:1])), key=lambda f: -f.w[0] * f.length)      # the long side that looks at the runway
        f.panel(f.length * .42, f.length * .42 + .95, z, z + 2.05, .02, "oc_wood")
        for a in (.12, .66):
            f.panel(f.length * a, f.length * a + 1.3, z + 1.0, z + 2.0, .02, "glass_dark")


def build(ap, b):
    n = b["name"]
    m = Mesh(n, n)
    {"Restaurantes_Oeste": restaurantes, "Finca_Oeste": finca}[n](m)
    m.done()
