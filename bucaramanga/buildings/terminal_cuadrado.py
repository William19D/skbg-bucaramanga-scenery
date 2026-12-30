"""Square block of the terminal, turned 45 degrees: white walls, flat roof of a stained mid grey with raised white bands.

Corners true (u, v): S and E solved on the tower photo of December 2025, N and W on the satellite. Only the south-west façade is seen on that photo; the other sides are
plain because no picture shows them. The white closed corridor that arrives at the south-west wall, 4.9 m from its west corner, belongs to the pier."""
import math

import common as c
from aptkit import pieces as pc
from aptkit.mesh import Mesh

N, E, S, W = (177.7, -104.1), (199.0, -82.1), (178.5, -62.3), (157.2, -84.3)
F0, TOP, DECK = c.F0, 10.6, 10.12
LA, LB = math.dist(S, W), math.dist(S, E)
A, B = ((W[0] - S[0]) / LA, (W[1] - S[1]) / LA), ((E[0] - S[0]) / LB, (E[1] - S[1]) / LB)


def q(a, b):
    """a metres from S towards W, b metres from S towards E -> (u, v)"""
    return S[0] + A[0] * a + B[0] * b, S[1] + A[1] * a + B[1] * b


def slab(m, a0, a1, b0, b1, z0, z1, mat, top=None):
    c.uprism(m, [q(a0, b0), q(a1, b0), q(a1, b1), q(a0, b1)], z0, z1, mat, top)


def lattice(m, u, v, z0, z1, side, r, bay):
    """White triangular lattice mast; returns its three legs (t, s)."""
    t, s = c.F(u, v)
    R = side / math.sqrt(3)
    leg = [(t + R * math.cos(math.radians(a)), s + R * math.sin(math.radians(a))) for a in (90, 210, 330)]
    n = round((z1 - z0) / bay)
    for p in leg:
        m.tube((*p, z0), (*p, z1), r, "mast_white", 5)
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        for k in range(3):
            p, q = (leg[k], leg[(k + 1) % 3])[::1 if (i + k) % 2 else -1]
            m.tube((*p, a), (*q, b), r * .45, "mast_white", 4, caps=False)
            m.tube((*p, b), (*q, b), r * .40, "mast_white", 4, caps=False)
    return leg


def build(ap, b):
    m = Mesh("Terminal_Cuadrado_muros", b["name"])
    f = pc.facade(m, c.F(*W), c.F(*S))                                           # south-west: a from W to S
    if f.w[0] * (c.F(*S)[0] - c.F(*N)[0]) + f.w[1] * (c.F(*S)[1] - c.F(*N)[1]) < 0:
        f = pc.facade(m, c.F(*S), c.F(*W))
    x = (lambda a: a) if math.dist(f.p(0, 0)[:2], c.F(*W)) < .01 else (lambda a: LA - a)
    bays = [(21.5, 25.15), (27.35, 30.05)]
    holes = [(*sorted((x(p), x(r))), 4.55, 8.30) for p, r in bays]
    pc.wall(f, 0, LA, F0, 9.55, "wall_white", sorted(holes), thickness=.30)
    for h in holes:                                                             # tall greenish glazing between white piers
        pc.window(f, h, 3, (.33, .66), "glass_green", "metal_white", depth=.14)
        c.room(f, h[0], h[1], h[2], h[3], 3.0, -.32, lamps=2)
    for p, r in ((20.9, 21.5), (25.15, 27.35), (30.05, LA)):                      # piers in relief
        p, r = sorted((x(p), x(r)))
        f.box(max(p, 0), min(r, LA), -.02, .16, F0, 8.45, "wall_white")
    a0, a1 = sorted((x(13.7), x(18.2)))                                           # white cabin fixed to the wall
    f.box(a0, a1, -.05, 1.10, 3.35, 7.95, "panel_white", "roof_white")
    f.box(a0 + .02, a1 - .02, 1.09, 1.105, 5.60, 5.64, "strip_grey")
    for p, r in ((S, E), (E, N), (N, W)):                                        # plain sides, not photographed
        g = pc.facade(m, c.F(*p), c.F(*r))
        ctr = c.F(*q(LA / 2, LB / 2))
        if (ctr[0] - g.origin[0]) * g.w[0] + (ctr[1] - g.origin[1]) * g.w[1] > 0:
            g = pc.facade(m, c.F(*r), c.F(*p))
        pc.wall(g, 0, g.length, F0, 9.55, "wall_white", thickness=.30)
        n = round(g.length / 5.1)
        for i in range(1, n):
            a = g.length * i / n
            g.box(a - .012, a + .012, -.01, .004, 0, 9.5, "strip_grey")            # panel joints
    m.done(smooth=38)

    r = Mesh("Terminal_Cuadrado_cubierta", b["name"])
    pc.parapet_roof(r, c.FF(q(-.12, -.12), q(LA + .12, -.12), q(LA + .12, LB + .12), q(-.12, LB + .12)), 9.5, TOP, "panel_white", "deck_dark", "panel_white", "metal_white", .34, .46)
    for b0, a0, a1 in ((9.0, .3, LA - .3), (23.2, .3, LA - .3), (1.9, 9.6, 23.6)):          # raised white bands
        slab(r, a0, a1, b0 - .35, b0 + .35, DECK - .02, DECK + .30, "panel_white", "roof_white")
    for a0, b0, b1 in ((9.6, 1.55, 22.85), (23.6, 1.55, LB - .3)):
        slab(r, a0 - .35, a0 + .35, b0, b1, DECK - .02, DECK + .292, "panel_white", "roof_white")
    line = [(161.2, -90.3), (172.1, -89.3), (185.5, -88.2), (195.1, -87.0)]                     # white beam over the roof, on feet
    for p, k in zip(line, line[1:]):
        c.bar(r, (*c.F(*p), 11.05), (*c.F(*k), 11.05), .55, .42, "panel_white")
    for i in range(7):
        u = 162.6 + 5.2 * i
        v = -90.3 + (u - 161.2) * (3.3 / 33.9)
        c.ubox(r, u - .06, u + .06, v - .2, v + .2, DECK - .02, 10.90, "strip_grey")
    for (u, v), k, h in (((175.9, -94.9), 1.8, .75), ((179.4, -92.9), .8, .60), ((174.0, -98.2), .75, .55)):       # dark boxes: skylights or hatches
        ab = lambda u, v: ((u - S[0]) * A[0] + (v - S[1]) * A[1], (u - S[0]) * B[0] + (v - S[1]) * B[1])
        a, bb = ab(u, v)
        slab(r, a - k, a + k, bb - k, bb + k, DECK - .02, DECK + h, "metal_dark", "deck_violet" if k > 1 else "glass_black")
    for i in range(3):                                                          # three ducts along the north-east side
        o = LB + .62 + .62 * i
        c.utube(r, (*q(1.5, o), 9.0), (*q(LA - 3.5, o), 9.0), .22, "duct_silver", 10)
    for i in range(6):
        a = 2.6 + 4.9 * i
        slab(r, a - .06, a + .06, LB - .05, LB + 2.15, 8.62, 8.80, "strip_grey")
    slab_ = lambda u, v, k, z0, z1, mat: c.ubox(r, u - k, u + k, v - k, v + k, z0, z1, mat)
    slab_(179.4, -94.5, .42, DECK - .02, DECK + .16, "concrete")                     # thin lattice mast seen on the photo from the tower
    leg = lattice(r, 179.4, -94.5, DECK + .14, 16.4, .65, .028, .75)
    y = leg[1][1]
    r.tube((leg[1][0], y, 16.3), (leg[2][0], y, 16.3), .02, "strip_grey", 5)
    r.tube(((leg[1][0] + leg[2][0]) / 2, y, 16.25), ((leg[1][0] + leg[2][0]) / 2, y, 16.8), .015, "strip_grey", 5)
    r.done(smooth=38)
