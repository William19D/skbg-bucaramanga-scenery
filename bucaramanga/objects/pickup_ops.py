"""Yellow-orange double-cab pick-up of the apron, 5.05 m (video of 22 December 2026, seconds 274 to 277): slanted black stripes under the windows, red and white squares on the rear door,
black chevrons on the front bumper. The white lettering of the front door is not legible and is left out."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_vehiculo", os.path.join(os.path.dirname(os.path.abspath(__file__)), "vehiculo.py"))
v = importlib.util.module_from_spec(_s)
_s.loader.exec_module(v)


def build(ap):
    m = Mesh("pickup_ops", PROTOTYPE + "pickup_ops")
    B, r = "pickup_yellow", v.ring
    v.loft(m, [(-2.42, r(.78, .48, .88, .78, .88, 1.12, .85, 1.18, 0)), (-.90, r(.78, .42, .895, .78, .89, 1.12, .85, 1.19, 0)), (1.12, r(.78, .42, .90, .78, .885, 1.10, .80, 1.21)),
               (1.70, r(.77, .42, .90, .78, .87, 1.08, .72, 1.18)), (2.20, r(.74, .44, .87, .78, .83, 1.04, .67, 1.14)), (2.42, r(.70, .48, .82, .78, .78, .99, .62, 1.07))], B)
    # bumpers, grille, lamps
    m.hexa([(-.86, 2.28, .40), (.86, 2.28, .40), (.74, 2.58, .40), (-.74, 2.58, .40)], [(-.88, 2.28, .66), (.88, 2.28, .66), (.76, 2.60, .66), (-.76, 2.60, .66)], B)
    m.hexa([(-.74, 2.36, .66), (.74, 2.36, .66), (.60, 2.50, .66), (-.60, 2.50, .66)], [(-.62, 2.36, .99), (.62, 2.36, .99), (.56, 2.46, .99), (-.56, 2.46, .99)], "void")
    m.box(-.58, .58, 2.44, 2.50, .80, .86, "hub")
    v.chevrons(m, 2.60, .43, .64, .72, "body_black", 4, .003)
    for s in (-1, 1):
        q = [(s * .60, 2.49, .74), (s * .82, 2.39, .74), (s * .80, 2.36, .98), (s * .60, 2.46, .98)]
        m.face(q[::-1] if s > 0 else q, "lens_clear")
        q = [(s * .826, 2.39, .76), (s * .878, 2.16, .76), (s * .862, 2.16, .97), (s * .805, 2.36, .97)]
        m.face(q[::-1] if s > 0 else q, "lens_amber")
        q = [(s * .885, -2.425, .74), (s * .70, -2.427, .74), (s * .70, -2.427, 1.08), (s * .885, -2.425, 1.08)]
        m.face(q[::-1] if s > 0 else q, "lens_red")
        v.stripes(m, s * .892, s, -2.38, 1.16, 1.02, 1.12, "body_black", .24, .08, .004)
        for i in range(4):                                                              # red and white squares on the rear door
            for j in range(4):
                y, z = -.62 + .095 * i, .60 + .095 * j
                q = [(s * .902, y, z), (s * .902, y + .095, z), (s * .902, y + .095, z + .095), (s * .902, y, z + .095)]
                m.face(q if s > 0 else q[::-1], "stripe_red" if (i + j) % 2 else "body_white")
        for y in (1.58, -1.45):
            v.arch(m, s * .901, y, .45, .40, s, .44)
            v.wheel(m, s * .905, y, .375, .24, s)
        for y in (1.10, .18, -.78):                                                       # door gaps
            q = [(s * .9025, y - .006, .50), (s * .9025, y + .006, .50), (s * .896, y + .006, 1.02), (s * .896, y - .006, 1.02)]
            m.face(q if s > 0 else q[::-1], "body_black")
        for y in (.32, -.62):
            m.box(min(s * .90, s * .925), max(s * .90, s * .925), y, y + .16, .93, .96, "body_black")
        m.box(min(s * .78, s * 1.05), max(s * .78, s * 1.05), 1.00, 1.10, 1.16, 1.34, "body_black")
    # load bed: a dark well inside the rails
    m.box(-.76, .76, -2.34, -.98, 1.18, 1.196, "void")
    m.box(-.90, .90, -2.52, -2.40, .46, .62, "hub")
    # cabin
    lo = [(-.86, -.90, 1.15), (.86, -.90, 1.15), (.845, 1.14, 1.17), (-.845, 1.14, 1.17)]
    hi = [(-.67, -.80, 1.69), (.67, -.80, 1.69), (.65, .52, 1.69), (-.65, .52, 1.69)]
    m.hexa(lo, hi, B)
    m.hexa(hi, [(-.59, -.72, 1.745), (.59, -.72, 1.745), (.57, .42, 1.745), (-.57, .42, 1.745)], B)
    mix = lambda a, b, k: tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
    def pane(c, u0, u1, v0, v1, n, mat="glass_black"):
        """c: corners low-a, low-b, high-b, high-a seen from outside."""
        P = lambda u, w: tuple(q + d * .006 for q, d in zip(mix(mix(c[0], c[1], u), mix(c[3], c[2], u), w), n))
        m.face([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], mat)
    pane((lo[2], lo[3], hi[3], hi[2]), .06, .94, .06, .93, (0, .6, .8))
    pane((lo[0], lo[1], hi[1], hi[0]), .10, .90, .18, .88, (0, -1, .2))
    pane((lo[1], lo[2], hi[2], hi[1]), .075, .405, .12, .88, (1, 0, .35))
    pane((lo[1], lo[2], hi[2], hi[1]), .455, .845, .12, .88, (1, 0, .35))
    pane((lo[3], lo[0], hi[0], hi[3]), .155, .545, .12, .88, (-1, 0, .35))
    pane((lo[3], lo[0], hi[0], hi[3]), .595, .925, .12, .88, (-1, 0, .35))
    m.tube((-.55, -1.02, 1.18), (-.55, -1.02, 1.80), .022, "body_black", 8)
    m.tube((-.55, -1.02, 1.80), (-.55, -1.02, 1.93), .065, "lens_amber", 12, .055)
    m.done(35)
