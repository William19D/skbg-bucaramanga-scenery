"""Slim telecommunication tower, 26 m, grey (uv 256.8, -187.2 and 262.0, -172.1)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_antenas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "antenas.py"))
antenas = importlib.util.module_from_spec(_s)
_s.loader.exec_module(antenas)


def build(ap):
    m = Mesh("tower_slim", PROTOTYPE + "tower_slim")
    antenas.lattice(m, 26.0, 2.1, .9, ("pole_grey", "ant_white", "pole_grey", "ant_white", "ant_red"), ((13.5, 210, .4), (17.0, 330, .35)), ((22.6, 1.3), (25.2, 1.1)), .8, .045)
    m.done(35)
