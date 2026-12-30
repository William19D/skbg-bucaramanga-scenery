"""Blue-grey lamp of the garden beside the tower, 9.5 m, one arm towards +y (Street View of August 2023)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_farolas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "farolas.py"))
farolas = importlib.util.module_from_spec(_s)
_s.loader.exec_module(farolas)


def build(ap):
    m = Mesh("lamp_garden", PROTOTYPE + "lamp_garden")
    farolas.lamp(m, 9.5, 1.7, (90,), "pole_bluegrey", "pole_bluegrey")
    m.done(35)
