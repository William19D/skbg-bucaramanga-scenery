"""CGAB of SKBG (Centro de Gestion Aeronautico de Bucaramanga, ready in 2018) and the small buildings of its car park. Ground at z 15 (CGAB) and z 14 (north).

Source: Google satellite only (no photo of it was found). The plan has the symmetry of a triangle: three wings 60 degrees apart around a courtyard, a hexagonal hall at two corners, the entrance
with its canopy at the third one, next to the turning circle, and a triangular pavilion in the middle. Read there: outlines, colours of the roofs, white screens with long openings in front of the
sides that look to the north-east (four on the wing, one on each hall), dark strips at the ends of the wings, parapets, canopy, dish (its shadow), equipment in the two corners.
Assumed: all heights (from the shadows, +-0.8 m), the openings of the other two wings (repeated by symmetry), every wall that faces the courtyard, the glass front, doors, posts."""
import math

from aptkit import geom, pieces as pc
from aptkit.mesh import Mesh

from common import F0, bar, room

Z = 15.0
M0 = (-321.3, -394.4)                                                           # middle of the triangle (t, s)
WINGS, HALL_A, HALL_B, FRONT = (-70.2, 169.8, 49.8), -130.2, -10.2, 109.8       # directions from the middle, degrees from +s towards +t
HW, OUT, INN = 8.4, 15.9, 9.0                                                   # half length of a wing, its outer and inner walls
TOP, LOW, HALL = Z + 3.55, Z + 3.05, Z + 3.75
R, DC = 6.55, 19.87                                                             # hexagon: radius, distance of its centre from the middle
YARD, CUT = 6.7, 9.3                                                            # courtyard: distance of the long sides and of the cut corners
W, G = "cgab_blanco", "cgab_canto"
SLOTS = [(-8.1, -4.6), (-4.1, -.6), (1.0, 3.5), (4.0, 7.7)]                     # openings of the north-east wing


def n_(deg):
    a = math.radians(deg)
    return math.sin(a), math.cos(a)


def pt(deg, a, b, c=M0):
    """Plan point: a to the right of who looks at the side `deg` from outside, b away from the middle."""
    n = n_(deg)
    return c[0] - n[1] * a + n[0] * b, c[1] + n[0] * a + n[1] * b


def side(m, deg, b, c=M0, z=0.0):
    n = n_(deg)
    return pc.Frame(m, (c[0] + n[0] * b, c[1] + n[1] * b), (-n[1], n[0]), z)


def box(m, deg, a0, a1, b0, b1, z0, z1, mat, top=None, c=M0):
    side(m, deg, 0, c).box(a0, a1, b0, b1, z0, z1, mat, top)


def screen_wall(m, deg, c, b, a0, a1, slots, z1):
    """White wall 0.65 m in front of the building, with long openings; the windows are at the back of them."""
    f, d = side(m, deg, b + .65, c), .65
    z0, z = Z + F0, (Z + 1.45, Z + 2.80)
    pc.wall(f, a0, a1, z0, z1, W, [(*s, *z) for s in slots], d + .1)
    f.box(a0 - .03, a1 + .03, -d - .02, .04, z1 - .01, z1 + .06, G)
    for s in slots:
        glazing(f, s, z, -.50, d + .1)


def glazing(f, s, z, b, back, more=.2):
    """Glass with its bars at depth `b` and the lit room right behind the wall, whose inner face is at `back`."""
    n = max(2, round((s[1] - s[0]) / 1.2))
    f.panel(s[0], s[1], z[0], z[1], b, "glass_dark")
    for i in range(n + 1):
        a = min(max(s[0] + (s[1] - s[0]) * i / n, s[0] + .025), s[1] - .025)
        f.box(a - .025, a + .025, b - .03, b + .04, z[0], z[1], "cgab_marco")
    for k in (z[0] + .025, z[1] - .025):
        f.box(s[0] - .012, s[1] + .012, b - .03, b + .04, k - .025, k + .025, "cgab_marco")
    floor = z[0] - (.5 if z[0] > Z + .6 else .03)
    room(f, s[0] - more, s[1] + more, floor, z[1] + .10, 2.4, -back - .01, lamps=max(1, round((s[1] - s[0]) / 2.4)))


# ---------------------------------------------------------------------------------- parts
def wing(m, k):
    deg = WINGS[k]
    plan = [pt(deg, a, b) for a, b in ((-HW, INN), (HW, INN), (HW, OUT), (-HW, OUT))]
    pc.parapet_roof(m, plan, TOP - .62, TOP, W, "cgab_cubierta", "ceiling", G, .22, .30)
    f = side(m, deg, OUT)
    if k == 0:
        screen_wall(m, deg, M0, OUT, -HW - 1.5, HW + 1.5, SLOTS, Z + 3.35)
    else:
        z = (Z + 1.45, Z + 2.80)
        pc.wall(f, -HW, HW, Z + F0, TOP - .62, W, [(*s, *z) for s in SLOTS], .22)
        for s in SLOTS:
            glazing(f, s, z, -.10, .22)
    for a, d in ((-HW, -1), (HW, 1)):                                           # end walls
        q = [pt(deg, a, INN), pt(deg, a, OUT)][::-d]
        m.face([(*q[0], Z + F0), (*q[1], Z + F0), (*q[1], TOP - .62), (*q[0], TOP - .62)], W)
    f = side(m, deg + 180, -INN)
    f.panel(-HW, HW, LOW - .05, TOP - .62, 0, W)
    for e in ((-1, 1), (-1,), (1,))[k]:                                         # lower strip between the wing and the hall
        a0, a1 = sorted((e * (HW - .02), e * 9.9))
        box(m, deg, a0, a1, 9.4, OUT - .02, Z + F0, LOW, W, "cgab_oscura" if k else "cgab_losa")
        box(m, deg, *sorted((e * 9.72, e * 9.92)), 9.4, OUT - .01, LOW - .02, LOW + .22, W, G)


def hall(m, deg, ridge):
    """Hexagonal hall: grey roof of two slopes with the ridge along a diagonal; screen wall to the north-east; glass on the side that looks like the roof in the satellite picture."""
    c = pt(deg, 0, DC)
    ang = [ridge + 60 * i for i in range(6)]
    high = lambda i: .80 if i % 3 == 0 else 0.0
    v = lambda i, r: pt(ang[i % 6], 0, r, c)
    for i in range(6):
        a, b = v(i, R), v(i + 1, R)                                             # counter-clockwise seen in (s, t) is clockwise in (t, s)
        za, zb = HALL + high(i % 6), HALL + high((i + 1) % 6)
        look = (ang[i] + 30) % 360
        glazed = abs((look + 130.2 + 180) % 360 - 180) < 1
        screened = abs((look - WINGS[0] + 180) % 360 - 180) < 1                 # closed by its screen wall
        lo = Z + 3.2 if glazed or screened else Z + F0
        m.face([(*b, lo), (*a, lo), (*a, za), (*b, zb)], W)
        if glazed:
            f = side(m, look, R * math.cos(math.pi / 6), c)
            h = R / 2
            f.panel(-h, h, Z + F0, Z + .12, 0, W)
            glazing(f, (-h, h), (Z + .12, Z + 3.2), -.06, .09, .05)
            f.box(-h, h, -.09, .0, Z + 2.18, Z + 2.24, "cgab_marco")
    e, t = R + .16, .16
    for i in (0, 3):                                                            # two slopes
        q = [v(i + j, e) for j in range(4)]
        z = [HALL + high((i + j) % 6) + .05 for j in range(4)]
        m.face([(*p, h) for p, h in zip(q, z)][::-1], "cgab_teja")
        for j in range(3):
            m.face([(*q[j + 1], z[j + 1] - t), (*q[j], z[j] - t), (*q[j], z[j]), (*q[j + 1], z[j + 1])], G)
            w0, w1 = v(i + j, R - .02), v(i + j + 1, R - .02)
            m.face([(*q[j], z[j] - t), (*q[j + 1], z[j + 1] - t), (*w1, z[j + 1] - t), (*w0, z[j] - t)], G)
    p, q = v(0, e), v(3, e)
    bar(m, (*p, HALL + .87), (*q, HALL + .87), .22, .05, "cgab_teja")
    screen_wall(m, WINGS[0], c, R * math.cos(math.pi / 6), -R / 2 - .02, R / 2 + .02, [(-1.75, .6)], Z + 3.55)
    return c


def ring(m):
    """Corridor around the courtyard."""
    yard = courtyard(0)
    outer = [pt(WINGS[0], 9.9, 9.45), pt(WINGS[0], -9.9, 9.45), pt(HALL_B, 3.2, 14.25), pt(HALL_B, -3.2, 14.25), pt(WINGS[2], 9.9, 9.45), pt(WINGS[2], -HW + .05, 9.3), pt(FRONT, 3.79, 11.9),
             pt(FRONT, -3.79, 11.9), pt(WINGS[1], HW - .05, 9.3), pt(WINGS[1], -9.9, 9.45), pt(HALL_A, 3.2, 14.25), pt(HALL_A, -3.2, 14.25)]
    m.flat(outer, LOW, "cgab_losa", holes=[yard])
    for p, q in ((outer[1], outer[2]), (outer[3], outer[4]), (outer[9], outer[10]), (outer[11], outer[0])):    # short walls in the corners of the halls
        m.face([(*q, Z + F0), (*p, Z + F0), (*p, LOW), (*q, LOW)], W)           # `outer` runs clockwise
    m.prism(courtyard(.30), LOW - .02, LOW + .42, W, G, holes=[courtyard(.0)])  # parapet
    for deg in WINGS:                                                           # long sides: bays of glass between piers
        f, h = side(m, deg + 180, -YARD), long_half()
        n = 5
        bays = [(-h + 2 * h * i / n + .16, -h + 2 * h * (i + 1) / n - .16, Z + .12, Z + 2.45) for i in range(n)]
        pc.wall(f, -h, h, Z + F0, LOW - .02, W, bays, .20)
        for b in bays:
            f.panel(*b, -.10, "glass_dark")
            for a in (b[0] + .025, (b[0] + b[1]) / 2, b[1] - .025):
                f.box(a - .025, a + .025, -.13, -.06, b[2], b[3], "cgab_marco")
            for z in (b[2] + .03, Z + 2.10, b[3] - .03):
                f.box(b[0], b[1], -.13, -.06, z - .03, z + .03, "cgab_marco")
        room(f, -h + .1, h - .1, Z + .06, Z + 2.62, 1.9, -.21, lamps=4)
    for deg in (HALL_A, HALL_B, FRONT):                                         # cut corners: a door in each
        f, h = side(m, deg + 180, -CUT), short_half()
        d = (-1.0, 1.0, Z + .10, Z + 2.35)
        pc.wall(f, -h, h, Z + F0, LOW - .02, W, [d], .20)
        pc.door(f.at(0, 0, Z + .10), -1.0, 1.0, 2.25, 2, "cgab_marco", "cgab_marco", "glass_dark", .08)
        if deg != FRONT:                                                        # that one leads to the entrance hall
            room(f, -1.3, 1.3, Z + .06, Z + 2.62, 2.4, -.21)


def long_half():
    return YARD * math.sqrt(3) - (2 * YARD - CUT) / math.cos(math.pi / 6)


def short_half():
    return (2 * YARD - CUT) * math.tan(math.pi / 6)


def courtyard(grow):
    """Hexagon of the courtyard with its sides moved outwards by `grow`."""
    r, c = YARD + grow, CUT + grow
    h = r * math.sqrt(3) - (2 * r - c) / math.cos(math.pi / 6)
    out = []
    for deg in (WINGS[0], WINGS[2], WINGS[1]):
        q = [pt(deg, h, r), pt(deg, -h, r)]
        out += q
    return out


def yard(m):
    m.flat(courtyard(-.45), Z + .06, "cgab_patio")
    m.prism(courtyard(.02), Z - .3, Z + .10, "cgab_anden", holes=[courtyard(-.45)])
    # pavilion
    r, z0, z1 = 3.05, Z + 2.75, Z + 3.05
    tri = lambda k: [pt(d + 60, 0, 2 * k) for d in (WINGS[0], WINGS[2], WINGS[1])]
    pc.parapet_roof(m, tri(r), z0, z1, W, "cgab_cubierta", "ceiling", G, .16, .12)
    q = r - .45
    for i, deg in enumerate(WINGS):
        f, h = side(m, deg, q), q * math.sqrt(3)
        holes = [(-2.9, -1.1, Z + .10, Z + 2.25), (1.1, 2.9, Z + .10, Z + 2.25)] if i == 0 else []
        pc.wall(f, -h, h, Z + F0, z0 + .02, W, holes, .14)
        for o in holes:
            pc.door(f.at(0, 0, Z + .10), o[0], o[1], 2.15, 2, "cgab_marco", "cgab_marco", "glass_dark", .06)
            f.box(o[0] - .35, o[1] + .35, -.02, .95, Z + 2.34, Z + 2.44, W)     # the two white boxes of the satellite picture, read as awnings
        if holes:
            room(f, -3.2, 3.2, Z + .06, Z + 2.5, .75, -.15, lamps=2)


def entrance(m):
    f = side(m, FRONT, 11.9)
    h = 3.79
    f.panel(-h, h, Z + F0, Z + .10, 0, "cgab_anden")
    top = Z + 2.85
    f.box(-h, h, -.25, .0, top, LOW + .12, W, G)
    f.panel(-h, -1.0, Z + .10, top, -.10, "glass")
    f.panel(1.0, h, Z + .10, top, -.10, "glass")
    f.panel(-1.0, 1.0, Z + 2.40, top, -.10, "glass")
    pc.door(f.at(0, 0, Z + .10), -1.0, 1.0, 2.30, 2, "cgab_marco", "cgab_marco", "glass", .10)
    for a in (-h + .04, -2.4, -1.04, 1.04, 2.4, h - .04):
        f.box(a - .04, a + .04, -.15, -.04, Z + .09, top + .01, "cgab_marco")
    for a0, a1, z in ((-h, -1.0, Z + .14), (1.0, h, Z + .14), (-h, h, Z + 2.42), (-h, h, top - .03)):
        f.box(a0, a1, -.14, -.05, z - .04, z + .04, "cgab_marco")
    # hall from the glass front to the door of the courtyard, whose wall is its back; it narrows towards it
    g, z0, z1, k, s, b0, b1 = side(m, FRONT, 0), Z + .09, top + .05, h - .02, short_half() - .03, CUT + .19, 11.74
    g.face([(-k, 11.89, z0), (k, 11.89, z0), (s, b0, z0), (-s, b0, z0)], "concrete")
    g.face([(-s, b0, z1), (s, b0, z1), (k, b1, z1), (-k, b1, z1)], "ceiling")
    g.face([(-s, b0, z1), (-k, b1, z1), (-k, b1, z0), (-s, b0, z0)], "interior_wall")
    g.face([(k, b1, z1), (s, b0, z1), (s, b0, z0), (k, b1, z0)], "interior_wall")
    for a in (-2.3, 0, 2.3):
        pc.strip_light(g, a, 10.75, z1 - .02, 1.25)
    box(m, FRONT, 1.25, 2.6, 10.25, 10.80, Z + .08, Z + 1.15, "cgab_gris", "cgab_marco")        # reception desk (assumed)
    # dark roof between the wings and the white canopy over the edge of the turning circle
    e1, e2 = pt(WINGS[1], HW - .03, OUT - .1), pt(WINGS[1], HW + 1.35, OUT - .1)
    e5, e6 = pt(WINGS[2], -HW - 1.35, OUT - .1), pt(WINGS[2], -HW + .03, OUT - .1)
    plan = [e1, e2, pt(FRONT, -4.7, 14.85), pt(FRONT, 4.7, 14.85), e5, e6, pt(WINGS[2], -HW + .03, 9.36), pt(FRONT, 3.6, 11.88), pt(FRONT, -3.6, 11.88), pt(WINGS[1], HW - .03, 9.36)]
    m.prism(plan, Z + 2.90, Z + 3.00, "cgab_canto", "cgab_oscura", True)
    c = side(m, FRONT, 0)
    c.box(-4.65, 4.65, 14.75, 16.2, Z + 2.86, Z + 3.12, W, "cgab_cubierta")
    for a in (-4.2, -1.45, 1.45, 4.2):
        p = pt(FRONT, a, 13.75)
        m.tube((*p, Z + F0), (*p, Z + 2.76), .08, "cgab_marco", 14)
        m.tube((*p, Z + .05), (*p, Z + .16), .14, "cgab_marco", 14)
        c.box(a - .06, a + .06, 11.95 if abs(a) < 3 else 13.6, 16.0, Z + 2.74, Z + 2.91, "cgab_marco")
    for a in (-2.8, 0, 2.8):
        pc.downlight(side(m, FRONT, 13.2), a, 0, Z + 2.90, .09, "lamp_white")
    # platform
    plat = [pt(WINGS[1], HW - .05, OUT), pt(WINGS[1], HW + 1.5, OUT), pt(FRONT, -4.9, 14.0), pt(FRONT, 4.9, 14.0), pt(WINGS[2], -HW - 1.5, OUT), pt(WINGS[2], -HW + .05, OUT),
            pt(WINGS[2], -HW + .05, 9.3), pt(FRONT, 3.7, 11.95), pt(FRONT, -3.7, 11.95), pt(WINGS[1], HW - .05, 9.3)]
    m.prism(plat, Z - .4, Z + .10, "cgab_anden")


def equipment(m, ca, cb):
    """Dish on the west hall and condensers in the corners beside the halls."""
    f = side(m, WINGS[0], 0, ca)
    x, y, z = .4, 3.6, HALL + .3
    base = f.p(x, y, z)
    m.tube(base, (*base[:2], z + 1.25), .09, "metal_grey", 10)
    n = n_(20.0)                                                                # looks to the east, up
    r, s = 1.25, []
    q = lambda i, j: (base[0] + n[1] * r * i / 4 * math.cos(j) * .78 + n[0] * (.10 + .30 * (i / 4) ** 2) + n[0] * -.62 * r * i / 4 * math.sin(j),
                      base[1] - n[0] * r * i / 4 * math.cos(j) * .78 + n[1] * (.10 + .30 * (i / 4) ** 2) + n[1] * -.62 * r * i / 4 * math.sin(j),
                      z + 1.35 + .78 * r * i / 4 * math.sin(j) + .22 * (i / 4) ** 2)
    k = 20
    for i in range(1, 5):
        for j in range(k):
            a, b = 2 * math.pi * j / k, 2 * math.pi * (j + 1) / k
            m.double([q(i - 1, a), q(i, a), q(i, b), q(i - 1, b)] if i > 1 else [q(0, a), q(1, a), q(1, b)], "white")
    m.tube((*base[:2], z + 1.20), q(0, 0), .10, "metal_grey", 10)
    tip = (base[0] + n[0] * 1.0, base[1] + n[1] * 1.0, z + 2.0)
    for j in (.6, 2.6, 4.7):
        m.tube(q(4, j), tip, .014, "metal_grey", 5)
    m.tube(tip, (tip[0] - n[0] * .14, tip[1] - n[1] * .14, tip[2] - .10), .05, "metal_grey", 8)
    for sgn in (1, -1):
        g = side(m, WINGS[0], 0)
        for i, b in enumerate((12.6, 14.0)):
            a = sgn * 10.55 if sgn > 0 else -11.45
            pc.ac_unit(g, a + sgn * .35 * i, b, Z + .05, .95, .75, 1.15, 1, G)


def apron(m, ca, cb):
    """Pavement of 1.3 m around the building, one level, no overlaps."""
    k, w, z = 1.3 / math.cos(math.pi / 6), 1.3, Z + .06
    put = lambda q: m.flat(q, z, "cgab_anden", skirt=.40)
    b0 = DC / 2 + R * math.cos(math.pi / 6) + .60                               # foot of the screens of the halls
    a0 = DC * math.cos(math.pi / 6) + R / 2
    put([pt(WINGS[0], a, b) for a, b in ((a0, b0), (-a0, b0), (-a0 - .75, b0 + w), (a0 + .75, b0 + w))])
    for c, first, turn, sgn in ((ca, -100.2, -60, 1), (cb, -40.2, 60, -1)):
        v = lambda i, r=R: pt(first + turn * i, 0, r, c)
        near = WINGS[1] if sgn > 0 else WINGS[2]
        put([v(1), v(0), pt(WINGS[0], sgn * a0, b0), pt(WINGS[0], sgn * (a0 + .75), b0 + w), v(1, R + k)])
        put([v(2), v(1), v(1, R + k), v(2, R + k)])
        put([pt(near, -sgn * 9.88, 9.5), pt(near, -sgn * 9.88, OUT + w), v(2, R + k), v(2), v(3)])
        put([pt(near, -sgn * 9.88, OUT - .04), pt(near, -sgn * 9.88, OUT + w), pt(near, sgn * (HW + 1.5), OUT + w), pt(near, sgn * (HW + 1.5), OUT - .04)])
        put([pt(WINGS[0], sgn * 9.88, 9.5), pt(WINGS[0], sgn * 9.88, b0 + .02), pt(WINGS[0], sgn * (a0 - R), b0 + .02), v(-1), v(-2)])


# ---------------------------------------------------------------------------------- small buildings of the car park
def north(m):
    """Walled yard with two rooms and the grey-roofed building beside it (ground at z 14)."""
    z, wall = 14.0, "cgab_gris"
    o, h = (-316.3, -342.5), 2.3
    A, B = -23.6, 66.4                                                          # directions of its short and long sides, degrees from +s towards +t
    u, v = n_(A), n_(B)
    q = lambda a, b: (o[0] + u[0] * a + v[0] * b, o[1] + u[1] * a + v[1] * b)
    hu, hv = 4.7, 7.8
    out, inn = [q(-hu, -hv), q(hu, -hv), q(hu, hv), q(-hu, hv)], [q(-hu + .16, -hv + .16), q(hu - .16, -hv + .16), q(hu - .16, hv - .16), q(-hu + .16, hv - .16)]
    m.prism(out, z + F0, z + h, wall, G, holes=[inn])
    m.flat(inn, z + .06, "cgab_anden")
    for b0, b1, d in ((-5.8, -3.5, 1), (3.9, 6.2, -1)):                         # rooms with white flat roofs
        plan = [q(-2.5, b0), q(4.5, b0), q(4.5, b1), q(-2.5, b1)]
        m.prism([q(-2.35, b0 + .15), q(4.35, b0 + .15), q(4.35, b1 - .15), q(-2.35, b1 - .15)], z, z + 2.66, W)
        pc.parapet_roof(m, plan, z + 2.62, z + 2.86, W, "cgab_cubierta", "soffit", G, .12, .10)
        g = side(m, B if d > 0 else B + 180, (b1 if d > 0 else -b0) - .15, o)
        for a in (-1.6, 1.4):
            pc.door(g.at(0, .10, z + .06), a - .45, a + .45, 2.1, 1, "cgab_puerta", "cgab_marco", None, .06)
    g = side(m, B, hv, o)                                                       # gate of the yard, towards the road
    g.box(-4.1, -2.9, -.02, .03, z + .06, z + 2.10, "cgab_puerta")
    for a in (-4.12, -2.88):
        g.box(a - .04, a + .04, -.02, .05, z + .04, z + 2.16, "cgab_marco")
    # building with the grey roof
    e = [(-314.0, -350.9), (-306.4, -347.6), (-303.0, -356.6), (-311.0, -359.8)]
    pc.parapet_roof(m, e, z + 2.75, z + 3.2, W, "cgab_teja", "soffit", G, .30, .22)
    c = geom.ccw(e)
    for i in range(4):
        p, r = c[i], c[(i + 1) % 4]
        d = math.dist(p, r)
        f = pc.Frame(m, p, ((r[0] - p[0]) / d, (r[1] - p[1]) / d))
        road = (r[0] + p[0]) / 2 > -306                                         # side of the road: door and window
        holes = [(7.6, 8.6, z + .05, z + 2.15), (1.2, 3.2, z + 1.0, z + 2.1), (4.4, 6.4, z + 1.0, z + 2.1)] if road else []
        pc.wall(f, 0, d, z + F0, z + 2.75, wall, holes, .15)
        if road:
            pc.door(f.at(0, 0, z + .05), 7.6, 8.6, 2.1, 1, "cgab_puerta", "cgab_marco", None, .06)
            f.panel(7.6, 8.6, z + .05, z + 2.15, -.14, "cgab_puerta")
            for w in holes[1:]:
                pc.window(f, w, 2, (), "glass_dark", "cgab_marco", .07, .05)
                room(f, w[0] - .2, w[1] + .2, z + .5, z + 2.5, 2.2, -.16)
            pc.wall_light(f, 8.1, z + 2.42)


def build(ap, b):
    name = b["name"]
    if name == "CGAB_Norte":
        m = Mesh("Cgab_norte", name)
        north(m)
        m.done()
        return
    m = Mesh("Cgab_alas", name)
    for k in range(3):
        wing(m, k)
    ring(m)
    m.done()
    m = Mesh("Cgab_salas", name)
    ca, cb = hall(m, HALL_A, 139.8), hall(m, HALL_B, 79.8)
    equipment(m, ca, cb)
    apron(m, ca, cb)
    m.done()
    m = Mesh("Cgab_patio", name)
    yard(m)
    entrance(m)
    m.done()
