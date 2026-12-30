"""Small white bus with yellow and black stripes on the bumper, 7.4 m (video of 22 December 2026, second 290: seen from the front, under the pier; its sides are not seen and stay plain)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_vehiculo", os.path.join(os.path.dirname(os.path.abspath(__file__)), "vehiculo.py"))
v = importlib.util.module_from_spec(_s)
_s.loader.exec_module(v)


def build(ap):
    m = Mesh("bus_white", PROTOTYPE + "bus_white")
    B, r = "body_white", v.ring
    v.loft(m, [(-3.70, r(1.02, .42, 1.06, .90, 1.02, 2.50, .86, 2.82)), (-3.45, r(1.08, .36, 1.12, .90, 1.09, 2.58, .92, 2.90)), (3.10, r(1.08, .36, 1.12, .90, 1.09, 2.58, .92, 2.90)),
               (3.50, r(1.04, .36, 1.09, .90, 1.03, 2.52, .84, 2.82)), (3.72, r(.96, .38, 1.02, .90, .92, 2.20, .74, 2.66))], B)
    m.hexa([(-1.06, 3.40, .34), (1.06, 3.40, .34), (.94, 3.84, .34), (-.94, 3.84, .34)], [(-1.07, 3.40, .74), (1.07, 3.40, .74), (.96, 3.85, .74), (-.96, 3.85, .74)], "gen_yellow")
    v.chevrons(m, 3.852, .37, .71, .92, "body_black", 5, .003)
    m.face([(.90, 3.742, 1.02), (-.90, 3.742, 1.02), (-.84, 3.732, 2.16), (.84, 3.732, 2.16)], "glass_black")
    m.face([(.72, 3.735, 2.24), (-.72, 3.735, 2.24), (-.66, 3.72, 2.52), (.66, 3.72, 2.52)], "void")
    m.face([(.40, 3.742, 2.31), (-.40, 3.742, 2.31), (-.40, 3.733, 2.46), (.40, 3.733, 2.46)], "lamp_exit")
    for s in (-1, 1):
        m.tube((s * .74, 3.70, .88), (s * .74, 3.79, .88), .11, "lens_clear", 14)
        m.tube((s * .94, 3.62, .90), (s * .94, 3.74, .90), .07, "lens_amber", 10)
        q = [(s * 1.118, -3.30, 1.42), (s * 1.118, 2.55, 1.42), (s * 1.106, 2.55, 2.38), (s * 1.106, -3.30, 2.38)]
        m.face(q if s > 0 else q[::-1], "glass_black")
        for i in range(1, 5):
            y = -3.30 + 5.85 * i / 5
            q = [(s * 1.121, y - .03, 1.42), (s * 1.121, y + .03, 1.42), (s * 1.109, y + .03, 2.38), (s * 1.109, y - .03, 2.38)]
            m.face(q if s > 0 else q[::-1], "body_black")
        for y in (2.35, -2.10):
            v.arch(m, s * 1.122, y, .54, .46, s, .40)
            v.wheel(m, s * 1.125, y, .43, .27, s, 5)
        m.box(min(s * 1.08, s * 1.32), max(s * 1.08, s * 1.32), 3.52, 3.60, 1.70, 2.12, "body_black")
        m.tube((s * 1.0, 3.40, 2.05), (s * 1.15, 3.56, 2.05), .025, "body_black", 5)
        q = [(s * 1.03, -3.702, .95), (s * .88, -3.704, .95), (s * .86, -3.704, 1.35), (s * 1.02, -3.702, 1.35)]
        m.face(q[::-1] if s > 0 else q, "lens_red")
    q = [(1.121, 2.62, .52), (1.121, 3.30, .52), (1.106, 3.30, 2.40), (1.106, 2.62, 2.40)]
    m.face(q, "glass_black")
    m.face([(-.80, -3.706, 1.55), (.80, -3.706, 1.55), (.74, -3.704, 2.35), (-.74, -3.704, 2.35)], "glass_black")
    m.box(-.55, .55, -1.6, .4, 2.90, 3.10, "light_grey")
    m.done(35)
