"""Telecommunication tower with the big dish, 39 m, red foot and pale upper part (uv 246.3, -200.9)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_antenas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "antenas.py"))
antenas = importlib.util.module_from_spec(_s)
_s.loader.exec_module(antenas)


def build(ap):
    m = Mesh("tower_dish", PROTOTYPE + "tower_dish")
    antenas.lattice(m, 39.0, 3.9, 1.3, ("ant_red", "ant_red", "ant_white", "ant_white", "ant_red", "ant_white", "ant_red"), ((12.6, 20, 1.15), (15.8, 200, .5), (18.2, 110, .6), (24.5, 250, .45)), ((21.4, 1.9), (30.5, 1.5), (36.8, 1.4)))
    m.done(35)
