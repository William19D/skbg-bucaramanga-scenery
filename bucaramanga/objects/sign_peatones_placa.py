"""Pedestrians, lime diamond of .60 m with a small arrow plate below it: beside the front stairs of the terminal (Street View of August 2023; the arrow is read as pointing down to the crossing)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_diamond", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sign_diamond.py"))
d = importlib.util.module_from_spec(_s)
_s.loader.exec_module(d)


def build(ap):
    m = Mesh("sign_peatones_placa", PROTOTYPE + "sign_peatones_placa")
    d.diamond(m, "sign_lime", .425, 2.72)
    d.walker(m, .425, 2.72)
    m.box(-.165, .165, -.004, .012, 1.86, 2.27, "sign_lime")
    y = .016
    for q in ([(.075, 2.185), (.105, 2.155), (-.025, 2.025), (-.055, 2.055)], [(-.10, 1.945), (-.10, 2.085), (.04, 1.945)]):
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))
        m.face([(x, y, z) for x, z in (q[::-1] if area > 0 else q)], "ink_black")
    m.done()
