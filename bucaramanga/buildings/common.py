"""Shared by the buildings of SKBG.

Frame of the main apron and the terminal (u, v), metres: u along the terminal from the tower towards the east yard (bearing 100.7 true), v towards the runway (bearing 190.7 true),
z over the aprons (1,189 m). (u, v, z) is a mirrored system: never write faces with it by hand; use the frames below, whose outside is always right.

Levels measured in research/evidence.md: aprons 0, main floor of the terminal and of the pier 3.6, road in front 3.45 (falls to 2.0 at u 217 and to 1.4 at the west loop), car park 3.5."""
import math
import os

from aptkit import geom, pieces as pc

F0 = pc.FOUNDATION
O, U, V = (-245.6, -8.1), (-.85477, .51902), (.51902, .85477)
MAIN = 3.6                                                                      # main floor: check-in hall, departures, pier, front pavement
DIN = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"               # Blender's own font without it
DIN = DIN if os.path.exists(DIN) else None
HERE = os.path.dirname(os.path.abspath(__file__))


def F(u, v):
    """(u, v) -> (t, s)"""
    return O[0] + U[0] * u + V[0] * v, O[1] + U[1] * u + V[1] * v


def FF(*q):
    return [F(*p) for p in q]


def UV(t, s):
    """(t, s) -> (u, v)"""
    return (t - O[0]) * U[0] + (s - O[1]) * U[1], (t - O[0]) * V[0] + (s - O[1]) * V[1]


def _ground():
    path = os.path.join(os.path.dirname(HERE), "terrain.py")
    scope = {"__name__": "terrain", "__file__": path}
    with open(path, encoding="utf-8") as f:
        exec(compile(f.read(), path, "exec"), scope)
    return scope["ground_z"]


ground_z = _ground()                                                            # height of the ground at (t, s)
ground_uv = lambda u, v: ground_z(*F(u, v))


# ---------------------------------------------------------------------------------- façades in the frame of the terminal
# Frame.p(a, b, z): a to the right seen from outside, b outwards. The names say where the wall looks; `origin` moves a = 0
def apron(m, v, z=0.0):
    """Wall at v that looks at the apron (+v): a = u."""
    return pc.Frame(m, F(0, v), U, z)


def land(m, v, z=0.0):
    """Wall at v that looks at the road (-v): a = -u."""
    return pc.Frame(m, F(0, v), (-U[0], -U[1]), z)


def east(m, u, z=0.0):
    """Wall at u that looks east (+u, away from the tower): a = -v."""
    return pc.Frame(m, F(u, 0), (-V[0], -V[1]), z)


def west(m, u, z=0.0):
    """Wall at u that looks west (-u, towards the tower): a = v."""
    return pc.Frame(m, F(u, 0), V, z)


def ubox(m, u0, u1, v0, v1, z0, z1, mat, top=None, bottom=True):
    """Box with its sides along u and v."""
    (u0, u1), (v0, v1) = sorted((u0, u1)), sorted((v0, v1))
    apron(m, 0).box(u0, u1, v0, v1, z0, z1, mat, top)


def uprism(m, outline, z0, z1, mat, top=None, bottom=False, holes=()):
    """Vertical extrusion of an outline [(u, v), ...]."""
    m.prism(FF(*outline), z0, z1, mat, top, bottom, holes=[FF(*h) for h in holes])


def against(m, outline, side, z0, z1, mat, top=None, bottom=False):
    """uprism without the one side ((u, v), (u, v)) that leans on a wall of another group: nobody sees it, and it would lie in one plane with that wall."""
    gone, ring = set(FF(*side)), geom.ccw(FF(*outline))
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if {a, b} != gone:
            m.face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mat)
    m.flat(FF(*outline), z1, top or mat)
    if bottom:
        m.flat(FF(*outline), z0, mat, up=False)


def open_end(f, section, end, a0, a1, mat, top=None):
    """Frame.extrude without its side at b = end, which touches a floor or a wall of another group."""
    s = geom.ccw(section)
    for (b0, z0), (b1, z1) in zip(s, s[1:] + s[:1]):
        if abs(b0 - end) > 1e-6 or abs(b1 - end) > 1e-6:
            f.face([(a0, b0, z0), (a1, b0, z0), (a1, b1, z1), (a0, b1, z1)], top if top and b1 < b0 - 1e-6 and abs(z1 - z0) < 1e-3 else mat)
    for tri in geom.triangulate(s):
        f.face([(a0, *q) for q in tri], mat)
        f.face([(a1, *q) for q in tri][::-1], mat)


def utube(m, a, b, radius, mat, sides=8, radius2=None, caps=True):
    """Tube between two points (u, v, z)."""
    m.tube((*F(*a[:2]), a[2]), (*F(*b[:2]), b[2]), radius, mat, sides, radius2, caps)


# ---------------------------------------------------------------------------------- façades in the frame of the runway (hangars, fire station, tower, CGAB)
def frames(m):
    """A(t) looks at the runway (+t), a = s; L(t) at -t, a = -s; N(s) to +s, a = -t; S(s) to -s, a = t."""
    return (lambda t: pc.Frame(m, (t, 0), (0, 1)), lambda t: pc.Frame(m, (t, 0), (0, -1)), lambda s: pc.Frame(m, (0, s), (-1, 0)), lambda s: pc.Frame(m, (0, s), (1, 0)))


# ---------------------------------------------------------------------------------- pieces
def room(f, a0, a1, z0, z1, depth=2.6, b=-.24, mat="interior_wall", lamps=1, back="interior_wall"):
    """What is seen through a window: floor, ceiling, back and side walls, one lamp. Closed, so that no daylight comes through."""
    c = b - depth
    f.panel(a0, a1, z0, z1, c, back)
    f.face([(a0, c, z0), (a0, b, z0), (a0, b, z1), (a0, c, z1)][::-1], mat)
    f.face([(a1, b, z0), (a1, c, z0), (a1, c, z1), (a1, b, z1)][::-1], mat)
    f.face([(a0, b, z0), (a1, b, z0), (a1, c, z0), (a0, c, z0)], "concrete")
    f.face([(a0, c, z1), (a1, c, z1), (a1, b, z1), (a0, b, z1)], "ceiling")
    for i in range(lamps):
        a = a0 + (a1 - a0) * (i + .5) / lamps
        pc.strip_light(f, a, c + depth * .5, z1 - .02, min(1.25, (a1 - a0) * .6))


def split(f, a, z, w=.82, h=.56, d=.30, b=.12, mat="light_grey"):
    """Outdoor unit of a split air conditioner on two brackets, round fan towards the front."""
    f.box(a, a + w, b, b + d, z, z + h, mat)
    x, y, r = a + w * .38, z + h / 2, h * .40
    f.tube((x, b + d - .01, y), (x, b + d + .012, y), r, "grille", 18)
    f.tube((x, b + d, y), (x, b + d + .02, y), r * .25, mat, 10)
    for k in (.10, w - .15):
        f.box(a + k, a + k + .05, -.06, b + d + .02, z - .06, z + .015, "metal_grey")


def grid(f, a0, a1, z0, z1, cols, rows=1, b=-.10, glass="glass_dark", bar=.055, frame="metal_white"):
    """Glass with a net of frames."""
    f.panel(a0, a1, z0, z1, b, glass)
    for i in range(cols + 1):
        x = min(max(a0 + (a1 - a0) * i / cols, a0 + bar / 2), a1 - bar / 2)
        f.box(x - bar / 2, x + bar / 2, b - .035, b + .035, z0, z1, frame)
    for i in range(rows + 1):
        z = min(max(z0 + (z1 - z0) * i / rows, z0 + bar / 2), z1 - bar / 2)
        f.box(a0, a1, b - .03, b + .03, z - bar / 2, z + bar / 2, frame)


def bar(m, a, b, w, h, mat):
    """Straight member of rectangular section between two points (t, s, z); h in the vertical plane."""
    d = [b[i] - a[i] for i in range(3)]
    k = math.hypot(d[0], d[1])
    x = (-d[1] / k, d[0] / k) if k > 1e-6 else (1.0, 0.0)
    if k > 1e-6:
        q = lambda p, i, j: (p[0] + x[0] * w / 2 * i, p[1] + x[1] * w / 2 * i, p[2] + h / 2 * j)
        m.hexa([q(a, -1, -1), q(b, -1, -1), q(b, 1, -1), q(a, 1, -1)], [q(a, -1, 1), q(b, -1, 1), q(b, 1, 1), q(a, 1, 1)], mat)
    else:
        m.box(a[0] - w / 2, a[0] + w / 2, a[1] - h / 2, a[1] + h / 2, a[2], b[2], mat)


def roof_unit(f, a, b, z, w=2.2, d=1.4, h=1.3, ducts=()):
    """Packaged air conditioner on a roof with its silver ducts: ducts = [[(a, b, z), ...], ...]."""
    pc.ac_unit(f, a, b, z, w, d, h)
    for q in ducts:
        pc.duct(f, q, .24, "duct_silver")


def logo(name, inks=None):
    """Layers of a logo of logos.json for Frame.art()."""
    from aptkit.mesh import logo_layers
    return logo_layers(os.path.join(HERE, "logos.json"), name, inks) if inks else logo_layers(os.path.join(HERE, "logos.json"), name)
