"""Narrow leaf, 2.3 m, of the gate that closes the branch of the fire station (its leaves are not visible in any picture: supposed like the others)."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("gate_leaf_base", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gate_leaf.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def build(ap):
    _m.leaf("gate_leaf_s", 2.32)
