"""Fire station of SKBG (SEI, delivered in 2017): hall of three bays, two-storey block with the striped façade, watch tower, low rooms behind, blue shelter and gate shed.

Local plan, turned 2 degrees: x towards the runway (front of the hall), y towards the apron, z over the ground (0.0). Measured on
  Aerocivil, Facebook, 5 October 2026: photo of the +y side (camera solved, +-0.15 m along the façade) and two photos of the inside of the hall (camera solved, +-0.4 m): the passage
    under the lower roof between the hall and the block, its falling ceiling, rafters, posts, glazing, red pipe and the terrace above;
  ANBAC, Facebook, 20 February 2023: video of the hall with three trucks (columns, trusses, louvres, lockers, filling pipes);
  Google satellite: plan, slope of the big roof (from its shadow), equipment on the roofs, bays painted on the ground.
Assumed and made plain: the end of that passage at the foot of the watch tower, its doors, ground floor under the canopy and its glass door, the sides of the watch tower that face the runway and the hangars, front columns, low wall at -y,
flight of the steel stair, the door from the blue shaft to the balcony, the doors of the two small rooms, posts of the blue shelter, the shed."""
import math

from aptkit import geom, pieces as pc
from aptkit.mesh import Mesh

from common import F0, bar, frames, room, split

OT, OS, TURN = -178.0, -314.0, math.radians(2.0)
CA, SA = math.cos(TURN), math.sin(TURN)
KIND = {"+x": (SA, CA), "-x": (-SA, -CA), "+y": (-CA, SA), "-y": (CA, -SA)}    # direction of `a` for a wall that looks that way

# hall
X0, X1, Y0, Y1, Y2 = -13.4, 13.6, -14.2, 14.1, 15.1                            # edges of the white sheet; grey flashing up to Y2
RIDGE, EAVE, CREST = .1, 9.0, 10.95
AXES = (-12.4, -7.1, -1.8, 3.4, 8.8, 13.9)                                      # lines of columns; the three bays of the trucks are the middle ones
REAR, FRONT = -12.4, 12.6
BAYS = (-4.45, .8, 6.1)                                                         # middle of each truck
# two-storey block, link and tower
BX0, BX1, BY0, BY1 = -16.5, -.28, 15.5, 22.62
YW, XB = 17.88, 8.60                                                             # wall at the back of the passage and end of the passage
LX1, TX1 = 3.66, 12.29                                                          # stair block and front of the tower
AEROCIVIL = [[(-.352, -.35), (-.304, -.22), (-.307, -.22), (-.399, -.27), (-.29, -.176), (-.217, .053), (-.223, .055), (-.334, .06), (-.207, .075), (-.205, .076), (-.085, .447), (.067, .447),
              (.069, .445), (.183, .121), (.364, .139), (.368, .139), (.215, .059), (.209, .056), (.208, .054), (.353, -.348), (.226, -.348), (.104, -.012), (.1, -.005), (-.15, -.138),
              (-.226, -.35)], [(-.115, -.03), (-.11, -.028), (-.017, .047), (-.085, .053)], [(-.071, .095), (-.048, .096), (.067, .11), (-.003, .293), (-.004, .292), (-.008, .282)]]


# ---------------------------------------------------------------------------------- local frame
def P(x, y):
    return OT + x * CA + y * SA, OS + y * CA - x * SA


def fr(m, kind, c, z=0.0):
    """Frame of the wall at x = c or y = c that looks at `kind`."""
    return pc.Frame(m, P(c, 0) if kind[1] == "x" else P(0, c), KIND[kind], z)


def sp(kind, p, q):
    """The interval p..q of the local coordinate, in the `a` of that wall."""
    return (p, q) if kind in ("+x", "-y") else (-q, -p)


def box(m, x0, x1, y0, y1, z0, z1, mat, top=None):
    fr(m, "-y", 0).box(x0, x1, -y1, -y0, z0, z1, mat, top)


def panel(m, kind, c, p, q, z0, z1, mat):
    fr(m, kind, c).panel(*sp(kind, p, q), z0, z1, 0, mat)


def flat(m, x0, x1, y0, y1, z, mat, up=True):
    m.flat([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], z, mat, up=up)


def tube(m, a, b, r, mat, sides=8, caps=True):
    m.tube((*P(*a[:2]), a[2]), (*P(*b[:2]), b[2]), r, mat, sides, None, caps)


def member(m, a, b, w, h, mat):
    bar(m, (*P(*a[:2]), a[2]), (*P(*b[:2]), b[2]), w, h, mat)


def cornice(m, path, profile, mat, closed=False):
    """Moulding along a path (x, y) whose outside is at the right, mitred at the corners and closed at both ends. profile: (outwards, z) from the foot to the top."""
    n = len(path)
    d = [((q[0] - p[0]) / math.dist(p, q), (q[1] - p[1]) / math.dist(p, q)) for p, q in zip(path, path[1:])]
    w = [(v[1], -v[0]) for v in d]

    def off(i, b):
        u = None if closed else w[0] if i == 0 else w[-1] if i == n - 1 else None
        if u is None:
            (ax, ay), (cx, cy) = (w[-1], w[0]) if i in (0, n - 1) else (w[i - 1], w[i])
            k = 1 / (1 + ax * cx + ay * cy)
            u = ((ax + cx) * k, (ay + cy) * k)
        return P(path[i][0] + u[0] * b, path[i][1] + u[1] * b)
    for (b0, z0), (b1, z1) in zip(profile, profile[1:]):
        for i in range(n - 1):
            m.face([(*off(i, b0), z0), (*off(i + 1, b0), z0), (*off(i + 1, b1), z1), (*off(i, b1), z1)], mat)
    for tri in () if closed else geom.triangulate(geom.ccw(profile)):
        m.face([(*off(0, b), z) for b, z in tri], mat)
        m.face([(*off(n - 1, b), z) for b, z in tri][::-1], mat)


# ---------------------------------------------------------------------------------- hall
zr = lambda x: CREST - (CREST - EAVE) / 13.5 * abs(x - RIDGE)                   # top of the sheet


def hall_roof(m):
    f = fr(m, "+x", 0)
    prof = [(X0, EAVE), (RIDGE, CREST), (X1, EAVE)]
    pc.roof_sheet(f, Y0, Y1, prof, .06, "bomb_techo", "bomb_techo_abajo", "bomb_canto", True, .5)
    pc.roof_sheet(f, Y1 - .02, Y2, [(b, z - .012) for b, z in prof], .06, "bomb_tapajunta", "bomb_techo_abajo", "bomb_tapajunta", False)
    x = X0 + .5
    while x < X1 - .2:                                                          # purlins
        box(m, x - .035, x + .035, Y0 + .3, Y2 - .2, zr(x) - .20, zr(x) - .05, "bomb_correa")
        x += 1.5
    for kind, c in (("+x", X1), ("-x", X0)):
        a0, a1 = sp(kind, Y0, Y2)
        pc.gutter(fr(m, kind, c), a0, a1, -.01, EAVE - .02, "bomb_canto", .16)


def truss(m, y):
    """Lattice of triangular section: two upper chords under the purlins, one level lower chord with a node every 1.79 m (photo of 2026)."""
    n, mat = 14, "bomb_cercha"
    top = lambda x: zr(x) - .232
    low = lambda x: 8.30
    ends = (REAR, FRONT)
    for dy in (-.42, .42):
        for p, q in ((ends[0], RIDGE), (RIDGE, ends[1])):
            tube(m, (p, y + dy, top(p)), (q, y + dy, top(q)), .045, mat, 6)
    for p, q in ((ends[0], RIDGE), (RIDGE, ends[1])):
        tube(m, (p, y, low(p)), (q, y, low(q)), .052, mat, 6)
    xs = [ends[0] + (ends[1] - ends[0]) * i / n for i in range(n + 1)]
    for p, q in zip(xs, xs[1:]):
        k = (p + q) / 2
        for dy in (-.42, .42):
            tube(m, (p, y, low(p)), (k, y + dy, top(k)), .022, mat, 4, False)
            tube(m, (k, y + dy, top(k)), (q, y, low(q)), .022, mat, 4, False)
        tube(m, (k, y - .42, top(k)), (k, y + .42, top(k)), .018, mat, 4, False)
    for x in ends:                                                              # posts and plate over the column
        for dy in (-.42, .42):
            tube(m, (x, y, low(x)), (x, y + dy, top(x)), .03, mat, 6, False)
        box(m, x - .15, x + .15, y - .15, y + .15, 7.98, 8.09, "metal_grey")


def hall_frame(m):
    for y in AXES:
        truss(m, y)
        box(m, REAR - .2, REAR + .2, y - .2, y + .2, F0, 8.0, "bomb_columna")
        box(m, FRONT - .22, FRONT + .22, y - .22, y + .22, F0, 8.0, "bomb_columna")
        box(m, FRONT - .27, FRONT + .27, y - .27, y + .27, F0, .22, "bomb_viga")
    box(m, FRONT - .17, FRONT + .17, AXES[0] - .1, AXES[-1] + .1, 7.45, 7.985, "bomb_viga")
    for y in (AXES[0], AXES[-1]):                                               # downpipes of the front gutter
        tube(m, (X1 + .07, y, EAVE - .15), (FRONT + .27, y, 8.2), .045, "bomb_canto", 8)
        tube(m, (FRONT + .27, y, 8.22), (FRONT + .27, y, .10), .045, "bomb_canto", 8)


def hall_rear(m):
    """Wall behind the trucks: white base with a door, translucent strip, beam, louvres between columns and a top beam; open under the roof."""
    a0, a1, hole = AXES[0] + .2, AXES[-1] + .2, (2.2, 3.1)
    f = fr(m, "+x", REAR + .08)
    pc.wall(f, a0, a1, F0, 2.72, "bomb_blanco", [(*hole, .04, 2.12)], .16)
    room(f, hole[0] - .1, hole[1] + 1.2, .04, 2.12, 2.6, -.2, lamps=1)
    for y in hole:
        f.box(y - .05, y + .05, -.17, .03, .03, 2.17, "bomb_blanco")
    f.box(hole[0] - .05, hole[1] + .05, -.17, .03, 2.12, 2.20, "bomb_blanco")
    box(m, REAR - .03, REAR + .03, a0, a1, 2.70, 3.58, "bomb_lamina")
    n = 36
    for i in range(n):                                                          # ribs of the translucent sheet
        y = a0 + (a1 - a0) * (i + .5) / n
        box(m, REAR + .02, REAR + .05, y - .03, y + .03, 2.71, 3.57, "bomb_lamina")
    box(m, REAR - .24, REAR + .24, AXES[0] - .2, a1, 3.55, 4.20, "bomb_viga")
    box(m, REAR - .24, REAR + .24, AXES[0] - .2, a1, 7.47, 7.985, "bomb_viga")
    bays = [(p + .2, q - .2) for p, q in zip(AXES, AXES[1:])]
    for p, q in bays:
        for y in (p, q - .06):
            box(m, REAR - .06, REAR + .06, y, y + .06, 4.18, 7.49, "bomb_celosia")
        for i in range(22):
            z = 4.27 + i * .147
            fr(m, "+x", REAR).sheet([(p + .05, -.055, z + .10), (q - .05, -.055, z + .10), (q - .05, .055, z), (p + .05, .055, z)], "bomb_celosia")


def lockers(m):
    y0, y1, x0, x1 = 3.7, 6.7, REAR + .07, REAR + .60
    box(m, x0, x1, y0, y1, .03, 2.02, "bomb_casillero")
    for i in range(8):
        for j in range(2):
            y, z = y0 + (y1 - y0) * i / 8, .10 + .95 * j
            box(m, x1 - .005, x1 + .014, y + .02, y + .355, z, z + .90, "bomb_casillero")
            box(m, x1 + .01, x1 + .035, y + .30, y + .32, z + .40, z + .52, "black")
            for k in range(3):
                box(m, x1 + .01, x1 + .018, y + .08, y + .27, z + .74 + .04 * k, z + .752 + .04 * k, "black")


def hall_floor(m):
    """Blue floor with the yellow lines of the three lanes cut in it (one skin: nothing lies on top of anything) and a plain strip along the rear wall."""
    x0, xm, x1, y0, y1, z = REAR + .05, REAR + 1.6, X1 - .4, AXES[0] - .1, BY0 + .02, .04
    flat(m, x0, xm, y0, y1, z, "bomb_beige")
    flat(m, REAR - .04, XB + .02, y1, YW + .02, z, "bomb_beige")                # passage
    cuts, y = [], y0
    for c in BAYS:
        for k in (c - 1.95, c + 1.95):
            cuts += [(y, k - .06, "bomb_piso"), (k - .06, k + .06, "bomb_linea")]
            y = k + .06
    cuts.append((y, y1, "bomb_piso"))
    for p, q, mat in cuts:
        flat(m, xm, x1, p, q, z, mat)
    for kind, c, p, q in (("+x", x1, y0, y1), ("-x", x0, y0, y1), ("-y", y0, x0, x1)):
        panel(m, kind, c, p, q, F0, z, "concrete")
    for c in BAYS:                                                              # wheel stops
        for y in (c - 1.12, c + 1.12):
            box(m, -9.95, -9.77, y - .42, y + .42, .02, .19, "yellow")
            for k in (-.24, .0, .24):
                box(m, -9.957, -9.763, y + k - .055, y + k + .055, .03, .197, "black")


def pipes(m):
    """Red fire-fighting pipes: ring on the rear wall, main hung under the trusses and a drop with blue valve over two of the trucks."""
    r = "bomb_rojo"
    x = REAR + .19
    tube(m, (x, AXES[0] + .3, 3.02), (x, YW + .01, 3.02), .045, r)
    for y in (-10.0, -4.5, 1.0, 7.4, 12.0):
        box(m, REAR + .02, x + .02, y - .03, y + .03, 2.965, 3.0, r)
    tube(m, (x, -9.6, .03), (x, -9.6, 3.02), .045, r)
    main = 6.9
    tube(m, (-6.9, 1.2, main), (-6.9, YW - .17, main), .085, r, 10)
    tube(m, (-9.2, YW - .17, main), (XB + .01, YW - .17, main), .06, r)          # along the back wall of the passage
    for x1 in (-9.0, -4.0, 1.0, 6.0):
        box(m, x1 - .03, x1 + .03, YW - .19, YW + .02, main - .09, main - .05, r)
    for y in (1.2, 6.5, 11.4):
        tube(m, (-6.9, y, main), (-6.9, y, zr(-6.9) - .19), .04, r, 6)
    for y in (1.2, 6.5):
        tube(m, (-6.9, y, main), (-6.9, y, 4.62), .06, r)
        tube(m, (-6.9, y, 4.66), (-6.9, y, 4.40), .10, "bomb_valvula", 12)
        tube(m, (-7.06, y, 4.54), (-6.74, y, 4.54), .045, "bomb_valvula", 8)
    tube(m, (-6.9, 4.4, main), (-6.9, 6.5, 5.3), .035, r, 6)                    # brace of the drop


def hall_side(m):
    """-y side: low wall between the first and the last column, open above."""
    y = AXES[0]
    box(m, REAR + .15, FRONT - .2, y - .08, y + .08, F0, 3.10, "bomb_blanco")
    box(m, REAR + .15, FRONT - .2, y - .12, y + .12, 3.08, 3.22, "bomb_viga")


def hall_lamps(m):
    for x in (-6.9 + 1.5, .6, 8.1):
        for y in (-4.45, .8, 6.1, 11.3):
            z = 8.9
            for k in (-.35, .35):
                tube(m, (x, y + k, z), (x, y + k, zr(x) - .19), .008, "steel", 4, False)
            f = fr(m, "+x", 0)
            f.box(y - .55, y + .55, x - .14, x + .14, z - .07, z + .01, "white")
            f.box(y - .52, y + .52, x - .11, x + .11, z - .10, z - .065, "lamp_white")


def steel_stair(m):
    """Stair along the block to its upper floor: the landing with the railing is seen in the photo of 2026, the flight is assumed."""
    y0, y1, top, foot, n = 16.56, YW + .01, 4.20, -4.3, 24
    x0, x1 = REAR - .03, -10.6
    box(m, x0, x1, y0, y1, top - .12, top, "bomb_viga", "steel")
    run = (foot - x1) / (n - 1)
    for i in range(1, n):
        x, z = x1 + run * (i - 1), top - top * i / n
        box(m, x, x + run + .02, y0 + .04, y1 - .04, z - .035, z, "steel")
    for y in (y0 + .02, y1 - .06):
        member(m, (x1 - .05, y, top - .12), (foot + .05, y, .06), .05, .24, "bomb_viga")
    f = fr(m, "-y", y0 + .05)
    pc.railing(f, [(x0 + .30, 0, top), (x1, 0, top), (foot, 0, .10)], 0, 1.0, "steel", 1.2, (.28, .52, .76))
    tube(m, (x1, y0 + .1, .0), (x1, y0 + .1, top - .1), .05, "steel")


# ---------------------------------------------------------------------------------- two-storey block, link and tower
LOWER = [(-.02, 7.83), (.34, 7.83), (.36, 7.98), (.16, 8.10), (.16, 8.24), (.42, 8.30), (.42, 8.46), (-.40, 8.46)]
UPPER = [(-.02, 9.38), (.30, 9.38), (.32, 9.50), (.13, 9.60), (.13, 9.72), (.38, 9.78), (.38, 9.99), (-.22, 9.99), (-.22, 9.50)]
WINDOWS = [(-2.07, -1.46), (-4.40, -3.74), (-7.10, -6.54), (-9.96, -9.27), (-13.94, -13.41)]
STRIPES = [(-1.20, -.27, .10, "bomb_azul"), (-1.46, -1.19, .035, "bomb_azul"), (-3.74, -3.42, .10, "bomb_blanco"), (-5.50, -4.40, .10, "bomb_azul"), (-6.54, -5.49, .035, "bomb_azul"),
           (-9.27, -8.60, .10, "bomb_blanco"), (-11.01, -9.96, .10, "bomb_azul"), (-11.43, -11.00, .02, "bomb_azul"), (-12.09, -11.43, .10, "bomb_azul"), (-15.0, -13.94, .10, "bomb_azul"),
           (-16.1, -14.99, .035, "bomb_azul")]


def block(m):
    f = fr(m, "+y", BY1)
    holes = [(*sp("+y", *w), 4.09, 7.80) for w in WINDOWS]
    pc.wall(f, *sp("+y", BX0, BX1), F0, 8.30, "bomb_blanco", holes, .20)
    for h in holes:
        pc.window(f, h, 1, [i / 9 for i in range(1, 9)], "glass_dark", "bomb_marco", .08, .045, None)
        room(f, h[0] - .25, h[1] + .25, h[2] - .15, h[3] + .1, 1.7, -.215)
    for x0, x1, b, mat in STRIPES:
        f.box(*sp("+y", x0, x1), -.02, b, 3.88, 7.85, mat)
    cornice(m, [(BX1, YW + .03), (BX1, BY1), (BX0, BY1), (BX0, BY0)], LOWER, "bomb_gris")
    panel(m, "+x", BX1, YW + .03, BY1 - .2, 3.80, 8.0, "bomb_blanco")
    panel(m, "-x", BX0, BY0, BY1 - .2, F0, 8.0, "bomb_blanco")
    # upper floor, set back 2.4 m from the hall
    ux0, ux1, uy1 = BX0 + .15, BX1 - .31, BY1 - .15
    panel(m, "+y", uy1, ux0, ux1, 8.44, 9.40, "bomb_gris_osc")
    panel(m, "+x", ux1, YW, uy1, 8.44, 9.40, "bomb_gris_osc")
    panel(m, "-x", ux0, YW, uy1, 8.44, 9.40, "bomb_gris_osc")
    panel(m, "-y", YW, ux0, ux1, 8.44, 9.40, "bomb_gris_osc")
    cornice(m, [(ux1, YW), (ux1, uy1), (ux0, uy1), (ux0, YW), (ux1, YW)], UPPER, "bomb_gris", True)
    flat(m, ux0 + .2, ux1 - .2, YW + .2, uy1 - .2, 9.52, "bomb_cubierta")
    flat(m, BX0 + .38, LX1 + .1, BY0 + .01, YW + .1, 8.45, "bomb_cubierta")     # lower roof over the passage: terrace


def side(m):
    """What the hall sees beside the trucks: an open passage under the lower roof. Its cream ceiling falls towards the back wall, on steel rafters and thin posts;
    at its end the wall is glazed and the ceiling is ribbed, with lamps."""
    W, V = "bomb_beige_pared", "bomb_viga"
    xa, ya, za, yb, zb = REAR - .02, BY0 + .06, 8.32, 17.10, 7.28
    fall = lambda y: za + (zb - za) * (y - ya) / (yb - ya)
    panel(m, "-y", BY0, BX0, REAR - .13, F0, 8.46, W)                           # block beyond the rear wall of the hall, and end wall of the passage
    box(m, REAR - .14, xa, AXES[-1] + .18, YW + .02, F0, 8.62, W)
    panel(m, "-y", BY0, XB, TX1, F0, 8.30, W)                                   # foot of the watch tower
    panel(m, "-x", XB, BY0, YW, F0, 8.34, W)
    box(m, xa - .02, TX1 + .02, BY0 - .04, BY0 + .08, 8.26, 8.47, V)            # edge of the lower roof
    m.face([(*P(XB, ya), za), (*P(xa, ya), za), (*P(xa, yb), zb), (*P(XB, yb), zb)], W)
    for i in range(8):
        x = -9.70 + 2.58 * i
        if x < XB - .1:
            member(m, (x, BY0 + .05, fall(BY0 + .05) - .02), (x, yb + .02, zb - .035), .06, .07, V)
    y = 16.40
    member(m, (xa - .02, y, fall(y) - .03), (XB + .02, y, fall(y) - .03), .08, .08, "bomb_beige")
    for x in (REAR + .12, -4.54, 3.20):
        tube(m, (x, y, .0), (x, y, fall(y) - .02), .055, V, 10)
    # level strip along the back wall: plain, then ribs with a lamp in every second or third field
    x = BX1
    flat(m, xa - .01, x, yb - .02, YW + .02, zb, "bomb_beige", False)
    flat(m, x, XB + .01, yb - .02, YW + .02, zb + .26, V, False)
    panel(m, "+x", x, yb - .02, YW + .02, zb, zb + .27, "bomb_beige")
    panel(m, "+y", yb, x, XB, zb, zb + .27, "bomb_beige")
    for i in range(7):
        a = x + .75 + 1.17 * i
        box(m, a, a + .42, yb - .01, YW + .02, zb, zb + .28, "bomb_beige")
    for a in (1.27, 4.78, 7.12):
        pc.strip_light(fr(m, "-y", (yb + YW) / 2), a, 0, zb + .25, .62)
    # back wall
    f = fr(m, "-y", YW)
    doors = [(-3.6, -2.6, .04, 2.14), (1.1, 2.1, .04, 2.14), (-11.95, -11.05, 4.20, 6.30)]
    link, hall = (-.10, 3.48, 4.40, 6.98), (4.05, 5.90, 4.40, 6.98)
    pc.wall(f, xa - .01, XB + .01, F0, zb + .28, W, [*doors, link, hall], .2, "bomb_blanco")
    for x0, x1, z0, z1 in doors:
        pc.door(f.at(0, 0, z0), x0, x1, z1 - z0, 1, "bomb_puerta", "bomb_marco", None, .08)
        f.panel(x0, x1, z0, z1, -.17, "bomb_puerta")
    for h, n, bars in ((link, 3, ()), (hall, 2, (6.58,))):
        f.sheet([(h[0], -.10, h[2]), (h[1], -.10, h[2]), (h[1], -.10, h[3]), (h[0], -.10, h[3])], "glass")
        for i in range(n + 1):
            a = min(max(h[0] + (h[1] - h[0]) * i / n, h[0] + .03), h[1] - .03)
            f.box(a - .03, a + .03, -.14, -.06, h[2], h[3], "bomb_marco")
        for z in (h[2] + .03, *bars, h[3] - .03):
            f.box(h[0], h[1], -.135, -.065, z - .03, z + .03, "bomb_marco")
    room(f, hall[0] - .1, hall[1] + .1, hall[2] - .4, hall[3] + .15, 2.4, -.21, lamps=2)


def gallery(m):
    """Between the block and the stairs: the glazed wall of the passage seen from outside, the terrace with its railing above it and, in front, the entrance hall under a low roof."""
    box(m, BX1 - .02, LX1 + .02, YW + .01, YW + .22, 7.54, 8.47, "bomb_blanco", "bomb_canto")
    pc.railing(fr(m, "+y", YW + .12), [(-LX1 + .06, 0, 8.47), (-BX1 - .48, 0, 8.47)], 0, .95, "bomb_baranda", 1.3, (.30, .62))
    box(m, BX1 - .1, LX1 + .05, YW + .12, 22.50, 3.72, 3.885, "bomb_canto", "bomb_cubierta")
    f = fr(m, "+y", 22.42)
    a0, a1 = sp("+y", BX1, LX1)
    hole = (-3.05, -.55, .0, 2.62)
    pc.wall(f, a0, a1, F0, 3.74, "bomb_blanco", [hole], .2)
    pc.door(f, -2.75, -.85, 2.30, 2, "bomb_marco", "bomb_marco", "glass", .10)
    for p, q in ((-3.05, -2.75), (-.85, -.55)):
        f.panel(p, q, .05, 2.30, -.10, "glass")
        f.box(p, q, -.13, -.07, F0, .06, "bomb_marco")
    f.panel(-3.05, -.55, 2.30, 2.62, -.10, "glass")
    f.box(-3.05, -.55, -.14, -.05, 2.56, 2.62, "bomb_marco")
    for a in (-3.05, -.61):
        f.box(a, a + .06, -.14, -.05, F0, 2.6, "bomb_marco")
    room(f, -3.3, -.3, .0, 2.9, 4.05, -.21, lamps=2)
    pc.wall_light(f, -.25, 2.45)
    box(m, LX1 - .01, LX1 + .15, 22.30, 22.55, F0, 3.72, "bomb_blanco")          # step to the front of the stairs


def canopy(m):
    """Ledge along the whole façade (its front is seen in the photo, its plan in the satellite picture)."""
    box(m, BX0, 6.9, 22.40, 24.80, 3.70, 3.895, "bomb_canto")
    for x in (-13.5, -9.5, -5.5, -1.5, 1.8, 5.2):
        pc.downlight(fr(m, "+y", 23.6), -x, 0, 3.70, .09, "lamp_warm")


def stairs_block(m):
    """White block with the narrow stepped windows and the light-blue glass panel."""
    f = fr(m, "-x", LX1)
    holes = [(-21.08, -20.55, 7.10, 8.76), (-20.46, -19.99, 6.64, 8.03)]
    pc.wall(f, -22.55, -(YW + .1), 3.80, 11.45, "bomb_blanco", holes, .15)
    box(m, LX1, LX1 + .15, BY0 + .2, YW + .1, 8.40, 11.45, "bomb_blanco")
    for h in holes:
        f.panel(*h, -.10, "bomb_bloque_vidrio")
        for a in (h[0] + .025, (h[0] + h[1]) / 2, h[1] - .025):
            f.box(a - .02, a + .02, -.11, -.05, h[2], h[3], "bomb_marco")
        n = 6
        for i in range(n + 1):
            z = min(max(h[2] + (h[3] - h[2]) * i / n, h[2] + .02), h[3] - .02)
            f.box(h[0], h[1], -.11, -.055, z - .02, z + .02, "bomb_marco")
        f.box(h[0] - .06, h[1] + .06, -.12, .05, h[2] - .07, h[2] + .003, "bomb_blanco")
    panel(m, "+y", 22.55, LX1 + .15, 6.97, F0, 11.10, "bomb_blanco")
    box(m, LX1 + .15, 8.60, 22.35, 22.55, 11.10, 11.45, "bomb_blanco")
    box(m, LX1, 8.60, BY0, BY0 + .2, 8.44, 11.45, "bomb_blanco")
    box(m, 8.45, 8.60, BY0 + .2, 22.35, 8.40, 11.24, "bomb_blanco")
    flat(m, LX1 + .14, 8.50, BY0 + .18, 22.37, 11.20, "bomb_cubierta")
    glass_panel(m, "+y", 22.55, 3.92, 10.78, True)
    glass_panel(m, "-y", BY0, 8.50, 10.78, False)


def glass_panel(m, kind, c, z0, z1, front):
    f = fr(m, kind, c)
    a0, a1 = sp(kind, 3.93, 6.95)
    f.box(a0, a1, -.01, .05, z0, z1, "bomb_marco")
    mid = (a0 + a1) / 2
    levels = [z for z in (3.92, 6.20, 8.48, 10.78) if z > z0 + .1]
    lo = z0
    for hi in levels:
        for p, q in ((a0, mid), (mid, a1)):
            f.panel(p + .025, q - .025, lo + .025, hi - .025, .056, "bomb_panel" if lo > 7 else "bomb_panel_bajo")
        lo = hi
    disc = [[(.5 * math.cos(k * math.pi / 18), .5 * math.sin(k * math.pi / 18)) for k in range(36)]]
    badge = [[(.5 * (1 - .07 * (k % 4 > 1)) * math.cos(k * math.pi / 16), .5 * (1 - .07 * (k % 4 > 1)) * math.sin(k * math.pi / 16)) for k in range(32)]]
    if front:                                                                   # emblem, and badge of the fire service: too small to read, plain shape in its colours
        at = lambda x: -x
        f.art([("bomb_tinta_azul", disc), ("bomb_tinta_blanca", AEROCIVIL)], .66, at(6.0), 9.84, .060)
        f.art([("bomb_oro", badge), ("bomb_panel_claro", [[(x * .62, y * .62) for x, y in disc[0]]]), ("bomb_oro", [[(x * .34, y * .34) for x, y in disc[0]]])], 1.06, at(4.60), 9.80, .060)


def tower(m):
    B, W = "bomb_azul", "bomb_blanco"
    box(m, 6.95, 9.27, 21.95, 23.30, F0, 10.80, B)                              # shaft
    box(m, 6.29, 9.42, 21.90, 23.55, 10.76, 11.43, B)                           # its cap
    f = fr(m, "+y", 23.30)
    a0, a1 = sp("+y", 8.20, 8.91)                                               # small window that stands ajar
    f.box(a0, a1, -.01, .03, 10.13, 10.57, "bomb_marco")
    f.panel(a0 + .05, a1 - .05, 10.18, 10.52, .034, "void")
    q = [(a0 + .06, .16, 10.17), (a1 - .06, .16, 10.17), (a1 - .06, .03, 10.51), (a0 + .06, .03, 10.51)]
    f.sheet(q, "glass_dark")
    for p, r in zip(q, q[1:] + q[:1]):
        f.tube(p, r, .018, "bomb_marco", 5)
    panel(m, "+y", 23.28, 10.07, TX1, F0, 8.0, W)
    panel(m, "+y", 23.28, 9.26, 10.07, F0, 8.0, B)
    box(m, 10.07, 11.10, 23.20, 23.35, F0, 7.80, W)
    panel(m, "+x", TX1, BY0, 23.28, F0, 8.0, W)
    # balcony
    cornice(m, [(TX1, BY0), (TX1, 23.28), (7.0, 23.28)],
            [(-.05, 7.76), (.40, 7.76), (.43, 7.90), (.20, 8.02), (.20, 8.18), (.47, 8.24), (.47, 8.47), (0, 8.47)], "bomb_gris")
    flat(m, 8.55, TX1, BY0, 23.28, 8.47, "bomb_gris")
    fr(m, "+y", 0)
    rail = [(9.32, 23.64), (12.65, 23.64), (12.65, 15.66), (12.0, 15.66)]
    pc.railing(fr(m, "+y", 0), [(-x, y, 8.47) for x, y in rail], 0, .92, "bomb_baranda", 1.25, (.11, .22, .33, .44, .55, .66, .77))
    # floor under the watch room, set back
    box(m, 8.55, 12.0, 15.80, 21.70, 8.44, 9.93, W)
    split(fr(m, "+y", 21.70, 8.47), -11.2, .10, .84, .60, .32, .06)
    pc.door(fr(m, "+x", 9.27, 8.50), 22.24, 23.04, 1.98, 1, "bomb_puerta", "bomb_marco", None, -.03)     # way out of the stairs to the balcony (assumed: not seen)
    box(m, 8.62, 12.95, 15.35, 22.10, 9.90, 10.07, "bomb_gris")


def watch(m):
    """Watch room: glass from floor to roof with a white band at desk height, front wall leaning out."""
    x0, x1, x2, y0, y1, z0, zh = 8.66, 12.49, 13.42, 15.60, 21.85, 10.06, 12.86
    lean = lambda z: x1 + (x2 - x1) * (z - z0) / (zh - z0)
    for a, b, mat in ((z0, 10.81, "bomb_vidrio_bajo"), (11.18, zh, "bomb_vidrio")):
        fr(m, "+y", y1).face([(-lean(a), 0, a), (-x0, 0, a), (-x0, 0, b), (-lean(b), 0, b)], mat)
        fr(m, "-y", y0).face([(x0, 0, a), (lean(a), 0, a), (lean(b), 0, b), (x0, 0, b)], mat)
        m.face([(*P(lean(a), y0), a), (*P(lean(a), y1), a), (*P(lean(b), y1), b), (*P(lean(b), y0), b)], mat)
        fr(m, "-x", x0).panel(-y1, -y0, a, b, 0, mat)
    p, w = "bomb_poste", .11
    za, zb = 10.78, 11.20                                                       # white band
    for kind, c in (("+y", y1), ("-y", y0)):
        f = fr(m, kind, c)
        s = -1 if kind == "+y" else 1
        lo = [(x0, -.05), (lean(za), -.05), (lean(za), .03), (x0, .03)]
        up = [(x0, -.05), (lean(zb), -.05), (lean(zb), .03), (x0, .03)]
        order = lambda q, z: [(*f.p(s * x, b)[:2], z) for x, b in (q if s < 0 else q[::-1])]
        m.hexa(order(lo, za), order(up, zb), "bomb_banda")
    m.hexa([(*P(lean(za) - .05, y0), za), (*P(lean(za) + .03, y0), za), (*P(lean(za) + .03, y1), za), (*P(lean(za) - .05, y1), za)],
           [(*P(lean(zb) - .05, y0), zb), (*P(lean(zb) + .03, y0), zb), (*P(lean(zb) + .03, y1), zb), (*P(lean(zb) - .05, y1), zb)], "bomb_banda")
    box(m, x0 - .03, x0 + .05, y0, y1, za, zb, "bomb_banda")
    for y in (y0, 17.68, 19.77, y1):
        member(m, (x1, y, z0 - .02), (x2, y, zh + .02), w if y in (y0, y1) else .07, .13, p)
        box(m, x0 - .06, x0 + .06, y - (.08 if y in (y0, y1) else .035), y + (.08 if y in (y0, y1) else .035), z0 - .02, zh + .02, p)
    for y in (y0, y1):
        box(m, 10.89, 11.03, y - .06, y + .06, z0 - .02, zh + .02, p)
    e = .07
    for z in (z0 + .04, zh - .02):                                              # sill and head
        x = lean(z)
        for y in (y0, y1):
            box(m, x0, x + .02, y - e, y + e, z - .05, z + .05, p)
        box(m, x - e, x + e, y0, y1, z - .05, z + .05, p)
        box(m, x0 - e, x0 + e, y0, y1, z - .05, z + .05, p)
    # inside
    flat(m, x0 + .05, x1 - .05, y0 + .05, y1 - .05, 10.085, "bomb_piso_vigia")
    flat(m, x0 + .05, x2 - .08, y0 + .05, y1 - .05, 12.80, "ceiling", up=False)
    box(m, 11.55, 12.36, y0 + .10, y1 - .10, 10.80, 10.86, "bomb_mesa")
    for y in (y0 + .3, 18.7, y1 - .3):
        box(m, 11.7, 12.2, y - .03, y + .03, 10.08, 10.81, "bomb_mesa")
    f = fr(m, "-x", 12.10)
    for y in (17.0, 19.0, 20.4):
        pc.screen(f, -y, 11.12, .56, .34, .0)
        f.box(-y - .03, -y + .03, -.03, .012, 10.85, 11.0, "black")
    for y in (17.6, 19.8):
        chair(m, 10.95, y)
    for x, y in ((10.2, 17.2), (10.2, 20.2)):
        pc.strip_light(fr(m, "+x", x), y, 0, 12.80, 1.2)


def chair(m, x, y):
    z = 10.08
    for k in range(5):
        c, s = math.cos(k * 2 * math.pi / 5), math.sin(k * 2 * math.pi / 5)
        tube(m, (x, y, z + .07), (x + .27 * c, y + .27 * s, z + .035), .022, "black", 5)
        tube(m, (x + .27 * c, y + .27 * s, z), (x + .27 * c, y + .27 * s, z + .05), .03, "black", 6)
    tube(m, (x, y, z + .06), (x, y, z + .46), .03, "steel", 8)
    box(m, x - .24, x + .24, y - .24, y + .24, z + .44, z + .53, "bomb_mesa")
    box(m, x - .27, x - .21, y - .21, y + .21, z + .50, z + 1.02, "bomb_mesa")


def watch_roof(m):
    x0, x1, y0, y1 = 6.44, 15.84, 13.62, 24.72
    pc.roof_sheet(fr(m, "+x", 0), y0, y1, [(x0, 13.24), (x1, 13.28)], .24, "bomb_techo", "bomb_sotechado", "bomb_canto", True, .6)
    for x in (7.65, 9.90, 12.25, 14.55):
        box(m, x - .08, x + .08, y0 + .12, y1 - .12, 12.84, 13.035, "bomb_viga_techo")
    for y in (15.60, 21.85):                                                    # on the two glass lines
        box(m, x0 + .5, x1 - .5, y - .06, y + .06, 12.86, 13.03, "bomb_viga_techo")


def antennas(m):
    mat = "metal_grey"
    x, y, z0, z1, r = 3.95, 20.70, 11.18, 19.4, .13                              # lattice pole at the edge of the stair block; its top is out of the photo
    leg = [(x + r * math.cos(a), y + r * math.sin(a)) for a in (.3, .3 + 2 * math.pi / 3, .3 + 4 * math.pi / 3)]
    for p in leg:
        tube(m, (*p, z0), (*p, z1), .014, mat, 4)
    n = 20
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        for k in range(3):
            p, q = leg[k], leg[(k + 1) % 3]
            tube(m, (*(p if i % 2 else q), a), (*(q if i % 2 else p), b), .007, mat, 3, False)
    tube(m, (x, y, z1 - .3), (x, y, z1 + 1.1), .012, mat, 4)
    for z in (z1 - .25, z1 - .05):
        for k in range(3):
            tube(m, (x, y, z), (*leg[k], z), .008, mat, 3, False)
    for x, y, h in ((7.0, 21.1, 3.1), (7.6, 23.6, 1.0), (13.0, 23.9, .8)):      # whips on the watch roof
        tube(m, (x, y, 13.2), (x, y, 13.55), .02, mat, 5)
        tube(m, (x, y, 13.5), (x, y, 13.28 + h), .009, mat, 4)
    x, y = 6.62, 15.0                                                           # antenna with two crossbars at the edge of that roof
    tube(m, (x, y, 13.2), (x, y, 14.45), .025, mat, 6)
    tube(m, (x, y, 14.4), (x, y, 16.3), .009, mat, 4)
    for z in (13.86, 14.20):
        tube(m, (x, y - .45, z), (x, y + .45, z), .014, mat, 5)
    tube(m, (x, y - .44, 13.80), (x, y - .44, 14.26), .012, mat, 4)
    tube(m, (x, y + .44, 13.80), (x, y + .44, 14.26), .012, mat, 4)


def drum(m, x, y, profile, n=22):
    """Body of revolution on a vertical axis, profile = [(radius, z, material of the band above it), ...] from the bottom to the top."""
    q = lambda r, z, j: (*P(x + r * math.cos(2 * math.pi * j / n), y + r * math.sin(2 * math.pi * j / n)), z)
    for (r0, z0, mat), (r1, z1, _) in zip(profile, profile[1:]):
        for j in range(n):
            # P turns the plan clockwise by 2 degrees and keeps its hand: counter-clockwise in (x, y) stays so in (t, s)
            m.face([q(r0, z0, j), q(r0, z0, j + 1), q(r1, z1, j + 1), q(r1, z1, j)], mat)
    for (r, z, _), d, mat in ((profile[0], -1, profile[0][2]), (profile[-1], 1, profile[-2][2])):
        m.face([q(r, z, j) for j in range(n)][::d], mat)


def roof_things(m):
    x, y = -1.20, 19.90                                                         # shrouded dish that looks almost straight up, with its grey box, on the roof of the block
    w = "bomb_blanco"
    drum(m, x, y, [(.33, 10.66, w), (.565, 10.96, "bomb_canto"), (.605, 10.965, "bomb_canto"), (.605, 11.03, "bomb_canto"), (.575, 11.035, w), (.57, 11.36, w), (.53, 11.54, w), (.42, 11.64, w), (.24, 11.67, w)])
    tube(m, (x, y, 9.50), (x, y, 10.68), .07, "metal_grey", 10)
    box(m, x + .17, x + .59, y + .16, y + .58, 10.50, 10.93, "bomb_gris")
    tube(m, (x, y, 10.58), (x + .22, y + .21, 10.58), .035, "metal_grey", 8)
    f = fr(m, "-y", 0)
    pc.ac_unit(f, -6.0, -20.85, 9.52, 2.6, 2.6, 1.02, 2, "bomb_canto")          # b = -y
    pc.duct(f, [(-3.5, -18.9, 9.95), (-2.6, -18.9, 9.95), (-2.6, -18.9, 9.50)], .22, "bomb_canto")
    for x, y in ((-14.8, 16.2), (-12.5, 16.2), (-14.8, 18.7), (-12.5, 18.7)):
        pc.ac_unit(f, x, -y - (1.6 if y > YW else 1.2), 9.52 if y > YW else 8.45, 1.7, 1.5, .92, 1, "bomb_canto")
    pc.ac_unit(f, -2.4, -17.3, 8.45, .95, .5, .85, 1, "bomb_canto")
    g = fr(m, "-x", 4.55, 11.20)                                                # split units on the stair block, fan towards the back
    split(g, -19.85, .06, 1.05, .82, .36, .05, "bomb_canto")
    g.box(-20.40, -19.98, .04, .40, .0, .86, "bomb_blanco")                     # plain white cabinet beside it
    box(m, 4.5, 4.62, 18.75, 20.40, 11.19, 11.27, "metal_grey")


# ---------------------------------------------------------------------------------- low parts behind
def rear(m):
    W = "bomb_blanco"
    x0, x1, y0, y1 = -18.2, REAR - .12, -12.5, 11.5
    parapet(m, x0, x1, y0, y1, 4.28, 5.0, W, open_front=True)
    for y in (-10.8, -6.1, -.4, 5.7):                                           # four dark round vents in line
        tube(m, (-14.9, y, 4.25), (-14.9, y, 4.55), .16, "metal_grey", 12)
        tube(m, (-14.9, y, 4.50), (-14.9, y, 4.72), .30, "bomb_junta", 14)
    parapet(m, -16.2, REAR - .12, y1 - .02, BY0 + .01, 8.45, 8.68, W, open_front=True, first=.02)
    parapet(m, -19.9, BX0 + .01, 12.6, 22.0, 4.10, 4.30, W, open_front=True)
    for x, y0, y1, h, d, z in ((-24.85, -7.2, -2.5, 3.0, 4.4, .44), (-23.85, 3.64, 6.94, 3.3, 3.8, .0)):    # two small separate rooms; the road climbs past the first: its door stands higher
        parapet(m, x, x + d, y0, y1, h - .12, h, "bomb_beige_pared", False, .15)
        f = fr(m, "-x", x)
        c = -(y0 + y1) / 2
        f.box(c - .56, c + .56, -.02, .035, F0, z + 2.16, "bomb_marco")
        pc.louvre(f, (c - .50, c + .50, z + .06, z + 2.10), "metal_grey", .0, .12)
        f.box(c - .85, c + .85, -.02, .55, z + 2.24, z + 2.33, "bomb_canto")


def parapet(m, x0, x1, y0, y1, deck, top, mat, open_front, w=.18, first=0.0):
    """Closed low volume with a sunken roof. open_front: the +x side leans on another wall and gets no parapet of its own; its wall is still there, seen through the louvres
    of the hall. first: width at y0 where the neighbour already has that wall."""
    for kind, c, p, q in (("-x", x0, y0, y1), ("-y", y0, x0, x1), ("+y", y1, x0, x1)) + ((() if open_front else (("+x", x1, y0, y1),))):
        panel(m, kind, c, p, q, F0, top, mat)
    xe = x1 if open_front else x1 - w
    rim = [(x0, y0), (x1, y0), (x1, y0 + w), (x0 + w, y0 + w), (x0 + w, y1 - w), (x1, y1 - w), (x1, y1), (x0, y1)]
    if open_front:
        m.flat([P(*q) for q in rim], top, "bomb_canto")
        panel(m, "+x", x1, y0 + first, y1, F0, deck, mat)
        for y in (y0, y1 - w):
            panel(m, "+x", x1, y, y + w, deck, top, mat)
    else:
        m.flat([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], top, "bomb_canto", holes=[[P(x0 + w, y0 + w), P(xe, y0 + w), P(xe, y1 - w), P(x0 + w, y1 - w)]])
        panel(m, "-x", xe, y0 + w, y1 - w, deck, top, mat)
    panel(m, "+x", x0 + w, y0 + w, y1 - w, deck, top, mat)
    panel(m, "+y", y0 + w, x0 + w, xe, deck, top, mat)
    panel(m, "-y", y1 - w, x0 + w, xe, deck, top, mat)
    flat(m, x0 + w, xe, y0 + w, y1 - w, deck, "bomb_cubierta")


def shelter(m):
    """Blue sheet behind the block, flat with a steep side towards the hangars. What is under it is not seen: open, on steel posts."""
    f = fr(m, "-y", 0)
    pc.roof_sheet(f, -27.0, -20.0, [(-21.9, 4.10), (-12.4, 4.00), (-10.4, 2.15)], .05, "bomb_lona", "bomb_lona", "bomb_lona", True, .7)
    box(m, -27.05, -25.95, 12.5, 21.9, 4.06, 4.20, "bomb_canto")
    for x in (-26.7, -23.5, -20.3):
        for y, z in ((10.62, 2.30), (12.4, 3.88), (17.1, 3.93), (21.6, 3.98)):
            box(m, x - .05, x + .05, y - .05, y + .05, F0, z, "bomb_poste")
        member(m, (x, 12.3, 3.90), (x, 21.8, 4.0), .08, .13, "bomb_poste")
        member(m, (x, 10.5, 2.17), (x, 12.42, 3.93), .07, .08, "bomb_poste")


def shed(m):
    """Gate shed beside the driveway: only its ribbed roof is seen."""
    A, L, N, S = frames(m)
    t0, t1, s0, s1 = -156.8, -149.4, -330.8, -325.3
    W = "bomb_beige_pared"
    n = N(s1)                                                                   # a = -t
    d, w = (150.6, 151.5, 0, 2.1), (153.2, 154.8, 1.0, 2.1)
    pc.wall(n, -t1, -t0, F0, 2.95, W, [d, w], .15)
    pc.door(n, d[0], d[1], 2.1, 1, "bomb_puerta", "bomb_marco", None, .07)
    n.panel(d[0], d[1], 0, 2.1, -.14, "bomb_puerta")
    pc.window(n, w, 2, (), "glass_dark", "bomb_marco", .07, .05)
    room(n, w[0] - .3, w[1] + .3, .5, 2.6, 2.4, -.16)
    S(s0).panel(t0, t1, F0, 2.95, 0, W)
    A(t1).panel(s0, s1 - .15, F0, 2.95, 0, W)
    L(t0).panel(-s1 + .15, -s0, F0, 2.95, 0, W)
    pc.roof_sheet(A(0), s0 - .35, s1 + .45, [(t0 - .35, 3.02), (t1 + .35, 3.42)], .07, "bomb_techo_caseta", "bomb_techo_abajo", None, True, .4)
    for s in (s0, s1):                                                          # gable strips up to the sheet
        q = [(t0, 2.90), (t1, 2.90), (t1, 3.34), (t0, 2.98)]
        g = S(s) if s == s0 else N(s)
        g.face([(t, 0, z) for t, z in q] if s == s0 else [(-t, 0, z) for t, z in (q[1], q[0], q[3], q[2])], W)
    A(t1).panel(s0, s1, 2.90, 3.34, 0, W)
    pc.wall_light(n, 152.4, 2.35)


def build(ap, b):
    name = b["name"]
    if name == "Bomberos_Azul":
        m = Mesh("Bomberos_azul", name)
        shelter(m)
        m.done()
        return
    if name == "Bomberos_Caseta":
        m = Mesh("Bomberos_caseta", name)
        shed(m)
        m.done()
        return
    for part, jobs in (("nave", (hall_roof, hall_frame, hall_rear, hall_side, hall_floor)), ("dotacion", (lockers, pipes, hall_lamps, steel_stair)),
                       ("bloque", (block, side, gallery, canopy, stairs_block)), ("vigia", (tower, watch, watch_roof)), ("cubiertas", (antennas, roof_things)), ("atras", (rear,))):
        m = Mesh("Bomberos_" + part, name)
        for job in jobs:
            job(m)
        m.done(20 if part == "vigia" else 38)
