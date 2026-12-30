"""White box truck with the letters GCG, 6.4 m (video of 22 December 2026, second 290, behind the pier; the letters are the ones that are read)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_vehiculo", os.path.join(os.path.dirname(os.path.abspath(__file__)), "vehiculo.py"))
v = importlib.util.module_from_spec(_s)
_s.loader.exec_module(v)

from aptkit import pieces as pc


def build(ap):
    m = Mesh("truck_gcg", PROTOTYPE + "truck_gcg")
    B, r = "body_white", v.ring
    v.loft(m, [(1.55, r(.94, .52, .98, 1.0, .96, 1.62, .84, 2.22, 0)), (2.88, r(.94, .52, .98, 1.0, .95, 1.62, .80, 2.22, 0)), (3.20, r(.92, .52, .96, 1.0, .93, 1.34, .88, 1.42, 0)), (3.24, r(.88, .54, .93, .98, .90, 1.28, .85, 1.36, 0))], B)
    m.face([(.84, 3.200, 1.462), (-.84, 3.200, 1.462), (-.76, 2.916, 2.172), (.76, 2.916, 2.172)], "glass_black")
    m.box(-.96, .96, 3.18, 3.34, .42, .68, "body_white")
    m.box(-.62, .62, 3.22, 3.245, .92, 1.14, "void")
    m.box(-.42, .42, -3.10, 2.9, .52, .74, "body_black")
    m.box(-1.08, 1.08, -3.15, 1.42, .82, 2.98, "body_white", "body_white")
    m.box(-1.10, 1.10, -3.17, 1.44, .80, .88, "hub")
    for s in (-1, 1):
        for q in ([(s * .982, 1.72, 1.32), (s * .980, 2.78, 1.32), (s * .966, 2.78, 1.62), (s * .970, 1.72, 1.62)], [(s * .970, 1.72, 1.62), (s * .966, 2.78, 1.62), (s * .860, 2.70, 2.06), (s * .884, 1.72, 2.06)]):
            m.face(q if s > 0 else q[::-1], "glass_black")
        m.tube((s * .76, 3.20, .80), (s * .76, 3.25, .80), .10, "lens_clear", 12)
        v.arch(m, s * .985, 2.45, .48, .44, s, .53)
        v.wheel(m, s * .99, 2.45, .40, .26, s, 5)
        v.wheel(m, s * 1.00, -1.75, .40, .46, s, 5)
        m.box(min(s * .98, s * 1.16), max(s * .98, s * 1.16), 2.86, 2.94, 1.30, 1.72, "body_black")
        f = pc.Frame(m, (s * 1.08, 0), (0, s))
        f.text("GCG", .52, 0, 2.20, "sign_blue", .012, bold=.010)
        m.box(min(s * .98, s * 1.08), max(s * .98, s * 1.08), -3.17, -3.15, 1.0, 1.25, "lens_red")
    m.done(35)
