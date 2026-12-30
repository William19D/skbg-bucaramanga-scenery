"""Height of the ground of SKBG over the aprons (1,189 m): the same table for the models, the grass, the fence and the mesh. Written by tools/relieve.py."""
import bisect
import json
import os

_G = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "terrain_grid.json"), encoding="utf-8"))
_T, _S, _Z = _G["t"], _G["s"], _G["z_cm"]


def ground_z(t, s):
    """Each cell is two triangles, split from (t0, s0) to (t1, s1), like in the mesh."""
    t, s = min(max(t, _T[0]), _T[-1]), min(max(s, _S[0]), _S[-1])
    i, j = min(max(bisect.bisect_right(_T, t) - 1, 0), len(_T) - 2), min(max(bisect.bisect_right(_S, s) - 1, 0), len(_S) - 2)
    x, y = (t - _T[i]) / (_T[i + 1] - _T[i]), (s - _S[j]) / (_S[j + 1] - _S[j])
    a, b, c, e = _Z[i][j], _Z[i + 1][j], _Z[i][j + 1], _Z[i + 1][j + 1]
    return (a * (1 - y) + c * (y - x) + e * x if y >= x else a * (1 - x) + b * (x - y) + e * y) / 100
