"""Relief of SKBG: writes terrain_grid.json, read by terrain.py (model, grass, fence) and by the mesh. Run with the Python of Blender (numpy):
  PYTHON bucaramanga/tools/relieve.py airport-scenery/scripts bucaramanga
z in metres over the aprons (1,189 m). Sources (research/evidence.md): official profile of the runway (AIP), SRTM 30 m and Copernicus 90 m for the hills, and heights measured on dated photos."""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
from aptkit import geom  # noqa: E402

P = sys.argv[2]
ap = json.load(open(os.path.join(P, "airport.json"), encoding="utf-8"))
PAV = {p["name"]: p["outline"] for p in ap["pavements"]}
O, U, V = (-245.6, -8.1), (-.85477, .51902), (.51902, .85477)
F = lambda u, v: (O[0] + U[0] * u + V[0] * v, O[1] + U[1] * u + V[1] * v)
FF = lambda *q: [F(*p) for p in q]
UVof = lambda t, s: ((t - O[0]) * U[0] + (s - O[1]) * U[1], (t - O[0]) * V[0] + (s - O[1]) * V[1])


def lines(*parts):
    return np.array(sorted({round(a + (b - a) * i / n, 3) for a, b, n in parts for i in range(n + 1)}))


BAND = 170.0                                                                                    # outer strip where the relief melts into the one of the simulator
LT = lines((-770, -610, 8), (-610, -487, 61), (-487, -461, 26), (-461, -412, 24), (-412, -383, 29), (-383, -356, 27), (-356, -330, 13), (-330, -240, 45), (-240, -216, 12), (-216, -196, 10), (-196, -160, 18), (-160, -120, 20), (-120, -96, 6), (-96, -30, 9), (-30, -22.5, 1), (-22.5, 0, 2), (0, 22.5, 2), (22.5, 30, 1), (30, 66, 4),
           (66, 78, 3), (78, 79.7, 1), (79.7, 80.6, 1), (80.6, 82.4, 1), (82.4, 84, 1), (84, 86, 1), (86, 90, 1), (90, 100, 2), (100, 121, 3), (121, 127.7, 1), (127.7, 131.5, 1), (131.5, 139.5, 1), (139.5, 150, 1), (150, 278, 16), (278, 390, 7), (390, 560, 10), (103.5, 103.5, 1))    # to 560: the restaurants (t 246 to 333) stood in the outer strip until 1.5.0, on ground up to 22 m too low
LS = lines((-1490, -1310, 9), (-1310, -1240, 7), (-1240, -1160, 16), (-1160, -960, 22), (-960, -720, 80), (-720, -420, 60), (-420, -260, 80), (-260, -180, 20), (-180, -112, 34), (-112, -80, 32), (-80, -22, 29), (-22, -4, 18), (-4, 60, 32), (60, 130, 35), (130, 250, 60), (250, 420, 34), (420, 760, 34), (760, 860, 20), (860, 905, 9), (905, 1040, 23), (1040, 1062, 7),
           (1062, 1250, 94), (1250, 1310, 6), (1310, 1380, 10), (1380, 1550, 9), *[(a + b, a + b, 1) for a in (-18.6, 938.3, 997.3) for b in (-1.35, -.9, .9, 1.35)])     # 1 m where the avenue, the front path, the lane of the taxis and the car park lie one above the other
T, S = np.meshgrid(LT, LS, indexing="ij")
X = np.stack([T.ravel(), S.ravel()], 1)


# ---------------------------------------------------------------------------------------------------- hills from the elevation models
def dem(name):
    d = json.load(open(os.path.join(P, "research", "trace", name)))
    return np.array(d["t"], float), np.array(d["s"], float), np.array(d["z"], float) - 1189.0


def bil(D, t, s):
    A, B, Z = D
    i = np.clip(np.searchsorted(A, t) - 1, 0, len(A) - 2)
    j = np.clip(np.searchsorted(B, s) - 1, 0, len(B) - 2)
    x, y = np.clip((t - A[i]) / (A[i + 1] - A[i]), 0, 1), np.clip((s - B[j]) / (B[j + 1] - B[j]), 0, 1)
    return Z[i, j] * (1 - x) * (1 - y) + Z[i + 1, j] * x * (1 - y) + Z[i, j + 1] * (1 - x) * y + Z[i + 1, j + 1] * x * y


def blur(D, sigma):
    A, B, Z = D
    for axis, g in ((0, A), (1, B)):
        W = np.exp(-.5 * ((g[:, None] - g[None, :]) / sigma) ** 2)
        W /= W.sum(1, keepdims=True)
        Z = W @ Z if axis == 0 else Z @ W.T
    return A, B, Z


SRTM, COP = blur(dem("dem_srtm.json"), 24), blur(dem("dem_cop.json"), 22)
CANOPY = 2.0                                                                                    # both models see the tops of the woods, not the ground
base = lambda t, s: .65 * bil(SRTM, t, s) + .35 * bil(COP, t, s) - CANOPY


# ---------------------------------------------------------------------------------------------------- shapes
def poly_dist(q, B):
    """Distance to the outline, negative inside, and the nearest point of the outline."""
    B = np.array(B, float)
    d, w, near = np.full(len(q), 1e9), np.zeros(len(q), bool), np.zeros((len(q), 2))
    for a, c in zip(B, np.roll(B, -1, 0)):
        u = c - a
        n = u @ u
        if n < 1e-12:
            continue
        k = np.clip(((q - a) @ u) / n, 0, 1)
        r = a + k[:, None] * u
        e = np.hypot(*(q - r).T)
        m = e < d
        d[m], near[m] = e[m], r[m]
        x = (a[1] > q[:, 1]) != (c[1] > q[:, 1])
        w ^= x & (q[:, 0] < (c[0] - a[0]) * (q[:, 1] - a[1]) / (c[1] - a[1] + 1e-30) + a[0])
    return np.where(w, -d, d), near


def line_dist(q, L):
    """Distance to a polyline and the length along it at the nearest point."""
    L = np.array(L, float)
    D = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    d, at = np.full(len(q), 1e9), np.zeros(len(q))
    for i, (a, c) in enumerate(zip(L, L[1:])):
        u = c - a
        n = u @ u
        k = np.clip(((q - a) @ u) / n, 0, 1)
        e = np.hypot(*(q - a - k[:, None] * u).T)
        m = e < d
        d[m], at[m] = e[m], D[i] + k[m] * math.sqrt(n)
    return d, at


step = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
SHAPES, RIDGES = [], []


def ridge(name, crest, right, left):
    """Hill with a crest (t, s, z)... that falls `right` and `left` metres per metre on each side of it, walked in the order given."""
    C = np.array(crest, float)
    d, z, near = np.full(len(X), 1e9), np.zeros(len(X)), np.zeros(len(X))
    for a, c in zip(C, C[1:]):
        u = c[:2] - a[:2]
        k = np.clip(((X - a[:2]) @ u) / (u @ u), 0, 1)
        q = X - a[:2] - k[:, None] * u
        e = np.hypot(*q.T)
        side = u[0] * q[:, 1] - u[1] * q[:, 0]
        m = e < d
        d[m], z[m], near[m] = e[m], (a[2] + k * (c[2] - a[2]))[m], np.where(side > 0, left, right)[m]
    RIDGES.append((name, z - near * (np.hypot(d, 5) - 5)))


def pad(name, outline, z, up=1.0, down=.6, grow=0.0, keep=True):
    """Ground given by z(t, s) or a number inside the outline; outside, banks of slope `up` (cut) and `down` (fill)."""
    f = z if callable(z) else (lambda t, s, c=float(z): np.full(np.shape(t), c))
    d, near = poly_dist(X, outline)
    d = d - grow
    zi, zo = f(X[:, 0], X[:, 1]), f(near[:, 0], near[:, 1])
    up, down = [k(X[:, 0], X[:, 1]) if callable(k) else k for k in (up, down)]
    SHAPES.append((name, d, np.where(d <= 0, zi, zo), up, down, keep))


def road(name, line, knots, width, up=.9, down=.55, keep=True):
    """Ground of a road: heights at knots ((t, s), z), straight between them along the line, smoothed over 30 m."""
    L = np.array(geom.smooth_curve(line, 8), float)
    D = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    K = sorted((float(line_dist(np.array([k], float), L)[1][0]), z) for k, z in knots)
    q = np.arange(0, D[-1] + 5, 5.0)
    z = np.interp(q, [k[0] for k in K], [k[1] for k in K])
    n = 7
    z = np.convolve(np.pad(z, n // 2, mode="edge"), np.ones(n) / n, "valid")
    d, at = line_dist(X, L)
    SHAPES.append((name, d - width / 2 - 1.0, np.interp(at, q, z), up, down, keep))


def profile(line, knots, n=7):
    """Axis of a road with its heights: knots ((t, s), z), straight between them along the line, smoothed over n steps of 5 m."""
    L = np.array(line, float)
    D = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    K = sorted((float(line_dist(np.array([k], float), L)[1][0]), z) for k, z in knots)
    q = np.arange(0, D[-1] + 5, 5.0)
    z = np.interp(q, [k[0] for k in K], [k[1] for k in K])
    return L, q, np.convolve(np.pad(z, n // 2, mode="edge"), np.ones(n) / n, "valid")


def way(name, outline, profiles, grow=2.6, up=.9, down=.55, keep=True):
    """Ground of a road under its whole pavement and `grow` metres of verge: level from edge to edge, with the height of the nearest axis (a mean of them where two roads meet)."""
    def level(p):
        w, z = np.zeros(len(p)), np.zeros(len(p))
        for L, q, h in profiles:
            d, at = line_dist(p, L)
            k = 1 / (d + .3) ** 4
            w, z = w + k, z + k * np.interp(at, q, h)
        return z / w
    d, near = poly_dist(X, outline)
    d = d - (grow(X[:, 0], X[:, 1]) if callable(grow) else grow)
    up, down = [k(X[:, 0], X[:, 1]) if callable(k) else k for k in (up, down)]
    SHAPES.append((name, d, np.where(d <= 0, level(X), level(near)), up, down, keep))


# ---------------------------------------------------------------------------------------------------- runway, taxiways and aprons
def rz(s):
    """Middle of the runway: level to s = -381 and 0.999 % down to threshold 35 (1,175 m), with a vertical curve of 200 m."""
    s = np.asarray(s, float)
    a, L, g = -381.0, 100.0, -.00999
    z = np.where(s < a - L, 0.0, np.where(s > a + L, g * (s - a), g * (s - a + L) ** 2 / (4 * L)))
    return z


OFF = np.array([(-1300, .1), (-640, .12), (-480, .15), (-381, .2), (-300, .75), (-200, 1.15), (-85, 1.6), (-38, 1.75), (100, 1.95), (435, 1.9), (700, 1.55), (900, 1.05), (1000, .65), (1060, .3), (1110, .12), (1300, .1)])
offs = lambda s: np.interp(s, OFF[:, 0], OFF[:, 1])
zA = lambda s: rz(s) + offs(s)
JOIN = [PAV[n] for n in PAV if n.startswith(("Calle ", "Salida", "A ", "B", "C", "D", "Exit", "Taxi")) and not n.startswith(("Canal", "Concreto", "Carril", "Bahia", "Borde", "Camino", "Claro", "Cuneta", "Cinta"))]


def air(t, s):
    """Ground of the runway side: crowned runway, strips falling 1.2 %, taxiway A over the islands."""
    t, s = np.asarray(t, float), np.asarray(s, float)
    z = rz(s) - .01 * np.minimum(np.abs(t), 30)
    z = np.where(t > 30, z - .012 * (t - 30), z)
    x = np.clip((-30 - t) / 66, 0, 1)
    z = np.where(t < -30, rz(s) - .3 * (1 - x) + offs(s) * step(x), z)
    y = np.clip((-120 - t) / 85, 0, 1)
    gate = step((s + 352) / 14) * step((82 - s) / 14)                                           # only where there is an apron behind taxiway A
    return np.where(t < -120, zA(s) * (1 - y * gate) - .25 * (1 - gate) * step((-120 - t) / 8), z)


STRIP = [(-78, -1207), (78, -1207), (78, 1120), (70, 1150), (44, 1202), (26, 1209), (7, 1213), (-12, 1211), (-46, 1211.6), (-60, 1211), (-80, 1203.4), (-97.4, 1197.6), (-110, 1191.4), (-119.4, 1185), (-126.4, 1178), (-132.4, 1169.4), (-136.2, 1160), (-137.8, 1150), (-137.8, 1141), (-136.8, 1131), (-132.8, 1110), (-127.2, 1089), (-119.6, 1057), (-115, 1040), (-113, 1000), (-118, 950), (-126.6, 910), (-126.6, 90), (-128.6, 80), (-133.5, 66), (-143.5, 50), (-156, 43.8), (-170, 43.2), (-182, 47), (-206, 58.5), (-240, 14), (-215, -60), (-215, -86),
         (-215, -286), (-156, -288), (-156, -334), (-126.6, -345), (-126.6, -560), (-120, -600), (-78, -700)]
MAIN = FF((1.2, 88), (268, 88), (268, 29), (278.4, 23), (278.4, -14), (285.6, -18), (283, -27.5), (279, -33.5), (275, -39.5), (271, -46), (267.6, -50.6), (260.6, -54.6), (260.6, -69), (260.4, -80), (257, -100), (256.6, -112), (254.4, -121.6), (203.9, -121.6), (203.9, -123.6), (202.0, -123.6), (202.0, -124.6), (183, -124.6), (183, -112), (72, -112), (72, -106), (57.6, -106), (57.6, -104.6), (34, -104.5), (10, -100), (-30, -96), (-42, -60), (-10, -55), (0, 0))
HANG = [(-213, -286), (-213, -86), (-245, -70), (-262, -96), (-283, -112), (-292, -128), (-324, -166), (-324, -243), (-317, -248), (-317, -263), (-313, -266), (-313, -287), (-300, -294.5), (-282, -294.5), (-250, -288), (-246, -284)]
FIRE = [(-199.5, -334.5), (-148, -334.5), (-148, -287.8), (-208.9, -287.8), (-208.9, -303.0), (-206, -303.0), (-206, -304.4), (-205.3, -305.0), (-205.3, -315.4), (-203.9, -315.8), (-203.9, -321.3), (-199.5, -323.6)]      # with the pavement on its western side

# ---------------------------------------------------------------------------------------------------- surroundings, from less to more important
with open(os.path.join(P, "research", "lagos.json"), encoding="utf-8") as f_:                       # shores of the satellite, metre by metre (research/trace/cubierta.py)
    SHORES = json.load(f_)["lakes"]
WATER = {"north": (SHORES["north"], -11.0), "south": (SHORES["south"], -23.0)}
terrace = lambda t, s: zA(s) + .3 + .022 * np.clip(-126 - t, 0, 80)
pad("terrace by exit D", [(-126, 405), (-160, 402), (-157, 440), (-146, 456), (-141, 464), (-126, 464)], terrace, up=.6, down=.6, keep=False)
pad("works road", [(-126, 460), (-142, 460), (-143.5, 500), (-142.6, 560), (-139.5, 612), (-126, 612)], terrace, up=.75, down=.6, keep=False)     # the cut face beside exit D: 8 m high in 15 m (satellite 2026, video of 24 December 2026)
pad("terrace of the works", [(-126, 612), (-142, 604), (-160, 611), (-172, 615), (-186, 622), (-200, 636), (-203, 655), (-203, 800), (-196, 812), (-168, 806), (-165, 846), (-150, 862), (-141, 880), (-132, 890), (-126, 905)], terrace, up=1.3, down=.6, keep=False)
road("works road south", [(-170, 911), (-166.6, 899), (-164.6, 888), (-160.4, 872), (-153.6, 862.6), (-145.6, 863.4), (-139.4, 872), (-137.6, 890), (-136.4, 910), (-131.8, 934), (-125.6, 950), (-118.4, 962), (-112.4, 970.4)],
     [((-170, 911), -15.7), ((-164.6, 888), -14.5), ((-160.4, 872), -13.2), ((-153.6, 862.6), -12.2), ((-145.6, 863.4), -11.4), ((-137.6, 890), -11.2), ((-136.4, 910), -11.4), ((-125.6, 950), -12.2), ((-112.4, 970.4), -12.6)], 6.6, up=.8, down=.6, keep=False)
road("works road north", [(-66.7, -1198.4), (-80, -1193.8), (-90, -1188), (-100, -1182.5), (-110, -1177.5), (-122, -1172.6), (-128.8, -1171)], [((-66.7, -1198.4), -.3), ((-80, -1193.8), -.6), ((-100, -1182.5), -1.8), ((-122, -1172.6), -3.2), ((-128.8, -1171), -3.4)], 6.4, up=.6, down=.5, keep=False)
road("track 17", [(60, -1207.8), (70, -1210.7), (81, -1208.6), (90, -1203.3), (100, -1192.5), (110, -1181)], [((60, -1207.8), -.9), ((70, -1210.7), -1.2), ((81, -1208.6), -1.8), ((90, -1203.3), -2.5), ((100, -1192.5), -3.4), ((110, -1181), -4.2)], 4.5, up=.6, down=.5, keep=False)
road("perimeter west", ap["tools"]["axes"]["occidente"],
     [((125, -686), 3.2), ((114.4, -628), .8), ((91.6, -592.6), -.8), ((81.4, -560), -1.0), ((80.4, -505), -1.1), ((92, -474), -.6), ((104.4, -449), .3), ((119, -420.5), 1.5), ((130, -400), 2.7), ((135.4, -375), 3.3), ((135, -330), 3.8), ((134.8, -262), 4.2), ((134.4, -212), 6.6), ((134, -150), 5.6),
      ((134, -88), 4.4), ((136.2, -48.5), 4.9), ((146, -37.4), 6.3), ((163, -36.1), 8.7), ((181, -35.8), 11.1), ((204, -35.4), 13.9), ((224, -36), 16.8), ((248, -37.5), 20.6), ((256, -38.8), 22.2)], 6.6, up=.7, down=.5, keep=False)
pad("grass mound", [(-187, 60), (-182, 56), (-170, 54.5), (-157, 56), (-150, 62), (-148, 72), (-152, 82), (-164, 85), (-180, 82), (-187, 72)], 2.5, up=.6, down=.26, keep=False)
pad("bare platform 35", [(-163, 1141), (-176, 1133), (-190, 1140), (-196, 1152), (-196, 1176), (-188, 1198), (-176, 1212), (-160, 1214), (-150, 1205), (-158, 1190), (-164, 1170)], lambda t, s: -15.0 - .3 * np.clip(-180 - np.asarray(t, float), 0, 18), up=.8, down=.8, keep=False)
for n, (q, z) in WATER.items():
    pad("lake " + n, q, z - .6, up=.55, down=9, keep=True)
NORTH = profile(ap["tools"]["axes"]["norte"],
                [((-317, -711), -3.9), ((-281, -763), -6.2), ((-256, -799), -8.6), ((-240.6, -831), -9.4), ((-219.6, -883), -9.0), ((-176.7, -1001.7), -7.5), ((-146.7, -1099.6), -3.2), ((-128.8, -1172.5), -3.4), ((-103, -1213), -4.6), ((-46.7, -1225.8), -5.0), ((61.7, -1230.8), -5.6), ((118, -1189), -4.6), ((83.5, -1145), -2.4), ((83.3, -1080), -2.6), ((82.4, -993), -3.0), ((87.5, -905.8), -2.0),
                 ((97, -885), -1.8), ((91.8, -818), -.2), ((115.8, -768), 1.8), ((125, -686), 3.2)])
for n in ("Via perimetral norte", "Via perimetral norte 1", "Via perimetral norte 2"):
    way(n, PAV[n], [NORTH], grow=2.2)
AXIS_ = ap["tools"]["axes"]
R_SOUTH = profile(AXIS_["sur"], [(F(219.4, -186), 1.6), (F(246, -146), .72), (F(254, -126), .22), (F(260, -110), .0), (F(265, -90), -.4), (F(270.6, -62.5), -.7), (F(272.4, -57), -.95), (F(279.5, -43.3), -2.6), (F(286, -34), -3.6), ((-511, 202), -8.0), ((-479, 285), -12.0), ((-382, 355), -17.0), ((-324, 455), -19.5), ((-318, 515), -20.5), ((-313, 575), -20.0), ((-306, 694), -17.2), ((-263, 800), -15.8),
     ((-225, 847), -15.6), ((-154, 943), -15.8), ((-133, 999), -16.4), ((-135, 1058), -17.0), ((-148, 1116), -17.8), ((-143, 1174), -18.6), ((-108, 1217), -19.6), ((-50, 1228), -20.8), ((9, 1230), -22.4), ((68, 1242), -25.4), ((123, 1263), -29.0), ((171, 1299), -33.0), ((254, 1360), -38.5)])
R_WEST = profile(FF((219.4, -186), (207, -190), (195, -192), (160, -204), (130, -208), (95, -209.3)) + [q for q in AXIS_["vereda"][::-1] if UVof(*q)[0] < 54],
                 [(F(219.4, -186), 1.6), (F(150, -207), 1.45), (F(95, -209), 1.7), (F(48, -218), 3.0), (F(-4.7, -253), 6.2), ((-358, -262), 8.4), ((-370, -309), 10.4), ((-404, -349), 11.8), ((-428, -368), 11.1), ((-445, -392), 10.2), ((-455, -416), 9.2), ((-465, -437.5), 8.0)])
R_NORTH = profile(FF((219.4, -186), (226, -203), (236, -212), (244.5, -219), (247.2, -227), (244.6, -241), (241.6, -256), (238.2, -267), (234.5, -275), (229.7, -289), (224.7, -305), (219.0, -320.5), (215.6, -335)),     # down to the village: heights of the elevation models, evened
                  [(F(219.4, -186), 1.6), (F(236, -212), 1.3), (F(247.2, -227), .6), (F(244.6, -241), -.6), (F(241.6, -256), -2.2), (F(238.2, -267), -3.6), (F(229.7, -289), -6.8), (F(219.0, -320.5), -11.6), (F(215.6, -335), -14.0)], 5)
R_CGAB = profile([(-362, -243), (-356.4, -252.4), (-351.4, -261.2), (-346.3, -272.4), (-339.8, -279.1), (-331.6, -287.6), (-324.4, -296.6), (-313.6, -317), (-307.0, -330), (-301.6, -341), (-296.4, -353), (-291.4, -368), (-288.6, -386), (-290.4, -396)], [((-362, -243), 7.4), ((-348, -270), 8.8), ((-339.8, -279.1), 9.4), ((-324.4, -296.6), 11.0), ((-313.6, -317), 12.6), ((-301.6, -341), 13.9), ((-291.4, -368), 14.8), ((-288.6, -386), 15.0)])
R_FIRE = profile([(-294, -352), (-292.6, -344), (-288.0, -337.0), (-281.6, -331.0)] + AXIS_["bomberos"], [((-294, -352), 14.2), ((-288.0, -337.0), 13.0), ((-281.6, -331.0), 11.8), ((-273.0, -325.5), 10.4), ((-262, -319.2), 8.7), ((-251.8, -313), 7.2), ((-236.6, -304.1), 4.95), ((-227.5, -301.4), 3.75), ((-220, -302.9), 2.85), ((-212.6, -309.9), 1.75), ((-210, -314.5), 1.25), ((-208.3, -320), .75), ((-203.9, -326.2), .2), ((-198, -328.2), .05), ((-190, -328.8), 0.0), ((-157.4, -329.2), 0.0)])
pad("cgab", [(-343.5, -418), (-318, -421), (-292, -417), (-280, -409), (-279.6, -397), (-284, -378), (-289, -366), (-297.4, -363), (-316, -369), (-330, -366.4), (-337, -372), (-345, -400), (-348, -410)], 15.0, up=.7, down=.55)
pad("cgab parking", [(-326.4, -341.2), (-337.6, -321.6), (-346.4, -307), (-347.4, -293), (-345.6, -285), (-342.6, -283), (-337, -283.6), (-327, -297), (-310.4, -331.6), (-309.4, -335)], lambda t, s: 10.1 + (np.clip(-286 - s, 0, 50)) * .078, up=.9)
pad("cgab yard", [(-305.2, -344.6), (-311.0, -333.8), (-327.2, -340.6), (-322.2, -351.9), (-315, -349.6)], 14.05, up=.9)
pad("cgab block", [(-305.6, -346.8), (-301.2, -358), (-310.6, -361.8), (-315.6, -351), (-309, -347.6)], 14.3, up=.9)
# land side of the terminal: heights read on the photos of August 2023 (lane and pavement) and December 2025 (from the tower)
CTRL = np.array([(210, -176, 1.7), (180, -176, 1.6), (150, -176, 1.5), (120, -176, 1.45), (90, -175, 1.45), (70, -176, 1.5), (54, -176, 1.4), (55, -165, 1.32), (55, -148, 1.22), (56, -132, 1.12), (57, -120, .95), (52, -112, .7), (70, -166, 1.75), (70.5, -156, 2.05), (71, -147, 2.35), (74, -138, 2.65),
                 (80, -133, 2.85), (86, -131.5, 3.0), (93, -131, 3.25), (101, -131, 3.4), (110, -131, 3.45), (130, -131, 3.45), (150, -131, 3.45), (170, -131, 3.45), (181, -131, 3.42), (190, -131, 3.2), (203, -132, 2.62), (217, -140, 1.95), (217, -147.4, 1.68), (230, -146.4, 1.24), (237, -147, .96), (241, -149, .80), (226, -160, 1.45), (217, -160, 1.68), (215, -172, 1.62)])


def tps(C, lam=.02):
    q, z = C[:, :2] / 50.0, C[:, 2]
    k = lambda a, b: (lambda r2: .5 * r2 * np.log(r2 + 1e-12))(((a[:, None] - b[None]) ** 2).sum(-1))
    n = len(q)
    A = np.zeros((n + 3, n + 3))
    A[:n, :n] = k(q, q) + lam * np.eye(n)
    A[:n, n:] = np.c_[np.ones(n), q]
    A[n:, :n] = A[:n, n:].T
    w = np.linalg.solve(A, np.r_[z, 0, 0, 0])
    return lambda u, v: k(np.stack([u, v], 1) / 50.0, q) @ w[:n] + w[n] + np.stack([u, v], 1) / 50.0 @ w[n + 1:]


LANE = tps(CTRL)
# West end of the front: the lane of the gate lies at the level of the apron, the lane of the terminal climbs beside it, and between both there is a lawn with two hedges that ends in a bank at the foot
# of the curved stairs. Heights read on eleven pictures of one panorama of August 2023, solved as one camera (kerbs, hedges and marks on their places of the satellite)
GATE_V, GATE_Z = [-182, -178.6, -172, -166, -158, -150, -141, -135, -104], [.90, .78, .50, .33, .22, .15, .08, .05, .05]
LANE_W = tps(np.array([(66.3, -163, .95), (66.3, -159.5, 1.05), (66.3, -156, 1.2), (66.3, -151, 1.42), (66.3, -147, 1.3), (66.5, -143.5, 1.12), (67.1, -140.5, 1.05), (69.3, -135.5, 1.02), (71.05, -133.7, 1.1), (73, -131.7, 1.33), (75, -130.7, 1.6), (77.3, -129.6, 1.86), (79.8, -128.8, 2.24), (81.9, -128.4, 2.55), (83.7, -128, 2.71),
                       (74.5, -162, 1.65), (73.6, -157, 1.85), (73.5, -150, 1.98), (74.5, -144.2, 1.78), (76.2, -140.8, 1.72), (78.4, -138, 1.86), (80.9, -136, 2.15), (83.6, -134.9, 2.5), (87.5, -134.6, 2.95), (75.4, -135.0, 1.75), (79.6, -132.0, 2.15), (86, -131.5, 3.0), (86, -127.8, 2.95), (93, -131, 3.25), (93, -127.6, 3.27), (93, -134.6, 3.25),
                       (101, -131, 3.4), (101, -134.6, 3.4), (101, -127.6, 3.42), (64, -178.6, 1.48), (69.6, -178.6, 1.6), (73, -178.6, 1.69), (79, -178.6, 1.66), (90, -178, 1.5), (100, -176, 1.45), (69, -171, 1.3), (78, -171, 1.6), (90, -174, 1.5), (57, -178.6, 1.15), (57, -170, 1.0)]), .0006)
LAWN = tps(np.array([(83, -128, 2.85), (78, -129, 2.12), (75, -130.5, 1.8), (73, -131.5, 1.52), (71, -133.5, 1.3), (69.4, -135.2, 1.2), (67.2, -141, 1.22), (66.4, -145.6, 1.4), (66.4, -151, 1.6), (66.4, -156, 1.38), (66.4, -160, 1.2), (65.6, -164.6, 1.05), (71.5, -129, 1.45), (69.4, -129.3, 1.4), (68.2, -129.7, 1.32), (66.9, -130.1, 1.32),
                     (65.6, -130.4, 1.2), (64.3, -130.8, 1.05), (63.1, -132, .82), (62.5, -135.6, .72), (61.6, -139, .55), (61.2, -145, .55), (61.2, -155, .6), (61.4, -162.4, .6), (73, -127.6, 1.5), (77, -127.6, 1.9), (81, -127.6, 2.5), (84, -127, 2.85)]), .0006)
LAWN_EDGE = [(61.2, -162.6), (61.0, -150), (61.1, -140), (62.2, -136.4), (62.5, -134), (63.0, -132), (64.2, -130.9), (65.6, -130.35), (66.9, -130.0), (68.2, -129.55), (69.4, -129.15), (70.6, -128.8), (72.2, -128.5), (73.6, -127.9), (73.6, -125.5), (84.6, -125.5), (84.6, -127.3), (83, -128.1), (78, -129.2), (73, -131.7), (69.2, -135.6),
             (67, -141), (66.2, -145.6), (66.2, -163), (64, -164.8)]
LANE_SIDE = [(66.2, -200), (66.2, -145.6), (67, -141), (69.2, -135.6), (73, -131.7), (78, -129.2), (83, -128.1), (84.6, -127.4), (84.6, -123.9), (260, -123.9), (260, -200)]


def front(u, v):
    """Ground at the front of the terminal, in the frame of the aprons."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    q = np.stack([u, v], -1).reshape(-1, 2)
    a, b = q[:, 0], q[:, 1]
    east = step((a - 84) / 9)
    drive = np.clip(LANE_W(a, b) * (1 - east) + LANE(a, b) * east, .3, 3.45)
    low = np.interp(b, GATE_V, GATE_Z)
    d, near = poly_dist(q, LAWN_EDGE)
    bank = np.where(d <= 0, LAWN(a, b), np.maximum(low, LAWN(near[:, 0], near[:, 1]) - 1.2 * np.maximum(d, 0)))
    z = np.where(poly_dist(q, LANE_SIDE)[0] <= 0, drive, bank)
    k, j = step((a - 51.5) / 14.5), step((-163 - b) / 4)                                        # the mouth of both lanes on the avenue
    return (z * (1 - j) + (low * (1 - k) + drive * k) * j).reshape(u.shape)


lane = lambda t, s: front(*UVof(np.asarray(t, float), np.asarray(s, float)))
pad("verge", FF((52, -181.4), (208, -181.4), (208, -189), (180, -197), (150, -206), (95, -208), (62, -212), (52, -200)), lambda t, s: (lambda u, v: (lambda k: front(u, np.full(np.shape(u), -181.0)) * (1 - k) + np.interp(u, [52, 62, 95, 150, 208], [2.9, 2.6, 1.7, 1.45, 1.6]) * k)(np.clip((-181 - v) / 20, 0, 1)))(*UVof(np.asarray(t, float), np.asarray(s, float))), up=.6)
pad("taxi yard", FF((146, -213), (157, -225.6), (200, -256), (212, -267), (232, -259), (232.6, -236), (230, -219), (230, -214.8), (222.2, -207.8), (216.2, -204.4), (209.6, -202.4), (192, -206.8), (174.6, -211.4), (163, -216.2)), lambda t, s: np.interp(-UVof(t, s)[1], [212, 226], [1.52, 1.9]), up=.7, down=1.6)
pad("meson", FF((10, -254), (26, -271), (45, -251), (30, -235)), 5.3)
pad("military", FF((-14, -217), (11, -227), (25, -192), (-2, -182)), 3.2)
pad("huts north", FF((52, -203), (69, -203), (69, -192), (52, -192)), 2.6)
for n in [n for n in PAV if n.startswith(("Via Vereda Palonegro", "Anden vereda"))]:
    way(n, PAV[n], [R_WEST], up=1.0)
way("avenue", PAV["Avenida y rotonda"], [R_WEST, R_SOUTH, R_NORTH], up=lambda t, s: np.where(UVof(t, s)[1] < -228, 2.2, 1.0), down=lambda t, s: np.where(UVof(t, s)[1] < -228, .8, .55),
    grow=lambda t, s: np.where(UVof(t, s)[0] > np.interp(UVof(t, s)[1], [-228, -185, -165, -138.6, -118.6, -96.5, -59, -40], [250, 226, 235.8, 252.6, 259, 265.3, 274.3, 290]), .9, 2.6))       # the bank of the antenna hill begins at the kerb
for n in ("Via al aeropuerto sur", "Via al aeropuerto sur 2"):
    way(n, PAV[n], [R_SOUTH], grow=2.4, up=1.6, down=.65)
pad("west yard", FF((-30, -172), (49.6, -172), (49.6, -112), (30, -112), (12, -114), (-30, -124)), lambda t, s: np.interp(UVof(t, s)[1], [-172, -140, -124, -115, -111], [.55, .30, .22, .15, .08]), up=1.0)      # level with the lane of the gate (Street View, August 2023)
pad("lanes", FF((49.8, -181), (206, -181), (214, -174), (243, -156), (241.4, -147.6), (240.4, -145.1), (236.7, -145.0), (230, -142.0), (220, -136.4), (210, -130.1), (204, -127.4), (199, -126.6), (186.6, -126.6), (186.6, -124.2), (71.6, -124.2), (71.6, -105.8), (49.8, -105.8)), lane, up=2.5, down=2.5)


pad("gate", FF((28, -121.4), (57, -121.4), (57, -104.6), (28, -104.6)), .05, up=2, down=2)          # the sliding leaf needs a level rail; both lanes and the hut stand on it
pad("inner road", FF((-50, -126), (-20, -118), (0, -112), (14, -113), (28, -112), (28, -104.6), (57, -104.6), (57, -100), (-50, -100)), .1, up=1.5)
PARKC = np.array([(78, -166, 2.45), (87, -170.6, 2.25), (104, -169.7, 2.08), (125, -169.7, 1.72), (137, -170, 1.42), (147, -169.7, 1.38), (157, -169.7, 1.55), (168.5, -169.7, 1.67), (186, -170, 1.75), (200, -169.7, 1.88), (207, -170, 1.82), (104, -164.4, 2.24), (125, -164.4, 1.95), (147, -164.4, 1.60),
                  (168.5, -164.4, 1.85), (200, -164.4, 1.95), (104, -158.5, 2.5), (125, -158.5, 2.22), (145, -158, 2.05), (168.5, -158.5, 2.1), (200, -158, 2.15), (79, -145, 3.02), (77, -155, 2.75), (84, -137.8, 3.28), (94.5, -137.8, 3.35), (112, -137.8, 3.37), (134, -137.8, 3.44), (167, -137.8, 3.44),
                  (181, -137.5, 3.38), (190, -137.5, 3.18), (200, -137.5, 2.95), (206, -137.5, 2.82), (214.4, -149.8, 2.15), (214.4, -162.6, 1.86)])
PARKZ = tps(PARKC, .05)                                                                         # floor of the car park: it climbs 1.7 m from the avenue to the terminal. Heights read on ten Street View pictures of 2023 with the painted bays as measure
parkz = lambda t, s: np.clip(PARKZ(*UVof(np.asarray(t, float), np.asarray(s, float))), 1.3, 3.46)
pad("car park", FF((207.6, -170.4), (87.5, -170.5), (84.5, -170.4), (82.8, -169.8), (80.9, -168.8), (79.4, -167.4), (77.9, -165.9), (76.6, -164.5), (75.9, -162.9), (75.6, -161.1), (75.5, -149.8), (75.5, -145.0), (76.2, -142.8), (77.4, -141.1), (78.8, -139.8), (80.3, -138.5), (81.9, -137.3), (83.6, -136.8), (188, -136.8),
                   (199.4, -136.6), (206.2, -137.0), (206.8, -144.4), (207.9, -146.4), (210.2, -148.2), (215.0, -148.4), (215.0, -163.0), (210.2, -163.2), (208.6, -165.4)), parkz, up=3, down=3)
pad("front path", FF((186.6, -124.65), (202.4, -124.65), (202.4, -126.7), (186.6, -126.7)), lambda t, s: (lambda u, v: np.where(v > -125.05, 2.52, 3.42 - .0747 * (u - 186.6)))(*UVof(np.asarray(t, float), np.asarray(s, float))), up=2.5, down=2.5)
# lawn between the lane of the terminal, the airport road and the lane of the taxis (two panoramas of August 2023, solved with the marks of the satellite): a table at 1.3 to 1.65 m that falls to the lane of the
# taxis in 5 m and stands .7 m over the airport road; the lane of the terminal comes down along its northern side
JARDIN_T = [(200, -126.7), (205, -128.0), (210, -130.3), (215, -133.4), (220, -136.6), (225, -139.5), (230, -142.2), (233.5, -144.2), (236.7, -145.25), (238.6, -145.4), (240.4, -145.3), (242.6, -144.5), (244.0, -143.2), (245.3, -140.9), (247.5, -136.2), (252.2, -125.2), (251.0, -123.2), (249.0, -121.8), (246, -121.6), (200, -121.6)]
road_s = lambda p: float(np.interp(line_dist(np.array([p]), R_SOUTH[0])[1][0], R_SOUTH[1], R_SOUTH[2]))
rim = []
for (a0, a1), (b0, b1) in zip(JARDIN_T, JARDIN_T[1:]):
    n = max(1, round(math.hypot(b0 - a0, b1 - a1) / 3))
    for i in range(n):
        u, v = a0 + (b0 - a0) * i / n, a1 + (b1 - a1) * i / n
        if u < 206 and v > -125.6:
            continue
        p = F(u, v)
        rim.append((u, v, .08 if v > -122 else float(lane(np.array([p[0]]), np.array([p[1]]))[0]) + .12 if u < 241 else road_s(p) + .10))
rim += [(u, v, road_s(F(u + 1.6, v + .6)) + .72) for u, v in ((242.9, -141.6), (245.6, -135.6), (248.0, -130.0))]                                   # crest of the bank of the airport road
rim += [(u, v, 1.32) for u in (231.4, 235.8, 240.2) for v in (-126.6, -130.6)] + [(244.6, -128.7, 1.60), (241.6, -139.6, 1.45), (239.8, -135.4, 1.58), (237.9, -132.2, 1.60), (224, -130.6, 1.45), (214, -127.6, 1.60)]
rim += [(u, -123.6, .52) for u in (208, 216, 224, 232, 240, 247)]
SLOPE = tps(np.array(rim), .0006)
pad("garden by the taxis", FF(*JARDIN_T), lambda t, s: np.clip(SLOPE(*UVof(np.asarray(t, float), np.asarray(s, float))), .05, 2.7), up=2.5, down=2.5)
pad("main apron", MAIN, 0.0, up=1.4, down=1.15)
pad("hangars", HANG, 0.0, up=1.3, down=.6)
pad("corner of the tower", [(-198, -96), (-264, -96), (-264, -50), (-242, 22), (-198, 22)], 0.0)
pad("fire station", FIRE, 0.0, up=3.0, down=.6)
pad("localizer", [(-23, -1210.2), (23, -1210.2), (23, -1200), (-23, -1200)], air, up=.55, down=1.0)          # its pad is 35 m wide on the satellite
pad("runway side", STRIP, air, up=.55, down=lambda t, s: np.where(s < -1190, 1.0, .5))                          # the bank behind threshold 17 is steep: the road runs 5 m lower only 14 m away
MOUTH = tps(np.array([(256, v, .0) for v in (-65, -62, -59, -56, -53)] + [(260.2, v, .0) for v in (-64, -61, -58, -55.6)] + [(265.9, -65.6, -.55), (267.2, -62, -.66), (268.2, -59, -.78), (269.6, -55.4, -1.05), (267.0, -54.4, -.95), (271, -62, -.72), (272.4, -57, -.95), (263.4, -65.6, -.30), (263.4, -55.0, -.48)]), .002)
pad("east access", FF((257, -64.4), (263.0, -64.6), (266.6, -66.0), (270.0, -55.2), (266.4, -54.2), (260.4, -55.4), (257, -55.4)), lambda t, s: np.minimum(MOUTH(*UVof(np.asarray(t, float), np.asarray(s, float))), .0), up=2.5, down=1.2)
way("cgab road", PAV["Via CGAB"], [R_CGAB], up=.9, down=lambda t, s: np.where((t > -335) & (t < -298) & (s > -314) & (s < -258), 1.7, .85))     # 10 m over the yard of the hangars, 6 m away: one even bank, no wall at its foot
way("branch of the fire station", PAV["Ramal bomberos"], [R_FIRE, R_CGAB], grow=1.6)
way("fire road", PAV["Via bomberos"], [R_FIRE], grow=1.6)

# ---------------------------------------------------------------------------------------------------- put together
Z = base(X[:, 0], X[:, 1])
# hills cut by the works and by the southern road: crest heights measured on the video of 24 December 2026 (frames at 109-111 s and 168-185 s)
# hill between the access road and the lane of the houses with the antennas: its houses and towers stand 5 to 6 m over the road (Street View of August and March 2023; roofs and feet by resection, within 1.5 m)
ridge("antenna hill", [(*F(u_, v_), z_) for u_, v_, z_ in ((244.5, -203, 1.9), (247.0, -196, 2.9), (249.5, -188, 4.6), (253.0, -178, 5.8), (257.5, -168, 6.0), (262.0, -159, 5.7), (266.5, -148, 4.8), (270.5, -135, 3.8), (274.0, -122, 3.4), (276.0, -111, 3.4), (278.5, -99, 2.4), (281.5, -86, 1.0), (284.0, -73, -.4))], .30, .30)
ridge("hill by exit D", [(-160, 440, -5), (-170, 452, -1), (-176, 466, 3), (-181, 490, 4), (-184, 520, 3.8), (-184, 548, 4), (-180, 575, 3), (-172, 598, .5), (-166, 612, -3)], .1, .55)
ridge("mound 1", [(-188, 934, -14), (-187, 946, -6), (-182, 960, -3.4), (-173, 977, -3.2), (-163, 995, -3.6), (-155, 1009, -8.5), (-148, 1023, -14), (-142, 1036, -16.5)], .42, .9)
ridge("mound 2", [(-149, 1078, -17), (-157, 1086, -9.5), (-165, 1095, -7.8), (-171, 1107, -7.8), (-172, 1119, -9), (-174, 1130, -12.5), (-177, 1142, -15)], .35, .9)
for n, z in RIDGES:
    Z = np.maximum(Z, z)
for n, d, z, up, down, keep in SHAPES:
    e = np.maximum(d, 0)
    e = np.where(np.asarray(up) >= 2, e, np.hypot(e, 4.5) - 4.5)                                                # the top and the foot of a bank are round; a wall is not
    Z = np.clip(Z, z - down * e, z + up * e)
for n, d, z, up, down, keep in SHAPES:
    if keep:
        Z = np.where(d <= 0, z, Z)
# the land beside a lake stays above the water
for n, (q, z) in WATER.items():
    d, _ = poly_dist(X, q)
    Z = np.where((d > 0) & (d < 40), np.maximum(Z, z + np.minimum(.25 * d, 2.5)), Z)
# the islands between taxiway A and the runway are a little lower: they drain to the channel in the middle
pav = np.full(len(X), 1e9)
for p in ap["pavements"]:
    if p["use"] in ("taxiway", "runway", "apron", "overrun") and min(q[0] for q in p["outline"]) < -20 and max(q[0] for q in p["outline"]) > -110:
        pav = np.minimum(pav, poly_dist(X, p["outline"])[0])
inside = (X[:, 0] < -30) & (X[:, 0] > -96) & (X[:, 1] > -640) & (X[:, 1] < 1040)
Z = np.where(inside, Z - .75 * step((pav - 3) / 22), Z)
# ---------------------------------------------------------------------------------------------------- western side
# measured on the video of 24 December 2026, seconds 236 to 267: camera of each frame solved with the side line of the runway and the edge of the channel, checked with the weather units and the climbing road
def table(tt, ss, zz, w):
    """z of a table (rows: s, columns: t) laid over the relief with the weight w(t, s)."""
    global Z
    A, B, M = np.array(tt, float), np.array(ss, float), np.array(zz, float).T
    k = np.clip(w(X[:, 0], X[:, 1]), 0, 1)
    Z = Z * (1 - k) + bil((A, B, M), np.clip(X[:, 0], A[0], A[-1]), np.clip(X[:, 1], B[0], B[-1])) * k


ramp = lambda x, a, b: step((x - a) / (b - a))
CREST = np.array([(-430, .9), (-420, 1.4), (-398, 2.8), (-380, 3.4), (-330, 3.9), (-285, 3.9), (-262, 4.3), (-240, 5.4), (-212, 6.7), (-190, 6.3), (-150, 5.7), (-110, 5.1), (-88, 4.5), (-70, 4.6), (-26, 5.0), (-13, 4.6), (10, 4.0), (28, 3.9), (105, 2.4), (130, 1.9), (172, 1.6), (196, .5), (215, -1.2), (240, -4.6),
                  (270, -9.0), (300, -12.6), (330, -15.4)])
crest = lambda s: np.interp(s, CREST[:, 0], CREST[:, 1])
# behind the slope: public road level with the crest, and the hill of the restaurants (terrace at 24-25 m, road climbing at s -36)
FAR_T = [127.7, 131.5, 139.5, 163, 181, 204, 224, 248, 268, 300, 330]
FAR_S = [-430, -330, -240, -170, -100, -60, -36, 0, 40, 62, 90, 130, 180, 230, 330]
FAR = [[.9, .9, .8, -.6, -2.6, -5.4, -7.0, -8.4, -9.4, -11.6, -13], [3.9, 3.8, 3.8, 3.0, 2.2, .6, -1.2, -3.6, -6, -9.6, -11], [5.4, 5.3, 5.2, 4.6, 3.8, 1.8, -.4, -2.4, -2.8, -1, 1], [6.0, 5.9, 5.9, 5.0, 3.8, 2.0, .6, .4, 1.6, 3.8, 6],
       [4.8, 4.7, 4.7, 5.4, 6.2, 7.4, 8.6, 10.6, 13, 16.5, 18], [4.7, 4.7, 5.0, 7.4, 9.4, 11.8, 14.2, 17.6, 20, 22, 21], [4.9, 5.0, 5.4, 8.7, 11.1, 13.9, 16.8, 20.6, 23.5, 24.3, 23], [4.3, 4.6, 5.4, 8.8, 11.3, 14.2, 17.2, 21.2, 24.3, 24.6, 23],
       [3.8, 4.1, 5.0, 8.3, 10.8, 13.8, 17.6, 22.2, 24.3, 24, 21], [3.3, 3.5, 4.2, 7.0, 9.4, 12.6, 16.8, 21, 22.5, 21, 18], [2.7, 2.7, 2.9, 4.4, 6.4, 9.6, 13.4, 17, 18, 16, 13], [1.9, 1.7, 1.2, 1.2, 2.2, 5, 8.6, 11.6, 13, 12, 9],
       [1.2, .9, .2, -1.5, -2, -.6, 2, 4.6, 6, 5.5, 3.5], [-3.2, -3.6, -5, -8, -8.6, -7.6, -5.6, -3.4, -1.5, -1, -2], [-15.4, -15.6, -16.2, -17, -16.6, -14.8, -11.8, -8.6, -6, -4, -4.5]]
table(FAR_T, FAR_S, FAR, lambda t, s: (t > 127.6) * ramp(s, -430, -392) * (1 - ramp(s, 230, 330)) * (1 - ramp(t, 330, 375)))
# the slope itself, 8 to 10 m high in 49 m, with a steeper foot by the weather unit
FT, FZ, FC = [79.7, 82.4, 84, 86, 90, 95, 100, 107, 114, 121, 127.7], [0, .10, .17, .25, .34, .43, .50, .61, .73, .87, 1], [0, .165, .245, .33, .39, .45, .51, .61, .73, .87, 1]
SS = list(range(-430, 331, 10))
foot = lambda s: float(rz(s)) - .888
cut = lambda s: float(step((s + 70) / 25) * step((55 - s) / 25))
table(FT, SS, [[foot(s) + (float(crest(s)) - foot(s)) * (a * (1 - cut(s)) + b * cut(s)) for a, b in zip(FZ, FC)] for s in SS], lambda t, s: ((t > 79.6) & (t < 127.8)) * ramp(s, -430, -392) * (1 - ramp(s, 250, 330)))
# hill of the weather station (s 905 to 1062): a cut face of 1 to 2.5 m at t 80, a bare terrace and a grass crest
HT, HS = [80.6, 84, 90, 100, 110, 120, 135, 150, 170, 190, 220], [905, 912, 924, 936, 945, 958, 970, 982, 992, 1000, 1010, 1020, 1030, 1040, 1050, 1062]
HZ = [[-14.4, -15.6, -17.2, -17.6, -16.4, -15, -12.6, -10.2, -8, -7, -7.4], [-13.8, -14.2, -14.6, -14.5, -13.5, -12.5, -10.5, -8.5, -6.6, -6, -6.8], [-12.3, -12.0, -11.8, -11.3, -10.2, -9.2, -7.5, -6, -4.6, -4.6, -6], [-11.9, -11.5, -11.0, -10, -8.8, -7.8, -6.2, -4.8, -3.6, -4, -5.8],
      [-11.9, -11.0, -10.3, -9.2, -8.0, -7.2, -5.6, -4.2, -3.2, -3.6, -5.6], [-11.6, -11.6, -11.2, -8.6, -6.8, -6.2, -4.8, -3.6, -2.8, -3.2, -5.2], [-11.9, -11.8, -11.6, -8.6, -6.2, -5.8, -4.4, -3.2, -2.6, -3, -5.2], [-12.6, -12.0, -11.1, -8.8, -6.2, -5.8, -4.2, -3.0, -2.5, -3, -5.2],
      [-12.8, -13.0, -12.9, -10.5, -6.6, -6.0, -4.2, -3.0, -2.5, -3, -5.4], [-13.2, -13.7, -13.6, -13.0, -7.2, -6.2, -4.4, -3.2, -2.8, -3.4, -5.8], [-13.2, -13.6, -13.4, -13.1, -7.6, -6.8, -5.0, -3.6, -3.4, -4, -6.6], [-13.2, -13.5, -13.2, -11.5, -8.2, -7.8, -6.5, -5.5, -5.4, -6, -8.4],
      [-12.9, -12.8, -12.4, -11.0, -9.2, -9.2, -8.8, -8.5, -8.6, -9.2, -11.4], [-13.6, -13.4, -13.0, -12.2, -11.2, -11.4, -12, -13, -13.6, -14.2, -16], [-14.9, -15.2, -15.8, -16.5, -17.3, -18, -19.5, -21, -21.6, -22, -22.6], [-15.9, -17, -18.6, -21, -22.6, -24, -26, -27.6, -28.4, -28.6, -28]]
table(HT, HS, HZ, lambda t, s: (t > 80.5) * ramp(s, 896, 911) * (1 - ramp(s, 1050, 1066)) * (1 - ramp(t, 190, 250)))
# tracks without measured heights: level from side to side, with the height that the hill has along their axis, evened
PAVED = np.full(len(X), 1e9)
for p in ap["pavements"]:
    if p["use"] in ("taxiway", "runway", "apron", "overrun"):
        PAVED = np.minimum(PAVED, poly_dist(X, p["outline"])[0])


def bench(name, axis, win=25.0, grow=1.4, blend=5.0):
    global Z
    L = np.array(AXIS_[axis], float)
    D = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]
    q = np.arange(0, D[-1] + 2.5, 2.5)
    n = int(win / 2.5) // 2
    h = bil((LT, LS, Z.reshape(T.shape)), np.interp(q, D, L[:, 0]), np.interp(q, D, L[:, 1]))
    h = np.convolve(np.pad(h, n, mode="edge"), np.ones(2 * n + 1) / (2 * n + 1), "valid")
    d = (poly_dist(X, PAV[name])[0] if name in PAV else line_dist(X, L)[0] - 1.5) - grow              # the eastern track is worn grass, not a pavement
    k = (1 - step(d / blend)) * step(PAVED / 4)
    Z = Z * (1 - k) + np.interp(line_dist(X, L)[1], q, h) * k


for n, a in (("Via de obras este", "obras este"), ("Via de obras oriente", "obras oriente"), ("Via de obras norte", "obras norte"), ("Camino perimetral este", "camino este"), ("Via perimetral occidente", "occidente")):
    bench(n, a)
# the three stairs lie in notches of the slope, just under their steps
for m_, (z0, z1), run in ((-18.6, (-4.62, -3.02), 3.0), (938.3, (-14.02, -11.02), 6.6), (997.3, (-14.66, -13.06), 3.0)):
    k_ = (np.abs(X[:, 1] - m_) < 1.0) & (X[:, 0] > 79.5) & (X[:, 0] < 79.9 + run + .9)
    Z = np.where(k_, np.clip(z0 + (z1 - z0) * (X[:, 0] - 79.9) / run, z0, z1) - .14, Z)
# level ground under small things that stand in a slope: the nodes of the relief are farther apart than they are long
for n_, t0, t1, s0, s1, z0 in (("blue cabin", 97, 104, 1003, 1012, -13.05), ("weather unit", 83.5, 90.5, -16.5, -10.5, -1.6), ("hut of the crest", 120.5, 128, -58.5, -51.5, 4.4),
                               ("blue shed b", -267.5, -254.5, -393.5, -380, 12.77)):
    Z = np.where((X[:, 0] > t0) & (X[:, 0] < t1) & (X[:, 1] > s0) & (X[:, 1] < s1), z0, Z)
# the long blue shed stands 4 m from the road and 1.3 m under it: level under the shed itself, with banks up to the road and down to the meadow. A box of level ground cut a step of 1.5 m into the bank
d = poly_dist(X, [(-283.0, -369.7), (-282.3, -376.6), (-268.0, -374.9), (-268.7, -368.2)])[0]
e = np.maximum(d, 0)
Z = np.where((d < 6) & (poly_dist(X, PAV["Via CGAB"])[0] > 1), np.clip(Z, 13.6 - .6 * e, 13.6 + .6 * e), Z)
Z = Z.reshape(T.shape)
json.dump({"t": LT.tolist(), "s": LS.tolist(), "band": BAND, "z_cm": np.round(Z * 100).astype(int).tolist(), "water": {n: {"outline": [[round(a, 1), round(b, 1)] for a, b in q], "z": z} for n, (q, z) in WATER.items()}},
          open(os.path.join(P, "terrain_grid.json"), "w"), separators=(",", ":"))
print(f"terrain_grid.json: {len(LT)} x {len(LS)} nodes, {(len(LT) - 1) * (len(LS) - 1)} cells, z {Z.min():.1f} to {Z.max():.1f} m, {os.path.getsize(os.path.join(P, 'terrain_grid.json')) // 1024} KB")
