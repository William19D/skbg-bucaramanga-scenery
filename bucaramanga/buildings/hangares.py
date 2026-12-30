"""Hangars of the Golf apron. z = 0 is the apron. Frame of the runway: t grows towards the runway (west), s towards the south.
Front row (Hangares_Frente) between the Golf apron and the lane: blue, FCV, striped, vault, dark red and light grey hangars, open to both sides. Rear row, mouth to the lane:
Tadema, Aviacol, strip building, checkered hangar and its lean-to.
The mouths towards the lane are shown open, with their gates folded or rolled aside: an aircraft starts inside each hangar and taxies out along the yellow line. The floors lie 2 cm over
the ground of the simulator; gates, lamps and furniture come from taller.py.
Plans and roofs: satellite picture of 2026 corrected with the height of each edge; heights and façades: video of January 2019 (seconds 90 to 436) and of December 2026
(seconds 255 to 281 and 588 to 608 of the other one). See research/notes_hangares.md."""
import math

from aptkit import pieces as pc
from aptkit.mesh import Mesh

import common as c
import taller as tl

F0, FLOOR = pc.FOUNDATION, .05


# ------------------------------------------------------------------------------------------------ pieces of a sheet-metal shed (used by the other modules too)
def roof(m, t0, t1, profile, mat, under="hg_under", edge=None, thick=.05, ribs=0.0, bands=(), slopes=None, plain_ends=False):
    """Sheet roof that runs along t: profile = [(s, z), ...]. bands = [(t, material), ...]: the sheet changes at that t (or {segment: [...]}); slopes = {segment: material}."""
    p, edge = sorted(profile), edge or mat
    cuts = lambda i: [(t0, mat), *[b for b in (bands.get(i, ()) if isinstance(bands, dict) else bands) if t0 < b[0] < t1]]
    for i, ((sa, za), (sb, zb)) in enumerate(zip(p, p[1:])):
        for (ta, k), tb in zip(cuts(i), [q[0] for q in cuts(i)[1:]] + [t1]):
            k = (slopes or {}).get(i, k)
            m.face([(ta, sa, za), (tb, sa, za), (tb, sb, zb), (ta, sb, zb)], k)
        m.face([(t0, sb, zb - thick), (t1, sb, zb - thick), (t1, sa, za - thick), (t0, sa, za - thick)], under)
        m.face([(t0, sb, zb - thick), (t0, sa, za - thick), (t0, sa, za), (t0, sb, zb)], edge)
        m.face([(t1, sa, za - thick), (t1, sb, zb - thick), (t1, sb, zb), (t1, sa, za)], edge)
    (sa, za), (sb, zb) = p[0], p[-1]
    m.face([(t0, sa, za - thick), (t1, sa, za - thick), (t1, sa, za), (t0, sa, za)], edge)
    m.face([(t1, sb, zb - thick), (t0, sb, zb - thick), (t0, sb, zb), (t1, sb, zb)], edge)
    if ribs:
        f = pc.Frame(m, (0, 0), (1, 0))
        for i, (q, r) in enumerate(zip(p, p[1:])):
            for (ta, k), tb in zip(cuts(i), [x[0] for x in cuts(i)[1:]] + [t1]):
                pc.roof_ribs(f, ta, tb, [(-r[0], r[1]), (-q[0], q[1])], (slopes or {}).get(i, k), ribs)


def at(profile, s):
    """Height of a roof at s."""
    p = sorted(profile)
    for (sa, za), (sb, zb) in zip(p, p[1:]):
        if s <= sb or (sb, zb) == p[-1]:
            return za + (zb - za) * (s - sa) / (sb - sa)


def nodes(profile, step):
    """Positions along s that include every corner of the profile."""
    p, out = sorted(profile), []
    for (sa, _), (sb, _) in zip(p, p[1:]):
        n = max(1, round((sb - sa) / step))
        out += [sa + (sb - sa) * i / n for i in range(n)]
    return out + [p[-1][0]]


def lattice(m, lo, hi, w, mat, web=.028, posts=True, cross=False, first=0):
    """Girder between two lines of points (t, s, z) with the same number of nodes: chords, posts and zigzag (cross: both diagonals)."""
    for line in (lo, hi):
        for a, b in zip(line, line[1:]):
            c.bar(m, a, b, w, w, mat)
    for i in range(len(lo) - 1):
        if cross or (i + first) % 2:
            m.tube(lo[i], hi[i + 1], web, mat, 4, caps=False)
        if cross or not (i + first) % 2:
            m.tube(hi[i], lo[i + 1], web, mat, 4, caps=False)
    if posts:
        for a, b in zip(lo, hi):
            m.tube(a, b, web, mat, 4, caps=False)


def rafter(m, t, profile, s0, s1, depth, mat, step=1.2, w=.08, web=.026, under=.165, posts=True):
    """Lattice portal that follows the roof at a fixed t."""
    x = [s for s in nodes(profile, step) if s0 + .3 < s < s1 - .3]
    x = [s0] + x + [s1]
    hi = [(t, s, at(profile, s) - under) for s in x]
    lattice(m, [(q[0], q[1], q[2] - depth) for q in hi], hi, w, mat, web, posts)


def purlins(m, t0, t1, profile, mat, step=1.5, w=.06, h=.09, under=.05):
    for s in nodes(profile, step):
        z = at(profile, s) - under - h / 2 + .012
        c.bar(m, (t0, s, z), (t1, s, z), w, h, mat)


def post(m, t, s, top, mat, dt=.22, ds=.22, low=F0):
    m.box(t - dt / 2, t + dt / 2, s - ds / 2, s + ds / 2, low, top, mat)


def lattice_post(m, t, s, top, mat, size=.5, w=.07, step=.6):
    """Column of four corner bars with a zigzag on each face, on a concrete foot."""
    k = size / 2
    q = [(t - k, s - k), (t + k, s - k), (t + k, s + k), (t - k, s + k)]
    for a in q:
        m.box(a[0] - w / 2, a[0] + w / 2, a[1] - w / 2, a[1] + w / 2, F0, top, mat)
    n = max(2, round(top / step))
    for a, b in zip(q, q[1:] + q[:1]):
        for i in range(n):
            u, v = (a, b) if i % 2 else (b, a)
            m.tube((*u, top * i / n), (*v, top * (i + 1) / n), .018, mat, 4, caps=False)
    m.box(t - k - .12, t + k + .12, s - k - .12, s + k + .12, F0, .10, "concrete")


def gate(f, a0, a1, top, n, mat="hg_tube", low=.12, b=0.0, wire="chainlink", diag=False, bars=0.0, spikes=0.0, mid=None, r=.035, beam=0.0):
    """Gate of tubes: n panels with mesh, V diagonals or upright bars, spikes on top; the posts reach the ground."""
    w = (a1 - a0) / n
    for i in range(n + 1):
        f.tube((a0 + w * i, b, -.20), (a0 + w * i, b, top), r, mat, 6)
    for z in [low, top] + ([mid] if mid else []):
        f.tube((a0, b, z), (a1, b, z), r * .9, mat, 6)
    if beam:
        f.box(a0, a1, b - .06, b + .06, .02, beam, mat)
    if wire:
        f.sheet([(a0, b - .01, low), (a1, b - .01, low), (a1, b - .01, top), (a0, b - .01, top)], wire)
    for i in range(n if diag else 0):
        x0, x1 = a0 + w * i, a0 + w * (i + 1)
        f.tube((x0, b, top if i % 2 else low), (x1, b, low if i % 2 else top), r * .7, mat, 5, caps=False)
    if bars:
        k = max(1, round((a1 - a0) / bars))
        for i in range(1, k):
            x = a0 + (a1 - a0) * i / k
            f.tube((x, b, low), (x, b, top), .011, mat, 4, caps=False)
    if spikes:
        k = max(1, round((a1 - a0) / spikes))
        for i in range(1, k):
            x = a0 + (a1 - a0) * i / k
            f.tube((x, b, top), (x, b, top + .25), .014, mat, 4, .002, caps=False)


def lamp(m, t, s, top, z, r=.24):
    """Bell lamp that hangs from the roof."""
    m.tube((t, s, z + .25), (t, s, top), .012, "dark_grey", 4, caps=False)
    m.tube((t, s, z), (t, s, z + .30), r, "aluminium", 12, .07)
    m.tube((t, s, z - .012), (t, s, z + .03), r * .86, "lamp_white", 12)


def slab(m, t0, t1, s0, s1, top="hg_floor", z=FLOOR):
    m.box(t0, t1, s0, s1, F0, z, "concrete_old", top)


def dish(f, a, b, z, r=.45, turn=.5):
    """Satellite dish on a short mast."""
    f.tube((a, b, z), (a, b, z + .62), .025, "metal_grey", 6)
    o, n = (a, b, z + .62), 12
    d = (math.sin(turn) * .75, math.cos(turn) * .75, .66)
    k = math.sqrt(sum(q * q for q in d))
    d = [q / k for q in d]
    x = (d[1], -d[0], 0)
    k = math.hypot(*x[:2])
    x = [q / k for q in x]
    y = (d[1] * x[2] - d[2] * x[1], d[2] * x[0] - d[0] * x[2], d[0] * x[1] - d[1] * x[0])
    ring = [[o[i] + d[i] * .16 + r * (x[i] * math.cos(2 * math.pi * j / n) + y[i] * math.sin(2 * math.pi * j / n)) for i in range(3)] for j in range(n)]
    for j in range(n):
        f.sheet([o, ring[j], ring[(j + 1) % n]], "light_grey")
    f.tube(o, [o[i] + d[i] * .42 for i in range(3)], .012, "metal_grey", 4)


def gable_wall(m, t, s0, s1, profile, mat, z0=F0, thick=.2, under=.06):
    """Wall at a fixed t up to the roof."""
    x = [s0] + [s for s, _ in sorted(profile) if s0 < s < s1] + [s1]
    for sa, sb in zip(x, x[1:]):
        lo = [(t - thick / 2, sa, z0), (t + thick / 2, sa, z0), (t + thick / 2, sb, z0), (t - thick / 2, sb, z0)]
        m.hexa(lo, [(q[0], q[1], at(profile, q[1]) - under) for q in lo], mat)


# ------------------------------------------------------------------------------------------------ front row, from north to south
LANE, WEST = -248.7, -216.6                                                     # gates and first frames of the two mouths


def azul(m):
    """Blue hangar, open from the lane to the apron: cream lattice portal to the lane, trusses with a short king post, raised ridge vent with a clear strip, brick walls lower than the
    roof (videos of January 2019 and January 2025). Its tall blue gate is shown folded at the south end of the mouth."""
    A, L, N, S = c.frames(m)
    s0, s1, t0, t1 = -280.0, -253.9, -249.15, -218.05
    p = [(s0 - .30, 5.35), (-267.2, 7.70), (s1 + .12, 5.38)]
    slab(m, -248.9, -218.2, s0, s1, "hg_floor_azul", tl.PISO)
    roof(m, t0, t1, p, "hg_blue", edge="hg_blue_edge", ribs=.66)
    purlins(m, t0 + .05, t1 - .05, p, "hg_purlin", 1.6)
    v = [(-269.5, at(p, -269.5) + .42), (-267.2, 8.20), (-265.8, 7.91), (-265.0, at(p, -265.0) + .42)]
    roof(m, t0 - .12, t1 + .12, v, "hg_blue", edge="hg_blue_edge", slopes={2: "hg_clear"}, ribs=.66)
    for i in range(7):
        t, d = LANE + (t1 - .45 - LANE) * i / 6, .55 if i in (0, 6) else .45
        rafter(m, t, p, s0 + .1, s1 - .1, d, "hg_cream" if i == 0 else "truss_grey", 1.15 if i in (0, 6) else 1.5)
        z = at(p, -267.2) - .165 - d
        m.tube((t, -267.2, z - .30), (t, -267.2, z + .42), .045, "hg_tube", 8)
        m.tube((t, -267.2, z - .33), (t, -267.2, z - .30), .048, "metal_dark", 8)
        for s, k in ((s0 + .16, "hg_blue_edge" if i == 0 else "concrete_light"), (s1 - .16, "hg_lattice" if i in (0, 6) else "concrete_light")):
            post(m, t, s, at(p, s) - .10, k)
        for s in (-269.4, -265.1):
            m.box(t - .04, t + .04, s - .04, s + .04, at(p, s) - .08, at(v, s) - .02, "truss_grey")
        for j, s in enumerate((-273.7, -260.6) if i < 6 else ()):
            tl.bell(m, t + 2.5, s, at(p, s) - .05, 5.30, "metal_dark" if (i + j) % 3 == 0 else "aluminium")
    m.box(LANE + .15, t1 - .55, s0 - .10, s0 + .04, F0, 4.35, "hg_brick")
    m.box(LANE + .15, t1 - .55, s1 - .04, s1 + .10, F0, 4.35, "hg_brick")
    f = N(s0 + .04)                                                             # door to the brick annex; blue barred leaf near the west end (January 2025)
    f.box(238.0, 239.1, -.02, .05, tl.PISO, 2.20, "metal_dark")
    f.box(238.07, 239.03, .04, .065, tl.PISO + .03, 2.13, "metal_grey")
    f.box(221.0, 222.3, -.01, .012, tl.PISO, 2.20, "metal_dark")
    tl.leaf(f, 221.05, 222.25, 2.16, 1, "hg_door_blue", b=.05, low=.10, r=.025, wire=None, mid=(1.10,), bars=.13, wheels=False)
    tl.extinguisher(f, 224.4)
    for a in (242.2, 242.6):                                                     # yellow chocks beside the wall
        f.box(a, a + .30, .12, .24, tl.PISO, tl.PISO + .10, "yellow")
    # north end of the mouth: brick panel under the board of LANS, blue to the inside (January 2025), white to the lane (January 2019)
    m.box(-248.66, -248.46, s0 + .30, -276.50, F0, 3.67, "hg_brick")
    m.box(-248.72, -248.40, s0 + .30, -276.50, 3.66, 4.62, "metal_grey")
    A(-248.40).panel(s0 + .36, -276.56, 3.72, 4.56, .004, "hg_board_blue")
    A(-248.40).art(c.logo("lans", {"ink_navy": "ink_white"}), 2.35, -278.10, 4.14, .012)
    L(-248.72).panel(276.56, -s0 - .36, 3.72, 4.56, .004, "white")
    # leaves of the gate, two rows of mesh in white frames
    tl.stack(m, (-248.36, -254.24), (0, -1), 2.30, 8, .085, 4.72, side=-1, wire_on=(0, 7), mat="hg_royal", inner="hg_tube", mid=(2.36,))
    m.box(LANE - .03, LANE + .03, -276.4, s1 - .25, -.05, tl.PISO + .006, "metal_dark")
    f = S(s1 - .04)                                                             # south wall, next to the lane: the older board of LANS, blue stripe, extinguisher
    f.box(-247.60, -244.05, .0, .17, 3.93, 4.66, "metal_grey")
    f.panel(-247.54, -244.11, 3.99, 4.60, .174, "hg_board_cream")
    f.art(c.logo("lans"), 1.72, -246.50, 4.30, .182)
    f.box(-247.3, -244.3, .0, .012, 1.28, 1.36, "hg_base_blue")
    tl.extinguisher(f, -243.4)
    for q in ([(-248.88, -267.05), (-218.25, -267.05), (-218.25, -266.89), (-248.88, -266.89)], [(-219.63, -279.6), (-219.47, -279.6), (-219.47, -254.3), (-219.63, -254.3)]):                       # the cross line is where the nose wheels stop (January 2025)
        m.flat(q, tl.PISO + .004, "hg_line")
    tl.tug(pc.Frame(m, (0, 0), (1, 0)), -222.6, 277.2, 24)


def anexo(m):
    """Brick annex north of the blue hangar: barred window to the lane, blue board to the west, blue lean-to roof with three clear sheets."""
    s0, s1, t0, t1 = -283.4, -280.1, -249.1, -218.3
    lane, west, north = pc.facade(m, (t0, s1), (t0, s0)), pc.facade(m, (t1, s0), (t1, s1)), pc.facade(m, (t0, s0), (t1, s0))
    p = [(s0 - .30, 3.18), (s1 + .02, 4.20)]
    w = (1.05, 2.25, 1.05, 2.45)
    for f, holes in ((lane, [w]), (west, []), (north, [])):
        pc.wall(f, 0, f.length, F0, 3.22, "hg_brick", holes, inside="plaster_grey")
    for t in (t0 + .11, t1 - .11):
        x = [(t - .11, s0), (t + .11, s0), (t + .11, s1), (t - .11, s1)]
        m.hexa([(*q, 3.20) for q in x], [(q[0], q[1], at(p, q[1]) - .06) for q in x], "hg_brick")
    m.box(t0 + .20, LANE + .20, s1 - .12, s1 + .03, F0, 4.12, "hg_brick")       # closes the gap between the annex and the wall of the hangar
    pc.window(lane, w, 4, (.2, .4, .6, .8), sill="hg_brick")
    c.room(lane, .6, 2.9, tl.PISO, 3.0, 3.0, lamps=0)
    roof(m, t0 - .15, t1 + .15, p, "hg_blue", edge="hg_blue_edge", ribs=.66)
    for t in (-232.5, -229.6, -226.6):
        q = [(t - .5, -282.0), (t + .5, -282.0), (t + .5, -280.8), (t - .5, -280.8)]
        m.hexa([(*x, at(p, x[1]) - .01) for x in q], [(*x, at(p, x[1]) + .055) for x in q], "hg_clear")
    west.box(.35, 2.95, -.01, .05, 2.02, 3.02, "hg_base_blue")
    pc.gutter(north, -.15, north.length + .15, .30, 3.16, "metal_grey", .11)
    for a in (.5, north.length - .5):
        north.tube((a, .36, .06), (a, .36, 3.08), .045, "metal_grey", 6)


def fcv(m):
    """Oxide-red lattice portal to the lane and grey roof behind it, open to the west. The narrow leaves of its mouth (white frames, mesh below 2.1 m) are shown folded at both ends."""
    A, L, N, S = c.frames(m)
    s0, s1 = -253.4, -233.4
    slab(m, -249.0, -232.9, s0 - .3, s1 + .1, "hg_floor", tl.PISO)
    n = 17
    for t in (LANE - .22, LANE + .22):                                          # box girder: two planes joined below and above
        x = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
        lattice(m, [(t, s, 4.95) for s in x], [(t, s, 5.58) for s in x], .07, "hg_oxide", .020, cross=True)
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        for z in (4.95, 5.58):
            m.tube((LANE - .22, s, z), (LANE + .22, s, z), .018, "hg_oxide", 4, caps=False)
    for s in (s0, s1):
        lattice_post(m, LANE, s, 5.60, "hg_oxide", .46)
    L(LANE).box(-s1 + .24, -s0 - .24, -.05, .05, 4.84, 4.93, "hg_tube")          # guide of the leaves and their rail on the floor
    m.box(LANE - .03, LANE + .03, s0 + .3, s1 - .3, -.05, tl.PISO + .006, "metal_dark")
    for s, k in ((s0 + .44, 1), (s1 - .44, -1)):
        tl.stack(m, (LANE + .06, s), (1, 0), 1.12, 8, .085, 4.82, side=-k, wire_on=(7,), r=.024, mid=(2.09,), wire_top=2.09)
    p = [(-253.72, 4.90), (-243.6, 6.40), (-233.25, 4.90)]
    roof(m, -247.8, -232.8, p, "hg_fcv", edge="hg_oxide", under="hg_under_light")
    purlins(m, -247.75, -232.85, p, "hg_oxide", 1.7)
    for t in (-247.4, -242.7, -238.0, -233.3):
        rafter(m, t, p, s0, s1, .45, "hg_oxide", 1.35)
        for s in (s0 + .02, s1 - .02):
            lattice_post(m, t, s, 4.80, "hg_oxide", .30, .06, .8) if t != -247.4 else post(m, t, s, 4.80, "hg_oxide", .12, .12)
    for t in (-245.0, -240.3, -235.7):
        for s in (-248.6, -238.6):
            tl.bell(m, t, s, at(p, s) - .05, 4.62)
    m.flat([(-248.95, -242.98), (-239.0, -242.98), (-239.0, -242.78), (-248.95, -242.78)], tl.PISO + .004, "hg_line")
    tl.extinguisher(S(-232.67), -240.6)


def porton_azul(m, t, s0, s1, top=2.6):
    """Double gate of blue corrugated sheet."""
    f = pc.facade(m, (t, s1), (t, s0))
    n = f.length
    for a0, a1 in ((0, n / 2 - .02), (n / 2 + .02, n)):
        f.box(a0, a1, -.03, .03, .10, top, "hg_blue_edge")
        k = max(3, round((a1 - a0) / .22))
        for i in range(k):
            x = a0 + (a1 - a0) * (i + .5) / k
            f.box(x - .05, x + .05, .025, .055, .14, top - .04, "hg_blue")
    for a in (.0, n):
        f.box(a - .06, a + .06, -.06, .06, F0, top + .08, "hg_blue_edge")
    f.box(0, n, -.02, .02, .02, .12, "metal_dark")


def rayado(m):
    """Striped roof: white sheets with a dark gap every 1.4 m, dark red towards the Golf apron. Middle of its mouth to the lane open between two blue gates (video of 22 December 2026)."""
    A, L, N, S = c.frames(m)
    s0, s1, t0, t1 = -232.6, -214.9, -249.0, -216.3
    p = [(s0 - .1, 3.32), (-223.8, 5.60), (s1 + .1, 3.32)]
    slab(m, -248.9, -216.9, s0, s1, "hg_floor", tl.PISO)
    bands, t = [], t0 + 1.12
    while t < -231.9:
        bands += [(t, "hg_gap"), (t + .30, "hg_sheet")]
        t += 1.42
    bands += [(-231.7, "hg_red"), (-218.0, "hg_sheet")]
    roof(m, t0, t1, p, "hg_sheet", bands=bands, edge="hg_sheet", under="hg_under")
    purlins(m, t0 + .05, t1 - .05, p, "hg_dark", 1.6)
    for i in range(6):
        t = -248.6 + (31.8) * i / 5
        rafter(m, t, p, s0 + .1, s1 - .1, .42, "hg_dark", 1.7)
        for s in (s0 + .2, s1 - .2):
            post(m, t, s, 3.16, "hg_brick" if i == 0 else "concrete_light", .50 if i == 0 else .24, .50 if i == 0 else .24)
        if i in (0, 2, 4):
            for s in (-227.6, -219.8):
                tl.bell(m, t + 3.2, s, at(p, s) - .05, 3.62)
    for s in (s0 + .02, s1 - .02):
        m.box(-248.4, -217.0, s - .08, s + .08, F0, 2.9, "hg_brick")
    m.flat([(-248.88, -223.67), (-239.5, -223.67), (-239.5, -223.47), (-248.88, -223.47)], tl.PISO + .004, "hg_line")
    tl.extinguisher(S(s1 - .10), -243.0)
    tl.extinguisher(N(s0 + .10), 226.0)
    # west mouth: white block wall with a small window, then the sliding gate of five panels
    f = A(WEST)
    w = (-231.75, -231.10, 1.35, 1.95)
    pc.wall(f, s0 + .1, -230.35, F0, 2.72, "hg_block", [w], thickness=.16)
    pc.window(f, w, 1, (), depth=.06, sill=None)
    gate(f, -230.25, s1 - .35, 2.62, 5, "hg_galv")
    f.box(-224.6, -224.1, .02, .045, 2.05, 2.35, "white")
    porton_azul(m, -249.35, -233.2, -230.7)
    porton_azul(m, -249.30, -217.0, -214.75)


def pasillo(m):
    """Narrow flat-roofed building between the striped hangar and the vault: light portico with a barred opening to the lane, dark door to the west."""
    s0, s1, t0, t1 = -214.4, -211.2, -248.1, -216.9
    lane, west, north, south = (pc.facade(m, (t0, s1), (t0, s0)), pc.facade(m, (t1, s0), (t1, s1)), pc.facade(m, (t0, s0), (t1, s0)), pc.facade(m, (t1, s1), (t0, s1)))
    hole, door = (.55, 2.65, .10, 2.55), (.95, 2.25, F0, 2.25)
    pc.wall(lane, 0, lane.length, F0, 3.16, "hg_wall_cream", [hole], inside="plaster_grey")
    pc.wall(west, 0, west.length, F0, 3.16, "hg_brick", [door], inside="plaster_grey")
    for f in (north, south):
        pc.wall(f, 0, f.length, F0, 3.16, "hg_brick", inside="plaster_grey")
    m.box(t0 + .23, t1 - .23, s0 + .23, s1 - .23, F0, tl.PISO, "concrete_old", "hg_floor")
    m.box(t0 + .03, t1 + .30, s0 - .06, s1 + .06, 3.15, 3.32, "concrete_light", "hg_flat")      # it ends behind the board: its edge once cut the mark in two
    lane.box(-.10, lane.length + .10, -.22, .12, 2.62, 3.62, "hg_wall")          # portico: its upper part is the white board
    for a in (-.10, lane.length - .22):
        lane.box(a, a + .32, .0, .12, F0, 2.63, "hg_wall")
    k = 13
    for i in range(k):
        a = hole[0] + .08 + (hole[1] - hole[0] - .16) * i / (k - 1)
        lane.tube((a, -.10, .06), (a, -.10, 2.55), .012, "hg_tube", 4, caps=False)
    for z in (.18, 1.30, 2.45):
        lane.box(hole[0], hole[1], -.12, -.08, z, z + .04, "hg_tube")
    pc.door(west, door[0], door[1], 2.25, 1, "metal_dark")
    dish(lane, .35, -.6, 3.31, .42, -.5)
    lane.art(c.logo("aca"), 2.20, lane.length / 2 + .02, 3.13, .128)              # mark of ACA on the board (video of 14 September 2023)


def boveda(m):
    """Vaulted hangar: white lattice arches at both ends, light blue sheets to the lane and pale ones to the Golf apron. The barred gate of the lane is shown folded along the side walls."""
    A, L, N, S = c.frames(m)
    s0, s1, t0, t1 = -211.0, -193.2, -248.5, -216.5
    mid, half = (s0 + s1) / 2, (s1 - s0) / 2
    p = [(s0 + (s1 - s0) * i / 14, 3.92 + 2.38 * (1 - ((s0 + (s1 - s0) * i / 14 - mid) / half) ** 2)) for i in range(15)]
    slab(m, -248.9, -216.7, s0, s1, "hg_floor", tl.PISO)
    roof(m, t0, t1, p, "hg_vault_blue", bands=[(-233.0, "hg_vault_pale")], edge="hg_tube", under="hg_under_light", ribs=1.3)
    for i in range(7):
        t = t0 + .15 + (t1 - t0 - .30) * i / 6
        end = i in (0, 6)
        x = [s for s, _ in p] if not end else nodes(p, .62)
        hi = [(t, s, at(p, s) - .11) for s in x]
        q = [mid + (s - mid) * .955 for s in x]
        lo = [(t, a, at(p, s) - .11 - (.50 if end else .34)) for a, s in zip(q, x)]
        lattice(m, lo, hi, .07 if end else .05, "hg_tube" if end else "hg_lattice", .022, posts=False)
        for s in (s0 + .10, s1 - .10):
            post(m, t, s, 3.86, "hg_tube", .20, .20)
        if not end:
            m.tube((t, s0 + .2, 3.74), (t, s1 - .2, 3.74), .018, "hg_lattice", 4, caps=False)
            m.tube((t, mid, 3.74), (t, mid, 5.85), .012, "hg_lattice", 4, caps=False)
        if i in (0, 2, 4):
            for s in (mid - 4.2, mid + 4.2):
                tl.bell(m, t + 2.6, s, at(p, s) - .05, 4.10)
    for s in (s0 + .02, s1 - .02):
        m.box(-248.2, -216.9, s - .08, s + .08, F0, 3.05, "hg_block")
    w = (s1 - s0 - .5) / 5
    for s, k, n in ((s0 + .38, 1, 2), (s1 - .38, -1, 3)):
        tl.stack(m, (LANE + .10, s), (1, 0), w, n, .11, 2.35, side=-k, wire=None, bars=.155, mid=(1.25,), low=.12)
    m.flat([(-248.88, -202.01), (-239.5, -202.01), (-239.5, -201.81), (-248.88, -201.81)], tl.PISO + .004, "hg_line")
    tl.extinguisher(S(s1 - .10), -240.5)
    f = A(WEST)
    gate(f, s0 + 1.35, s1 - .30, 2.30, 5, "hg_tube", low=.30, beam=.32, b=.10)
    gate(f, s0 + .25, s0 + 1.25, 2.30, 1, "hg_tube", low=.30, beam=.32, b=.10)


def rojo(m):
    """Dark red gable hangar: lattice portals, four-panel mesh gate and a brick pier to the west; the barred gate of the lane is shown folded along the side walls. One sees through it from the lane
    to the runway (video of January 2025)."""
    A, L, N, S = c.frames(m)
    s0, s1, t0, t1 = -193.1, -174.3, -248.5, -216.8
    p = [(s0 - .02, 3.70), (-191.1, 3.70 + 2.6 * 2.0 / 8.9), (-184.2, 6.30), (s1 + .05, 3.80)]
    slab(m, -248.9, -217.0, s0, s1, "hg_floor", tl.PISO)
    roof(m, t0, t1, p, "hg_wine", bands=[(-218.5, "hg_sheet")], edge="hg_dark")
    q = [(t, s) for t, s in ((-232.3, -193.0), (-218.55, -193.0), (-218.55, -191.15), (-232.3, -191.15))]
    m.hexa([(*x, at(p, x[1]) - .01) for x in q], [(*x, at(p, x[1]) + .03) for x in q], "hg_vault_pale")
    purlins(m, t0 + .05, t1 - .05, p, "hg_dark", 1.7)
    for i in range(7):
        t = -248.2 + 31.1 * i / 6
        rafter(m, t, p, s0 + .1, s1 - .1, .52, "hg_lattice" if i in (0, 6) else "hg_dark", 1.1 if i in (0, 6) else 1.8)
        for s in (s0 + .22, s1 - .22):
            k = "hg_brick_paint" if i == 0 else "hg_lattice"
            post(m, t, s, at(p, s) - .16, k, .42 if i == 0 else .20, .42 if i == 0 else .20)
        if i in (0, 2, 4):
            for s in (-188.3, -179.6):
                tl.bell(m, t + 2.6, s, at(p, s) - .05, 4.02)
    m.box(-248.0, -217.2, s0 + .02, s0 + .16, F0, 2.95, "hg_block")
    m.box(-248.0, -217.2, s1 - .16, s1 - .02, F0, 2.95, "hg_brick")
    gate(A(WEST), -192.6, -176.15, 2.78, 4, "hg_galv", mid=None)
    m.box(-217.0, -216.3, -176.0, -174.45, F0, 2.55, "hg_brick_paint")
    for a, b in ((-175.95, -175.35), (-175.15, -174.55)):
        m.box(-216.95, -216.45, a, b, 2.54, 2.86, "white")
    w = (s1 - s0 - 1.0) / 4
    for s, k in ((s0 + .60, 1), (s1 - .60, -1)):
        tl.stack(m, (LANE + .10, s), (1, 0), w, 2, .11, 2.30, side=-k, wire=None, bars=.155, low=.12)
    m.flat([(-248.88, -183.51), (-239.5, -183.51), (-239.5, -183.31), (-248.88, -183.31)], tl.PISO + .004, "hg_line")
    tl.extinguisher(N(s0 + .16), 240.5)


def gris(m):
    """Light grey gable hangar at the south end: mesh gate to the west, orange posts and a low wall with mesh on the south side; the barred gate of the lane is shown folded along the sides."""
    A, L, N, S = c.frames(m)
    s0, s1, t0, t1 = -174.3, -153.6, -248.85, -217.0
    p = [(s0 + .06, 3.86), (-164.2, 6.70), (s1 + .12, 4.10)]
    slab(m, -248.9, -217.0, s0 + .1, s1, "hg_floor", tl.PISO)
    roof(m, t0, t1, p, "hg_grey", edge="hg_grey")
    t, i = t0 + .55, 0                                                          # dark joints between the clear sheets of both slopes
    while t < t1 - .4:
        for a, b in ([(-171.0, -167.7)] if t > -232.4 else []) + [(-167.7, -164.3), (-164.1, -160.5)]:
            if b < -165 and t < -232.4 and i % 4 == 3:
                continue
            q = [(t, a), (t + .17, a), (t + .17, b), (t, b)]
            m.hexa([(*x, at(p, x[1]) - .01) for x in q], [(*x, at(p, x[1]) + .02) for x in q], "hg_gap", bottom=False)
        t, i = t + .95, i + 1
    purlins(m, t0 + .05, t1 - .05, p, "hg_dark", 1.8)
    for i in range(7):
        t = -248.4 + 31.0 * i / 6
        rafter(m, t, p, s0 + .3, s1 - .1, .52, "hg_lattice" if i in (0, 6) else "hg_dark", 1.15 if i in (0, 6) else 1.8)
        post(m, t, s1 - .22, at(p, s1 - .22) - .16, "hg_brick_paint", .28, .28)
        if i:
            post(m, t, s0 + .34, at(p, s0 + .34) - .16, "hg_lattice", .20, .20)
        if i in (0, 2, 4):
            for s in (-169.2, -159.0):
                tl.bell(m, t + 2.6, s, at(p, s) - .05, 4.25)
    m.box(-248.0, -217.3, s1 - .30, s1 - .14, F0, .95, "hg_brick_paint", "concrete_old")
    f = pc.facade(m, (-248.2, s1 - .22), (-217.3, s1 - .22))
    f.sheet([(0, 0, .95), (f.length, 0, .95), (f.length, 0, 2.60), (0, 0, 2.60)], "chainlink")
    f.tube((0, 0, 2.60), (f.length, 0, 2.60), .03, "hg_galv", 6)
    gate(A(WEST), -172.95, -154.15, 2.78, 4, "hg_galv")
    w = (s1 - s0 - .9) / 4
    for s, k in ((s0 + .58, 1), (s1 - .52, -1)):
        tl.stack(m, (LANE + .10, s), (1, 0), w, 2, .11, 2.30, side=-k, wire=None, bars=.155, low=.12)
    m.flat([(-248.88, -163.90), (-239.5, -163.90), (-239.5, -163.70), (-248.88, -163.70)], tl.PISO + .004, "hg_line")
    tl.extinguisher(N(s0 - .025), 240.5)                                         # on the wall that it shares with the dark red one


# ------------------------------------------------------------------------------------------------ rear row, mouths to the lane (+t)
def tadema(m):
    """TAR Tadema: shed of dark sheets on trusses of blue angles, open to the lane; two closed rooms leave a deep bay between them, brick lattice in the back gable. Its blue gate (eight panels
    with mesh and spikes) is shown folded at both ends (video of 14 September 2023, second 84.4, solved)."""
    A, L, N, S = c.frames(m)
    s0, s1, t0, t1, sr = -262.3, -245.1, -306.7, -288.4, -253.75
    p = [(s0 - .25, 3.76), (sr, 5.08), (s1 + .20, 3.76)]
    slab(m, t0 + .1, t1 + .10, s0 - .05, s1 + .05, "hg_floor_pale", tl.PISO)
    roof(m, t0 - .15, t1 + .05, p, "hg_worn", ribs=.66, edge="hg_tadema", under="hg_under_dark")
    for t, s, a, h in ((-291.2, -258.0, 2.2, .9), (-292.6, -248.4, 4.6, .55), (-289.8, -250.2, 4.0, .6), (-297.0, -250.4, 2.0, .5), (-303.0, -253.0, .5, 1.6)):
        q = [(t - h / 2, s - a / 2), (t + h / 2, s - a / 2), (t + h / 2, s + a / 2), (t - h / 2, s + a / 2)]
        if q[0][1] < sr < q[2][1]:
            q = [(x, min(y, sr - .05)) for x, y in q]
        m.hexa([(*x, at(p, x[1]) - .01) for x in q], [(*x, at(p, x[1]) + .055) for x in q], "hg_patch")
    purlins(m, t0 + .05, t1 - .02, p, "hg_dark", 1.45)
    for i in range(5):
        t = t1 - .02 + (t0 + .30 - t1) * i / 4
        rafter(m, t, p, s0 - .16, s1 + .12, .33, "hg_tadema", .60 if i == 0 else 1.35, w=.055, web=.018, under=.10, posts=False)
        post(m, t, s1 - .06, at(p, s1 - .06) - .14, "hg_tadema", .12, .12)
        if i:
            post(m, t, s0 + .10, at(p, s0 + .10) - .14, "hg_tadema", .10, .10, 2.90)   # short posts on the wall
        if i in (1, 2):
            for s in (-256.4, -251.6):
                tl.bell(m, t + 1.1, s, at(p, s) - .05, 3.62, "hg_tadema", .17, globe=True)
    m.box(-288.60, -287.90, s0 + .02, s0 + .30, F0, 3.0, "hg_turquoise")         # pier at the end of the north wall
    m.box(t0 + .1, -288.58, s0 + .02, s0 + .20, F0, 2.95, "hg_block", "concrete_light")
    f = N(s0 + .20)                                                             # things on that wall: name, line of text, small pictures, benches
    f.text("Tadema", .40, 291.98, 2.33, "ink_tadema", .006, font="/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf", bold=.01)
    f.box(291.15, 292.80, 0, .006, 2.10, 2.135, "ink_tadema")
    tl.papers(f, [(291.65 + .31 * i + .05 * (j % 2), 1.60 - .24 * j, .20 + .03 * ((i + j) % 2), .17) for j in range(2) for i in range(9 - j)], "hg_yellow_wood")
    tl.bench(f, 291.4, 292.9, .10, .42)
    tl.bench(f, 293.2, 294.5, .12, .44, h=.62)
    # closed rooms on both sides of the deep bay
    for a, b, t, s in ((s0 + .19, -257.0, -295.5, -257.0), (-248.9, s1 - .08, -296.0, -248.9)):
        m.box(t0 + .1, t, a, b, F0, 2.95, "hg_block", "concrete_light")
        A(t).box(a, b, 0, .012, F0, .32, "hg_floor_pale")
    f = A(-295.488)
    tl.shelf(f, -260.80, -259.25, 0, .30, (1.80, 2.37), "metal_dark", [(0, -260.7, .22, .20, "red"), (0, -260.3, .30, .13, "steel"), (0, -259.8, .24, .24, "white"), (1, -260.6, .34, .16, "hg_carton"),
                                                                          (1, -259.95, .18, .24, "blue"), (1, -259.65, .26, .15, "metal_grey")], legs=False)
    tl.table(f, -260.9, -258.6, .06, .72, 1.02, "hg_wood_dark", "hg_navy", [(-260.6, .20, .40, .26, .16, "metal_dark"), (-259.7, .16, .26, .30, .22, "hg_carton")], castors=False)
    f.box(-260.92, -258.58, .725, .735, .70, 1.03, "hg_navy")
    f.box(-261.62, -261.36, .0, .11, .92, 1.98, "red")                          # overall on a hook
    f.box(-261.58, -261.40, .03, .13, 1.45, 1.90, "metal_dark")
    f = A(-295.988)
    tl.shelf(f, -246.52, -245.38, 0, .28, (1.83, 2.34), "metal_dark", [(0, -246.4, .20, .18, "blue"), (0, -246.0, .28, .12, "steel"), (1, -246.3, .30, .16, "white"), (1, -245.8, .22, .20, "metal_grey")], legs=False)
    f.box(-245.36, -245.31, 0, .05, tl.PISO, 2.80, "metal_dark")
    tl.extinguisher(f, -247.6)
    # back wall of the bay: dark blue base, window band, plain door; brick lattice under the roof
    b = t0 + .12
    f = A(b + .18)
    w, d = (-256.6, -251.2, 1.20, 2.62), (-249.95, -249.08, F0, 2.42)
    pc.wall(f, -257.0, -248.9, F0, 4.05, "hg_block", [w, d], thickness=.18, inside="hg_block")
    pc.window(f, w, 5, (.62,), frame="hg_tadema", sill=None)
    pc.door(f, d[0], d[1], 2.42, 1, "hg_wall")
    f.box(-257.0, w[1], .0, .03, F0, 1.18, "hg_navy")
    m.box(b, b + .18, s0 + .02, -256.99, 2.90, 3.40, "hg_block")
    m.box(b, b + .18, -248.91, s1 - .08, 2.90, 3.40, "hg_block")
    z, i = 3.45, 0
    while z < 4.80:
        y = [k / 20 for k in range(round(s0 * 20), round(s1 * 20)) if at(p, k / 20) - .20 > z + .08 and (z > 4.06 or not -257.0 < k / 20 < -248.9)]
        for u, v in ([(y[0], y[-1])] if z > 4.06 and y else [(y[0], -257.0), (-248.9, y[-1])] if y and y[0] < -257.3 and y[-1] > -248.6 else []):
            m.box(b + .05, b + .14, u, v, z, z + .085, "hg_celosia")
        z += .17
    for i in range(25):
        y = s0 + .5 + (s1 - s0 - 1.0) * i / 24
        lo = 4.04 if -257.0 < y < -248.9 else 3.39
        if at(p, y) - .20 > lo + .1:
            m.box(b + .07, b + .12, y - .035, y + .035, lo, at(p, y) - .16, "hg_celosia")
    # corner post with mast and dish; gate folded in two stacks
    m.tube((t1 + .03, s1 + .02, F0), (t1 + .03, s1 + .02, 4.05), .035, "hg_tadema", 8)
    dish(pc.Frame(m, (t1 + .03, s1 + .02), (0, 1)), 0, 0, 3.45, .40, .3)
    for s, k in ((-261.75, 1), (-244.98, -1)):
        tl.stack(m, (-285.42, s), (-1, 0), 2.05, 4, .10, 2.17, side=k, wire_on=(0, 3), mat="hg_tadema", inner="hg_tadema", spikes=.21, low=.10, r=.030)
    m.box(-285.45, -285.39, s0 + .3, s1 - .1, -.05, .008, "metal_dark")           # rail of the gate
    # small white-roofed hut behind
    h = [(-317.0, -249.5), (-308.2, -249.5), (-308.2, -245.6), (-317.0, -245.6)]
    for f in pc.facades(m, h):
        pc.wall(f, 0, f.length, F0, 2.45, "hg_block", thickness=.15)
    roof(m, -317.2, -308.0, [(-249.75, 2.42), (-245.4, 2.75)], "hg_white", ribs=.66)
    m.hexa([(-316.9, -249.4, 2.43), (-308.3, -249.4, 2.43), (-308.3, -245.7, 2.43), (-316.9, -245.7, 2.43)],
           [(-316.9, -249.4, 2.42), (-308.3, -249.4, 2.42), (-308.3, -245.7, 2.69), (-316.9, -245.7, 2.69)], "hg_block")
    g = pc.facade(m, (-308.2, -249.5), (-308.2, -245.6))
    g.box(1.4, 2.4, -.01, .05, .05, 2.05, "metal_grey")


def aviacol(m):
    """Flying school hangar: gable between a line of posts (north) and a white block wall with doors (south), lower sheets over the bay behind the posts and over the rooms behind that wall; at the
    back a lower dark red roof on a gable of brick lattice. Inside and front: six frames of the video of 14 September 2023 solved together (research/cameras/aviacol_inside.json); back: Street View
    of August 2023 from the hill road; awning and board: video of 22 December 2026; sheets: satellite, 2026. The gate is shown rolled to both sides."""
    A, L, N, S = c.frames(m)
    s0, sw, s1, sr, t0, t1 = -241.3, -223.4, -220.6, -231.9, -314.5, -294.0      # posts, inner wall, outer wall of the rooms, ridge
    p = [(s0 - .15, 4.45), (sr, 7.05), (sw + .12, 4.62)]
    bay = [(-244.75, 3.25), (s0 + .10, 4.22)]
    rooms = [(sw + .02, 3.90), (s1 + .30, 3.08)]
    ts = (t1 - .35, -300.75, -307.50, t0 + .35)                                  # frames
    slab(m, -321.95, t1 - .1, -244.6, s1, "hg_floor_aviacol", tl.PISO)
    P = tl.PISO + .004
    strip = lambda x0, x1, y0, y1, k, dz=0: m.flat([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], P + dz, k)
    strip(-314.0, -295.0, -224.32, sw - .03, "hg_floor_blue")                    # walkway along the south wall, two lines beside it
    strip(-314.0, -295.0, -224.71, -224.61, "hg_line")
    strip(-314.0, -295.0, -224.42, -224.32, "hg_line")
    strip(-295.0, -294.8, s0 + .18, sw - .03, "hg_line")                         # across the mouth, and the line of the aircraft
    strip(-313.6, -295.0, -232.05, -231.85, "hg_line")
    strip(-297.75, -297.25, -223.93, -223.85, "hg_line", .003)                   # arrow into the hangar and dashes on the walkway
    m.face([(-297.95, -223.89, P + .003), (-297.72, -224.04, P + .003), (-297.72, -223.74, P + .003)], "hg_line")
    for x in (-299.95, -302.15, -304.4):
        strip(x - .28, x, -223.93, -223.85, "hg_line", .003)
    for x, y in ((-311.6, -238.6), (-311.6, -235.6)):                           # yellow squares around the engines on stands
        for a0, a1, b0, b1 in ((-1, 1, -1, -.92), (-1, 1, .92, 1), (-1, -.92, -.92, .92), (.92, 1, -.92, .92)):
            strip(x + a0, x + a1, y + b0, y + b1, "hg_line")

    def sheets(wide, a, b):                                                      # pale sheets with a dark one every .55 m; wide = brown bands
        out, t = [], a
        while t < b:
            brown = any(x0 <= t + .1 < x1 for x0, x1 in wide)
            out += [(t, "hg_worn")] if brown else [(t, "hg_patch"), (t + .34, "hg_dun")]
            t += .55
        return out
    roof(m, t0, t1, p, "hg_patch", bands={0: sheets([(-301.0, -299.5), (-295.9, -295.2)], t0, t1), 1: sheets([(-306.7, -305.2)], t0, t1)}, under="hg_under_mid", ribs=.55)
    roof(m, t0 + .1, t1 - .5, bay, "hg_dun", bands=[(-311.0, "hg_worn"), (-309.7, "hg_patch"), (-307.6, "hg_worn"), (-306.3, "hg_patch"), (-305.0, "hg_worn"), (-300.2, "hg_fcv")], under="hg_under", ribs=.82)
    roof(m, t0 + .1, t1 - .57, rooms, "hg_worn", bands=[(-308.7, "hg_patch"), (-307.5, "hg_worn"), (-306.5, "hg_patch"), (-305.8, "hg_worn"), (-304.7, "hg_patch"), (-303.5, "hg_worn"), (-300.9, "hg_patch"), (-300.2, "hg_worn")],
         under="hg_under", ribs=.82)
    purlins(m, t0 + .05, t1 - .05, p, "hg_oxide", 1.15, .05, .08)
    purlins(m, t0 + .15, t1 - .55, bay, "hg_oxide", .95, .05, .08)
    for i, t in enumerate(ts):
        rafter(m, t, p, s0 + .02, sw - .02, .40, "hg_oxide", .62 if i in (0, 3) else .95, web=.020)
        post(m, t, s0, 4.28, "hg_wall", .34, .34)
        post(m, t, s0, .42, "hg_base_blue", .37, .37)
        if 0 < i < 3:
            m.box(t - .26, t + .26, s0 - .20, s0 + .20, 3.16, 3.24, "hg_wall")   # corbel that carries the lower sheets
            tl.exit_plate(N(s0 + .17), -t, 2.20, .26, .13)
            N(s0 + .17).box(-t + .135, -t + .16, 0, .025, 1.25, 3.15, "metal_grey")
        c.bar(m, (t, -244.55, at(bay, -244.55) - .19), (t, s0 - .10, at(bay, s0 - .10) - .19), .07, .12, "hg_oxide")
    c.bar(m, (ts[0], sr, 6.32), (ts[0], sr, 6.90), .08, .08, "hg_oxide")
    m.box(t0 + .2, t1 - .18, s0 - .14, s0 + .14, 4.00, 4.36, "hg_wall")           # beam over the columns
    for i, (t, s) in enumerate([(ts[0], sr)] + [(t, s) for t in (-297.5, -304.1, -310.8) for s in (-236.6, -227.7)]):
        tl.bell(m, t, s, 6.50 if not i else at(p, s) - .05, 5.62 if not i else 4.55 + .12 * (i % 3), "white", .20, globe=True)
    # north side: outer wall, front wall of the bay with a sloped top, office under the line of columns
    f = pc.facade(m, (t0 + .2, -244.6), (t1 - .4, -244.6))
    pc.wall(f, 0, f.length, F0, 3.10, "hg_wall", thickness=.18, inside="hg_block")
    f.box(0, f.length, .0, .03, F0, .50, "hg_base_blue")
    slope = lambda a, b, u, v, mat: m.hexa([(x, y, F0) for x, y in ((a, u), (b, u), (b, v), (a, v))], [(x, y, at(bay, y) - .05) for x, y in ((a, u), (b, u), (b, v), (a, v))], mat)
    slope(t1 - .58, t1 - .40, -244.58, s0 - .15, "hg_block")
    f = A(t1 - .40)
    f.box(-244.6, s0 - .17, .0, .03, F0, .50, "hg_base_blue")
    g = pc.facade(m, (t1 - .52, s0 + .10), (t1 - 5.0, s0 + .10))                  # a = -294.52 - t
    X = lambda t: -t - 294.52
    w, v, d = (X(-294.95), X(-296.74), .78, 1.80), (X(-294.95), X(-296.74), 1.83, 2.13), (X(-297.26), X(-298.17), F0, 2.17)
    pc.wall(g, 0, g.length, F0, 3.84, "hg_block", [w, v, d], thickness=.18, inside="hg_wall")
    m.box(t1 - 5.0, t1 - 4.82, -244.42, s0 - .07, F0, 3.30, "hg_block")
    m.box(t1 - 4.99, t1 - .58, -244.45, s0 - .06, 3.02, 3.10, "ceiling", "concrete_light")
    pc.window(g, w, 3, (), depth=.10, frame="metal_white", sill=None)
    pc.louvre(g, v, "metal_white")
    for i in range(1, 9):
        a = w[0] + (w[1] - w[0]) * i / 9
        g.tube((a, .02, w[2] - .03), (a, .02, w[3] + .03), .009, "hg_tube", 4)
    for z in (1.12, 1.46):
        g.tube((w[0] - .02, .02, z), (w[1] + .02, .02, z), .009, "hg_tube", 4)
    for a0, a1, z0, z1 in ((d[0] - .05, d[0], tl.PISO, 2.23), (d[1], d[1] + .05, tl.PISO, 2.23), (d[0] - .05, d[1] + .05, 2.18, 2.23)):
        g.box(a0, a1, -.12, .02, z0, z1, "metal_grey")
    x = [0, d[0] - .05, d[1] + .05, g.length]
    for a0, a1 in zip(x[::2], x[1::2]):
        g.box(a0, a1, .0, .03, F0, .45, "hg_base_blue")
    q = (X(-294.95), X(-296.49))                                                # board: Piper above, Cessna below, thin coloured lines on its edges
    g.box(q[0], q[1], .0, .035, 2.07, 3.82, "hg_board_white")
    g.box(q[0], q[1], .034, .037, 2.965, 2.971, "light_grey")
    g.art(c.logo("piper"), 1.13, q[0] + .69, 3.42, .038)
    g.art(c.logo("cessna"), .80, q[0] + .65, 2.52, .038)
    for a, z0, z1, k in ((q[0] + .02, 3.00, 3.80, "ink_red"), (q[1] - .07, 2.99, 3.80, "ink_blue"), (q[1] - .08, 2.10, 2.93, "ink_red")):
        g.panel(a, a + .012, z0, z1, .040, k)
        g.panel(a - .025, a + .037, z0 + .03, z0 + .042, .041, k)
    tl.exit_plate(g, X(-298.50), 2.11, .32, .14)
    tl.papers(g, [(X(-298.49), 1.87, .33, .16)], "ink_green")
    h = N(-244.42)                                                              # inside the office: shelves with binders in front of the open door
    tl.shelf(h, 296.95, 298.70, 0, .34, (.45, .90, 1.35, 1.80), "metal_grey",
             [(i, 297.02 + .115 * j, .085, .29, ("black", "white", "metal_dark", "ink_blue", "light_grey", "black", "red")[(i * 5 + j * 3) % 7]) for i in range(4) for j in range(14) if (i * 7 + j) % 6])
    # bay behind the columns: mesh partitions in blue frames, names on the wall, furniture
    f = N(s0)
    for a0, a1 in ((301.33, 302.36), (302.45, 303.47), (303.71, 305.66), (305.75, 307.20)):
        tl.leaf(f, a0, a1, 1.90, 1 if a1 - a0 < 1.2 else 2, "hg_door_blue", low=.10, r=.022, wheels=False)
        for a in (a0, a1):
            f.tube((a, 0, F0), (a, 0, .12), .022, "hg_door_blue", 6)
    f.sheet([(303.75, -.03, .12), (304.66, -.03, .12), (304.66, -.03, 1.88), (303.75, -.03, 1.88)], "hg_sheet_green")
    tl.letters(h, "AVIACOL", .135, 1.02, 304.55, 2.24, "ink_black", .006)
    tl.letters(h, "Escuela de Aviación Civil Colombiana", .050, 1.10, 304.55, 2.10, "ink_black", .006, 0)
    tl.letters(h, "TLA", .36, 1.02, 306.15, 2.155, "ink_black", .006, 0)
    tl.papers(h, [(307.55, 2.12, .30, .22)], "metal_dark")
    tl.chair(h, 304.5, .75, 200)
    tl.bucket(h, 303.95, .40, "blue")
    tl.tyre(h, 305.70, .42)
    tl.tyre(h, 305.72, .44, tl.PISO + .17)
    tl.shelf(h, 306.60, 307.45, 0, .40, (.50, .95, 1.40), "metal_dark", [(0, 306.66, .30, .22, "hg_carton"), (0, 307.02, .34, .16, "metal_grey"), (1, 306.68, .36, .14, "metal_dark"), (1, 307.10, .26, .24, "red"),
                                                                              (2, 306.66, .30, .15, "metal_dark"), (2, 307.00, .24, .20, "light_grey"), (2, 307.28, .12, .26, "metal_dark")])
    tl.cabinet(h, 308.30, 309.20, .02, .52, 1.95)
    tl.crate(h, 309.75, 311.05, .10, 1.00, tl.PISO + .10, .92, "hg_wood")
    for a in (309.80, 310.35, 310.90):
        h.box(a, a + .10, .10, 1.00, tl.PISO, tl.PISO + .11, "hg_wood")
    tl.crate(h, 311.40, 312.00, .10, .60, tl.PISO, .46)
    tl.crate(h, 311.46, 311.94, .14, .56, .46, .82)
    tl.shelf(h, 299.25, 300.35, 0, .42, (.45, .95, 1.45, 1.95), "hg_door_blue", [(i, 299.30 + .26 * j, .20, .14 + .05 * ((i + j) % 3), ("hg_carton", "blue", "metal_grey", "red", "white")[(2 * i + j) % 5]) for i in range(4) for j in range(4)])
    tl.toolbox(h, 301.45, .10)
    tl.drum(h, 302.80, .50, "hg_yellow")
    # floor of the hall behind the wings: engines on stands, table with castors against the posts, trolley
    e = pc.Frame(m, (0, 0), (1, 0))                                              # a = t, b = -s
    tl.engine(e, -311.6, 238.6)
    tl.turbine(e, -311.6, 235.6)
    f = N(s0 + .20)
    tl.table(f, 308.05, 310.65, .22, 1.40, .95, load=[(308.3, .45, .50, .40, .30, "metal_dark"), (309.0, .50, .16, .16, .27, "ink_blue"), (309.35, .35, .55, .45, .05, "metal_grey"), (310.1, .55, .30, .35, .20, "hg_carton")])
    f.box(308.07, 310.63, .24, 1.38, .31, .36, "hg_plastic")
    tl.crate(f, 308.3, 309.0, .40, .95, .35, .62)
    f.box(309.25, 310.2, .42, 1.10, .35, .55, "steel")
    tl.cart(f, 311.9, .12, load=[(.10, .08, .24, .20, .16, 2, "hg_carton"), (.42, .10, .28, .18, .10, 1, "metal_dark"), (.12, .10, .40, .22, .12, 0, "blue")])
    tl.hand_truck(f, 313.1, .05)
    # south wall: white block with a blue base; hatch of the counter, doors, seal of the school; over it a slot, then the beam that carries the roof
    f = pc.facade(m, (t0 + .2, sw), (t1 - .4, sw))                              # its good side looks into the hangar (-s)
    n, X = f.length, lambda t: t - (t0 + .2)
    d = [(X(-295.60), X(-294.75), F0, 2.20), (X(-298.80), X(-296.35), 1.0, 1.85), (X(-298.80), X(-296.35), 1.90, 2.22), (X(-300.30), X(-299.45), F0, 2.18), (X(-306.90), X(-306.20), F0, 2.18)]
    pc.wall(f, 0, n, F0, 3.67, "hg_block", d, thickness=.20, inside="hg_block")
    for a0, a1, z0, z1 in ((d[0][0] - .05, d[0][0], tl.PISO, 2.25), (d[0][1], d[0][1] + .05, tl.PISO, 2.25), (d[0][0] - .05, d[0][1] + .05, 2.20, 2.25)):
        f.box(a0, a1, -.10, .02, z0, z1, "metal_dark")
    f.at(d[0][0], -.10, 0, 96).box(0, .80, -.02, .02, tl.PISO, 2.18, "metal_dark")                                                       # its leaf stands open into the room
    pc.window(f, d[1], 2, (), depth=.08, frame="metal_white", sill="metal_white")
    pc.louvre(f, d[2], "metal_grey")
    f.box(X(-297.62), X(-296.38), -.05, -.02, 1.03, 1.82, "black")                # sliding plate with the mark of the school
    f.art(c.logo("aviacol_wings"), .92, X(-297.0), 1.53, -.017)
    f.art(c.logo("aviacol_name", {"ink_slate": "ink_white"}), .62, X(-297.0), 1.28, -.017)
    f.panel(X(-297.30), X(-296.70), 1.165, 1.180, -.016, "ink_white")
    f.box(X(-299.36), X(-298.86), .01, .045, 1.0, 1.86, "metal_white")            # shutter folded back
    for i in range(6):
        f.box(X(-299.33), X(-298.89), .044, .052, 1.05 + .135 * i, 1.10 + .135 * i, "light_grey")
    pc.door(f, d[3][0], d[3][1], 2.18, 1, "metal_grey")
    tl.leaf(f, d[3][0] + .03, d[3][1] - .03, 2.14, 1, "metal_white", b=-.02, low=.06, r=.018, wire=None, mid=(1.08,), bars=.12, wheels=False)
    pc.door(f, d[4][0], d[4][1], 2.18, 1, "metal_grey")
    x = [0, *[q for a in sorted((d[0], d[3], d[4])) for q in (a[0] - .05, a[1] + .05)], n]
    for a0, a1 in zip(x[::2], x[1::2]):
        f.box(a0, a1, .0, .03, F0, .45, "hg_base_blue")
    f.box(X(-298.28), X(-296.92), .0, .018, 2.25, 3.61, "hg_board_white")          # round seal on a square plate
    f.art(c.logo("seal"), 1.26, X(-297.60), 2.93, .022)
    f.box(X(-302.68), X(-301.43), .0, .020, 2.54, 3.28, "metal_dark")              # black and yellow squares
    tl.checks(f, X(-302.66), X(-301.45), 2.56, 3.26, 7, 4, .022, "ink_black", "ink_yellow")
    tl.papers(f, [(X(-301.02), 1.86, .32, .24), (X(-301.02), 1.58, .32, .20), (X(-301.52), 1.72, .30, .42)])
    f.box(X(-304.30), X(-302.35), .0, .30, 1.12, 1.15, "white")                    # shelf on one leg, things on it
    f.box(X(-304.28), X(-304.24), .24, .28, tl.PISO, 1.13, "white")
    for a, w_, h_, k in ((-304.1, .30, .22, "metal_dark"), (-303.6, .22, .16, "hg_carton"), (-303.2, .26, .28, "light_grey"), (-302.75, .24, .14, "red")):
        f.box(X(a), X(a) + w_, .05, .25, 1.15, 1.15 + h_, k)
    f.box(X(-305.10), X(-304.80), .0, .16, .42, 1.52, "red")                       # red cover of a hose, orange on top
    f.box(X(-305.10), X(-304.80), .0, .17, 1.52, 1.74, "orange")
    f.box(X(-300.92), X(-300.68), .0, .10, .92, 1.10, "hg_yellow")
    f.box(X(-299.15), X(-298.85), .06, .30, tl.PISO, .56, "black")                 # loudspeaker
    f.tube((X(-299.0), .30, .24), (X(-299.0), .312, .24), .10, "metal_dark", 12)
    f.box(X(-295.88), X(-295.0), .06, .55, tl.PISO, tl.PISO + .018, "rubber")      # mat in front of the first door
    tl.extinguisher(f, X(-301.50), .12, tl.PISO, "steel")
    tl.extinguisher(f, X(-305.75), .11, .95)
    tl.cabinet(f, X(-310.05), X(-309.15), .02, .46, 1.78)
    tl.toolbox(f, X(-308.75), .05, h=.62)
    f.box(X(-307.95), X(-307.30), .06, .44, tl.PISO, .30, "red")
    f.box(X(-307.92), X(-307.33), .10, .40, .30, .33, "metal_dark")
    a = X(-311.2)                                                               # round yellow tank on a trolley
    f.tube((a, .40, .22), (a, .40, .82), .24, "hg_yellow", 14)
    f.tube((a, .40, .82), (a, .40, .92), .24, "hg_yellow", 14, .10)
    f.tube((a, .40, .92), (a, .40, 1.00), .035, "metal_dark", 8)
    f.box(a - .26, a + .26, .14, .66, .13, .22, "metal_dark")
    for u, y in ((-.2, .20), (.2, .20), (-.2, .60), (.2, .60)):
        tl.wheel(f, a + u, y, .05)
    for t in (*ts[1:], t1 - .52):                                                # stubs over the wall, conduits down to the switches
        m.box(max(t - .15, t0 + .2), min(t + .15, t1 - .40), sw + .01, sw + .19, 3.66, 3.99, "hg_wall")
    for t in (-296.15, -300.62, -305.95):
        f.box(X(t) - .012, X(t) + .012, .0, .025, 1.30, 3.66, "metal_grey")
        f.box(X(t) - .05, X(t) + .05, .0, .045, 1.18, 1.32, "hg_wall")
    m.box(t0 + .2, t1 - .2, sw - .04, sw + .24, 3.97, 4.40, "hg_wall")
    m.box(t0 + .2, t1 - .2, sw + .16, sw + .20, 4.39, at(p, sw + .12) - .03, "hg_dark")
    # rooms behind that wall; their front is one with the corner pier and carries the banner of the school
    m.hexa([(x, y, F0) for x, y in ((t0 + .2, s1 - .18), (t1 - .58, s1 - .18), (t1 - .58, s1), (t0 + .2, s1))],
           [(x, y, at(rooms, y) - .05) for x, y in ((t0 + .2, s1 - .18), (t1 - .58, s1 - .18), (t1 - .58, s1), (t0 + .2, s1))], "hg_block")
    gable_wall(m, t0 + .28, sw + .20, s1 - .17, rooms, "hg_block", F0, .16)
    q = [(t1 - .58, sw + .19), (t1 - .40, sw + .19), (t1 - .40, s1), (t1 - .58, s1)]
    m.hexa([(*x, F0) for x in q], [(*x, 3.93 if x[1] < s1 - .1 else 3.02 + .13) for x in q], "hg_block")
    post(m, t1 - .37, sw + .10, 3.99, "hg_wall", .34, .34)
    f = A(t1 - .40)
    f.box(sw - .07, sw + .27, .14, .17, F0, .46, "hg_base_blue")
    f.box(sw + .27, s1, .0, .03, F0, .45, "hg_base_blue")
    for i in range(9):                                                           # broken lower edge of the paint
        a = sw + .30 + .27 * i
        f.box(a, a + .16, .0, .029, .44, .49 + .035 * ((i * 5) % 3), "hg_base_blue")
    u0, u1 = sw + .74, s1 - .06
    f.box(u0, u1, .0, .012, 1.10, 2.62, "hg_board_white")
    f.panel(u0 + .05, u0 + .075, 1.16, 2.52, .016, "ink_flag")                    # pole with a small cross
    f.panel(u0 + .02, u0 + .105, 2.44, 2.465, .017, "ink_flag")
    cols, rows, ww, hh = 6, 6, .125, .135
    wave = lambda x: .045 * math.sin(x * 5.2) - .05 * x
    for i in range(14):
        for j in range(rows):
            x0, z0 = i * ww, 1.62 + j * hh
            k = "ink_flag" if i < cols and (i + j) % 2 == 0 else "ink_flag_pale" if i >= cols and (i + j) % 4 == 0 else "ink_flag_salmon" if i >= cols and (i + j) % 4 == 2 and j > 1 else None
            if k and u0 + .09 + x0 + ww < u1 - .01:
                y = [(x0, z0), (x0 + ww, z0), (x0 + ww, z0 + hh), (x0, z0 + hh)]
                f.face([(u0 + .09 + x, .015, z + wave(x)) for x, z in y], k)
    f.art(c.logo("aviacol_wings"), 1.62, (u0 + u1) / 2 + .03, 1.93, .020)
    f.art(c.logo("aviacol_name"), .98, u1 - .62, 1.34, .016)

    # mast and dish over the corner pier
    m.tube((t1 - .30, sw + .10, 4.38), (t1 - .30, sw + .10, 6.35), .022, "metal_grey", 6)
    dish(pc.Frame(m, (t1 - .30, sw + .10), (0, 1)), 0, 0, 4.36, .42, .35)
    # lower roof behind, one step under the big one: the gap lets the light in
    a0, a1, b0, b1 = -322.6, t0 + .30, -322.0, t0 + .45
    q = [(s0 - .15, 3.47), (-232.0, 6.30), (sw + .12, 3.68)]
    pale = lambda *x: [k for t in x for k in ((t, "hg_dun"), (t + .22, "hg_red"))]
    roof(m, a0, a1, q, "hg_brown_red", under="hg_under_red", ribs=.55, bands={1: [(a0 + .02, "hg_red"), *pale(-319.2, -317.4, -316.2, -315.2)]}, edge="hg_brown_red")
    purlins(m, b0 + .1, a1 - .1, q, "hg_oxide", 1.15, .05, .08)
    for t in (a1 - .12, -318.1):
        for (sa, za), (sb, zb) in zip(q, q[1:]):
            c.bar(m, (t, sa + .15 * (sa < -240), za - .19), (t, sb - .12 * (sb > -225), zb - .19), .08, .20, "hg_oxide")
    for s, k in ((s0, 0), (sw + .10, 1)):
        m.box(b0 + .1, b1, s - .10, s + .10, F0, 3.12, "hg_block")               # side walls, an open slot under the eave
        c.bar(m, (b0 + .1, s, at(q, s) - .14), (b1 + .02, s, at(q, s) - .14), .10, .16, "hg_dark")
    foot, band = 2.70, .40
    x = [s0 - .10, -232.0, sw + .20]
    for sa, sb in zip(x, x[1:]):
        for t0_, t1_, dz, mat in ((b0, b0 + .18, 0, "hg_brick_old"), (b0 + .17, b0 + .20, .004, "hg_wall")):                      # brick outside, plaster inside
            y = [(t0_, sa), (t1_, sa), (t1_, sb), (t0_, sb)]
            m.hexa([(*k, at(q, k[1]) - band + dz) for k in y], [(*k, at(q, k[1]) - .06 - dz) for k in y], mat)
    m.box(b0, b0 + .20, x[0], x[2], F0, foot, "hg_block")
    piers = [(x[0], x[0] + .28), (-235.74, -235.46), (-232.34, -232.06), (-228.48, -228.20), (x[2] - .28, x[2])]
    for a, b in piers:
        m.box(b0 - .03, b0 + .22, a, b, foot - .02, min(at(q, a), at(q, b)) - band + .05, "hg_brick_old")
    for (_, a), (b, _) in zip(piers, piers[1:]):
        z, i = foot + .045, 0
        while z < 5.8:                                                          # courses of the lattice, each as long as the slope lets it: dark outside, cream inside
            y = [k / 20 for k in range(round(a * 20), round(b * 20) + 1) if at(q, k / 20) - band > z + .06]
            if y:
                m.box(b0 + .04, b0 + .095, max(a - .02, y[0]), min(b + .02, y[-1]), z, z + .085, "hg_celosia_old")
                m.box(b0 + .094, b0 + .15, max(a - .02, y[0]), min(b + .02, y[-1]), z, z + .085, "hg_celosia")
            z += .16
        n = round((b - a) / .62)
        for i in range(1, n):                                                   # upright bricks
            y = a + (b - a) * i / n
            m.box(b0 + .06, b0 + .13, y - .035, y + .035, foot - .02, min(at(q, y - .035), at(q, y + .035)) - band + .04, "hg_celosia")
    f = A(b0 + .20)                                                             # at the back: ladder, mesh cage with spikes, posts with warning tape
    tl.ladder(f, -238.9, .02, 3.05)
    tl.leaf(A(-318.35), -227.35, sw - .05, 2.0, 3, "hg_galv", spikes=.24, wheels=False, low=.06)
    tl.leaf(N(-227.35), 318.35, 321.75, 2.0, 3, "hg_galv", spikes=.24, wheels=False, low=.06)
    for k in ((-318.35, -227.35), (-318.35, -225.4), (-320.05, -227.35), (-321.75, -227.35)):
        m.tube((*k, F0), (*k, .10), .032, "hg_galv", 6)
    tl.drum(f, -226.3, .60)
    tl.drum(f, -225.5, .62, "metal_dark")
    tl.shelf(f, -234.9, -233.3, .02, .46, (.50, 1.05, 1.60), "metal_grey", [(i, -234.8 + .37 * j, .28, .16 + .06 * ((i + 2 * j) % 3), ("hg_carton", "metal_dark", "blue", "white")[(i + j) % 4]) for i in range(3) for j in range(4)])
    tl.crate(f, -231.9, -230.9, .05, .85, tl.PISO, .74, "hg_wood")
    tape = [(-314.9, -229.4), (-314.9, -226.2), (-317.6, -228.4)]
    for x, y in tape:
        tl.warning_post(e, x, -y)
    for a, b in zip(tape, tape[1:] + tape[:1]):
        for i in range(12):
            u, w_ = [a[k] + (b[k] - a[k]) * i / 12 for k in (0, 1)], [a[k] + (b[k] - a[k]) * (i + 1) / 12 for k in (0, 1)]
            m.double([(*u, .90), (*w_, .90), (*w_, .97), (*u, .97)], "black" if i % 2 else "yellow")
    # low sheds on both sides of it
    for y0, y1, z0, z1, mat in ((-244.5, s0 - .11, 2.45, 3.06, "hg_brown_red"), (sw + .21, s1 + .05, 3.06, 2.46, "hg_brown")):
        e = [(y0, z0), (y1, z1)]
        roof(m, -322.3, t0 + .19, e, mat, under="hg_under_red", ribs=.82)
        for x0, x1, u, v in ((-321.9, t0 + .19, y0 + .10, y0 + .26) if y0 < -240 else (-321.9, t0 + .19, y1 - .26, y1 - .10), (-321.9, -321.74, y0 + (.25 if y0 < -240 else 0), y1 - (0 if y0 < -240 else .25))):
            k = ((x0, u), (x1, u), (x1, v), (x0, v))
            m.hexa([(*r, F0) for r in k], [(*r, at(e, r[1]) - .04) for r in k], "hg_block")
    slope(t0 + .2, t0 + .38, -244.42, s0 - .15, "hg_block")                      # end of the bay towards the lower roof
    # wall towards Tadema: painted on this side, bare clay blocks on the other
    m.box(-294.45, -286.80, -243.71, -243.62, F0, 3.00, "hg_block_bare")
    m.box(-294.45, -286.80, -243.63, -243.55, F0, 3.00, "hg_wall_worn", "concrete_old")
    m.box(-286.98, -286.66, -244.12, -243.53, F0, 3.05, "hg_wall")
    m.box(-287.00, -286.64, -244.14, -243.51, F0, .50, "hg_base_blue")
    # low canopy with a black top between that wall and the front, on a grey frame with one post; white board on two legs beside the front, gate rolled to both sides
    for x in (-294.30, -292.62, -290.94, -289.28):
        m.box(x - .03, x + .03, -243.60, -239.62, 2.14, 2.22, "hg_galv")
    m.box(-294.42, -289.22, -239.70, -239.62, 2.13, 2.23, "hg_galv")
    m.box(-294.40, -289.20, -243.58, -239.58, 2.215, 2.25, "hg_awning")
    m.tube((-289.28, -240.55, F0), (-289.28, -240.55, 2.16), .035, "hg_galv", 8)
    f = N(-221.05)
    f.box(289.55, 292.60, -.05, .05, 2.08, 3.95, "hg_wall")
    f.box(289.50, 292.65, -.07, .07, 3.93, 4.02, "hg_wall_worn")
    for a in (289.92, 291.08):
        f.box(a, a + .75, -.16, .16, F0, 2.10, "hg_wall")
    for b, k in ((-286.50, 0), (-285.70, 1)):
        for a0 in (-244.10, -224.50):
            tl.leaf(A(b), a0, a0 + 5.80, 1.82, 2, "hg_tube", diag="v", spikes=.28, low=.14)
    for b in (-286.50, -285.70, -284.90):
        m.box(b - .03, b + .03, -244.1, -218.6, -.05, .008, "metal_dark")


def tira(m):
    """Strip building between Aviacol and the checkered hangar: white front with a sloped top, white sheets with four small ventilators and dark fibre-cement sheets."""
    s0, sf, s1, t0, t1, tn = -220.40, -218.30, -210.6, -321.0, -290.0, -293.9   # the front 4 m are narrower
    p = [(s0 - .07, 2.205), (-215.2, 2.80), (s1 + .20, 3.90)]                    # behind the front wall the roof falls to the north (Street View, August 2023)
    front, south = pc.facade(m, (t1, sf), (t1, s1)), pc.facade(m, (t1, s1), (t0, s1))
    d = (.36, 1.20, F0, 2.20)
    pc.wall(front, 0, front.length, F0, 3.02, "hg_wall", [d], thickness=.18)
    pc.door(front, d[0], d[1], 2.20, 1, "metal_grey")
    for a, b, u, v in ((t0, tn, s0, s0 + .18), (tn - .18, tn, s0 + .17, sf), (tn - .01, t1 - .01, sf, sf + .18)):
        q = ((a, u), (b, u), (b, v), (a, v))
        m.hexa([(*x, F0) for x in q], [(*x, at(p, x[1]) - .06) for x in q], "hg_block")
    pc.wall(south, 0, south.length, F0, 3.02, "hg_block", thickness=.18)
    gable_wall(m, t0 + .09, s0 + .16, s1 - .16, p, "hg_block", F0, .18)
    x = [(t1 - .18, sf), (t1, sf), (t1, s1), (t1 - .18, s1)]
    m.hexa([(*q, 3.00) for q in x], [(q[0], q[1], 3.30 if q[1] == sf else 3.97) for q in x], "hg_wall")
    m.hexa([(t0 + .05, s1 - .18, 3.0), (t1 - .19, s1 - .18, 3.0), (t1 - .19, s1, 3.0), (t0 + .05, s1, 3.0)],
           [(t0 + .05, s1 - .18, 3.78), (t1 - .19, s1 - .18, 3.78), (t1 - .19, s1, 3.79), (t0 + .05, s1, 3.79)], "hg_block")
    roof(m, t0 - .15, t1 - .19, [(sf - .20, at(p, sf - .20)), *p[1:]], "hg_white", slopes={1: "hg_canaleta_dark"}, ribs=.82)
    roof(m, t0 - .15, tn + .08, [(p[0][0], p[0][1] - .012), (sf - .17, at(p, sf - .17) - .012)], "hg_white", ribs=.82)
    for t in (-317.6, -310.5, -305.5, -300.0):
        z = at(p, -216.6)
        m.tube((t, -216.6, z - .05), (t, -216.6, z + .30), .16, "metal_grey", 10)
        m.tube((t, -216.6, z + .28), (t, -216.6, z + .50), .24, "aluminium", 12, .20)
        m.tube((t, -216.6, z + .50), (t, -216.6, z + .60), .20, "aluminium", 12, .03)
    tl.steps(c.frames(m)[2](-219.72), 291.94, 0, 1.95, .70, run=.15, deck=.76)                                               # rolling maintenance stairs beside its door (video of 14 September 2023)


def ajedrez(m):
    """Checkered hangar: free-standing pale lattice portal, white tubular gate with mesh, V bars and spikes, dark corrugated vault of a gable over a blue floor. The inner three panels of
    each half of the gate are shown rolled over the outer two; north wall inside after the video of 20 November 2018 (second 262, solved)."""
    A, L, N, S = c.frames(m)
    s0, s1, sr, t0, t1 = -210.3, -177.3, -193.7, -322.3, -291.0
    p = [(s0 - .10, 5.00), (sr, 8.42), (s1 + .10, 5.00)]                         # ridge and portal: camera of the video of 22 December 2026, second 281, solved on 12 points
    slab(m, t0 + .1, -289.0, s0, s1, "hg_floor_blue", tl.PISO)
    roof(m, t0, t1, p, "hg_wine", edge="hg_dark")
    # clear sheets: rows across the slope; between s -202 and -185.5 the sheets are white with dark dots
    rows = 23
    for a, b in ((-202.0, sr - .02), (sr + .02, -185.5)):
        q = [(t0 + .35, a), (t1 - .30, a), (t1 - .30, b), (t0 + .35, b)]
        m.hexa([(*x, at(p, x[1]) - .01) for x in q], [(*x, at(p, x[1]) + .025) for x in q], "hg_sheet", bottom=False)
    for i in range(rows):
        t = t0 + .85 + (t1 - t0 - 1.5) * i / (rows - 1)
        s = s0 + .45
        while s < s1 - .3:
            inner = -202.0 < s < -185.5
            if abs(s - sr) > .45 and abs(s + 202.0) > .35 and abs(s + 185.5) > .35:
                h, k, z = (.25, .34, .042) if inner else (.21, .36, .020)
                m.face([(x, y, at(p, y) + z) for x, y in ((t - h, s - k), (t + h, s - k), (t + h, s + k), (t - h, s + k))], "hg_wine" if inner else "hg_sheet")
            s += 1.02
    purlins(m, t0 + .05, t1 - .05, p, "hg_dark", 1.9)
    # portal in front of the roof: outer chord above the roof line, its columns to the ground
    portal = [(s0 + .2, 5.05), (sr, 8.58), (s1 - .1, 5.05)]
    x = nodes(portal, 1.05)
    hi = [(-289.4, s, at(portal, s)) for s in x]
    lo = [(-289.4, sr + (s - sr) * .955, min(6.82, at(portal, s) - .92)) for s in x]  # flat under the ridge
    lattice(m, lo, hi, .10, "hg_portal", .032)
    for s, k in ((s0 + .2, 1), (s1 - .1, -1)):
        a, b = s, sr + (s - sr) * .955
        for y in (a, b):
            m.box(-289.45, -289.35, y - .05, y + .05, F0, 5.05 if y == a else 4.14, "hg_portal")
        for i in range(6):
            z0, z1 = .1 + .66 * i, .1 + .66 * (i + 1)
            m.tube((-289.4, a if i % 2 else b, z0), (-289.4, b if i % 2 else a, z1), .024, "hg_portal", 4, caps=False)
        m.box(-289.7, -289.1, min(a, b) - .15, max(a, b) + .15, F0, .08, "concrete")
    for s in (-206.0, -198.0, sr, -189.4, -181.4):                              # ties from the portal to the first frame of the roof
        c.bar(m, (-289.4, s, at(portal, s) - .06), (t1 - .25, s, at(p, s) - .22), .05, .05, "hg_portal")
    m.box(-289.37, -289.22, s1 - .13, s1 - .09, 4.46, 4.50, "metal_grey")        # floodlight on the south column
    m.box(-289.23, -289.11, s1 - .27, s1 + .05, 4.36, 4.60, "hg_wall")
    m.box(-289.12, -289.095, s1 - .24, s1 + .02, 4.39, 4.57, "lamp_white")
    for i in range(6):
        t = t1 - .30 - 30.6 * i / 5
        rafter(m, t, p, s0 + .15, s1 - .15, .55, "hg_dark", 1.75, web=.024)
        for s in (s0 + .30, s1 - .30):
            post(m, t, s, at(p, s) - .16, "hg_dark", .26, .26)
    # walls
    m.box(t0 + .15, t1 - .2, s1 - .16, s1 + .02, F0, 3.05, "hg_block")
    m.box(t0 + .15, t1 - .2, s0 - .02, s0 + .14, F0, 4.93, "hg_wall")             # north side closed up to the eave (video of 22 December 2026 and Street View of August 2023)
    w = [(a, a + 1.7, 2.35, 3.05) for a in (-207.5, -204.6, -201.7, -190.5, -187.6, -184.7)]
    f = A(t0 + .32)
    pc.wall(f, s0 + .05, s1 - .05, F0, 4.40, "hg_wall", w, thickness=.18, inside="hg_block")
    for q in w:
        pc.window(f, q, 2, (), sill=None)
    q = [(s0 + .05, 4.38), (sr, 4.38), (s1 - .05, 4.38)]
    gable_wall(m, t0 + .23, s0 + .05, s1 - .05, p, "hg_wall", 4.38, .18)
    f.box(-196.6, -195.6, -.01, .05, .05, 2.10, "metal_grey")
    for i, t in enumerate((-294.6, -300.6, -306.8, -313.0)):
        for j, s in enumerate((-202.0, sr, -185.4)):
            tl.bell(m, t, s, at(p, s) - .03, 5.05 + .22 * ((i + 2 * j) % 3), "aluminium", .23)
    # north wall inside: grey, with its red warning, a box and a door with papers under it
    f = N(s0 + .14)
    f.box(-t1 + .20, -t0 - .33, 0, .012, F0, 4.92, "hg_wall_grey")
    tl.letters(f, "PROHIBIDO FUMAR", .40, 4.80, 294.0, 3.95, "ink_dark_red", .018)
    f.box(293.0, 294.8, .012, .10, 2.95, 3.35, "metal_white")
    f.panel(293.06, 294.74, 3.01, 3.29, .104, "glass_dark")
    for a in (293.6, 294.2):
        f.box(a - .02, a + .02, .10, .112, 3.0, 3.30, "metal_white")
    f.box(293.68, 294.62, .0, .05, tl.PISO, 2.12, "metal_dark")
    f.box(293.74, 294.56, .045, .062, tl.PISO + .03, 2.06, "metal_grey")
    tl.papers(f.at(0, .062), [(294.0, 1.62, .21, .29), (294.3, 1.60, .21, .29), (294.12, 1.25, .28, .20)])
    tl.extinguisher(f.at(0, .012), 297.95)                                     # on the wall sheet, or their plates would lie behind it; beside the post at 297.42
    tl.extinguisher(f.at(0, .012), 308.6)
    m.flat([(-312.0, -193.60), (-289.06, -193.60), (-289.06, -193.40), (-312.0, -193.40)], tl.PISO + .004, "hg_line")
    # gate on castors, two halves of five panels that meet at s -194.9
    f, mid, wn, ws = A(-289.02), -194.9, 2.912, 3.292
    n0, n1 = s0 + .75, s1 - 1.05
    for a0, a1, b, k in ((n0, n0 + 2 * wn, 0, 2), (n1 - 2 * ws, n1, 0, 2), (n0 - .97 * wn, n0 + 2.03 * wn, .17, 3), (-181.80, -181.80 + 3 * ws, .17, 3)):
        tl.leaf(f, a0, a1, 2.05, k, "hg_tube", b=b, diag="v", spikes=.36, r=.042, low=.14)
        f.tube((a0, b, .085), (a1, b, .085), .026, "hg_tube", 6)
    for a, k in ((n0 + 2.03 * wn, -1), (-181.80, 1)):                            # plates at the leaves that meet in the middle
        f.sheet([(a, .215, 2.05), (a, .215, 1.66), (a + k * .42, .215, 2.05)], "hg_tube")
    m.box(-289.06, -288.98, s0 + .2, s1 - .2, -.05, .008, "metal_dark")
    strip = [(-288.72, s0 + .6), (-288.62, s0 + .6), (-288.62, s1 - .8), (-288.72, s1 - .8)]
    m.flat(strip, .010, "hg_line")


def colgadizo(m):
    """Lean-to south of the checkered hangar: white front wall with a sloped top, pale corrugated roof; small rusty roof at its back."""
    s0, s1, t0, t1 = -177.2, -172.7, -321.8, -289.4
    p = [(s0 + .04, 3.10), (s1 + 1.5, 2.12)]
    x = [(t1 - .16, s0 + .02), (t1, s0 + .02), (t1, s1), (t1 - .16, s1)]
    m.hexa([(*q, F0) for q in x], [(*q, at(p, q[1]) + .10) for q in x], "hg_wall")
    q = [(t0, s0 + .05), (t0 + .16, s0 + .05), (t0 + .16, s1 - .17), (t0, s1 - .17)]
    m.hexa([(*y, F0) for y in q], [(*y, at(p, y[1]) - .05) for y in q], "hg_block")
    slab(m, t0 + .17, t1 - .17, s0 + .06, s1 - .17, z=tl.PISO)
    roof(m, t0 - .1, t1 - .17, p, "hg_grey", ribs=.66)
    for t in (-321.0, -315.0, -309.0, -303.0, -297.0, -291.0):                  # open side: posts, beam and rafters
        post(m, t, s1 - .12, at(p, s1 - .12) - .12, "hg_dark", .10, .10)
        c.bar(m, (t, s0 + .06, at(p, s0 + .06) - .11), (t, s1 + 1.40, at(p, s1 + 1.40) - .11), .06, .10, "hg_dark")
    c.bar(m, (t0 + .1, s1 - .12, at(p, s1 - .12) - .16), (t1 - .2, s1 - .12, at(p, s1 - .12) - .16), .08, .12, "hg_dark")
    q = [(-319.8, -172.60), (-313.2, -172.60), (-313.2, -169.4), (-319.8, -169.4)]
    for g in pc.facades(m, q):
        pc.wall(g, 0, g.length, F0, 2.00, "hg_block", thickness=.15)
    roof(m, -320.0, -313.0, [(-171.15, 2.02), (-169.2, 1.95)], "hg_red", ribs=.66)


def frente(b):
    for name, parts in (("Hangares_Norte", (azul, anexo, fcv)), ("Hangares_Medio", (rayado, pasillo, boveda)), ("Hangares_Sur", (rojo, gris))):
        m = Mesh(name, b["name"])
        for q in parts:
            q(m)
        m.done()


def traseros(b):
    for name, parts in (("Hangar_Aviacol", (aviacol,)), ("Hangar_Tira", (tira, colgadizo)), ("Hangar_Ajedrez", (ajedrez,))):
        m = Mesh(name, b["name"])
        for q in parts:
            q(m)
        m.done()


def solo_tadema(b):
    m = Mesh("Hangar_Tadema", b["name"])
    tadema(m)
    m.done()


def build(ap, b):
    {"Hangares_Frente": frente, "Hangares_Traseros": traseros, "Hangar_Tadema": solo_tadema}[b["name"]](b)
