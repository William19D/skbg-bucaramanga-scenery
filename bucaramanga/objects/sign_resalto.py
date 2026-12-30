"""Bump ahead, orange diamond (Street View of August 2023)."""
import importlib.util
import os

from aptkit.mesh import PROTOTYPE, Mesh

_s = importlib.util.spec_from_file_location("skbg_diamond", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sign_diamond.py"))
d = importlib.util.module_from_spec(_s)
_s.loader.exec_module(d)


def build(ap):
    m = Mesh("sign_resalto", PROTOTYPE + "sign_resalto")
    d.diamond(m, "sign_amber")
    d.bump(m)
    m.done()
