"""Yellow diamond with two lines that come together (road narrows), white post, on the lawn between the lane of the terminal and the access road (Street View of August 2023)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_diamond", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sign_diamond.py"))
d = importlib.util.module_from_spec(_s)
_s.loader.exec_module(d)


def build(ap):
    m = Mesh("sign_narrow", PROTOTYPE + "sign_narrow")
    d.diamond(m, "sign_amber")
    for g in (-1, 1):
        p = [(.20 * g, 2.13), (.20 * g, 2.30), (.09 * g, 2.44), (.09 * g, 2.60)]
        for (x0, z0), (x1, z1) in zip(p, p[1:]):
            m.face([(x0 + .028, .018, z0), (x0 - .028, .018, z0), (x1 - .028, .018, z1), (x1 + .028, .018, z1)], "ink_black")
    m.done()
