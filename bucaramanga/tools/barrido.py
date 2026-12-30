"""Does a moving bridge run into anything on its way between parked and docked?   python barrido.py [BRIDGE ...]  (Python with numpy, from the folder that holds bucaramanga/ and airport-scenery/;
ten seconds a bridge: several at the same time with their names)

Every bridge is moved with the interpreter of puente_movil.py through its whole manoeuvre, for every class of aircraft and several stops, and leaves its mark in cells of
20 cm. A cone, a person or a vehicle that shares a cell with it is a FAIL, and so is the way of the tug to the nose or the place where the marshaller waits aside. The tug (2.4 m high, 2.8 m with its
lamp: measured on capture 81 of the owner) comes along the service lane from the east: below the bridges it finds parked, and up to the stand whose bridge moves.
Run it after place.py whenever something near stands 1 to 5 was moved."""
import math
import os
import runpy
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(os.path.dirname(HERE), "airport-scenery", "scripts")
WHICH = [q for q in sys.argv[1:] if len(q) < 4]
sys.argv = ["puente_movil.py", KIT, os.path.join(HERE, "airport.json"), "none"]
g = runpy.run_path(os.path.join(HERE, "tools", "puente_movil.py"), run_name="bridge")
ap = g["toolkit"]()
from aptkit import obj8  # noqa: E402

CELL, B = .2, 1 << 12
UV = lambda t, s: ((t + 245.6) * -.85477 + (s + 8.1) * .51902, (t + 245.6) * .51902 + (s + 8.1) * .85477)
pack = lambda w: ((w[:, 0] + 2048) * B + w[:, 1] + 2048) * B + w[:, 2] + 2048
cells = lambda q: np.unique(pack(np.floor(q / CELL).astype(np.int64)))


def sample(tri):
    out = []
    for a, b, c in tri:
        n = min(max(int(max(np.linalg.norm(b - a), np.linalg.norm(c - b), np.linalg.norm(a - c)) / CELL * 1.4), 1), 80)
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1))
        m = i + j <= n
        out.append(a + i[m][:, None] / n * (b - a) + j[m][:, None] / n * (c - a))
    return np.concatenate(out)


things = []
for k in ap.data["xplane"]["raw_objects"]:
    u, v = UV(*k["ts"])
    if "Puente_" in k["file"] or not (-10 < u < 260 and -64 < v < -10):
        continue
    o = obj8.Obj(ap.path(k["file"]))
    q = sample(np.concatenate([(o.verts[o.index[a:a + c], :3] @ m[:3, :3].T + m[:3, 3]).reshape(-1, 3, 3) for a, c, m in o.pose()]))
    h, w = math.radians(k["heading_true"]), ap.frame.to_world(*k["ts"])
    east, north = q[:, 0] * math.cos(h) - q[:, 2] * math.sin(h), -q[:, 2] * math.cos(h) - q[:, 0] * math.sin(h)
    o0, ex, ey = (np.array(ap.frame.to_ts(w[0] + a, w[1] + b)) for a, b in ((0, 0), (1, 0), (0, 1)))
    uu, vv = UV(*(o0 + east[:, None] * (ex - o0) + north[:, None] * (ey - o0)).T)
    things.append((os.path.basename(k["file"]), u, v, cells(np.c_[uu, vv, q[:, 1]])))
for k in ap.data["library_objects"]:                           # their files are not here: a person is a post 70 cm wide
    u, v = UV(*k["ts"])
    if -10 < u < 260 and -64 < v < -10:
        things.append((k["path"].split("/")[-1], u, v, cells(np.array([(u + .35 * math.cos(a), v + .35 * math.sin(a), z) for a in np.linspace(0, 6.28, 12) for z in np.arange(.1, 1.9, .2)]))))
room = lambda u0, u1, v0, v1, z0=.3, z1=2.9: cells(np.stack(np.meshgrid(np.arange(u0, u1, .15), np.arange(v0, v1, .15), np.arange(z0, z1, .15)), -1).reshape(-1, 3))
LANE = room(10, 243, -60.2, -57.0)
own = runpy.run_path(os.path.join(HERE, "marshallers.py"))
for q in ap.stands:
    if q["name"] in own["STANDS"]:
        (u, v), (x, y) = UV(*q["ts"]), own["ASIDE"]
        things += [("the way of the tug", u, v - 9, room(u - 1.6, u + 1.6, v - 14.3, v - 4)), ("the marshaller aside", u + x, v - y, room(u + x - .35, u + x + .35, v - y - .35, v - y + .35, .1, 1.9))]
bad = 0
for n in [q for q in g["BRIDGES"] if str(q) in WHICH or not WHICH]:
    ob, ((u0, v0), _, _), base, seen = g["Drawn"](os.path.join(HERE, "objects", "xplane", f"{g['TEXTURE']}_{n}.obj")), g["BRIDGES"][n], {}, []
    for _, _, z, dv, sill, half, name in g["CLASSES"]:
        for c in list(g["CELLS"])[::3]:
            case = g["aircraft"](n, g["where"](ap), z, g["V_START"] - c * g["CELL"] * g["STEP_LAT"] * 111320 / .9827)
            group = np.nonzero(ob.visible({a: [x] for a, x in case.items()})[:, 0])[0][0]
            for n1 in (0, 3.2, *range(4, 15)):
                case[g["N1"]] = n1
                for first, count, m in ob.pieces(group, case):
                    if first not in base:
                        q = sample(ob.V[ob.I[first:first + count], :3].reshape(-1, 3, 3))
                        base[first] = np.c_[q, np.ones(len(q))]
                    q = base[first] @ m[:3].T
                    seen.append(cells(np.c_[u0 - q[:, 2], v0 + q[:, 0], q[:, 1]][q[:, 1] < 5]))
    swept = np.unique(np.concatenate(seen))
    hits = [(name, round(u, 1), round(v, 1)) for name, u, v, c in things if np.isin(c, swept).any()]
    case[g["N1"]] = 100                                                                    # engine running: parked
    q = np.concatenate([base[first] @ m[:3].T for first, _, m in ob.pieces(group, case)])
    low = q[(v0 + q[:, 0] > -60.2) & (v0 + q[:, 0] < -57.0), 1].min()
    if low < 2.9 or np.isin(LANE[LANE // B // B - 2048 >= (g["AXIS"][n] - 4) / CELL], swept).any():
        hits.append(("the service lane", f"{low:.2f} m free when parked"))
    bad += len(hits)
    print(f"{'FAIL' if hits else 'OK  '}  bridge {n} runs free between parked and docked" + (f", except for {hits}" if hits else f"; {len(things)} things looked at, {low:.2f} m free over the service lane when parked"))
sys.exit(bool(bad))
