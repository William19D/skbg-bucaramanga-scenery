"""Lamp in the median of the access road, 11.6 m, two short arms (Street View of August 2023: height from two pictures)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_farolas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "farolas.py"))
farolas = importlib.util.module_from_spec(_s)
_s.loader.exec_module(farolas)


def build(ap):
    m = Mesh("lamp_road", PROTOTYPE + "lamp_road")
    farolas.lamp(m, 11.6, 1.25, (0, 180), low="pole_grey")
    m.done(35)
