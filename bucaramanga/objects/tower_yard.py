"""Telecommunication tower beside the north road, 28 m, bands of red and grey (uv 233.0, -197.1)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_antenas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "antenas.py"))
antenas = importlib.util.module_from_spec(_s)
_s.loader.exec_module(antenas)


def build(ap):
    m = Mesh("tower_yard", PROTOTYPE + "tower_yard")
    antenas.lattice(m, 28.0, 3.4, 1.5, ("ant_red", "ant_white", "ant_red", "ant_white", "ant_red", "ant_white", "ant_red"), ((17.5, 300, .45), (21.0, 40, .4)), ((19.6, 1.7), (25.8, 1.5)), .9)
    m.done(35)
