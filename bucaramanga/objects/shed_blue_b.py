"""Second shed of the meadow of the air traffic building, 8.3 x 6.9 m, blue roof with a white edge (satellite 2026); height, walls and door supposed."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("shed_base", os.path.join(os.path.dirname(os.path.abspath(__file__)), "shed_blue_a.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def build(ap):
    _m.shed("shed_blue_b", 6.9, 8.3, ((1.0, "shed_blue"),), "xy")
