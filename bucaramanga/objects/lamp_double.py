"""Lamp of the avenue, 9.5 m, two curved arms (Street View of August 2023)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_farolas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "farolas.py"))
farolas = importlib.util.module_from_spec(_s)
_s.loader.exec_module(farolas)


def build(ap):
    m = Mesh("lamp_double", PROTOTYPE + "lamp_double")
    farolas.lamp(m, 9.5, 1.9, (0, 180))
    m.done(35)
