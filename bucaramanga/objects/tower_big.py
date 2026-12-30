"""Broad telecommunication tower on the hill over the access road, 33 m, red foot (uv 264.6, -160.3)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_antenas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "antenas.py"))
antenas = importlib.util.module_from_spec(_s)
_s.loader.exec_module(antenas)


def build(ap):
    m = Mesh("tower_big", PROTOTYPE + "tower_big")
    antenas.lattice(m, 33.0, 5.6, 1.4, ("ant_red", "ant_white", "ant_red", "pole_grey", "pole_grey", "ant_white", "ant_red"), ((16.0, 190, .6),), ((29.5, 1.5),), .8, .07)
    m.done(35)
