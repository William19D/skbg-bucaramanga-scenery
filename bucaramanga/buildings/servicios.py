"""Small service buildings west of the terminal: two sheet-metal stores, purple stall, fenced yard with white equipment houses and tank, sheet hut of the lawn, white hut and low cistern
beside the tower. Plans and roofs: satellite picture of 2026; hut of the lawn and hut of the tower: video of 22 December 2026 (seconds 269 to 281). Doors and windows that no picture
shows are supposed. See research/notes_hangares.md."""
import math

from aptkit import pieces as pc
from aptkit.mesh import Mesh

import common as c
import hangares as h

LOW = -.9                                                                       # foot of every wall, under its own ground


def sides(m, u0, u1, v0, v1, z):
    """Frames of a box with its sides along u and v: towards the road (a = -u), the apron (a = u), the tower (a = v) and the east (a = -v)."""
    return c.land(m, v0, z), c.apron(m, v1, z), c.west(m, u0, z), c.east(m, u1, z)


def shell(m, u0, u1, v0, v1, z, top, mat, land=(), apron=(), west=(), east=(), thickness=.16, inside=None):
    """Four walls with their openings; gives the frames back."""
    f = sides(m, u0, u1, v0, v1, z)
    for g, a0, a1, holes in ((f[0], -u1, -u0, land), (f[1], u0, u1, apron), (f[2], v0, v1, west), (f[3], -v1, -v0, east)):
        pc.wall(g, a0, a1, LOW, top, mat, list(holes), thickness=thickness, inside=inside)
    return f


def wedge(m, u0, u1, v0, v1, z, low, z0, z1, mat, t=.10):
    """Closes the walls up to a roof that goes from z0 at v0 to z1 at v1."""
    g = c.apron(m, 0, z)
    at = lambda v: z0 + (z1 - z0) * (v - v0) / (v1 - v0)
    for a in (u0, u1 - t):
        g.extrude([(v0 + .01, low), (v1 - .01, low), (v1 - .01, at(v1 - .01)), (v0 + .01, at(v0 + .01))], a, a + t, mat)
    for a, b in ((v0, v0 + t), (v1 - t, v1)):
        g.extrude([(a, low), (b, low), (b, at(b)), (a, at(a))], u0 + t, u1 - t, mat)


def bodega_1(m):
    """Store with light grey sheets; behind it three low bays with a pale floor."""
    z, u0, u1, v0, v1 = c.ground_uv(15, -160) + .06, 7.5, 23.0, -164.5, -155.7
    d, w = (11.2, 14.4, .02, 3.0), (17.0, 18.6, 1.3, 2.2)
    e = (19.6, 20.5, LOW, 2.1)
    f = shell(m, u0, u1, v0, v1, z, 3.18, "hg_block", apron=[d, w, e])
    pc.shutter_door(f[1], d[0], d[1], 3.0)
    pc.window(f[1], w, 2, ())
    pc.door(f[1], e[0], e[1], 2.1, 1, "metal_grey")
    c.ubox(m, u0 + .17, u1 - .17, v0 + .17, v1 - .17, z + LOW, z + .03, "concrete_old", "slab")
    wedge(m, u0, u1, v0, v1, z, 3.16, 3.66, 3.36, "hg_grey")
    r = c.apron(m, 0, z)
    p = [(v0 - .35, 3.74), (v1 + .45, 3.41)]
    pc.roof_sheet(r, u0 - .3, 20.6, p, .05, "hg_grey", "hg_under_light", None, True, .66)
    pc.roof_sheet(r, 20.62, u1 + .3, [(a, b - .03) for a, b in p], .05, "hg_dun", "hg_under_light", None, True, .66)
    pc.gutter(f[1], u0 - .3, u1 + .3, .43, 3.39)
    pc.downpipe(f[1], u0 + .25, 3.2)
    pc.downpipe(f[1], u1 - .25, 3.2)
    # bays: slab, back wall along the slope and partitions
    line = [(19.0, -168.4), (21.75, -168.95), (24.6, -169.5), (27.4, -170.0)]
    g = c.ground_uv(23, -168) + .06
    c.uprism(m, [(19.0, -168.4), (27.4, -170.0), (27.4, -165.6), (19.0, -165.6)], g - .7, g + .08, "concrete_old", "concrete_light")
    for (a, b), (d0, e0) in zip(line, line[1:]):
        c.uprism(m, [(a, b), (d0, e0), (d0, e0 + .16), (a, b + .16)], g - .9, g + 1.55, "hg_wall_cream", "concrete_light")
    for a, b in line:
        c.ubox(m, a - .08, a + .08, b + .10, -165.7, g - .9, g + 1.50, "hg_wall_cream", "concrete_light")


def bodega_2(m):
    """Store with a grey sheet roof and a white strip on its west edge; the block of its north end has white walls and a white roof."""
    z, u0, u1, v0, v1 = c.ground_uv(33.7, -162) + .06, 31.7, 35.7, -164.2, -155.2
    d, w = (-162.6, -161.7, LOW, 2.1), (-160.0, -158.4, 1.1, 2.1)
    f = shell(m, u0, u1, v0, v1, z, 3.02, "hg_block", west=[d, w])
    pc.door(f[2], d[0], d[1], 2.1, 1, "metal_grey")
    pc.window(f[2], w, 2, ())
    wedge(m, u0, u1, v0, v1, z, 3.0, 3.30, 3.10, "hg_block")
    c.ubox(m, u0 + .17, u1 - .17, v0 + .17, v1 - .17, z + LOW, z + .03, "concrete_old", "slab")
    r = c.apron(m, 0, z)
    p = [(v0 + .02, 3.37), (v1 + .35, 3.13)]
    pc.roof_sheet(r, u0 - .10, u1 + .25, p, .05, "hg_grey", "hg_under_light", None, True, .66)
    q = [(-161.8, 3.28), (v1 + .75, 3.10)]                                      # white sheets on the west side, on posts
    pc.roof_sheet(r, u0 - 1.15, u0 - .11, q, .05, "hg_white", "hg_under_light", None, True, .52)
    for v in (-161.5, -158.3, -155.1):
        zt = 3.28 - .18 * (v + 161.8) / 7.35
        c.ubox(m, u0 - 1.08, u0 - 1.0, v - .04, v + .04, z + LOW, z + zt - .06, "metal_grey")
        r.box(u0 - 1.08, u0 + .02, v - .04, v + .04, zt - .13, zt - .04, "metal_grey")
    a0, a1, b0, b1 = 29.0, 37.9, -167.9, -164.19
    w1, w2, d1 = (-36.6, -35.2, 1.1, 2.1), (-32.4, -31.0, 1.1, 2.1), (164.9, 165.8, LOW, 2.1)
    f = shell(m, a0, a1, b0, b1, z, 3.24, "hg_wall", land=[w1, w2], east=[d1])
    for q in (w1, w2):
        pc.window(f[0], q, 2, ())
    pc.door(f[3], d1[0], d1[1], 2.1, 1, "metal_grey")
    c.ubox(m, a0 + .17, a1 - .17, b0 + .17, b1 - .17, z + LOW, z + .03, "concrete_old", "slab")
    wedge(m, a0, a1, b0, b1, z, 3.22, 3.38, 3.56, "hg_wall")
    pc.roof_sheet(r, a0 - .25, a1 + .25, [(b0 - .25, 3.44), (b1 + .12, 3.63)], .05, "hg_white", "hg_under_light", None, True, .66)


def morada(m):
    """Stall with a purple ribbed roof, white band and lower purple awning towards the terminal."""
    z, u0, u1, v0, v1 = c.ground_uv(20, -131), 17.2, 23.1, -134.0, -130.3
    w1, w2, d = (17.7, 19.3, 1.05, 2.15), (19.9, 21.5, 1.05, 2.15), (21.9, 22.75, LOW, 2.1)
    f = shell(m, u0, u1, v0, v1, z, 2.52, "hg_wall_cream", apron=[w1, w2, d])
    for q in (w1, w2):                                                          # serving hatches, closed with sheet
        f[1].box(q[0], q[1], -.10, -.05, q[2], q[3], "metal_grey")
        f[1].box(q[0] - .05, q[1] + .05, -.16, .32, q[2] - .06, q[2], "hg_wall")
    pc.door(f[1], d[0], d[1], 2.1, 1, "metal_grey")
    c.ubox(m, u0 + .17, u1 - .17, v0 + .17, v1 - .17, z + LOW, z + .03, "concrete_old", "slab")
    wedge(m, u0, u1, v0, v1, z, 2.50, 2.78, 2.95, "hg_wall_cream")
    r = c.apron(m, 0, z)
    pc.roof_sheet(r, u0 - .2, u1 + .2, [(v0 - .25, 2.84), (v1 + .10, 3.02)], .05, "hg_mauve", "hg_under_light", None, True, .40)
    f[1].box(u0 - .2, u1 + .2, .12, .24, 2.42, 3.10, "hg_wall")                  # white band
    f[1].box(u0 - .2, u1 + .2, -.02, .13, 2.50, 2.62, "hg_wall")
    pc.roof_sheet(f[1], u0 - .1, u1 + .1, [(.22, 2.62), (2.0, 2.36)], .05, "hg_mauve", "hg_under_light", None, True, .40)
    for a in (u0 + .1, (u0 + u1) / 2, u1 - .1):
        f[1].tube((a, 1.88, LOW), (a, 1.88, 2.34), .035, "metal_grey", 6)
    f[1].box(u0, u1, 1.84, 1.92, 2.26, 2.33, "metal_grey")
    c.ubox(m, u0 - .1, u1 + .1, v1 - .01, v1 + 2.1, z - .6, z + .05, "concrete_old", "slab")


def mesh_fence(m, line, height, spacing=2.6, closed=False):
    """Chain-link fence that follows the ground: points (u, v)."""
    q = line + line[:1] if closed else line
    for a, b in zip(q, q[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, round(d / spacing))
        p = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
        z = [c.ground_uv(*x) for x in p]
        for i, x in enumerate(p):
            if i or b not in (line[0],):
                c.utube(m, (*x, z[i] - .7), (*x, z[i] + height + .03), .03, "hg_galv", 6)
        for i in range(n):
            for k in (.10, height):
                c.utube(m, (*p[i], z[i] + k), (*p[i + 1], z[i + 1] + k), .018, "hg_galv", 5, caps=False)
            s, t = c.F(*p[i]), c.F(*p[i + 1])
            m.double([(*s, z[i] + .06), (*t, z[i + 1] + .06), (*t, z[i + 1] + height), (*s, z[i] + height)], "chainlink")


def unit(m, u0, u1, v0, v1, z, slot=False):
    """White equipment house on a plinth: louvres on both long sides, flat overhanging lid, dark slot between its two halves."""
    c.ubox(m, u0 + .10, u1 - .10, v0 + .10, v1 - .10, z - .9, z + .18, "concrete_old", "concrete_light")
    c.ubox(m, u0 + .18, u1 - .18, v0 + .18, v1 - .18, z + .17, z + 2.05, "white")
    a, b = c.land(m, v0 + .18, z), c.apron(m, v1 - .18, z)
    n = 2
    for f, s in ((a, -1), (b, 1)):
        for i in range(n):
            x0 = u0 + .34 + (u1 - u0 - .68) * i / n
            x1 = x0 + (u1 - u0 - .68) / n - .12
            q = sorted((s * x0, s * x1))
            f.box(q[0], q[1], -.01, .025, .32, 1.92, "light_grey")
            for k in range(7):
                f.box(q[0] + .08, q[1] - .08, .02, .045, .46 + .13 * k, .53 + .13 * k, "metal_grey")
            f.box(q[1] - .16, q[1] - .11, .02, .06, 1.42, 1.62, "metal_dark")
    c.ubox(m, u0, u1, v0, v1, z + 2.04, z + 2.20, "white")
    if slot:
        vm = (v0 + v1) / 2
        c.ubox(m, u0 + .15, u1 - .9, vm - .20, vm + .20, z + 2.19, z + 2.30, "metal_dark", "grille")


def subestacion(m):
    """Fenced yard: three rows of two white houses, two grey cabinets, tank and low round cistern beside it. Its use is supposed."""
    g = c.ground_uv
    for v0, v1, a, b, s in ((-155.9, -153.4, (-3.0, -1.0), (-.6, 2.1), False), (-146.8, -144.5, (-4.6, -1.2), (-.6, 2.9), True), (-140.8, -138.2, (-4.9, -1.2), (-.6, 3.1), True)):
        for q, k in ((a, False), (b, s)):
            unit(m, q[0], q[1], v0, v1, g((q[0] + q[1]) / 2, (v0 + v1) / 2), k)
    for a, b in ((-4.2, -2.2), (-1.4, .8)):
        z = g(a, -151.7)
        c.ubox(m, a - .1, b + .1, -152.9, -150.5, z - .9, z + .12, "concrete_old", "concrete_light")
        c.ubox(m, a, b, -152.8, -150.6, z + .11, z + 1.55, "metal_grey", "metal_grey")
        f = c.apron(m, -150.6, z)
        for x in (a + .1, (a + b) / 2 + .03):
            f.box(x, x + (b - a) / 2 - .13, -.01, .03, .25, 1.45, "light_grey")
            f.box(x + .12, x + .17, .02, .06, .8, 1.0, "metal_dark")
    ring = [(-5.75, -156.7), (4.5, -156.7), (4.5, -137.2), (-5.75, -137.2)]
    mesh_fence(m, [(4.5, -145.2), (4.5, -137.2), (-5.75, -137.2), (-5.75, -156.7), (4.5, -156.7), (4.5, -148.4)], 2.2)
    for v in (-149.3, -143.0):
        mesh_fence(m, [(-5.65, v), (2.9, v)], 2.2, 2.9)
    z = g(4.5, -146.8)                                                          # double gate of the yard
    f = c.east(m, 4.5, z)
    h.gate(f, 145.3, 148.3, 2.15, 2, "hg_galv", diag=True)
    # tank and low round cistern
    z, p, n = g(-6.6, -129.4), c.F(-6.6, -129.4), 26
    m.tube((*p, z - .9), (*p, z + .20), 2.05, "concrete_light", n)
    m.tube((*p, z + .19), (*p, z + 3.9), 1.75, "hg_tank", n)
    m.tube((*p, z + 3.88), (*p, z + 4.12), 1.79, "hg_tank", n, .25)
    m.tube((*p, z + 4.05), (*p, z + 4.30), .16, "metal_grey", 10)
    for k in (1.35, 2.62):
        m.tube((*p, z + k), (*p, z + k + .05), 1.765, "hg_tank_seam", n)
    c.utube(m, (-4.88, -129.4, z + .5), (-3.6, -129.4, z + .5), .06, "metal_grey", 8)
    c.utube(m, (-3.6, -129.4, z - .5), (-3.6, -129.4, z + .56), .06, "metal_grey", 8)
    z, p = g(0, -132.3), c.F(0, -132.3)
    m.tube((*p, z - .9), (*p, z + .75), 1.70, "hg_concrete_old", n)
    m.tube((*p, z + .74), (*p, z + .84), 1.80, "concrete_light", n)
    c.ubox(m, -.35, .35, -132.65, -131.95, z + .83, z + .92, "metal_grey")


def sheet_fence(m, a, b, z, top, mat="hg_white"):
    """Wall of upright corrugated sheets between two points (u, v)."""
    p, q = c.F(*a), c.F(*b)
    f = pc.facade(m, p, q, z)
    foot = min(c.ground_uv(a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4) for k in range(5)) - z - .7
    f.box(0, f.length, -.025, .025, foot, top, mat)
    n = max(2, round(f.length / .30))
    for i in range(n):
        x = f.length * (i + .5) / n
        f.box(x - .06, x + .06, .02, .055, foot + .1, top - .02, mat)
    return f


def lote(m):
    """Hut of upright white sheets at the edge of the lawn, dark roof and a blue tarpaulin on poles."""
    u0, u1, v0, v1 = -24.3, -20.7, -147.0, -140.0
    z = max(c.ground_uv(u, v) for u in (u0, u1) for v in (v0, -144.6, -142.0, v1))
    for a, b, t in (((u0, v0), (u0, v1), 2.45), ((u0, v1), (u1, v1), 2.45), ((u1, v1), (u1, v0), 2.62), ((u1, v0), (u0, v0), 2.45)):
        p = c.F(*a), c.F(*b)
        cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
        o = c.F(cu, cv)
        k = (p[1][0] - p[0][0]) * (o[1] - p[0][1]) - (p[1][1] - p[0][1]) * (o[0] - p[0][0])
        sheet_fence(m, *((a, b) if k > 0 else (b, a)), z, t)
    r = c.west(m, 0, z)                                                         # roof: b = -u
    pc.roof_sheet(r, v0 - .25, v1 + .25, [(-u1 - .25, 2.70), (-u0 + .25, 2.50)], .04, "hg_brown", "hg_under", None, True, .50)
    c.ubox(m, u0 + .1, u1 - .1, v0 + .1, v1 - .1, -.7, z + .04, "concrete_old", "slab")
    f = c.apron(m, v1, z)
    f.box(-23.0, -22.1, .02, .07, .05, 2.0, "metal_grey")
    # white sheets in front, lower roof beside the hut
    pc.roof_sheet(r, -139.4, -136.0, [(17.5, 2.30), (20.6, 2.18)], .04, "hg_white", "hg_under_light", None, True, .50)
    for u, v in ((-20.4, -139.2), (-20.4, -136.2), (-17.7, -139.2), (-17.7, -136.2)):
        c.utube(m, (u, v, c.ground_uv(u, v) - .7), (u, v, z + 2.28 - .038 * (-17.5 - u)), .035, "hg_galv", 6)
    sheet_fence(m, (-20.5, -136.05), (-17.6, -136.05), z, 2.1)                   # its ribs look at the apron
    # tarpaulin: sags between its poles
    n, k = 6, 4
    q = [[(-20.6 + 8.4 * i / n, -144.9 + 4.3 * j / k) for j in range(k + 1)] for i in range(n + 1)]
    zt = lambda i, j: z + 2.55 - .10 * i / n - .30 * math.sin(math.pi * i / n) * math.sin(math.pi * j / k) + .10 * math.cos(math.pi * i / n * 2)
    for i in range(n):
        for j in range(k):
            m.double([(*c.F(*q[x][y]), zt(x, y)) for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], "hg_tarp")
    for i, j in ((0, 0), (0, k), (n, 0), (n, k), (n // 2, 0), (n // 2, k)):
        u, v = q[i][j]
        c.utube(m, (u, v, c.ground_uv(u, v) - .7), (u, v, zt(i, j) + .04), .035, "wood", 6)


def torre_1(m, outline):
    """White hut with upright sheet cladding and a flat grey roof north of the tower."""
    z, top = .1, 4.15
    for i, f in enumerate(pc.facades(m, outline, z)):
        n = f.length
        d = [(n / 2 - .5, n / 2 + .5, LOW, 2.2)] if i == DOOR else []
        w = [(n / 2 - .8, n / 2 + .8, 1.2, 2.2)] if i == (DOOR + 2) % 4 else []
        pc.wall(f, 0, n, LOW, top, "hg_wall", d + w, thickness=.16)
        if d:
            pc.door(f, d[0][0], d[0][1], 2.2, 1, "metal_grey")
        if w:
            pc.window(f, w[0], 2, ())
        k = max(4, round(n / .46))
        for j in range(1, k):                                                   # upright ribs of the cladding
            x = n * j / k
            if not any(q[0] - .1 < x < q[1] + .1 for q in d + w):
                f.box(x - .025, x + .025, -.01, .03, .04, top - .02, "hg_wall_worn")
    m.prism(outline, z + .0, z + .06, "concrete_old")
    e = 1.05
    cx, cy = sum(q[0] for q in outline) / 4, sum(q[1] for q in outline) / 4
    big = [(cx + (x - cx) * e, cy + (y - cy) * e) for x, y in outline]
    m.prism(big, z + top - .02, z + top + .22, "hg_wall", "hg_flat", bottom=True)


DOOR = 0


def torre_2(m, outline):
    """Low concrete cistern: slab, two lids and short pipes."""
    m.prism(outline, LOW, 1.12, "hg_concrete_old")
    cx, cy = sum(q[0] for q in outline) / 4, sum(q[1] for q in outline) / 4
    m.prism([(cx + (x - cx) * 1.05, cy + (y - cy) * 1.05) for x, y in outline], 1.11, 1.28, "concrete_light", "concrete_old", bottom=True)
    f = pc.facades(m, outline)[0]
    n = f.length
    for a in (n * .28, n * .72):
        f.box(a - .4, a + .4, -1.3, -.5, 1.27, 1.36, "metal_grey")
        f.box(a - .05, a + .05, -.62, -.56, 1.35, 1.42, "metal_dark")
    f.tube((n * .5, -1.0, 1.20), (n * .5, -1.0, 1.75), .05, "metal_grey", 8)
    f.tube((n * .5, -1.05, 1.72), (n * .5, -.72, 1.72), .05, "metal_grey", 8)
    f.tube((n * .15, .10, -.4), (n * .15, .10, .72), .045, "metal_grey", 8)
    f.tube((n * .15, .14, .70), (n * .15, -.06, .70), .045, "metal_grey", 8)


def build(ap, b):
    m = Mesh(b["name"], b["name"])
    make = {"Bodega_1": bodega_1, "Bodega_2": bodega_2, "Caseta_Morada": morada, "Subestacion": subestacion, "Casa_Lote": lote,
            "Caseta_Torre_1": lambda q: torre_1(q, c.FF((-16.4, -105.4), (-12.2, -107.7), (-9.4, -102.8), (-13.4, -100.3))),
            "Caseta_Torre_2": lambda q: torre_2(q, c.FF((-6.6, -88.9), (-1.8, -91.1), (-.2, -88.8), (-4.5, -86.3)))}[b["name"]]
    make(m)
    m.done()
