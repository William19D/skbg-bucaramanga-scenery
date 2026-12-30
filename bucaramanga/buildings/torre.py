"""Control tower of SKBG (rebuilt in 2017, in service since 13 March 2018).

Local plan: x = t - CT (towards the runway), y = s - CS (towards the terminal), z over the aprons. Measured on
  Street View, August 2023, camera solved with the mast of the apron (+-0.05 m along the facade): heights of storeys, joints and cab;
  Instagram @aerotunja, 24 July 2022: whole land side and the entrance;  Aerocivil, Facebook, 15 May 2026: north-west side, dotted panels, roof;
  video of 22 December 2026 (V2): base on the apron side, open corner of the terminal side, roof seen from three places.
Assumed: what is behind the glass of the offices, the glass of the ground storey in the open corner beside the stair, the flight layout of the stair, the inner door of the hall, the far side of the roof equipment (+-0.4 m)."""
import math

from aptkit import geom, pieces as pc
from aptkit.mesh import Mesh

from common import F0, bar

CT, CS = -286.5, -74.0                                                          # centre of the octagon
R, H = 4.34, 2.42                                                               # half width of the shaft and half length of its long faces
K = math.tan(math.pi / 8)
Z0, HEAD, WALL = 2.54, 26.0, 30.52                                              # foot of the panels, underside of the closed head, top of the shaft
JOINT = [2.52 + 1.82 * i for i in range(1, 16)]                                 # horizontal joints of the panels
S = {k: 3.07 + 3.34 * (k - 1) for k in range(1, 9)}                             # storeys: top of the teal spandrels
BX, BI, BN, BP = -6.90, -4.60, -1.00, 1.95                                      # stair block: end face, inner end of the zigzag, its two flanks
BACK = -2.75                                                                    # wall behind the open corner
FLOOR, SILL, GLASS, TOP = 30.94, 32.14, 34.34, 35.95                            # balcony, cab sill, head of the glass, top of the parapet


def P(x, y):
    return CT + x, CS + y


def octagon(r, h):
    """Counter-clockwise, first side = the one that looks at the runway."""
    return [P(r, -h), P(r, h), P(h, r), P(-h, r), P(-r, h), P(-r, -h), P(-h, -r), P(h, -r)]


def cab(z, d=0.0):
    """Outline of the glass of the cab at a height, d metres further out."""
    q = [(FLOOR, 3.42, 1.91), (SILL, 3.50, 1.96), (GLASS, 4.07, 2.27)]
    a, b = (q[0], q[1]) if z <= SILL else (q[1], q[2])
    k = (z - a[0]) / (b[0] - a[0])
    return octagon(a[1] + (b[1] - a[1]) * k + d, a[2] + (b[2] - a[2]) * k + d * K)


def band(m, out, inn, z0, z1, mat, top=None):
    """Closed ring between two outlines."""
    pc.ring(m, out, z0, out, z1, mat)
    pc.ring(m, out, z1, inn, z1, top or mat)
    pc.ring(m, inn, z1, inn, z0, mat)
    pc.ring(m, inn, z0, out, z0, mat)


def post(m, a, b, u, w, out, inn, mat):
    """Bar between two points of a facade whose direction is u: w along it, from `inn` behind to `out` in front."""
    n = (u[1], -u[0])
    q = lambda p, i, j: (p[0] + u[0] * i + n[0] * j, p[1] + u[1] * i + n[1] * j, p[2])
    m.hexa(*[[q(p, -w / 2, out), q(p, w / 2, out), q(p, w / 2, -inn), q(p, -w / 2, -inn)] for p in (a, b)], mat)


def joints(f, a0, a1, z0, z1, verticals, free=(), zs=JOINT):
    """Lines between the panels, 3 mm in front of them; free = [(a0, a1, z0, z1)] stays without lines."""
    def pieces(lo, hi, holes):
        for p, q in sorted(holes):
            if q > lo and p < hi:
                if p > lo:
                    yield lo, p
                lo = max(lo, q)
        if hi > lo:
            yield lo, hi
    for z in zs:
        if z0 + .05 < z < z1 - .05:
            for p, q in pieces(a0, a1, [h[:2] for h in free if h[2] < z < h[3]]):
                f.panel(p, q, z - .010, z + .010, .003, "torre_junta")
    for a in verticals:
        for p, q in pieces(z0, z1, [h[2:] for h in free if h[0] < a < h[1]]):
            f.panel(a - .008, a + .008, p, q, .0035, "torre_junta")


def dots(f, a0, a1, z, left, pitch=.20, dash=.115, h=.026):
    """One row of the perforated panels: `left` is where the row starts."""
    n = round((a1 - a0) / pitch)
    for i in range(n):
        a = a0 + (i + .5) * (a1 - a0) / n
        if a - dash / 2 >= left + .02:
            f.panel(a - dash / 2, a + dash / 2, z - h / 2, z + h / 2, .0025, "torre_punto")


# ------------------------------------------------------------------ shaft
def shaft(m):
    o = octagon(R, H)
    face = lambda i, q=None: pc.facade(m, o[i], q or o[(i + 1) % 8])
    T, TS, L, LN, N, NT = face(0), face(1), face(4), face(5), face(6), face(7)
    ES = pc.facade(m, o[2], P(BACK, R))                                         # terminal side: it runs past the corner up to the back wall
    skin, slit = "torre_panel", {}
    slit["ES"], slit["N"] = (3.85, 4.14, 27.15, 29.98), (.70, .99, 27.15, 29.98)
    for f, h in ((ES, slit["ES"]), (N, slit["N"])):
        pc.wall(f, 0, f.length, Z0, WALL, skin, [h], .26)
        pc.window(f, h, 1, (.62,), "glass_black", "torre_marco", .11, .035, None)
    for f in (T, TS, LN, NT):
        f.panel(0, f.length, Z0, WALL, 0, skin)
    joints(T, 0, T.length, Z0, WALL, (.32, 1.70, 3.12, 4.50))
    joints(TS, 0, TS.length, Z0, WALL, (.38, 1.36, 2.36))
    joints(ES, 0, ES.length, Z0, WALL, (.37, 1.80, 3.18, 4.53), [(3.18, 4.53, 27.07, 31)])
    joints(ES, 3.18, 4.53, 27.0, 27.2, (), zs=(27.07,))
    joints(LN, 0, LN.length, Z0, WALL, (1.19, 2.30))
    joints(N, 0, N.length, Z0, WALL, (.31, 1.66, 3.04, 4.47), [(.31, 1.66, 27.07, 31)])
    joints(N, .31, 1.66, 27.0, 27.2, (), zs=(27.07,))
    joints(NT, 0, NT.length, Z0, WALL, (1.42, 2.47))
    # perforated panels: full width at 26.2 m, cut by a line that goes on from the chamfer to the next side
    z = 26.18 - .085
    while z > 3.2:
        if min(abs(z - j) for j in JOINT) > .03:
            if z > 17.9:
                dots(LN, 0, LN.length, z, max(0, (25.9 - z) * .339))
            dots(N, 0, N.length, z, max(0, (17.45 - z) * .338))
            if z > 19.9:
                dots(NT, 0, NT.length, z, max(0, (24.3 - z) * .617))
        z -= .1655
    # closed head on the land side, above both open corners
    pc.wall(L, 0, L.length, HEAD, WALL, skin, [(1.32, 1.60, 28.13, 30.06)], .26)
    pc.louvre(L, (1.32, 1.60, 28.13, 30.06), "torre_rejilla", .05, .07)
    joints(L, 0, L.length, HEAD, WALL, (.375, 1.75, 3.13, 4.51), [(.375, 1.75, 27.6, 30.08), (.47, 3.42, 25, 27.56)])
    joints(L, .375, 1.75, 30.0, 30.2, (), zs=(30.08,))
    SL = pc.facade(m, P(BACK, R - .33), o[4])
    SL.panel(0, SL.length, HEAD, WALL, 0, skin)
    joints(SL, 0, SL.length, HEAD, WALL, ())
    E = pc.facade(m, P(BACK, R), P(BACK, BP))                                   # end of the terminal wall and wall behind the open corner
    E.panel(0, .33, HEAD, WALL, 0, skin)
    joints(E, 0, .33, HEAD, WALL, ())
    E.panel(0, E.length, 3.0, HEAD, 0, skin)
    joints(E, 0, E.length, 3.0, HEAD, (.33, 1.62))
    m.flat([P(BACK, R - .33), P(-R, H), P(-R, BP - .02), P(BACK, BP - .02)], HEAD, "torre_hormigon", up=False)
    # chamfer wall seen from its end, beside the offices
    f = pc.facade(m, P(-R, -2.20), P(-R, -H))
    f.panel(0, H - 2.20, Z0, HEAD, 0, skin)
    joints(f, 0, H - 2.20, Z0, HEAD, ())
    f = pc.facade(m, P(-3.78, -2.20), P(-R, -2.20))
    f.panel(0, R - 3.78, F0, HEAD, 0, skin)


def base(m):
    """Ground storey: painted wall 5 cm behind the panels."""
    o, q = octagon(R, H), octagon(R - .05, H - .05 * K)
    w = "torre_zocalo"
    T = pc.facade(m, q[0], q[1])
    win, door = (1.15, 2.75, .70, 2.46), (3.15, 4.52, F0, 2.70)
    pc.wall(T, 0, T.length, F0, Z0, w, [win, door], .24)
    pc.window(T, win, 1, (.80,), "torre_vidrio", "torre_marco", .08, .06, "white")
    T.panel(win[0] - .03, win[1] + .03, win[2] - .03, win[3] + .03, -.25, "fabric")
    # door recess: 0.95 m deep, white step, metal door at its back
    a0, a1, d = door[0], door[1], -.95
    w = "torre_base"                                                            # only the face of the window is white: the rest of the storey is blue-grey (V2, 289-292 s)
    T.face([(a0, -.24, F0), (a0, d, F0), (a0, d, Z0), (a0, -.24, Z0)], w)
    T.face([(a1, d, F0), (a1, -.24, F0), (a1, -.24, Z0), (a1, d, Z0)], w)
    T.face([(a0, d, Z0), (a1, d, Z0), (a1, 0, Z0), (a0, 0, Z0)], "soffit")
    g = T.at(0, d)
    pc.wall(g, a0, a1, F0, Z0, w, [(a0 + .22, a1 - .22, 0, 2.15)], .12)
    pc.door(g, a0 + .22, a1 - .22, 2.15, 1, "metal_grey", "torre_marco", None, .06)
    T.box(a0 + .01, a1 - .01, d + .01, .34, F0, .13, "white", "concrete_light")
    dish(m, (*T.p(4.50, .30)[:2], 2.18), .34, (.90, .30), "white", (*T.p(4.56, -.02)[:2], 2.18))
    for i, end in ((1, q[2]), (2, P(BACK, R - .05)), (5, None), (6, None), (7, None)):
        f = pc.facade(m, q[i], end or q[(i + 1) % 8])
        f.panel(0, f.length, F0, Z0, 0, w)
        if i == 1:
            f.box(-.1, f.length + .02, -.03, .42, F0, .09, "concrete_light")    # pale strip at the foot of the wall, from the step to the corner
    for i in (0, 1, 2, 5, 6, 7):                                                # lower edge of the panels
        a, b, c, e = o[i], o[(i + 1) % 8], q[(i + 1) % 8], q[i]
        if i == 2:
            b, c = P(BACK, R), P(BACK, R - .05)
        m.face([(*p, Z0) for p in (a, e, c, b)], "torre_junta")
    f = pc.facade(m, P(BACK, R - .05), P(BACK, R - .33))                        # end of the terminal wall
    f.panel(0, f.length, F0, 3.0, 0, w)
    f = pc.facade(m, P(BACK, R - .33), P(BACK + .17, R - .33))
    f.panel(0, f.length, F0, 3.0, 0, w)
    for a, b in ((P(-R, -2.20), P(-R, -H + .02)), (P(-R, -H + .02), q[5])):     # end of the chamfer wall beside the offices, closed up to the painted wall
        f = pc.facade(m, a, b)
        f.panel(0, f.length, F0, Z0, 0, w)
    # two condensers in front of the face beside the entrance, on their slab: place from five frames of V2 (22 Dec 2026, 289.2-292.2 s) with solved cameras
    f = pc.Frame(m, P(0, R), (-1, 0))
    f.box(-1.75, 1.65, .55, 1.75, F0, .10, "concrete")
    for a in (-1.60, 0.0):
        condenser(f, a, .75, .10)


def condenser(f, a, b, z, w=1.45, d=.78, h=1.55):
    """Cooling unit: plain pale sheets with two seams towards the runway, dark coils at the ends and towards the wall."""
    f.box(a, a + w, b, b + d, z + .06, z + h, "light_grey")
    for k in (.10, w - .22):
        f.box(a + k, a + k + .12, b + .02, b + d - .02, z - .02, z + .07, "metal_dark")
    for x in (a + w * .36, a + w * .70):
        f.box(x - .012, x + .012, b + d - .01, b + d + .004, z + .10, z + h - .08, "strip_grey")
    f.box(a + .06, a + w - .06, b - .012, b + .01, z + .20, z + h - .12, "grille")
    for e, k in ((a, -1), (a + w, 1)):
        f.box(min(e, e + k * .012), max(e, e + k * .012), b + .10, b + d - .10, z + .25, z + h - .18, "grille")
    for i in range(2):
        x = a + w * (i + .5) / 2
        f.tube((x, b + d / 2, z + h - .01), (x, b + d / 2, z + h + .07), .29, "light_grey", 18)
        f.tube((x, b + d / 2, z + h + .065), (x, b + d / 2, z + h + .078), .26, "void", 18)


def dish(m, c, r, d, mat, foot):
    """Parabolic antenna: centre, radius, plan direction it looks at, point of the wall or mast that holds it."""
    k = math.hypot(*d)
    n = (d[0] / k, d[1] / k)
    q = lambda a, w=0.0: (c[0] + n[0] * a - n[1] * w, c[1] + n[1] * a + n[0] * w, c[2])
    m.tube(q(-.02), q(.07), r * .55, mat, 20, r, caps=True)
    m.tube(q(.071), q(.0715), r * .96, "torre_antena", 20)
    m.tube(q(-.10), q(0), r * .22, "metal_grey", 10)
    m.tube(foot, q(-.06), .028, "metal_grey", 6)
    m.tube(q(.06), q(.34), .010, "metal_grey", 5)
    m.tube(q(.32), q(.40), .035, "metal_dark", 8)


# ------------------------------------------------------------------ stair block on the land side
def zigzag(n):
    """Heights of the n-th dotted band (1 = highest): top and foot at the outer end, top and foot at the inner end."""
    s = S[9 - n]
    top, inner = (s - .84, s - 1.70) if n % 2 else (s - 1.06, s - .26)
    return top, top - 1.64, inner, inner - 1.64


def block(m, g):
    """m: walls and frames; g: glass."""
    end, col = pc.facade(m, P(BX, BP), P(BX, BN)), .36
    wide = end.length                                                           # 2.95
    roof = 27.44
    flanks = ((pc.facade(m, P(BI, BP), P(BX, BP)), True), (pc.facade(m, P(BX, BN), P(BI, BN)), False))
    run = BI - BX                                                               # 2.30: length of the zigzag
    white, grey = "torre_marco", "torre_hormigon"
    # corner posts with grooves at every spandrel, dark plinth; inner posts
    for y0, y1 in ((BP - col, BP), (BN, BN + col)):
        m.box(*[CT + v for v in (BX, BX + .40)], CS + y0, CS + y1, F0, roof, grey)
        m.box(*[CT + v for v in (BX - .012, BX + .412)], CS + y0 - .012, CS + y1 + .012, F0, .25, "concrete_dark")
        for k in range(1, 9):
            for z in (S[k] + .02, S[k] - .40):
                m.box(*[CT + v for v in (BX - .004, BX + .404)], CS + y0 - .004, CS + y1 + .004, z - .016, z + .016, "torre_junta")
    for y0, y1 in ((BP - .16, BP), (BN, BN + .16)):
        m.box(CT + BI, CT - R + .02, CS + y0, CS + y1, F0, roof, grey)
    # glazed walls: end face, two flanks and the part inside the open corner
    ge = pc.facade(g, P(BX, BP), P(BX, BN))
    gf = (pc.facade(g, P(BI, BP), P(BX, BP)), pc.facade(g, P(BX, BN), P(BI, BN)))
    walls = [(end, ge, col, wide - col, 2.69), (flanks[0][0], gf[0], 0, run - .40, .32), (flanks[1][0], gf[1], .40, run, .32)]
    for f, fg, a0, a1, low in walls:
        for z0, z1 in [(low, S[1])] + [(S[k], S[k + 1]) for k in range(1, 8)] + [(S[8], roof)]:
            fg.panel(a0, a1, z0, z1, -.10, "torre_vidrio")
        for a in (a0 + .03, (a0 + a1) / 2, a1 - .03):
            f.box(a - .03, a + .03, -.14, -.045, low, roof, white)
        for k in range(1, 9):
            if S[k] - .4 > low - .1:
                f.box(a0, a1, -.115, -.075, S[k] - .36, S[k], "torre_antepecho")
            for z in (S[k] + .02, S[k] - .385):
                f.box(a0, a1, -.145, -.04, z - .025, z + .025, white)
        f.box(a0, a1, -.115, -.075, 27.12, roof - .04, "torre_antepecho")
        for z in (27.10, roof - .03):
            f.box(a0, a1, -.145, -.04, z - .025, z + .025, white)
        if low < 1:
            f.box(a0, a1, -.16, -.02, F0, low + .03, grey)
    inner = pc.facade(m, P(BACK, BP), P(BI, BP)), pc.facade(g, P(BACK, BP), P(BI, BP))
    length = inner[0].length
    for k in range(1, 9):
        z0, z1 = S[k], min(S[k] + 3.34, HEAD)
        if z1 > z0:
            inner[1].panel(0, length, z0, z1, -.10, "torre_vidrio_osc")
            for z in (z0 + .03, z1 - .55):
                inner[0].box(0, length, -.13, -.07, z - .025, z + .025, "rail_grey")
    for a in (.03, length * .5):
        inner[0].box(a - .025, a + .025, -.13, -.07, S[1], HEAD, "rail_grey")
    # its ground storey, hidden by the trees in every photo: closed with the same glass (assumed)
    e = -BI + BACK - .28
    inner[0].box(0, e, -.16, -.02, F0, .27, "torre_zocalo")
    inner[1].panel(0, e, .25, S[1] + .01, -.10, "torre_vidrio_osc")
    for a in (.035, e / 2, e - .03):
        inner[0].box(a - .035, a + .035, -.14, -.06, .25, S[1] + .01, white)
    for z in (.29, 2.12):
        inner[0].box(0, e, -.135, -.065, z - .03, z + .03, white)
    # bands of perforated sheet that wrap the block
    for n in range(1, 8):
        ot, ob, it, ib = zigzag(n)
        end.box(-.05, wide + .05, -.03, .05, ob, ot, "torre_panel")
        end.panel(wide / 2 - .008, wide / 2 + .008, ob, ot, .053, "torre_junta")
        rows = 10
        for i in range(rows):
            z = ot - .085 - i * (1.64 - .17) / (rows - 1)
            for j in range(18):
                a = -.03 + (j + .5) * (wide + .06) / 18
                end.panel(a - .055, a + .055, z - .012, z + .012, .0525, "torre_punto")
        for f, terminal in flanks:
            at = (lambda u: run - u) if terminal else (lambda u: u)             # u: distance from the outer end
            zt = lambda u: ot + (it - ot) * u / run
            lo = [(at(u), b, zt(u) - 1.64) for u, b in ((.03, .05), (run, .05), (run, -.03), (.03, -.03))]
            hi = [(a, b, z + 1.64) for a, b, z in lo]
            lo, hi = (lo, hi) if terminal is False else (lo[::-1], hi[::-1])
            m.hexa([f.p(*q) for q in lo], [f.p(*q) for q in hi], "torre_panel")
            for i in range(rows):
                dz = .085 + i * (1.64 - .17) / (rows - 1)
                for j in range(12):
                    u0, u1 = [.06 + (j + k) * (run - .10) / 12 for k in (.22, .78)]
                    q = [(at(u0), .0525, zt(u0) - dz - .012), (at(u1), .0525, zt(u1) - dz - .012), (at(u1), .0525, zt(u1) - dz + .012), (at(u0), .0525, zt(u0) - dz + .012)]
                    f.face(q if terminal is False else [q[1], q[0], q[3], q[2]], "torre_punto")
    # roof: thin dark slab that enters the head
    m.box(CT + BX - .04, CT - R + .03, CS + BN - .04, CS + BP + .04, roof, roof + .09, "dark_grey", "roof_membrane")
    # entrance: two glazed leaves below the first spandrel
    a0, a1, hd = col, wide - col, 2.66
    for a, b in ((a0, a0 + .07), (a1 - .07, a1)):
        end.box(a, b, -.16, -.03, F0, hd + .03, white)
    end.box(a0 + .07, a1 - .07, -.17, -.02, -.05, .055, "steel")
    mid = (a0 + a1) / 2
    for x0, x1, k in ((a0 + .076, mid - .004, -1), (mid + .004, a1 - .076, 1)):
        ge.panel(x0, x1, .06, hd - .01, -.10, "torre_vidrio")
        for x in (x0, x1 - .065):
            end.box(x, x + .065, -.125, -.075, .055, hd - .01, white)
        for z, h in ((.055, .11), (hd - .09, .08)):
            end.box(x0 + .065, x1 - .065, -.122, -.078, z, z + h, white)
        x = mid + k * .15
        end.tube((x, -.02, .85), (x, -.02, 1.55), .016, "steel", 8)
        for z in (.90, 1.50):
            end.tube((x, -.10, z), (x, -.02, z), .011, "steel", 6)
    end.box(-.62, wide + 1.25, .02, 1.72, F0, .035, "concrete", "concrete_light")                          # paved landing in front of the door
    # open corner: a beam per storey on the line of the chamfer, slab over the glazed ground storey
    for k in range(2, 8):
        z = S[k]
        m.prism([P(BACK + .02, 4.03), P(-4.79, BP - .03), P(-4.507, BP - .03), P(BACK + .02, 3.747)], z - .24, z, grey, bottom=True)
    m.prism([P(BACK + .02, 4.03), P(-4.79, BP - .03), P(-4.507, BP - .03), P(BACK + .02, 3.747)], HEAD - .23, HEAD + .01, grey, bottom=True)
    m.prism([P(BACK + .05, R - .33), P(-R, H), P(-R, BP - .03), P(BACK + .05, BP - .03)], 2.72, 3.07, grey, bottom=True)
    f, fg = pc.facade(m, P(BACK + .12, R - .33), P(BACK + .12, BP)), pc.facade(g, P(BACK + .12, R - .33), P(BACK + .12, BP))
    fg.panel(0, f.length, .25, 2.75, -.05, "torre_vidrio_osc")
    f.box(0, f.length, -.12, .02, F0, .27, "torre_zocalo")
    for a in (.035, f.length * .56, f.length - .035):
        f.box(a - .035, a + .035, -.09, -.01, .25, 2.75, white)
    for z in (.29, 2.12):
        f.box(0, f.length, -.085, -.015, z - .03, z + .03, white)
    m.box(CT + BACK + .02, CT + BACK + .14, CS + BP - .12, CS + BP + .02, F0, 2.76, white)                    # corner post between the two glazed walls
    closet(m, [P(BACK + .17, R - .33), P(BACK + .17, BP), P(-1.35, BP), P(-1.35, R - .33)], .06, 2.74, skip=0)


def closet(m, outline, z0, z1, skip=None, floor="floor_tile", wall="interior_wall", lamp=True):
    """Inside of a room: walls that look inwards (without side `skip`), floor, ceiling and one lamp."""
    o = geom.ccw(outline)
    if o != list(outline):
        raise ValueError("give the room counter-clockwise")
    for i, (a, b) in enumerate(zip(o, o[1:] + o[:1])):
        if i != skip:
            m.face([(*b, z0), (*a, z0), (*a, z1), (*b, z1)], wall)
    m.flat(o, z0, floor)
    m.flat(o, z1, "ceiling", up=False)
    if lamp:
        c = sum(p[0] for p in o) / len(o), sum(p[1] for p in o) / len(o)
        pc.strip_light(pc.Frame(m, c, (1, 0)), 0, 0, z1 - .02, .9)


def offices(m, g):
    """Corner between the stair block and the chamfer: a slab per storey, glass set back on a diagonal, louvres at the foot."""
    a, b = P(-2.92, BN), P(-3.80, -2.20)                                        # the two ends of the glass
    slab = [P(-R, BN + .01), P(-R, -1.85), P(-3.94, -2.23), P(-3.80, -2.23), P(-2.92, BN + .01)]
    room = [a, b, P(-3.80, -2.53), P(-2.30, -4.03), P(-1.90, -4.03), P(-1.90, BN)]
    f, fg, w = pc.facade(m, a, b), pc.facade(g, a, b), "torre_hormigon"
    tops = [S[k] for k in range(1, 8)] + [HEAD]
    for z in tops:
        m.prism(slab, z - .23, z, w, bottom=True)
    for k, (z0, z1) in enumerate(zip(tops, tops[1:])):
        z1 -= .23
        fg.panel(0, f.length, z0, z1, -.04, "torre_vidrio_osc")
        for x in (.025, f.length * .52, f.length - .025):
            f.box(x - .025, x + .025, -.08, .0, z0 - .01, z1 + .01, "rail_grey")
        for z in (z0 + .03, z1 - .50):
            f.box(0, f.length, -.075, -.005, z - .025, z + .025, "rail_grey")
        closet(m, room, z0 + .002, z1, skip=0)
        q = f.length * (1 if k % 2 == 0 else .5)
        f.panel(.03, q - .03, z0 + (.02 if k % 2 == 0 else 1.1), z1 - .004, -.16, "fabric")
    z1 = tops[0] - .23
    # ground storey: low wall and two louvres that follow the edge of the slab
    line = [P(-R + .03, BN + .01), P(-R + .03, -1.85), P(-3.93, -2.23)]
    for p, q in zip(line, line[1:]):
        h = pc.facade(m, p, q)
        h.box(0, h.length, -.14, 0, F0, .66, "torre_zocalo", w)
        pc.louvre(h, (.03, h.length - .03, .66, z1 + .01), "torre_marco", .06, .115)
    h.panel(h.length - .05, h.length + .22, .60, z1 + .01, -.116, "void")        # dark back goes on behind the end of the grille
    m.tube((*line[1], .6), (*line[1], z1 + .02), .05, "torre_marco", 8)
    # wall between the offices and the stair
    m.box(CT - R + .01, CT + BACK + .02, CS + BN, CS + BN + .14, F0, HEAD, "torre_panel")


def stair(m):
    """Inside of the block: dog-leg stair, a landing at the end face on every storey and another one half a storey higher at the shaft."""
    x0, x1, x2 = BX + .16, BX + 1.15, -3.55                                     # end face, start and end of the flights
    y0, y1 = BN + .17, BP - .17
    mid = (y0 + y1) / 2
    wall = pc.facade(m, P(BACK, BP), P(BACK, BN))
    pc.wall(wall, 0, wall.length, .05, HEAD, "interior_wall", [(.95, 2.05, .05, 2.25)], .10)
    pc.door(wall.at(0, 0, .05), .95, 2.05, 2.20, 2, "steel", "torre_marco", None, .04)
    wall.panel(.93, 2.07, .05, 2.27, -.105, "void")
    m.flat([P(-R, BN + .02), P(BACK, BN + .02), P(BACK, BP - .02), P(-R, BP - .02)], HEAD, "ceiling", up=False)      # the head of the shaft starts here
    m.flat([P(x0 - .05, y0), P(BACK, y0), P(BACK, y1), P(x0 - .05, y1)], .055, "floor_tile")
    m.prism([P(BX + .13, BN + .15), P(BACK, BN + .15), P(BACK, BP - .15), P(BX + .13, BP - .15)], F0, .05, "concrete")
    n, g = 9, .0
    for k in range(0, 7):
        z = .055 if k == 0 else S[k]
        half = z + (S[k + 1] - z) / 2
        m.box(CT + x2 - .02, CT + BACK, CS + y0, CS + y1, half - .20, half, "concrete_light", "floor_tile")
        if k:
            m.box(CT + x0, CT + x1 + .02, CS + y0, CS + y1, z - .20, z, "concrete_light", "floor_tile")
            pc.strip_light(pc.Frame(m, P(x0 + .55, mid), (0, 1)), 0, 0, z - .21, 1.2)
        for (a, b, za, zb), (ya, yb) in (((x1, x2, z, half), (mid + .05, y1)), ((x2, x1, half, S[k + 1]), (y0, mid - .05))):
            flight(m, a, b, za, zb, ya, yb, n)
    pc.strip_light(pc.Frame(m, P(x0 + .75, mid), (0, 1)), 0, 0, 27.42, 1.2)
    m.box(CT + x0, CT + x1 + .02, CS + y0, CS + y1, S[7] - .20, S[7], "concrete_light", "floor_tile")
    pc.strip_light(pc.Frame(m, P(x0 + .55, mid), (0, 1)), 0, 0, S[7] - .21, 1.2)


def flight(m, xa, xb, za, zb, ya, yb, n):
    """Inclined flight with n risers from (xa, za) up to (xb, zb), between ya and yb, and its handrail."""
    f = pc.Frame(m, P(0, ya), (0, 1) if xb > xa else (0, -1))                    # b grows towards +x or -x
    k = 1 if xb > xa else -1
    a0, a1 = (0, yb - ya) if k > 0 else (ya - yb, 0)
    run, rise, x = abs(xb - xa), (zb - za) / n, abs(0)
    b0 = xa * k
    go = run / (n - 1)
    pts = [(b0, za)]
    for i in range(n - 1):                                                       # the last riser is the edge of the landing
        pts += [(b0 + go * i, za + rise * (i + 1)), (b0 + go * (i + 1), za + rise * (i + 1))]
    low = [(b0 + run, zb - rise - .15), (b0, za - .15)]                          # parallel to the steps
    f.extrude(pts + low, a0, a1, "concrete_light", "floor_tile")
    inner = a0 if (k > 0) == (ya > 0) or abs(ya) < abs(yb) else a1
    for a in (inner,):
        f.tube((a, b0, za + .95), (a, b0 + run, zb + .92), .022, "steel", 6)
        for i in range(4):
            q = i / 3
            f.tube((a, b0 + run * q, za + (zb - za) * q - .03), (a, b0 + run * q, za + (zb - za) * q + .94), .014, "steel", 5)


# ------------------------------------------------------------------ balcony, cab and roof
def balcony(m, g):
    edge, wall = octagon(4.88, 2.50), octagon(R - .02, H)
    grey = "torre_hormigon"
    pc.ring(m, edge, 30.73, edge, FLOOR, grey)
    pc.ring(m, wall, 30.50, edge, 30.73, "concrete_dark")
    inn = octagon(3.30, 1.84)
    pc.ring(m, edge, FLOOR, inn, FLOOR, "roof_membrane")
    for i in range(8):                                                          # ribs below the slab
        a, b, c, d = wall[i], wall[(i + 1) % 8], edge[i], edge[(i + 1) % 8]
        for k in ((0, .5) if i % 2 == 0 else (0,)):
            p, q = [tuple(u[j] + (v[j] - u[j]) * k for j in (0, 1)) for u, v in ((a, b), (c, d))]
            bar(m, (*p, 30.47), (*q, 30.70), .09, .10, "concrete_dark")
    line = octagon(4.82, 2.475)
    for i in range(8):
        f, fg = pc.facade(m, line[i], line[(i + 1) % 8]), pc.facade(g, line[i], line[(i + 1) % 8])
        n = 3 if i % 2 == 0 else 2
        for j in range(n):
            a0, a1 = f.length * j / n, f.length * (j + 1) / n
            f.box(a0 - .022, a0 + .022, -.03, .03, FLOOR - .03, FLOOR + 1.42, "rail_grey")
            fg.sheet([(a0 + .05, 0, FLOOR + .06), (a1 - .05, 0, FLOOR + .06), (a1 - .05, 0, FLOOR + 1.36), (a0 + .05, 0, FLOOR + 1.36)], "glass")
            for z in (.30, 1.12):
                for a in (a0 + .035, a1 - .035):
                    f.box(a - .03, a + .03, -.018, .018, FLOOR + z - .03, FLOOR + z + .03, "steel")


def cabin(m, g, r):
    """m: frames and lower wall, g: glass, r: what is inside."""
    white, grey = "torre_marco", "torre_hormigon"
    lo, hi = SILL, GLASS
    band(m, cab(FLOOR, .03), cab(FLOOR, -.16), FLOOR - .02, 31.27, white)
    band(m, cab(lo, .035), cab(lo, -.10), 31.93, lo + .02, white)
    band(m, cab(hi, .05), cab(hi, -.12), hi - .02, hi + .17, white)
    at = lambda i, x, z, d=0.0: tuple(a + (b - a) * x for a, b in zip(cab(z, d)[i], cab(z, d)[(i + 1) % 8])) + (z,)
    for i in range(8):
        p, q = cab(lo)[i], cab(lo)[(i + 1) % 8]
        k = math.dist(p, q)
        u = ((q[0] - p[0]) / k, (q[1] - p[1]) / k)
        g.face([at(i, 0, lo), at(i, 1, lo), at(i, 1, hi), at(i, 0, hi)], "glass_cab")
        m.tube(at(i, 0, FLOOR + .25), at(i, 0, lo), .085, white, 8)
        m.tube(at(i, 0, lo - .02), at(i, 0, hi + .02), .085, white, 8)
        if i % 2 == 0:
            post(m, at(i, .5, lo), at(i, .5, hi), u, .10, .05, .07, white)
        # lower band: dark glass; on the land side a hatch to the balcony
        cells = [(0, 1)] if i % 2 else [(0, .5), (.5, 1)] if i != 4 else [(0, .505), (.80, 1)]
        for x0, x1 in cells:
            g.face([at(i, x, z, -.02) for x, z in ((x0, 31.25), (x1, 31.25), (x1, 31.95), (x0, 31.95))], "glass_cab")
        if i % 2 == 0 and i != 4:
            post(m, at(i, .5, 31.25), at(i, .5, 31.95), u, .09, .03, .06, white)
        r.face([at(i, x, z, -.12) for x, z in ((1, FLOOR + .06), (0, FLOOR + .06), (0, 31.24), (1, 31.24))], "interior_wall")
    f = pc.facade(m, cab(31.6)[4], cab(31.6)[5])
    a0, a1 = f.length * .505, f.length * .80
    f.box(a0, a1, -.10, .05, 31.25, 31.95, white)
    f.box(a0 + .16, a1 - .16, .045, .062, 31.29, 31.87, "torre_junta")
    f.tube((a1 - .24, .06, 31.52), (a1 - .24, .06, 31.68), .014, "steel", 6)
    # fascia of the roof: it opens out from the glass, stands straight and leans in at the top
    q = [(hi + .15, 4.11, 2.29), (35.02, 4.30, 2.38), (35.38, 4.30, 2.38), (35.80, 4.17, 2.32), (TOP, 4.06, 2.27)]
    rings = [(z, octagon(a, b)) for z, a, b in q]
    for (z0, a), (z1, b) in zip(rings, rings[1:]):
        pc.ring(m, a, z0, b, z1, grey)
    inn = octagon(3.88, 2.18)
    pc.ring(m, rings[-1][1], TOP, inn, TOP, grey)
    pc.ring(m, inn, TOP, inn, 35.52, grey)
    m.flat(inn, 35.52, "roof_membrane")
    pc.ring(m, cab(hi, .04), hi + .15, rings[0][1], hi + .15, white)
    for i in range(8):                                                          # joint between the two rows of panels of the fascia
        f = pc.facade(m, rings[2][1][i], rings[2][1][(i + 1) % 8])
        f.panel(0, f.length, 35.37, 35.385, .003, "torre_junta")
    # inside: floor, tiled ceiling with recessed lamps, desk along the windows of the runway side, monitors, chairs, dark roller screens
    r.flat(cab(FLOOR, -.12), FLOOR + .06, "floor_tile")
    r.flat(cab(hi, -.10), hi - .05, "ceiling", up=False)
    pc.ring(r, cab(hi, -.10), hi - .05, cab(hi, -.10), hi - .015, "ceiling")
    c = pc.Frame(r, P(0, 0), (0, 1))
    for a in (-2.2, 0, 2.2):
        for b in (-1.9, .3, 2.3):
            if abs(a) + abs(b) < 4.3:
                c.box(a - .32, a + .32, b - .32, b + .32, hi - .075, hi - .04, "white")
                c.box(a - .27, a + .27, b - .27, b + .27, hi - .085, hi - .07, "lamp_white")
                for j in range(4):
                    c.box(a - .27, a + .27, b - .19 + j * .125, b - .175 + j * .125, hi - .10, hi - .08, "aluminium")
    z = FLOOR + .06
    for i in (7, 0, 1, 2, 6):
        p, q = cab(z, -.20)[i], cab(z, -.20)[(i + 1) % 8]
        f = pc.facade(r, p, q)
        n = f.length
        f.extrude([(-.10, z + .70), (-.10, z + .75), (-.86, z + .75), (-.86, z + .70)][::-1], .12, n - .12, "torre_mesa")
        f.box(.16, n - .16, -.20, -.14, z, z + .71, "torre_mesa")
        for a in (.20, n - .24):
            f.box(a, a + .04, -.80, -.14, z, z + .71, "torre_mesa")
        k = max(2, round(n / .78))
        for j in range(k):
            a = n * (j + .5) / k
            w = f.at(a, -.32, 0, 180)
            r.tube(f.p(a, -.365, z + .74), f.p(a, -.365, z + 1.22), .02, "black", 6)
            pc.screen(w, 0, z + 1.10, .54, .34, .06)
        for j in range(1 if i % 2 else 2):
            chair(f, n * (j + .5) / (1 if i % 2 else 2), -1.25, z)
    for i in (0, 2, 3, 5, 6):                                                    # roller screens, half lowered against the sun
        r.hexa(*[[at(i, x, y, d) for x, d in ((.03, -.155), (.97, -.155), (.97, -.17), (.03, -.17))] for y in (hi - .55, hi - .06)], "torre_persiana")
    f = pc.Frame(r, P(-1.9, 0), (0, 1))                                         # console cabinets towards the stair
    f.box(-1.2, 1.2, -.30, .30, z, z + 1.05, "torre_mesa")
    for a in (-.75, 0, .75):
        pc.screen(f, a, z + .72, .56, .36, .30)


def chair(f, a, b, z):
    f.box(a - .24, a + .24, b - .22, b + .22, z + .44, z + .50, "black")
    f.box(a - .23, a + .23, b - .28, b - .22, z + .48, z + 1.02, "black")
    f.tube((a, b, z + .06), (a, b, z + .45), .03, "steel", 8)
    for k in range(5):
        q = 2 * math.pi * k / 5
        f.tube((a, b, z + .09), (a + .27 * math.cos(q), b + .27 * math.sin(q), z + .02), .018, "black", 5)


def roof(m):
    z, up, grey, cream = 35.50, TOP, "metal_grey", "torre_antena"
    pole = lambda x, y, z0, z1, r, mat=grey, n=6, r2=None: m.tube((*P(x, y), z0), (*P(x, y), z1), r, mat, n, r2)
    # beacon: orange drum with two lenses on a stand
    x, y = .35, 1.85
    m.box(*[CT + x + k for k in (-.22, .22)], *[CS + y + k for k in (-.22, .22)], z, z + .50, "metal_dark")
    m.tube((*P(x, y), z + .48), (*P(x, y), z + .68), .12, "metal_dark", 12)
    for k in (-1, 1):
        m.tube((*P(x, y), 36.42), (*P(x + k * .34, y), 36.42), .27, "torre_baliza", 20, .31)
        m.tube((*P(x + k * .335, y), 36.42), (*P(x + k * .345, y), 36.42), .27, "lamp_white", 20)
    # three high whips: two thick ones on the land side, one guyed towards the runway
    for y in (3.20, -3.20):
        pole(-1.65, y, z, up + 2.4, .045, cream, 8)
        pole(-1.65, y, up + 2.3, up + 5.0, .030, cream, 8)
        pole(-1.65, y, up + 4.9, up + 7.3, .013, grey, 5, .006)
        for h in (1.1, 2.4, 3.7):
            pole(-1.65, y, up + h, up + h + .14, .060, "metal_dark", 8)
    pole(3.10, -.30, z, up + 5.6, .032, grey, 8)
    pole(3.10, -.30, up + 5.5, up + 8.1, .014, grey, 5, .006)
    for a, b in ((-2.6, .4), (3.4, 2.0), (3.3, -2.2)):
        m.tube((*P(3.10, -.30), up + 4.4), (*P(a, b), up - .02), .008, "metal_dark", 4)
    # obstruction lights on two white posts
    for x, y, h in ((3.90, -.75, 3.45), (3.62, -1.05, 2.95)):
        pole(x, y, up - .25, up + h, .035, "white", 8)
        m.tube((*P(x, y), up + h - .02), (*P(x, y), up + h + .05), .075, "metal_dark", 10)
        m.tube((*P(x, y), up + h + .05), (*P(x, y), up + h + .22), .060, "lamp_red", 10, .045)
    m.box(CT + 3.50, CT + 4.00, CS - 1.15, CS - .65, up - .30, up - .24, grey)
    # dish of the land side on its triangular frame, drum with whip and H antenna towards the terminal
    for q in ((-3.35, 2.05), (-3.35, 2.65), (-2.75, 2.35)):
        m.tube((*P(*q), z), (*P(-3.15, 2.35), up + .55), .022, grey, 6)
    dish(m, (*P(-3.30, 2.35), up + .55), .42, (-1.0, .35), cream, (*P(-3.10, 2.33), up + .50))
    pole(1.35, 3.80, z, up + .95, .030)
    m.tube((*P(1.25, 3.80), up + .72), (*P(1.45, 3.80), up + .72), .30, "white", 18)
    pole(1.35, 3.80, up + .9, up + 2.6, .012, grey, 5, .006)
    for x, y in ((2.55, 3.55), (-3.80, .30)):
        pole(x, y, z, up + 2.1, .032)
        m.tube((*P(x - .45, y), up + .95), (*P(x + .45, y), up + .95), .016, grey, 5)
        m.tube((*P(x, y - .45), up + 1.02), (*P(x, y + .45), up + 1.02), .016, grey, 5)
        for a, b in ((-.45, 0), (.45, 0), (0, -.45), (0, .45)):
            pole(x + a, y + b, up + .55, up + 2.0, .011, grey, 5)
    pole(-.25, 1.0, z, up + 2.0, .024)                                          # sensor on an arm
    m.tube((*P(-.25, 1.0), up + 1.95), (*P(.55, 1.0), up + 1.95), .018, grey, 5)
    m.box(CT + .45, CT + .65, CS + .90, CS + 1.10, up + 1.82, up + 1.98, "white")
    # short whips on the parapet and one outside on a bracket
    for x, y, h in ((-.50, 3.75, 2.9), (-1.0, -3.80, 2.6), (.90, -3.80, 1.9), (-3.70, -1.10, 1.5), (3.70, 1.60, 2.2), (0, -3.80, 1.4)):
        pole(x, y, z, up + .5, .022)
        pole(x, y, up + .45, up + h, .011, "white", 5, .007)
    m.tube((*P(-1.6, -4.27), 35.20), (*P(-1.6, -4.62), 35.20), .018, grey, 5)
    pole(-1.6, -4.60, 35.12, 35.55, .028, "white")
    pole(-1.6, -4.60, 35.5, 37.0, .011, "white", 5, .007)
    # dome cameras on curved arms at the corners
    for a, b in (((-3.0, 3.0), (-3.75, 3.75)), ((-3.70, 1.55), (-4.55, 1.55)), ((-3.75, -1.95), (-4.40, -2.45)), ((2.95, -2.95), (3.65, -3.65))):
        c = tuple((p + q) / 2 for p, q in zip(a, b))
        m.pipe([(*P(*a), z), (*P(*a), up + .25), (*P(*c), up + .52), (*P(*b), up + .42), (*P(*b), up + .28)], .022, grey, 6)
        m.tube((*P(*b), up + .14), (*P(*b), up + .29), .10, "white", 12, .06)
        m.tube((*P(*b), up + .02), (*P(*b), up + .145), .045, "black", 12, .095)


def build(ap, b):
    name = b["name"]
    walls, stairs_, glass, cab_, inside, top = [Mesh(n, name) for n in ("Torre_fuste", "Torre_escalera", "Torre_vidrios", "Torre_cabina", "Torre_interior", "Torre_antenas")]
    shaft(walls)
    base(walls)
    block(walls, glass)
    offices(walls, glass)
    stair(stairs_)
    balcony(cab_, glass)
    cabin(cab_, glass, inside)
    roof(top)
    for m in (walls, stairs_, glass, cab_, inside, top):
        m.done(14 if m is cab_ else 38)                                         # the fascia of the cab has flat panels with clear creases
