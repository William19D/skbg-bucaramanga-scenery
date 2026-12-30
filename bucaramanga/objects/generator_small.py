"""Small yellow generator on two wheels, 1.1 m (video of December 2026, apron)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_vehiculo", os.path.join(os.path.dirname(os.path.abspath(__file__)), "vehiculo.py"))
v = importlib.util.module_from_spec(_s)
_s.loader.exec_module(v)


def build(ap):
    m = Mesh("generator_small", PROTOTYPE + "generator_small")
    for s in (-1, 1):
        v.wheel(m, s * .40, -.32, .17, .09, s, 4)
        m.pipe([(s * .27, -.52, .22), (s * .27, -.52, .74), (s * .27, .50, .74), (s * .27, .50, .22), (s * .27, -.52, .22)], .018, "body_black", 6)
        m.tube((s * .27, .46, .22), (s * .27, .46, .0), .02, "body_black", 6)
    m.tube((-.36, -.32, .17), (.36, -.32, .17), .018, "body_black", 6)
    m.box(-.25, .25, -.46, .44, .24, .56, "gen_yellow")
    m.box(-.22, .22, -.40, .30, .56, .70, "body_black")
    m.box(-.20, .20, .441, .47, .30, .50, "light_grey")
    m.pipe([(-.27, .50, .70), (-.27, .92, .80), (.27, .92, .80), (.27, .50, .70)], .018, "body_black", 6)
    m.done(35)
