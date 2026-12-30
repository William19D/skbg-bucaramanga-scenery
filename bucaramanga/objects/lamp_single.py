"""Lamp of the car park, 9.5 m, one curved arm towards +y (Street View of August 2023)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_farolas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "farolas.py"))
farolas = importlib.util.module_from_spec(_s)
_s.loader.exec_module(farolas)


def build(ap):
    m = Mesh("lamp_single", PROTOTYPE + "lamp_single")
    farolas.lamp(m, 9.5, 2.0, (90,))
    m.done(35)
