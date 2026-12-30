"""Writes the layout of SKBG into airport.json:  python3 bucaramanga/tools/plan.py airport-scenery/scripts bucaramanga/airport.json

Frame: s along the runway (+ = towards threshold 35, south-east), t across it (+ = west, away from the terminal), z = 0 the aprons (1,189 m).
Every line and border comes from research/trace (lines.json, borders.json), read on the captures of research/satellite.json; see research/evidence.md."""
import json
import math
import os
import random
import sys

sys.path.insert(0, sys.argv[1])
from aptkit import geom  # noqa: E402

PATH = sys.argv[2]
HERE = os.path.dirname(os.path.abspath(PATH))
with open(PATH, encoding="utf-8") as f:
    d = json.load(f)
read = lambda n: json.load(open(os.path.join(HERE, "research", "trace", n), encoding="utf-8"))
LINE, EDGE = read("lines.json"), read("borders.json")
rnd = random.Random(35)
# Exit D: the satellite picture is a mosaic with a blended seam at t = -66; borders, axis and holding position of the side of taxiway A appear 3.0 m too far north. The side of the
# runway is right (its touchdown marks are where the threshold puts them), so the other side is moved and every line becomes one again.
SEAM = 3.0
for n, last in (("D norte", -70.5), ("D sur", -74.5), ("Eje D grueso", -70.0)):
    LINE[n]["pts"] = [[a, b + SEAM] for a, b in LINE[n]["pts"] if a < last]
LINE["D norte"]["pts"].append(LINE["D norte b"]["pts"][0])
LINE["D sur"]["pts"].append(LINE["D sur b"]["pts"][0])
LINE["Borde A oeste 3"]["pts"].append(LINE["D norte"]["pts"][0])
LINE["Borde A oeste 4"]["pts"][0] = LINE["D sur"]["pts"][0]
LINE["Eje D"]["pts"][0] = [-73.4, 439.2]
EDGE["D n"] = [[-91.6, 403.9]] + [[a, b + SEAM] for a, b in EDGE["D n"] if a < -70] + [[-66.0, 425.4]] + [q for q in EDGE["D n"] if q[0] > -62]
EDGE["D s"] = [[-94.3, 476.6], [-92.6, 471.4], [-90.3, 466.0], [-87.0, 461.0], [-83.0, 457.4], [-78.3, 455.2], [-72.0, 454.2], [-66.4, 453.6], [-60.2, 453.0], [-52.0, 452.7], [-44.4, 452.8], [-40.0, 453.6], [-36.4, 455.3],
               [-33.2, 457.6], [-30.4, 460.4], [-28.4, 463.7], [-27.0, 467.6], [-26.6, 470.4]]
for n, q in geom.straighten_all({n: v["pts"] for n, v in LINE.items()}, tol=.32).items():                   # the seams between two captures left steps of 5 to 25 cm in the long lines
    LINE[n]["pts"] = [list(v) for v in q]
AXIS, C = 159.40669, -.2                                                                        # C: middle of the runway paint
d["origin"] = {"lat": 7.1263805556, "lon": -73.1847263889, "heading_true": AXIS, "anchor_ts": [-245, 0], "elevation_m": 1189.0}


def r(p):
    return [[round(a, 2), round(b, 2)] for a, b in p]


def hdg(dt, ds):
    return round((AXIS + math.degrees(math.atan2(dt, ds))) % 360, 2)


O, U, V = (-245.6, -8.1), (-.85477, .51902), (.51902, .85477)                                   # frame of the main apron: u along the terminal, away from the tower; v towards the runway


def F(u, v):
    return O[0] + U[0] * u + V[0] * v, O[1] + U[1] * u + V[1] * v


def FF(*q):
    return [F(*p) for p in q]


def uvh(du, dv):
    """Heading of a direction given in the frame of the main apron."""
    return hdg(U[0] * du + V[0] * dv, U[1] * du + V[1] * dv)


def band(line, width):
    return r(geom.offset(line, width / 2) + geom.offset(line, -width / 2)[::-1])


def ragged(*pts, amp=.7, step=11.0):
    """Edge of graded earth through the points: never ruled."""
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.dist(a, b) // step))
        u = ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))
        out.append(a)
        for i in range(1, n):
            e = rnd.uniform(-amp, amp)
            out.append((a[0] + (b[0] - a[0]) * i / n - u[1] * e, a[1] + (b[1] - a[1]) * i / n + u[0] * e))
    return out + [pts[-1]]


def box(t0, t1, s0, s1):
    return [(t0, s0), (t1, s0), (t1, s1), (t0, s1)]


def rot(c, up, length, width):
    """Rectangle round c, `length` along `up`."""
    n = math.hypot(*up)
    u = (up[0] / n * length / 2, up[1] / n * length / 2)
    w = (up[1] / n * width / 2, -up[0] / n * width / 2)
    return [(c[0] - u[0] - w[0], c[1] - u[1] - w[1]), (c[0] - u[0] + w[0], c[1] - u[1] + w[1]), (c[0] + u[0] + w[0], c[1] + u[1] + w[1]), (c[0] + u[0] - w[0], c[1] + u[1] - w[1])]


def ring(c, rad, a0=0, a1=360, step=6):
    n = max(2, round(abs(a1 - a0) / step))
    return [(c[0] + rad * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + rad * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


d.update(icao="SKBG", iata="BGA", name="Aeropuerto Internacional Palonegro", city="Bucaramanga", country="Colombia", version="1.0.0", sims=["xp11", "xp12"], package="",
         creator="El Eden Scenery", short_name="Bucaramanga_Palonegro")
d["repo"] = {"scripts": ["cubierta.py", "asfalto_olvidado.py", "camara_lineas.py"], "blend": "Bucaramanga", "url": "https://github.com/William19D/skbg-bucaramanga-scenery"}      # apt.py repo: which scripts of research/trace go out, name of the .blend
d["todo"] = []
d["sheets"] = ["PuenteMovil"]                                                                    # parts side by side, put together by tools/puente_movil.py
d["ground"] = {"seed": 35, "wear": .9, "colors": {"dirt": [150, 130, 108], "patch": [177, 186, 190]}, "slabs": "research/losas.json", "tones_map": "research/tonos.json", "cover": "research/cubierta.npz", "decals": "runways", "repairs": False}
d["xplane"] = {"ground": "ales", "grass": "3d", "always_flatten": False, "windsocks": []}
for k in ("slabs", "tones_map", "cover"):
    if not os.path.isfile(os.path.join(HERE, d["ground"][k])):
        del d["ground"][k]

# ---------------------------------------------------------------------------------------------------------------- runway
THR = 1050.8                                                                                     # AIP: 2,102 m between thresholds
common = dict(bars=12, bar_width=1.74, bar_length=30.2, digit_height=9.3, digit_gap=2.7, digit_clear=11.6, centre_width=.9, centre_on=30.8, centre_off=19.9, side_width=.9, end_stripe=2.0,
              end_stripe_width=43.6, aim_length=45.3, aim_width=10.4, aim_inner=8.8, touchdown=4, touch_length=23.0, touch_width=3.2, touch_skip=[2], arrow_tip=14.2, arrow_length=30.0,
              arrow_pitch=50.3, arrow_head="open")
d["runways"] = [{
    "ids": ["17", "35"], "ends_ts": [[C, -1202.0], [C, 1175.7]], "width": 45, "surface": "asphalt", "displaced": [151.2, 124.9], "overrun": [0, 0], "shoulder": 0,
    "markings": "precision", "rubber": [.35, .35],
    "marking_sizes": [dict(common, touch_coded=False, bar_start=5.2, aim_start=299.8, arrows=3), dict(common, touch_coded=False, bar_start=6.6, aim_start=301.2, arrows=2)],
    # AIP AD 2.14: edge, threshold, end, centre line every 30 m; PAPI 3 degrees on the left of both landings; no approach lights. Middle of the four lamps on the satellite: those of 35 at t 39.7, 48.8, 58.0 and 67.1,
    # those of 17 by the ends of their strip and the lids behind them
    "lights": {"edge": True, "threshold": True, "centerline": True, "papi": ["17", "35"], "papi_ts": {"17": [-52.5, -751.1], "35": [53.4, 749.4]}}}]

# ------------------------------------------------------------------------------------------------------------- pavements
P = []


def add(name, use, surface, outline, **k):
    P.append(dict(name=name, use=use, surface=surface, outline=r(geom.clean([tuple(q) for q in outline], .03)), holes=[r(h) for h in k.pop("holes", [])], **k))


e = lambda n: [tuple(q) for q in EDGE[n]]
back = lambda n: e(n)[::-1]
pts = lambda n: [tuple(q) for q in LINE[n]["pts"]]
# what a capture hides is not a border: a button of the map lies over the corner of the hangar apron (points 2 to 7), and on the straight edges beside the runway some points jumped
# in to the side line (tufts, joints between captures), which left bites of lawn in the pavement
GOLF_FG = [q for i, q in enumerate(e("golf fg")) if i not in range(2, 8)]


def steady(p, reach=90.0, most=.9):
    """Border east of the runway without the points that lie more than `most` metres inside the middle of their neighbours."""
    mid = lambda q: (lambda m: m[(len(m) - 1) // 2])(sorted(x[0] for x in p if abs(x[1] - q[1]) <= reach))
    return [q for q in p if q[0] - mid(q) <= most]


# the shoulder of taxiway A narrows where the drain of the lake comes near (satellite, s 72 to 100); the yellow edge line has no straight piece there, it comes out of the curve of the lake
A_ESTE_3B = [(max(q[0], -121.9) if q[1] < 100 else q[0], q[1]) for q in e("A este 3b")]
LINE["Borde A este 3"]["pts"] = [[-119.6, 65.0]] + [q for q in LINE["Borde A este 3"]["pts"] if q[1] > 66]
# asphalt outside the side lines of the runway: dark, uneven, three to five metres wide
add("Hombro oeste", "shoulder", "asphalt", [(22.2, 1201.6), (22.2, -1086.5)] + e("pista oeste"))
for i, (a, b) in enumerate(((-1203.4, -737), (-598, -362), (-294, -79), (-1, 408), (470, 1048)), 1):
    q_ = [(min(q[0], -24.4), q[1]) for q in steady(e(f"pista este {i}"))]
    add(f"Hombro este {i}", "shoulder", "asphalt", [(-22.6, a), (q_[0][0], a)] + q_ + [(q_[-1][0], b), (-22.6, b)])             # square ends: slanted ones left a bite of lawn at the exits (capture 109 of 1.4.0)
# corners between the shoulder and the exits, where the two bands do not meet: edge of the asphalt on the satellite
add("Hombro A norte", "shoulder", "asphalt", [(-22.0, -740.5), (-24.4, -740.5), (-24.5, -737.5), (-24.9, -735.0), (-25.6, -732.5), (-26.3, -730.0), (-27.0, -727.5), (-25.0, -726.5), (-22.0, -728.0)])
add("Hombro A sur", "shoulder", "asphalt", [(-22.0, -606.5), (-25.5, -606.5), (-27.15, -605.0), (-27.0, -603.0), (-26.6, -601.0), (-26.1, -599.2), (-25.65, -597.6), (-25.55, -596.0), (-22.0, -596.0)])
add("Hombro C norte", "shoulder", "asphalt", [(-22.0, -80.5), (-27.75, -80.5), (-27.75, -79.2), (-28.0, -77.3), (-29.0, -74.7), (-30.7, -71.3), (-31.7, -68.7), (-34.0, -63.3), (-37.0, -60.0), (-39.7, -57.7), (-42.3, -56.5), (-44.8, -55.4), (-47.3, -54.5), (-47.3, -52.5),
                                               (-42.3, -53.0), (-34.0, -56.0), (-27.0, -66.0), (-22.0, -72.0)])
add("Hombro B sur", "shoulder", "asphalt", [(-22.0, -297.0), (-26.7, -297.0), (-26.6, -295.6), (-27.2, -292.5), (-27.2, -290.0), (-22.0, -290.0)])
add("Hombro B norte", "shoulder", "asphalt", [(-22.0, -365.5), (-26.0, -365.5), (-26.03, -364.0), (-27.9, -361.8), (-24.4, -359.0), (-22.0, -359.0)])
add("Hombro D norte", "shoulder", "asphalt", [(-22.0, 405.0), (-27.3, 405.0), (-27.6, 409.0), (-27.6, 412.0), (-22.0, 412.0)])
add("Borde norte 17", "shoulder", "asphalt", [(-25.8, -1203.5), (47.4, -1203.4), (47.4, -1200), (-25.8, -1200)])
add("Plataforma de giro 17", "taxiway", "asphalt", [(20.5, -1203.0)] + e("pad 17 oeste") + [(20.5, -1085.6)], axis_true=AXIS)
add("Asfalto tras la 35", "shoulder", "asphalt", [(-23.6, 1173), (27.4, 1173), (27.4, 1206.2)] + ragged((27.4, 1206.2), (22.0, 1206.2), (10.0, 1204.9), (-3.4, 1203.6), (-6.0, 1202.0), (-22.9, 1201.2), amp=.12, step=6) + [(-22.9, 1201.2)], axis_true=AXIS)
add("Salida A", "taxiway", "asphalt", [(-20.5, -737)] + e("sal A este") + [(-119.6, -558), (-96.4, -558)] + back("sal A oeste") + [(-20.5, -598)], axis_true=hdg(-1, 1.45))
add("Calle A norte", "taxiway", "asphalt", e("A este") + [(-119.4, -75), (-96.2, -75)] + back("A oeste 2") + [(-96.2, -293.7), (-96.2, -360)] + back("A oeste 1"), axis_true=AXIS)
add("Calle B", "taxiway", "asphalt", [(-100, -360.2)] + e("B n") + [(-20.5, -362), (-20.5, -294)] + back("B s") + [(-100, -293.6)], axis_true=hdg(1, 0))
add("Calle C", "taxiway", "asphalt", [(-119.4, -76.2)] + e("C n") + [(-20.5, -77), (-20.5, -1)] + back("C s") + [(-119.4, -19.6)], axis_true=hdg(1, 0))
add("Calle D", "taxiway", "asphalt", [(-100, 403.6)] + e("D n") + [(-20.5, 408), (-20.5, 470)] + back("D s") + [(-100, 473.4)], axis_true=hdg(1, 0))
add("Calle A sur", "taxiway", "asphalt", [(-119.4, -21)] + e("A este 3a") + A_ESTE_3B + [(-112, 925)] + back("A oeste 4") + [(-96, 473.3), (-96, 404)] + back("A oeste 3b") + back("A oeste 3a") + [(-96, -21)], axis_true=AXIS)
add("Calle A1 y A2", "taxiway", "asphalt", [(-116.6, 921)] + e("35 este") + e("35 sur") + [(-20.5, 1176.4), (-20.5, 1051.4)] + back("A1 isla") + [(-94, 921)], axis_true=AXIS)
SQ = [(-177.1, -276.0), (-207.0, -276.0), (-207.0, -222.4), (-177.1, -222.4)]                     # old concrete of G11 and G12
APRON = FF((5.5, -62.4), (251.2, -62.4), (251.2, 22.6), (53.5, 22.6), (53.5, 77.2), (5.5, 77.2))
add("Plataforma Golf", "apron", "asphalt", [(-119.0, -320)] + e("golf a") + [(-143, -275.7), (-177.1, -276.0), (-177.1, -222.4), (-207.0, -222.4), (-207.0, -264.5), (-210.9, -264.5), (-212.4, -263.9), (-213.4, -262.4), (-213.95, -259.5), (-213.95, -236.5), (-215.2, -236.5), (-215.2, -151.6), (-248.0, -151.6), (-248.0, -100)] +
    [(-270.4, -78.0), (-267.4, -69.8), F(-3.2, -64.6), F(5.5, -62.4), F(5.5, 76.6)] + e("lago")[:-1] + [(-119.4, 72)], axis_true=hdg(1, -.95))
add("Concreto Golf", "apron", "concrete", SQ, slab=[4.6, 4.6], axis_true=AXIS)
add("Plataforma de hangares", "apron", "asphalt", [(-283.6, -281.7), (-264.6, -278.9), (-264.6, -273.9), (-247.4, -273.9), (-247.4, -100), (-270.4, -78.0)] + GOLF_FG[::-1][1:] + [(-288.85, -143.98), (-288.75, -159.0), (-289.12, -159.45), (-289.15, -172.0), (-288.95, -185.0), (-288.6, -196.0), (-287.6, -232.0), (-284.6, -240.0), (-284.2, -267.4)], axis_true=AXIS)
add("Plataforma principal", "apron", "concrete", APRON, slab=[6.16, 6.13], axis_true=uvh(1, 0))
add("Plataforma principal, asfalto", "apron", "asphalt", FF((53.5, 22.6), (251.2, 22.6), (251.2, 82.2), (54.0, 82.4), (54.0, 77.2), (53.5, 77.2)), axis_true=uvh(1, 0))
add("Base bajo las juntas", "shoulder", "asphalt", FF((-2, -61), (251.25, -61), (251.25, 26), (57, 26), (57, 80), (2, 78)))
add("Orilla hangar frente", "shoulder", "asphalt", [(-247.6, -153.7), (-228.3, -153.7), (-227.5, -151.2), (-247.6, -151.2)], axis_true=AXIS)                              # up to its wall (satellite)
# the tip of the grass island between A1 and the runway is paved: old asphalt with two thick yellow bars
add("Punta de la isla A1", "shoulder", "asphalt", [(-55.2, 1036.0)] + [q for q in pts("Borde A1") if q[1] > 1050][::2] + [(-22.65, 1050.9), (-22.65, 1033.2), (-28.7, 1034.0), (-32.0, 1035.7), (-33.7, 1038.7), (-36.0, 1040.0), (-40.0, 1040.3), (-41.3, 1042.3), (-45.0, 1043.4), (-47.5, 1043.2), (-48.9, 1041.3), (-50.2, 1037.0), (-51.4, 1031.0), (-52.2, 1027.5), (-54.6, 1027.5)], axis_true=AXIS)
# worn asphalt between the yellow edge lines and the lawn, wider than the margin of the other lanes (satellite): beside A1 before the tip, and on the north side of B, C and D
for n, out, back_ in (
        ("isla A1", [(-64.4, 997.0), (-63.1, 1000.6), (-61.3, 1004.9), (-59.2, 1009.6), (-57.8, 1013.2), (-56.3, 1016.7), (-54.8, 1020.0), (-53.4, 1023.0), (-52.7, 1025.6), (-51.9, 1028.6)], [(-54.8, 1028.6), (-58.4, 1018.6), (-63.4, 1003.0), (-65.4, 997.0)]),
        ("B norte fuera", [(-77.0, -341.2), (-75.2, -342.6), (-74.0, -343.4), (-72.0, -343.9), (-69.3, -344.4), (-65.5, -344.5), (-62.3, -344.3), (-60.2, -344.6), (-58.6, -345.9), (-57.2, -346.8), (-54.5, -347.2), (-51.0, -347.6), (-48.5, -348.2), (-46.3, -349.1), (-43.6, -349.8), (-41.4, -350.6),
                           (-39.5, -351.8), (-37.8, -352.8), (-35.8, -354.1), (-34.2, -355.7), (-32.8, -357.7), (-31.3, -359.7), (-30.3, -361.4), (-29.2, -363.6), (-28.2, -366.0), (-27.4, -369.0), (-26.9, -372.5), (-26.6, -376.0)], [(-25.0, -376.0), (-25.0, -365.6), (-26.4, -360.6), (-31.6, -352.6), (-35.6, -347.6), (-42.0, -344.6), (-52.0, -342.0), (-60.0, -341.0), (-70.0, -340.2), (-77.0, -340.4)]),
        ("C norte fuera", [(-79.4, -53.3), (-77.0, -54.0), (-74.8, -54.7), (-73.0, -55.4), (-71.0, -56.2), (-68.6, -56.5), (-66.0, -56.6), (-61.0, -56.9), (-56.0, -57.1), (-50.0, -57.4), (-46.0, -57.6), (-43.0, -57.9), (-41.0, -58.3), (-39.2, -58.6)], [(-38.6, -56.6), (-43.0, -54.6), (-47.3, -53.2), (-56.0, -52.0), (-66.0, -51.4), (-74.0, -51.9), (-79.4, -52.9)]),
        ("D norte fuera", [(-91.9, 401.0), (-90.8, 403.6), (-90.0, 406.0), (-89.3, 409.0), (-88.0, 411.5), (-86.6, 414.0), (-85.2, 416.1), (-84.0, 418.3), (-82.7, 420.1), (-80.9, 420.9), (-78.8, 421.4), (-76.5, 422.0), (-74.5, 422.6), (-71.5, 423.2), (-68.5, 423.5), (-65.0, 423.6), (-60.0, 423.5), (-52.0, 423.6), (-46.0, 423.5), (-41.5, 423.4), (-38.6, 423.0)],
                           [(-38.6, 423.8), (-46.0, 425.2), (-60.0, 426.2), (-70.0, 426.0), (-77.0, 425.0), (-82.0, 422.6), (-87.0, 419.0), (-91.0, 413.0), (-92.6, 406.0), (-92.6, 401.0)])):
    add(f"Orilla {n}", "shoulder", "asphalt", geom.simplify(out, .03) + back_, axis_true=AXIS)
# western side of the end of the 35, 1.4 m wider than the margin traced first (satellite)
add("Orilla 35 oeste", "shoulder", "asphalt", [(26.6, 1080.0), (27.3, 1080.0), (28.1, 1087.0), (28.5, 1095.0), (28.5, 1110.0), (28.6, 1120.0), (28.5, 1131.0), (28.8, 1145.0), (28.9, 1156.0), (28.9, 1166.0), (28.6, 1172.0), (28.1, 1178.0), (27.9, 1190.0), (27.8, 1206.0), (26.6, 1206.0)], axis_true=AXIS)
add("Orilla punta A1", "shoulder", "asphalt", [(-28.25, 1033.0), (-28.3, 1034.5), (-28.5, 1040.4), (-27.0, 1040.4), (-27.0, 1033.0)])
# fresh asphalt of December 2026 at head 35 (video of 24 Dec 2026, seconds 179 to 194): the head from s = 1031 with the bend of A1, and the whole lane of A2; the closed area, the tip of the island and A1 before the bend stay old
END35 = geom.offset(pts("Pad 35 sur"), .3)
END35 = END35 if END35[0][1] > pts("Pad 35 sur")[0][1] else geom.offset(pts("Pad 35 sur"), -.3)                                # outer edge of the white end line, from east to west
NEW35 = [[(22.6, 1031.0), (-22.5, 1031.0), (-22.5, 1050.9)] + pts("Borde A1")[:-1][::-1][:33] + [(-44.93, 1065.51), (-64.5, 1077.4), (-85.0, 1100.0), (-85.0, 1177.3)] + END35[1:],
         [(-83.3, 1023.9), (-92.6, 962.0), (-121.0, 960.0), (-121.0, 1178.0), (-101.9, 1177.8), END35[0], (-80.0, 1177.1), (-80.0, 1100.0)]]
with open(os.path.join(HERE, "research", "asfalto35.json"), "w") as f:                            # tools/tonos.py uses it
    json.dump({"fresh": [r(q) for q in NEW35], "old": [r(pts("Cerrada") + pts("Cerrada b")[1:-1]), next(p["outline"] for p in P if p["name"] == "Punta de la isla A1")]}, f)
# the pavement goes on for one to three metres beyond the yellow edge lines, darker, half covered with soil
for i, (n, w) in enumerate((("Borde A este 1", 1.7), ("Borde A oeste 1", 1.6), ("Borde A oeste 2", 1.6), ("Salida A este", 1.9), ("Salida A oeste", 1.9), ("B norte", 1.8), ("B sur", 1.9), ("C norte", 2.3), ("C sur", 1.2), ("Borde A este 3", 1.4),
                            ("Borde A oeste 3", 1.4), ("Borde A oeste 4", 1.4), ("Borde A1", 1.6), ("D norte", 1.2), ("D sur", 1.2), ("Borde lago", 1.0), ("Golf fuera f", .8), ("Golf fuera g", .8), ("Golf fuera e", .7), ("Golf borde a", .8),
                            ("Golf borde b", .7), ("Golf borde c", .5), ("Perim a", .8))):
    p = geom.simplify(geom.resample(pts(n), 4.0), .04)
    add(f"Orilla {n}", "shoulder", "asphalt", geom.offset(p, w) + geom.offset(p, -w)[::-1])
# where two of these margins of different width meet: a slow change instead of a step (the same edge on the satellite)
add("Orilla empalme A y C norte", "shoulder", "asphalt", [(-96.6, -84.5), (-95.0, -84.5), (-94.8, -81.0), (-94.5, -78.0), (-94.25, -76.2), (-94.0, -74.4), (-96.6, -74.4)])
add("Orilla empalme A y C sur", "shoulder", "asphalt", [(-96.6, -16.0), (-95.45, -16.0), (-95.45, -17.5), (-95.2, -18.8), (-94.7, -19.9), (-93.9, -20.7), (-92.9, -21.15), (-91.7, -21.3), (-91.7, -24.0), (-94.5, -24.0), (-96.6, -21.5)])
add("Orilla empalme A y lago", "shoulder", "asphalt", [(-119.0, 61.5), (-121.25, 61.5), (-121.15, 63.8), (-121.25, 67.0), (-121.5, 70.5), (-121.75, 73.0), (-121.9, 75.5), (-119.0, 75.5)])

exec(open(os.path.join(HERE, "tools", "landside.py"), encoding="utf-8").read())
exec(open(os.path.join(HERE, "tools", "perimetro.py"), encoding="utf-8").read())
# soil and dry tufts along the edges of the pavements that meet the lawn: metres and colour
SOIL = [150, 132, 104]
for p_ in P:
    w_ = next((w for k, w in (("Hombro", .8), ("Orilla Golf", .45), ("Orilla", .7), ("Punta de la isla", .7), ("Borde norte 17", .7), ("Asfalto tras", .8), ("Plataforma de giro", .7), ("Via al aeropuerto", .6), ("Via Vereda", .6), ("Via CGAB", .5), ("Glorieta", .5), ("Via bomberos", .5),
                                 ("Ramal", .5), ("Via interna", .5), ("Union", .4), ("Via taxis", .4), ("Acceso", .4), ("Avenida", .35), ("Canal ", .3)) if p_["name"].startswith(k)), None)
    if w_ and "fade" not in p_ and not p_["name"].endswith("fondo"):
        p_["fade"] = [w_, SOIL]
d["pavements"] = P

# ---------------------------------------------------------------------------------------------------------- taxi lines
paint, TL = [], []


def line(name, p=None, width=.15, border=False, **k):
    TL.append(dict(name=name, points=r(p or pts(name)), smooth=False, width=width, border=border, **k))


def paint_line(name, p, color, width, **k):
    paint.append(dict(kind="line", name=name, color=color, width=width, group=k.pop("group", "apron"), points=[tuple(q) for q in p], **k))


W, R, Y = (lambda n, p, w=.15, _c=c, **k: paint_line(n, p, _c, w, **k) for c in ("white", "red", "yellow"))
fill = lambda name, color, outline, **k: paint.append(dict(kind="polygon", name=name, color=color, group=k.pop("group", "road"), outline=[tuple(q) for q in outline], **k))
OLD = dict(group="road", z_order=-20)
sign = lambda name, text, ts, h, height, style, **k: paint.append(dict(kind="sign", name=name, text=text, ts=list(ts), heading_true=h, height=height, style=style, **k))
text = lambda name, t, ts, h, height, color="white", narrow=1.0, **k: paint.append(dict(kind="text", name=name, text=t, ts=list(ts), heading_true=h, height=height, color=color, narrow=narrow, **k))
arrow = lambda name, ts, h, n=3.6, w=.24, color="white": paint.append(dict(kind="arrow", name=name, color=color, group="road", ts=list(ts), heading_true=h, length=n, width=w))

for n, w in (("Eje A", .22), ("Eje A1", .22), ("Eje A2", .3), ("Eje A2 c", .2), ("Eje salida A", .15), ("Eje salida A b", .15), ("Eje B n", .3), ("Eje B s", .3), ("Eje B", .3), ("Eje B pista n", .3), ("Eje B pista s", .3), ("Eje C", .2),
             ("Eje C pista n", .3), ("Eje C pista s", .3), ("Eje C A n", .2), ("Eje C A s", .2), ("Eje D", .22), ("Eje D pista n", .3), ("Eje D pista s", .3), ("Eje C1", .15), ("Eje C1 b", .15), ("Eje C1 c", .15), ("Eje C2", .15), ("Eje C2 b", .15),
             ("Eje G1", .22), ("Eje G1 n", .22), ("Eje G1 s", .22), ("Eje G3", .22), ("Eje G3 n", .22), ("Eje G3 s", .22), ("Eje G5-9", .22),
             ("Eje G5-9 b", .18), ("Eje G5-9 n", .22), ("Eje G5-9 s", .22), ("G7", .3), ("G9 b", .3), ("Eje G7-9", .27), ("Eje hangares", .22), ("Giro 17", .22), ("Giro 35", .27), ("Calle PR", .15)):
    line(n, width=w)
for k, q in ((1, (-288.3, -253.2)), (2, None), (3, (-289.06, -193.5))):                           # up to the floor of the hangar; the one of Aviacol is worn out on its forecourt (marks.py)
    line(f"Hangar r{k}", [q] * bool(q) + pts(f"Hangar r{k}"), width=.22)
for k in range(1, 6):
    line(f"Hangar f{k}", width=.22)
GATE = {"1": 32.2, "2": 73.0, "3": 115.0, "4": 156.8, "5": 211.9}                                # u of the axis of every gate
# both curves from the lane to the axis of a gate, from it: the same at the five gates (S1 at 0.074 m per pixel); each runs through the middle of its numbered plate
TURN = {k: geom.smooth_curve(q, 4) for k, q in {
    "a": [(0, 12.65), (-.27, 14.1), (-.69, 15.4), (-1.3, 16.7), (-2.05, 17.9), (-2.9, 18.85), (-3.84, 19.65), (-4.8, 20.45), (-5.7, 21.15), (-6.7, 21.8), (-7.8, 22.3), (-8.5, 22.5)],
    "b": [(0, 12.65), (.35, 14.1), (.9, 15.5), (1.6, 16.8), (2.4, 17.95), (3.1, 18.85), (3.84, 19.6), (4.7, 20.35), (5.7, 21.05), (6.8, 21.65), (8.0, 22.15), (9.0, 22.5)]}.items()}
for n, u in GATE.items():                                                                        # yellow with a black edge on each side, 0.45 m in all: video of 22 December 2026
    line(f"P{n}", FF((u, -44.2), (u, 12.9)), .25, True, over_paint=True)
    for side, q in TURN.items():
        line(f"P{n} {side}", FF(*((u + x, v) for x, v in q)), .25, True)
# general aviation, on the satellite at 0.07 m per pixel, two by two with the video of 22 December 2026 (253 to 266 s): every stand has a line that turns round, a bar for the nose
# wheel and an open point. What a parked aircraft hides (end of the loops of G5 and G6) follows the shape of G10
line("Eje G10-12", [(-107.85, -268.85), (-112.1, -268.8), (-196.3, -269.1)], .22)
LOOP = {"G12": ([(-197.15, -269.05)], [(-197.15, -243.85), (-196.75, -243.3), (-194.85, -242.7), (-192.9, -243.3), (-191.2, -244.8), (-190.35, -246.9), (-190.3, -249.0), (-191.0, -250.6), (-191.96, -251.35), (-193.3, -252.3)], (-193.3, -260.96)),
        "G11": ([(-175.35, -269.0)], [(-175.35, -243.7), (-174.95, -243.1), (-173.3, -242.8), (-171.4, -243.2), (-169.65, -244.6), (-168.8, -246.5), (-168.7, -248.5), (-169.5, -250.4), (-170.4, -251.5), (-171.4, -252.3)], (-171.4, -261.0)),
        "G10": ([(-153.3, -268.95)], [(-153.3, -242.0), (-153.0, -241.5), (-151.5, -241.2), (-149.9, -241.6), (-148.4, -243.0), (-147.2, -244.2), (-146.4, -244.96)], (-140.6, -244.96)),
        "G4": ([(-107.8, -148.55), (-114.0, -148.55)], [(-164.0, -148.5), (-164.2, -146.85), (-164.4, -145.3), (-163.7, -143.4), (-162.4, -142.0), (-160.5, -141.4), (-158.5, -141.5), (-157.0, -142.3), (-155.65, -143.6), (-154.8, -144.65)], (-145.3, -144.65)),
        "G5": ([(-182.75, -104.85)], [(-182.85, -141.2), (-183.6, -141.5), (-184.9, -141.1), (-186.0, -140.4), (-187.2, -139.1), (-187.96, -137.2), (-188.35, -135.0), (-188.2, -133.2), (-187.5, -131.8), (-186.6, -131.0)], (-186.6, -122.6)),
        "G6": ([], [(-222.4, -108.7), (-223.6, -109.7), (-224.7, -111.3), (-226.5, -114.6), (-227.15, -117.0), (-227.2, -119.1)], (-227.2, -119.5)),
        "G6 b": ([(-227.2, -119.5)], [(-227.2, -129.85), (-226.0, -132.5), (-224.1, -134.1), (-221.8, -134.7)], (-219.5, -134.85)),
        "G6 c": ([(-219.5, -134.85)], [(-202.1, -134.85), (-201.6, -134.55), (-201.28, -133.05), (-201.7, -131.45), (-203.1, -129.95), (-204.3, -128.75), (-205.04, -127.95)], (-205.04, -122.25))}
for n, (a, q, b) in LOOP.items():
    line(n, a + geom.smooth_curve(q, 3) + [b], .3)
line("Eje G7-9 norte", geom.smooth_curve([(-210.4, -104.45), (-212.6, -104.6), (-218.0, -105.2), (-228.4, -106.35), (-245.6, -107.85)], 3), .3)
line("G9", geom.smooth_curve([(-245.6, -107.85), (-247.5, -107.65), (-249.05, -106.8), (-250.4, -105.7), (-251.2, -104.1), (-251.55, -100.9)], 3) + [(-252.3, -92.5)], .3)
line("G8", geom.smooth_curve([(-228.4, -106.35), (-230.2, -105.8), (-231.8, -104.5), (-232.7, -102.7), (-233.0, -100.0)], 3) + [(-238.2, -53.1)], .3)
# from the plates beside taxiway A to its axis
for n, q in (("G1 n", [(-111.0, -226.4), (-109.45, -225.1), (-108.2, -223.7), (-107.8, -222.7)]), ("G1 s", [(-111.0, -206.4), (-110.2, -207.1), (-109.2, -208.2), (-107.8, -209.8)]),
             ("G3 n", [(-111.0, -186.3), (-109.8, -185.4), (-108.6, -184.0), (-108.05, -182.9), (-107.8, -182.0)]), ("G3 s", [(-111.0, -165.4), (-110.2, -166.1), (-108.9, -167.5), (-107.8, -168.9)])):
    line(f"Eje {n} b", geom.smooth_curve(q, 3), .22)
# lead-in lines of the stands 11 to 6. What the parked aircraft hides at 9, 8 and 7 is straight at the other three: from the end of the curve to the bar
for n in ("11", "10", "9", "8", "7", "6"):
    k = 11 - int(n)
    q = pts(f"R{n}")
    if 0 < k < 5:
        q = [z for z in q if (z[0] + 245.6) * .51902 + (z[1] + 8.1) * .85477 < 52.0] + [F(93.3 + 34.6 * (k - 1), 71.0)]
    line(f"R{n}", q, width=.25)
    line(f"R{n} b", width=.25)
d["taxi_lines"] = TL
H1 = [("A norte", (-83.05, -611.15), (.712, -.703), 22.4, "35-17"), ("B", (-77.2, -326.55), (.9895, -.146), 21.6, "35-17"), ("C", (-76.35, -37.35), (.990, -.139), 20.6, "35-17"), ("D", (-74.4, 439.2), (1, 0), 21.4, "35-17"),
      ("A sur", (-101.8, 934.5), (.275, .9615), 21.6, "35-17"), ("A2", (-75.6, 1164.55), (1, 0), 23.0, "35-17")]
d["holds"] = [{"runway": "17/35", "name": n, "ts": list(ts), "heading_true": hdg(*u), "width": w, "pattern": "A", "enhanced": False} for n, ts, u, w, t in H1]

# ------------------------------------------------------------------------------------------------------- edges and limits
for n in ("Borde A1", "Borde A este 1", "Borde A este 3", "Borde A oeste 1", "Borde A oeste 2", "Borde A oeste 3", "Borde A oeste 4", "Salida A este", "Salida A oeste", "B norte", "B sur", "C norte", "D sur", "D sur b", "Cerrada", "Cerrada b", "Pad 35 este", "D norte"):
    Y(n, pts(n), .24, gap=.16, style="edge", group="taxi")
split = lambda p, t: ([q for q in p if q[0] <= t], [q for q in p if q[0] > t])
for n, t in (("C sur", -45), ("D norte b", -36)):                                                # dashed beside the runway: video of 24 Dec 2026
    a, b = split(geom.resample(pts(n), 1.0), t)
    Y(n, geom.simplify(a, .01), .24, gap=.16, style="edge", group="taxi")
    Y(n + " cortada", geom.simplify([a[-1]] + b, .01), .24, gap=.16, style="edge", group="taxi", on=1.5, off=1.5)
for n in ("Golf borde a", "Golf borde b", "Golf borde c", "Golf borde d", "Golf fuera a", "Golf fuera b", "Golf fuera c", "Golf fuera d", "Golf fuera f", "Golf fuera g", "Perim a", "Perim b", "Perim c", "Perim d"):
    Y(n, pts(n), .22, gap=.2 if n.startswith("Perim") else .14, style="edge", group="taxi")
for n, q in (("Golf fuera a2", [(-265.1, -278.2), (-265.0, -273.3)]), ("Golf fuera e", [(-287.9, -192.9), (-288.25, -183.7), (-288.6, -170.6)] + pts("Golf fuera e")),
             ("Golf esquina", [(-250.7, -153.1), (-248.4, -153.1), (-248.4, -146.2), (-209.3, -146.2)])):
    Y(n, q, .22, gap=.14, style="edge", group="taxi")
Y("Golf fuera a3", [(-277.9, -280.3), (-277.9, -267.3)], .3, group="taxi")
paint.append(dict(kind="line", name="Borde lago", color="yellow_worn", width=.2, gap=.15, style="edge", group="taxi", points=pts("Borde lago")))
for n, w in (("Pad 17 este", .6), ("Pad 17 norte", .5), ("Pad 17 oeste", .6), ("Pad 35 sur", .6), ("Pad 35 oeste", .5)):
    W(n, pts(n), w, group="taxi")
for n in ("Eje A2 b", "Eje D grueso"):                                                           # wide dashes 3 m on, 1 m off before the holding positions
    Y(n, pts(n), .95, style="dashed", on=3.0, off=1.0, group="taxi")
p = geom.resample(pts("Eje A"), 1.0)
Y("Eje A grueso", geom.simplify(p[-54:-3], .01), .95, style="dashed", on=3.0, off=1.0, group="taxi")
for n in ("Eje G2", "Eje G2 n", "Eje G2 s"):
    Y(n, pts(n), .22, style="dashed", on=1.1, off=1.1, z_order=12)
Y("Eje G2 n b", geom.smooth_curve([(-111.0, -192.6), (-110.2, -192.2), (-108.9, -191.3), (-108.1, -190.1), (-107.8, -189.0)], 3), .22, style="dashed", on=1.1, off=1.1)
Y("Eje G2 s b", geom.smooth_curve([(-111.0, -175.2), (-110.2, -175.7), (-108.5, -176.9), (-107.8, -177.7)], 3), .22, style="dashed", on=1.1, off=1.1)
for n in ("C1 previa", "C2 previa"):
    paint_line(n, pts(n), "yellow_worn", .15)
paint_line("Vieja 35", pts("Vieja 35"), "yellow_worn", .2)
for n, w in (("Vieja 17", .5), ("Vieja B", .3), ("Vieja C1", .5), ("Vieja C1 b", .3), ("Vieja C1 c", .4), ("Vieja G7", .3), ("Vieja G7 b", .3), ("Vieja C", .35), ("Vieja C b", .3), ("Vieja C a", .3), ("Vieja T", .3), ("Vieja G1b", .3),
             ("Vieja hang c", .3)):
    paint_line(n, pts(n), "erased", w, **OLD)
# white and red lines of the aprons
W("Blanca Golf", pts("Blanca Golf")[:-2] + [(-150.5, -109.2), (-152.5, -105.8), (-153.4, -103.7), (-154.7, -102.3)], .15)
W("Blanca Golf b", pts("Blanca Golf b"), .15)
for n in ("Blanca vieja", "Blanca vieja b", "Blanca vieja c"):
    paint_line(n, pts(n), "white_worn", .18, z_order=-14)
W("Borde G7-9", pts("Borde G7-9"), .3)
W("Borde G7-9 b", pts("Borde G7-9 b"), .3)
CORE = []


def limit(name, p, red, white, on=0, off=0):
    """Limit of an apron: a red line with a white edge on each side. All the edges go first and all the red after them, so two limits join like in reality; the dashes are cut on the
    middle line and stay whole round a corner."""
    for i, q in enumerate(geom.dashes(p, on, off) if on else [p]):
        for g in (-1, 1):
            W(f"{name} {g}", geom.offset(q, g * (red + white) / 2), white)
        CORE.append((name, q, red))


# red limits of the general aviation: thin, with white edges (V2, 254 to 258 s: 0.4 m in all the strong ones); solid or dashed as on the satellite
for n, q in (("a", [(-176.9, -256.9), (-145.05, -256.9), (-145.15, -128.3), (-186.0, -127.2), (-202.0, -126.8), (-204.85, -126.6), (-210.04, -127.5), (-219.7, -132.5), (-219.85, -145.4)]), ("b", [(-188.9, -166.5), (-179.1, -157.1), (-175.5, -152.7)]),
             ("d", pts("Rojo g789 b")), ("e", pts("Rojo g789 c")), ("f", pts("Rojo g789 d"))):
    limit("Rojo " + n, q, .22, .10)
paint_line("Rojo c", [(-263.1, -92.9), (-265.5, -68.3), (-260.01, -67.71)], "red_worn", .22, z_order=-6)                         # the side and the corner by G9 are faded: thin and pink on the satellite
for n, q in (("g", [(-145.2, -214.5), (-174.5, -214.85), (-175.1, -214.3), (-194.85, -194.85), (-195.6, -194.15), (-208.6, -194.1)]), ("h", [(-199.65, -223.1), (-199.65, -206.6), (-188.5, -206.6), (-185.6, -204.15)]),
             ("i", [(-208.6, -173.2), (-199.7, -173.2), (-199.65, -165.9), (-188.7, -165.8)]), ("j", [(-208.9, -149.65), (-176.0, -149.5)])):
    limit("Rojo " + n, q, .13, .07)
for n, q in (("k", [(-185.6, -204.15), (-176.6, -195.5)]), ("l", [(-199.7, -173.2), (-199.7, -184.8), (-188.35, -184.8), (-177.5, -195.4)]), ("m", [(-199.7, -173.2), (-195.1, -173.2), (-190.8, -169.0), (-188.9, -166.5)])):
    limit("Rojo " + n, q, .13, .07, 1.0, 1.0)
for n in ("Limite a", "Limite c", "Limite d", "Limite e", "Limite f", "Limite g"):               # red band edged with white, 0.55 m in all
    p = pts(n)
    for g in (-1, 1):
        W(n + f" {g}", geom.offset(p, g * .21), .13)
    R(n, p, .29)
p = pts("Limite b")                                                                              # the long one: the old black band shows beside it
for g in (-1, 1):                                                                                # video of 22 December 2026 at 302 s: 0.56 m in all, then 0.36 m of concrete and the old band, 0.57 m
    W(f"Limite b {g}", geom.offset(p, g * .205), .15)
R("Limite b", p, .27)
paint_line("Limite b viejo", geom.offset(p, -.92), "erased", .57, **OLD)
fill("Limite esquina", "erased", FF((-1.9, -.6), (.1, -2.5), (2.0, -.5), (0.0, 1.6)), z_order=-20)
for k in range(-1, 4):                                                                           # limits of the stands 6 to 11, the same thin line
    for x in "abc":
        limit(f"Rosa {k} {x}", pts(f"Rosa {k} {x}"), .13, .07)
limit("Rosa 4", FF((237, 50), (244.6, 63.5)), .13, .07)

exec(open(os.path.join(HERE, "tools", "marks.py"), encoding="utf-8").read())
for p in paint:
    for k in ("points", "outline"):
        if k in p:
            p[k] = r(p[k])
    if "ts" in p:
        p["ts"] = [round(v, 2) for v in p["ts"]]
d["paint"] = paint
exec(open(os.path.join(HERE, "tools", "layout.py"), encoding="utf-8").read())
for k in ("objects", "library_objects", "lights"):
    d.setdefault(k, [])
from aptkit import joints  # noqa: E402
for _ in range(2):                                                                               # no line of lawn between two pavements that touch in reality
    joints.close(d["pavements"], d["buildings"])
d["sources"] = [q for q in d["sources"] if "openstreetmap" in str(q).lower()][:1] + [                 # `credit` goes into the readme of the package: their licenses ask for it
    dict(what="Heights of the hills round the plateau (tools/relieve.py), blurred", url="https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM",
         date="2026-12-24", license="Copernicus DEM GLO-90, free, with this notice",
         credit="The hills around the airport were produced using Copernicus WorldDEM-90 (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved."),
    dict(what="Heights of the hills round the plateau (tools/relieve.py), blurred", url="https://www.opentopodata.org/datasets/srtm/", date="2026-12-24", license="public domain", credit="Also with heights of the Shuttle Radar Topography Mission (NASA, NGA)."),
]
d["readme"] = [
    dict(title="GROUND", sims=["xp12"], relief=True, lines=[
        "The airport stands on the default terrain of X-Plane 12. The custom mesh of this scenery, zzz_SKBG_terrain, is made for X-Plane 11 and comes with that package.",
        "The default terrain does not follow the ramps and the road in front of the terminal: buildings of the land side can stand above or below it."]),
    dict(title="BOARDING BRIDGES", sims=["xp11"], lines=[
        "Stands 1 to 5 have moving bridges, without plugins. Stop on the line of the stand, set the parking brake and shut down engine 1: the bridge comes to the door while the engine",
        "runs down, and goes back when you start it again. Keep the brake set until then: released with the engine off, the bridge jumps to its parked place. They know the usual single-aisle airliners: A320 family, 737, E-Jets, MD-80, 757."]),
    dict(title="MARSHALLERS", lines=[
        "At each of the stands 1 to 5 a marshaller stands on the line and guides the airplane that you fly, without plugins. They stand still until your airplane is in front of their gate and turned to it, with engine 1 running:",
        "only the marshaller of that gate moves. Taxi at less than 10 knots. The signals:",
        "- one arm stretched out and still, the other forearm beckoning, from level to upright: turn to the side of the still arm, also for small corrections on the straight;",
        "- both forearms beckoning, from level to upright: straight ahead;",
        "- both arms patting the air: slower (you have more than 10 knots, or more than 8 near the end);",
        "- arms level, then going up until the wands cross: stop. They cross when the nose wheel is on its line, the one for propeller airplanes or the one for jets.",
        "Set the parking brake, and the arms go down. Shut down engine 1, and the marshaller steps beside the line to leave room for the tug. Only your own airplane is seen, not the traffic of the simulator.",
        "The plugin AutoDGS stays off at this airport (file no_autodgs), or a second marshaller would stand in front of you."]),
    dict(title="ILS", lines=[
        "Runway 35 has the ILS of X-Plane's own navigation data: IBGA, 110.70 MHz. The localizer behind the threshold of runway 17 is the one that X-Plane draws.",
        "The glide path mast is ours, where the real one stands. The one of X-Plane stood in front of the PAPI, and only a library entry can take it away, which holds for the whole world:",
        "while this scenery is installed, the glide path masts of all other airports are drawn by a model of this package too. Their ILS works as before."]),
    dict(title="PUSHBACK", lines=[
        "No tug waits in front of the gates. The one of X-Plane is parked in the yard of the ground equipment, east of the apron, and comes along the service lane when you ask X-Plane for a pushback.",
        "It is the only service vehicle that X-Plane drives here."]),
    dict(title="HANGARS", lines=[
        "Nine start positions lie inside the hangars of the Golf apron. In the list of ramp starts their names begin with Hangar: LANS, FCV, rayado, abovedado, rojo, gris, TAR Tadema, Aviacol and de cuadros.",
        "The gates stand open: start the engine and taxi straight out. Only the airplane that you fly starts there, X-Plane puts no other traffic in hangars.",
        "Largest airplane that gets out without touching anything, wing span x length in metres: LANS 16.6 x 13.4; FCV, rojo and gris 15 x 12; de cuadros 15.4 x 11; abovedado 14 x 12;",
        "TAR Tadema 13 x 9.5; rayado 12 x 9; Aviacol 11 x 9 (a Cessna 172 has 11 x 8.3)."]),
    dict(title="SUPPOSED, BECAUSE NO PICTURE SHOWS IT", lines=[
        "- Texts of the eight narrow plates along the taxiways (G10 / 12, G5 / G9, C1 / C2, 35 / 17): place and shape are real, the letters cannot be read.",
        "- Inside of the terminal beyond what two videos show; inside of the tower, the fire station and the air traffic building.",
        "- Below the terminal: what the blocks of the pier hide on the videos (a few columns, the east wall). Rear door of the fire station; walls of two blue sheds.",
        "- Check-in hall: desks 37 to 42 and the backs of the hanging signs; the passage beside the shop, which ends in closed doors; furniture inside the shops.",
        "- Flight boards: the real departures of 25 December 2026 from 14:00 on. A gate only where the airline publishes it (LATAM); which flights are boarding is supposed.",
        "- Rain streaks and dust on the walls: how strong they are is read on photos and videos, which streak lies where is not.",
        "- Light behind the high windows of the terminal and in the tunnels of the bridges at night.",
        "- Telecommunication towers on the hill: place and height measured, bracing and antennas simplified; houses at their feet simplified.",
        "- Hangars: every gate is shown open, some were closed on the videos. Lamps, fire extinguishers and part of the furniture where no video shows the inside. The names of the start positions",
        "  describe the hangars: their real numbers are unknown. The word TADEMA is written with a similar font.",
        "- Marshallers: seen on a video of 24 December 2026 at stand 4, on the line, from behind; the front of the vest and the other four stands are supposed.",
        "- Fence north-east behind the lake, west of the southern half of the runway and along the public road.",
        "The works of December 2026 are shown as they were that month: fresh asphalt at runway 35, cut slopes, mounds and earth roads."]),
]
with open(PATH, "w", encoding="utf-8", newline="\n") as f:
    json.dump(d, f, indent=1, ensure_ascii=False)
print("OK   ", len(P), "pavements,", len(d["buildings"]), "buildings,", len(d["paint"]), "paint entries")
