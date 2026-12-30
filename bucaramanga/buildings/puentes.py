"""Fixed part of the five boarding bridges of SKBG: round pier (concrete plinth, white column, capital), floor, rotunda with its dark curtain and white roof, and the short neck into the pier.
The tunnel, the cabin, the wheels and the stairs move: tools/puente_movil.py makes them for X-Plane 11, X-Plane 12 draws its own.

Local frame of each bridge, shared with the moving part: origin on the axis of the rotunda, x = +v (towards the runway), y = +u (away from the tower), z over the aprons; right-handed.
Measured (research/evidence.md, bridges): centres and roof on the satellite picture of 2026 corrected of its tilt, heights on the video frame of 22 Dec 2026 and on the photo from the tower of Dec 2025.
Supposed: what the pictures do not show (inside, bolts, back of the plinth, the exact section of the cabinet beside the column)."""
import math

O, U, V = (-245.6, -8.1), (-.85477, .51902), (.51902, .85477)                   # the frame (u, v) of buildings/common.py; repeated so that the tests run without the toolkit
FLOOR = 4.20                                                                    # floor of the pier and of the rotundas
R, EAVE, CEILING, ROOF = 1.30, 1.42, 6.78, 6.86                                 # radius of the curtain and of the roof, under and upper side of the rim
# centre (u, v) of the rotunda, plane v of the wall of the pier, angles (from +v towards +u, degrees) between which the tunnel moves
BRIDGES = {1: ((23.4, -62.6), -64.0, (-15.5, 14.5)), 2: ((61.9, -62.6), -64.0, (10, 21.5)), 3: ((96.4, -62.6), -64.0, (20, 41)), 4: ((146.5, -62.6), -64.0, (6, 19)), 5: ((201.7, -62.6), -64.9, (5, 19))}
MOUTH = 47                                                                      # half of the opening for the tunnel, degrees
BACK = 123                                                                      # the curtain reaches the frame of the neck here, degrees from +v (photo from the tower: 129 on bridge 1, 116 on bridge 2)
NECK, DOOR = 1.12, 1.36                                                         # half width of the neck, and of the plate that closes the doorway of the pier around it


def F(u, v):
    return O[0] + U[0] * u + V[0] * v, O[1] + U[1] * u + V[1] * v


class Local:
    """Pieces in the frame of a bridge. `m`: mesh; `at(x, y)` gives the plan position in the scene."""

    def __init__(self, m, at):
        self.m, self.at = m, at

    def p(self, q):
        return (*self.at(q[0], q[1]), q[2])

    def face(self, q, mat, both=False):
        q = [self.p(a) for a in q]
        self.m.face(q, mat)
        if both:
            self.m.face(q[::-1], mat)

    def solid(self, lower, upper, mat, top=None, bottom=True):
        self.m.hexa([self.p(q) for q in lower], [self.p(q) for q in upper], mat, top, bottom)

    def box(self, x0, x1, y0, y1, z0, z1, mat, top=None, bottom=True):
        (x0, x1), (y0, y1), (z0, z1) = sorted((x0, x1)), sorted((y0, y1)), sorted((z0, z1))
        plan = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        self.solid([(*q, z0) for q in plan], [(*q, z1) for q in plan], mat, top, bottom)

    def tube(self, a, b, r, mat, sides=8, r2=None, caps=True):
        self.m.tube(self.p(a), self.p(b), r, mat, sides, r2, caps)

    def pipe(self, points, r, mat, sides=6):
        self.m.pipe([self.p(q) for q in points], r, mat, sides)

    def disc(self, r, z0, z1, mat, sides=36, r1=None, top=None, bottom=True, x=0.0, y=0.0):
        ring = lambda a, z: [(x + a * math.cos(2 * math.pi * i / sides), y + a * math.sin(2 * math.pi * i / sides), z) for i in range(sides)]
        self.solid(ring(r, z0), ring(r1 or r, z1), mat, top, bottom)

    def bar(self, a, b, w, h, mat):
        """Straight member of rectangular section w x h, h in the vertical plane."""
        d = [b[i] - a[i] for i in range(3)]
        k = math.hypot(d[0], d[1]) or 1e-9
        n = (-d[1] / k, d[0] / k)
        q = lambda c, i, j: (c[0] + n[0] * w / 2 * i, c[1] + n[1] * w / 2 * i, c[2] + h / 2 * j)
        self.solid([q(a, -1, -1), q(b, -1, -1), q(b, 1, -1), q(a, 1, -1)], [q(a, -1, 1), q(b, -1, 1), q(b, 1, 1), q(a, 1, 1)], mat)

    def curtain(self, r, a0, a1, z0, z1, mat, step=5.0, fold=0.0, slot=None, inside=None, x=0.0, y=0.0):
        """Roller curtain of vertical slats between two angles (degrees, counter-clockwise). fold: depth of the corrugation; slot: material of the joints; inside: material of the back."""
        n = max(1, round((a1 - a0) / step))
        at = lambda a, q: (x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a)))
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            line = [(a, r), ((a + b) / 2, r - fold), (b, r)] if fold else [(a, r), (b, r)]
            for (c, rc), (d, rd) in zip(line, line[1:]):
                self.face([(*at(c, rc), z0), (*at(d, rd), z0), (*at(d, rd), z1), (*at(c, rc), z1)], mat)
            if slot and i:
                w = math.degrees(.007 / r)
                self.face([(*at(a - w, r + .003), z0), (*at(a + w, r + .003), z0), (*at(a + w, r + .003), z1), (*at(a - w, r + .003), z1)], slot)
            if inside:
                self.face([(*at(b, r - fold - .02), z0), (*at(a, r - fold - .02), z0), (*at(a, r - fold - .02), z1), (*at(b, r - fold - .02), z1)], inside)
        if inside:                                                              # the two free edges
            p, q = r - fold - .02, r
            self.face([(*at(a0, p), z0), (*at(a0, q), z0), (*at(a0, q), z1), (*at(a0, p), z1)], mat)
            self.face([(*at(a1, q), z0), (*at(a1, p), z0), (*at(a1, p), z1), (*at(a1, q), z1)], mat)


def build(ap, b):
    from aptkit import mesh
    from aptkit import pieces as pc
    n = int(b["name"].rsplit("_", 1)[1])
    (u0, v0), wall, (lo, hi) = BRIDGES[n]
    at = lambda x, y: F(u0 + y, v0 + x)
    m = mesh.Mesh(f"Puente_{n}_pilar", b["name"])
    L = Local(m, at)
    # ------------------------------------------------------------ plinth, column, capital
    s, c = .97, .06
    plan = lambda e: [(-e, -e), (e, -e), (e, e), (-e, e)]
    L.solid([(*q, pc.FOUNDATION) for q in plan(s)], [(*q, 1.12 - c) for q in plan(s)], "concrete", bottom=False)
    L.solid([(*q, 1.12 - c) for q in plan(s)], [(*q, 1.12) for q in plan(s - c)], "concrete", bottom=False)
    L.disc(.71, 1.12, 1.19, "bridge_white", 24, bottom=False)
    L.disc(.71, 1.19, 1.34, "bridge_white", 24, r1=.50, bottom=False)
    for i in range(12):
        a = math.radians(30 * i + 15)
        L.tube((.66 * math.cos(a), .66 * math.sin(a), 1.185), (.66 * math.cos(a), .66 * math.sin(a), 1.26), .022, "steel", 6)
    L.disc(.50, 1.30, 3.20, "bridge_white", 28, bottom=False)
    L.disc(.50, 3.20, 3.62, "bridge_white", 28, r1=.78, bottom=False)
    L.disc(.78, 3.62, 3.90, "bridge_white", 28)
    # ------------------------------------------------------------ floor and beams of the rotunda
    L.disc(1.34, 3.90, 4.10, "bridge_beige", 36)
    L.disc(1.41, 4.10, FLOOR, "bridge_strip", 36, top="bridge_floor")
    # ------------------------------------------------------------ cabinet with the cables of the bridge, on its own post beside the column
    y0, y1, x0, x1 = -1.60, -.97, .02, .36
    L.box(x0 - .06, x1 + .06, -1.48, -1.08, pc.FOUNDATION, .12, "concrete", bottom=False)
    L.box(.12, .28, -1.40, -1.18, .12, 1.80, "bridge_white")
    L.box(x0 + .03, x1 - .03, y0 + .06, y1 - .06, 1.78, 2.06, "metal_grey")
    L.box(x0, x1, y0, y1, 2.05, 3.58, "bridge_white")
    L.box(x1, x1 + .012, y0 + .05, y1 - .05, 2.12, 3.50, "bridge_strip")
    L.box(x1 + .012, x1 + .03, y1 - .14, y1 - .10, 2.75, 2.90, "metal_dark")
    L.box(.16, .24, -1.20, -.44, 2.60, 2.68, "metal_grey")
    for i, (y, d) in enumerate(((-.90, 1.70), (-.82, 2.10), (-.74, 1.35))):
        n_ = 9
        a, e = (.30, y1 - .02, 3.50), (.34 + .05 * i, y + .26, 3.93)
        L.pipe([(a[0] + (e[0] - a[0]) * j / n_, a[1] + (e[1] - a[1]) * j / n_, a[2] + (e[2] - a[2]) * j / n_ - d * (1 - (2 * j / n_ - 1) ** 2)) for j in range(n_ + 1)], .024, "rubber", 5)
    for y in (-1.45, -1.28, -1.11):
        L.pipe([(.19, y, 3.57), (.19, y, 3.74), (.24, y + .20, 3.86), (.30, y + .42, 3.92)], .022, "rubber", 5)
    m.done(30)
    # ------------------------------------------------------------ curtain and roof
    m = mesh.Mesh(f"Puente_{n}_rotonda", b["name"])
    L = Local(m, at)
    z0, z1 = FLOOR - .01, CEILING + .01
    for a, e in ((hi + MOUTH, BACK), (-BACK, lo - MOUTH)):
        L.curtain(R, a, e, z0, z1, "bridge_curtain_dark", 5.0, .018, inside="bridge_curtain_dark")
        for q in (a, e):
            w = math.radians(q)
            L.tube((R * math.cos(w), R * math.sin(w), z0), (R * math.cos(w), R * math.sin(w), z1), .024, "bridge_rim", 6)
    L.disc(EAVE, CEILING, CEILING + .05, "bridge_rim", 48)
    L.disc(EAVE + .01, CEILING + .05, ROOF, "bridge_roof", 48, bottom=True)
    L.disc(EAVE + .01, ROOF, ROOF + .06, "bridge_roof", 48, r1=.30, bottom=False)
    L.disc(.09, ROOF + .05, ROOF + .15, "bridge_rim", 12, bottom=False)
    L.disc(.34, CEILING - .05, CEILING - .005, "lamp_white", 20)
    m.done(30)
    # ------------------------------------------------------------ neck into the pier
    m = mesh.Mesh(f"Puente_{n}_cuello", b["name"])
    L = Local(m, at)
    t0, t1, x0, x1 = 3.95, 6.79, wall - v0, R * math.cos(math.radians(BACK)) + .02

    def link(a, e, W):
        """Floor, roof and side walls between two planes x."""
        L.box(a, e, -W, W, t0, FLOOR - .012, "bridge_beige")
        L.box(a, e, .10 - W, W - .10, FLOOR - .012, FLOOR - .002, "bridge_floor", bottom=False)
        L.box(a, e, -W, W, 6.45, t1, "bridge_roof")
        for g in (-1, 1):
            L.box(a, e, g * (W - .10), g * W, FLOOR - .012, 6.45, "bridge_strip")

    def plate(x, W):
        """Frame that closes the step between the doorway, or the wider link, and the neck."""
        for g in (-1, 1):
            L.box(x - .03, x + .04, g * (NECK - .02), g * W, t0 - .03, t1 + .03, "bridge_white")
        L.box(x - .03, x + .04, .02 - NECK, NECK - .02, t1 - .01, t1 + .03, "bridge_white")

    if n == 5:                                                                  # the wall stands 0.9 m further back: a wider link first (satellite picture of 2026)
        link(x0 - .06, -1.42, DOOR - .02)
        plate(x0 + .01, DOOR + .03)
        plate(-1.42, DOOR)
        link(-1.45, x1, NECK)
    else:
        plate(x0 + .01, DOOR)
        link(x0 - .06, x1, NECK)
    for g in (-1, 1):                                                           # posts where the curtain ends
        L.box(x1 - .02, x1 + .07, g * (NECK - .12), g * (NECK + .012), t0 + .02, CEILING + .01, "bridge_strip")
    L.box(-1.24, -.94, -.55, .55, 6.42, 6.451, "lamp_white")
    m.done(30)
