"""One red water barrier of 1.9 m (Street View of August 2023 and satellite of December 2026: a row of them closes a file of the taxi lane)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_barrier", os.path.join(os.path.dirname(os.path.abspath(__file__)), "barrier_red.py"))
b = importlib.util.module_from_spec(_s)
_s.loader.exec_module(b)


def build(ap):
    m = Mesh("barrier_unit", PROTOTYPE + "barrier_unit")
    b.one(m, 0, "water_red")
    m.done()
