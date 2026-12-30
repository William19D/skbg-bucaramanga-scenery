"""Telecommunication tower north of the road to the taxi yard, 39 m, red and white (uv 240.8, -227.9)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_antenas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "antenas.py"))
antenas = importlib.util.module_from_spec(_s)
_s.loader.exec_module(antenas)


def build(ap):
    m = Mesh("tower_north", PROTOTYPE + "tower_north")
    antenas.lattice(m, 39.0, 4.0, 1.5, ("ant_red", "ant_white", "ant_red", "ant_white", "ant_red", "ant_white", "ant_red"), ((14.0, 230, .6), (20.5, 170, .5), (26.0, 260, .5)), ((33.0, 1.6), (37.4, 1.4)))
    m.done(35)
