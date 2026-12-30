"""Every mark of SKBG that is not one of the traced lines of research/trace/lines.json. Read by plan.py. Positions measured on the captures; colours and texts read on the videos of
22 and 24 December 2026 and on the photo from the tower of December 2025 (research/evidence.md)."""
up = lambda h: (math.sin(math.radians(h - AXIS)), math.cos(math.radians(h - AXIS)))
P_S, M_S, P_T, M_T = hdg(0, 1), hdg(0, -1), hdg(1, 0), hdg(-1, 0)
PLATE = ["yellow", "black", [["black", .22]], .34]
PALE = ["white", "black", [["black", .18]], .34]
WORN_PLATE = ["yellow_worn", "black", [["black", .22]], .34]
RUNWAY_PLATE = ["black", "white", [["white", .22]], .5]
A_PLATE = ["black", "yellow", [["white", .45]], .2]                                                # letters yellow, frame white: owner, 26 December 2026 (RAC 14), and the satellite when it is measured (evidence.md)
TALL = dict(stroke=.24, gap=.34)                                                                 # letters painted with tape: about 2.1 m high, narrow, strokes of .25 m (V1, 51.5 s; satellite)


def tora(name, number, c, h, size):
    """Declared distance beside the numbers of a head: TORA over the figure, with a small m."""
    u = up(h)
    at = lambda x, y: (c[0] + u[1] * x + u[0] * y, c[1] - u[0] * x + u[1] * y)
    sign(name, " ", c, h, 2.0, A_PLATE, size=size, group="taxi")
    text(name + " letras", "TORA", at(0, 1.38), h, 2.1, "yellow", .70, stroke=.27, gap=.22, group="taxi")
    text(name + " cifra", number, at(-.85, -1.38), h, 2.05, "yellow", .52, stroke=.24, gap=.17, group="taxi")
    text(name + " metros", "M", at(1.62, -1.80), h, 1.2, "yellow", .95, stroke=.24, group="taxi")


old = lambda name, o, z=-20, color="erased": fill(name, color, o, z_order=z)
dash = lambda name, p, w=.15, on=3.0, off=5.0, color="white", **k: paint_line(name, p, color, w, style="dashed", on=on, off=off, **k)
disc = lambda name, c, rad, color, **k: fill(name, color, ring(c, rad, 0, 345, 15), **k)


def hatch_band(name, quads, d, pitch, width, color, z=0):
    """Stripes with one direction d = (u, v) and one phase over a curved band cut into convex quads (u, v)."""
    v = (U[0] * d[0] + V[0] * d[1], U[1] * d[0] + V[1] * d[1])
    n, o = (-v[1], v[0]), F(*quads[0][0])
    for j, z_ in enumerate(quads):
        z_ = geom.ccw(FF(*z_))
        ks = [(q[0] - o[0]) * n[0] + (q[1] - o[1]) * n[1] for q in z_]
        for i in range(math.floor(min(ks) / pitch), math.ceil(max(ks) / pitch) + 1):
            f = (o[0] + n[0] * i * pitch, o[1] + n[1] * i * pitch)
            for q in geom.strip([(f[0] - v[0] * 60, f[1] - v[1] * 60), (f[0] + v[0] * 60, f[1] + v[1] * 60)], width):
                q = geom.clean(geom.clip_convex(q, z_), .05)
                if len(q) > 2 and abs(geom.area2(q)) > .02:
                    fill(f"{name} {j} {i}", color, q, group="road", z_order=z)


def hatch(name, poly, angle, pitch, width, color="red", z=0):
    """Thin parallel stripes inside a convex polygon. angle: in the plane (t, s), from +t towards +s."""
    z_ = geom.ccw([tuple(q) for q in poly])
    v, n = (math.cos(math.radians(angle)), math.sin(math.radians(angle))), (-math.sin(math.radians(angle)), math.cos(math.radians(angle)))
    ks, reach = [q[0] * n[0] + q[1] * n[1] for q in z_], max(math.dist(a, b) for a in z_ for b in z_)
    c, k, i = (sum(q[0] for q in z_) / len(z_), sum(q[1] for q in z_) / len(z_)), min(ks) + pitch * .5, 0
    m = c[0] * v[0] + c[1] * v[1]
    while k < max(ks):
        f = (k * n[0] + v[0] * m, k * n[1] + v[1] * m)
        for q in geom.strip([(f[0] - v[0] * reach, f[1] - v[1] * reach), (f[0] + v[0] * reach, f[1] + v[1] * reach)], width):
            q = geom.clean(geom.clip_convex(q, z_), .05)
            if len(q) > 2 and abs(geom.area2(q)) > .02:
                fill(f"{name} {i}", color, q, group="apron", z_order=z)
        k, i = k + pitch, i + 1


def tbar(name, c, u, half, w=.45, color="yellow", **k):
    """Bar across a lead-in line. u: direction of the line."""
    n = math.hypot(*u)
    paint_line(name, [(c[0] - u[1] / n * half, c[1] + u[0] / n * half), (c[0] + u[1] / n * half, c[1] - u[0] / n * half)], color, w, **k)


# ---------------------------------------------------------------------------------------------------- runway, head 17
for i, o in enumerate([(-8.3, -4.6, -1123.7, -1114.6), (-11, -8, -1078, -1070), (11.8, 14.2, -1160, -1152.6), (12.6, 13.2, -1169, -1160), (11.7, 14.1, -1141.6, -1135.2), (14.4, 18, -1131, -1124.4), (10.2, 14.1, -1111.2, -1105.8),
                       (-10.6, -8.1, -1013.7, -1011.2), (-9.6, -4.8, -1000.6, -993)]):
    old(f"parche 17 {i}", box(*o))
for s in (-1175.6, -1148.3, -1120.8):                                                             # short ticks on the shoulders
    for a, b in ((-24.3, -23.2), (44.4, 45.8)):
        W(f"marca {s} {a}", [(a, s), (b, s)], .3, group="taxi")
tora("TORA 17", "2252", (-9.1, -1137.2), P_S, [6.4, 7.1])
tora("TORA 35", "2226", (7.0, 1137.8), M_S, [6.2, 7.0])
# -------------------------------------------------------------------------------------- head 35: closed corner between A1 and A2
for i, (a, b) in enumerate([((-83.1, 1070.3), (-74.8, 1070.3)), ((-74.8, 1070.3), (-68.3, 1068.0)), ((-83.1, 1085.5), (-75.6, 1085.5)), ((-83.1, 1100.6), (-75.6, 1100.6)), ((-83.1, 1115.7), (-75.6, 1115.7)), ((-83.1, 1134.2), (-75.6, 1134.2)),
                            ((-79.8, 1149.4), (-74.4, 1144.8)), ((-64.6, 1144.8), (-64.6, 1152.2)), ((-52.7, 1144.8), (-52.7, 1152.2)), ((-40.9, 1144.8), (-40.9, 1152.2)), ((-30.2, 1143.9), (-25.1, 1149.2)), ((-30.0, 1133.6), (-22.9, 1133.6)),
                            ((-30.0, 1118.6), (-22.9, 1118.6)), ((-30.0, 1108.4), (-22.9, 1108.4)), ((-31.4, 1096.7), (-31.4, 1104.2)), ((-44.0, 1095.3), (-46.2, 1102.4)), ((-55.1, 1090.0), (-59.4, 1095.7)), ((-63.3, 1080.6), (-69.3, 1083.6)),
                            ((-46.2, 1060.6), (-39.6, 1058.0)), ((-33.8, 1073.1), (-33.6, 1065.9))]):
    paint_line(f"cerrada {i}", [a, b], "yellow", .9, group="taxi")
for t in (-100.3, -94.4, -88.3):
    W(f"guion A {t}", [(t - .9, 1043.3), (t + .9, 1043.3)], .3, group="taxi")
sign("letra A2", "A2", (-95.0, 979.7), P_S, 2.6, A_PLATE, size=[3.3, 4.45], narrow=.52, stroke=.26, gap=.30, group="taxi")
sign("letra A1", "A1", (-72.2, 1025.8), 177.0, 2.6, A_PLATE, size=[3.2, 4.45], narrow=.56, stroke=.26, gap=.30, group="taxi")
# --------------------------------------------------------------------------------------------------- taxiway A and its crossings
for s, c in ((-197.7, "white"), (391.9, "white"), (488.0, "white"), (405.0, "erased"), (473.3, "erased")):           # intermediate holding positions, by G2 and beside D
    dash(f"cruce A {s}", [(-117.6, s), (-97.7, s)], .3, .9, .9, c, group="road" if c == "erased" else "taxi", **({"z_order": -20} if c == "erased" else {}))
# across C1 and C2 an old holding pattern of which one row of dashes is left: its other row and the two full lines on the side of the apron are covered in black (V1, 59 s)
for i, (a, b) in enumerate((((-157.0, -78.4), (-144.8, -59.0)), ((-157.1, -15.3), (-145.1, 4.1)))):
    n_ = ((a[1] - b[1]) / math.dist(a, b), (b[0] - a[0]) / math.dist(a, b))
    side_ = lambda k: [(q[0] + n_[0] * k, q[1] + n_[1] * k) for q in (a, b)]
    for j, k in enumerate((.62, 1.24)):
        dash(f"linea tapada {i} {j}", side_(k), .36, 40, 1, "erased", group="road", z_order=-20)
    dash(f"guiones tapados {i}", side_(-.62), .38, 1.05, .95, "erased", group="road", z_order=-20)
    dash(f"intermedia {i}", [a, b], .32, 1.05, .95, "yellow_worn", group="taxi")
for i, o in enumerate((rot((-201.4, -54.2), (0, 1), 4, 4), rot((-176.6, -57.2), (.5, .866), 5, 5), rot((-170.1, -14.9), (1, .06), 6.5, 3.4), rot((-162.5, -11.7), (1, .06), 3, 2.2), rot((-156.5, -7.7), (.5, .866), 6, 6),
                       rot((-213.15, -5.15), (6.7, -2.5), 7.2, 1.0), box(-120.6, -117.8, -250.9, -245.1), box(-120.6, -117.8, -199.4, -193.9), box(-120.6, -117.8, -148.2, -142.6), box(-111, -108, 872, 881))):
    old(f"tapado A {i}", o)
old("parche claro A", box(-120.4, -117.5, -106.4, -100.4), color="patch")
line("Eje G5-9 m", [(-159.3, -105.6), (-150.4, -105.8)], .22)
sign("35-17", "35-17", (-155.5, -105.9), P_T, 2.35, ["erased", "white", [["white", .08], ["red", .18], ["white", .08]], .5], size=[8.5, 4.1], narrow=.86, stroke=.36, gap=.42, group="taxi")
# limit of the area of the tower on the way out of Golf: one line and one row of dashes towards the runway, pale (satellite; V2, 258 s)
paint_line("limite Golf", [(-152.2, -114.5), (-152.2, -97.2)], "yellow_worn", .20, group="taxi")
dash("limite Golf guiones", [(-151.4, -114.5), (-151.4, -97.2)], .20, .95, .85, "yellow_worn", group="taxi")
# arrow plates beside the line, all read by whoever taxies along it: three short rows on a narrow plate, four of them with a point (satellite). The video shows them black on yellow; their rows
# are not readable: deduced from where each line goes. The middle row shows two dark ends .8 m apart on the three clearest plates (C1-C2 and both of C): a double arrow is deduced
for n, a, b, c, h, size, tip in (("G10-12 norte", "G10", "12", (-112.05, -274.3), P_S, [2.5, 6.0], -.6), ("G10-12", "G10", "12", (-111.75, -259.6), P_S, [2.5, 6.0], 0), ("G5-9 norte", "G5", "G9", (-111.6, -122.3), P_S, [2.5, 6.0], -.6),
                                 ("G5-9", "G5", "G9", (-111.55, -88.7), P_S, [2.5, 6.0], -.6), ("C2 flecha", "C1", "C2", (-114.2, -64.2), 188.6, [2.5, 6.0], -.6), ("pista B", "35", "17", (-88.8, -322.6), P_T, [2.5, 6.0], -.6),
                                 ("pista C norte", "35", "17", (-81.9, -40.6), P_T, [2.4, 6.1], .6), ("pista C sur", "35", "17", (-81.4, -33.5), 251.0, [2.4, 6.2], 0)):
    sign("placa " + n, f"{a}\n↔\n{b}", c, h, 1.35, PLATE, size=size, narrow=.62 if len(a) > 2 else .80, stroke=.20, gap=.18, point=tip, group="taxi")
# plates of the branches G1 to G4: one row, turned to whoever taxies towards them (satellite at .07 m; G4 is read from the axis)
for t_, s_, h in (("G1", -227.4, M_S), ("G1", -205.1, P_S), ("G2", -192.5, M_S), ("G2", -174.9, P_S), ("G3", -186.6, M_S), ("G3", -164.3, P_S), ("G4", -148.6, M_T)):
    sign(f"placa {t_} {s_}", t_, (-113.0, s_), h, 2.0, PLATE, size=[3.4, 3.3], narrow=.80, group="taxi", **TALL)
for i, q in enumerate(([(-112.5, -197.4), (-110.9, -195.8), (-109.8, -194.0), (-108.6, -191.7), (-108.0, -190.1)], [(-111.4, -204.7), (-110.2, -206.3), (-108.6, -208.4)], [(-108.0, -160.5), (-108.6, -157.9), (-110.0, -154.9), (-112.3, -152.4), (-115.9, -150.4)],
                       [(-110.9, -145.3), (-109.5, -143.5), (-108.4, -141.3), (-108.0, -140.1)])):                       # what is left of older curves
    paint_line(f"curva vieja A {i}", q, "yellow_worn", .15, z_order=-14, smooth=True)
diamond = lambda c, u, d=.85: [(c[0] + u[0] * d, c[1] + u[1] * d), (c[0] + u[1] * d, c[1] - u[0] * d), (c[0] - u[0] * d, c[1] - u[1] * d), (c[0] - u[1] * d, c[1] + u[0] * d)]
fill("spot 1", "yellow", diamond((-107.8, -201.7), (0, 1)), group="taxi", z_order=50, over_lines=True)
text("spot 1 letras", "S1", (-104.9, -201.7), P_S, 2.1, "yellow", .8, group="taxi", z_order=50)
for n, u_ in (("S2", 4.3), ("S3", 117.9), ("S4", 181.7)):
    fill(f"spot {n[1]}", "yellow", diamond(F(u_, 22.5), U), group="taxi", z_order=50, over_lines=True)
    text(f"spot {n[1]} letras", n, F(u_, 25.5), uvh(-1, 0), 2.1, "yellow", .8, group="taxi", z_order=50)
# branches of C: C1 is read on the videos of 24 December; the others on the satellite at .07 m, turned to whoever reads them (C a stroke with serifs, 1 a plain stroke, 2 two dark ends)
for n, t_, ts, h, size, st in (("C2 a", "C2", (-112.8, -98.0), 125.5, [2.9, 3.35], PLATE), ("C2 b", "C2", (-147.4, -73.2), 99.0, [2.95, 3.2], PLATE), ("C2 c", "C2", (-225.9, -5.8), 340.0, [2.6, 3.2], PLATE),
                               ("C1 a", "C1", (-229.5, 16.1), 243.5, [2.9, 3.2], PLATE), ("C1 b", "C1", (-209.2, 25.6), 244.5, [2.8, 3.2], PLATE), ("C1 c", "C1", (-111.6, .1), 3.0, [2.9, 2.9], WORN_PLATE),
                               ("C1 d", "C1", (-104.3, -35.8), 81.5, [3.0, 3.2], PLATE), ("C2 d", "C2", (-99.7, -45.0), 25.0, [2.8, 3.1], PLATE)):
    sign("placa " + n, t_, ts, h, 2.05, st, size=[size[0] + .3, size[1] + .3], narrow=.70 if t_[-1] != "2" else .62, group="taxi", **TALL)
old("placa C1 vieja", rot((-233.9, 8.8), (1, .2), 3.3, 3.0), color="yellow_worn")

# --------------------------------------------------------------------------------------------------------- Golf: general aviation
for n, ts, h, st, size, k in (("G5", (-182.9, -109.9), M_T, PALE, [3.75, 3.4], .92), ("G6", (-227.7, -116.9), 41.5, PALE, [3.75, 3.5], .98), ("G7", (-219.2, -56.2), 63.4, PLATE, [3.8, 3.55], .84), ("G8", (-237.5, -58.2), 64.4, PLATE, [3.85, 3.45], .84),
                              ("G9", (-255.6, -62.8), M_T, PLATE, [3.8, 3.5], .86), ("G10", (-153.4, -263.6), M_T, PLATE, [4.65, 3.6], .84), ("G11", (-175.5, -263.6), M_T, PLATE, [4.6, 3.5], .92), ("G12", (-197.1, -263.6), M_T, PLATE, [4.65, 3.5], .86)):
    sign("puesto " + n, n, ts, h, 2.05, st, size=size, narrow=k, stroke=.27, gap=.34, group="apron")
CC = (-190.5, -262.8)
W("circulo Golf", ring(CC, 9.0), .5)
paint_line("circulo Golf fuera", ring((-190.8, -263.1), 12.7), "white_worn", .15)
paint_line("circulo Golf tapado", ring((-193.5, -236.1), 9.1), "erased", .5, **OLD)
paint_line("circulo Golf tapado b", ring((-193.4, -235.9), 13.4), "white_worn", .12)
old("H tapada a", box(-193.4, -187.7, -267.4, -258))
old("H tapada b", box(-196.3, -190.5, -240.8, -231.5))
for i in range(8):
    t_ = -203.58 + i * 3.56 / 7
    fill(f"cruce Golf {i}", "white", box(t_ - .125, t_ + .125, -263.65, -261.55), group="road")


def zone(name, parts, angle, at, pitch=1.10):
    """Hatching of a restricted area: the same thin line as its limits, red with white edges. parts: convex pieces; angle: of the strokes, from +t towards +s; at: a point on the middle
    of one stroke. Direction, pitch and place of the strokes measured on the satellite, eight areas."""
    v = (math.cos(math.radians(angle)), math.sin(math.radians(angle)))
    n = (-v[1], v[0])
    for z_ in parts:
        z_ = geom.ccw([tuple(q) for q in z_])
        ks = [(q[0] - at[0]) * n[0] + (q[1] - at[1]) * n[1] for q in z_]
        for i in range(math.ceil(min(ks) / pitch), math.floor(max(ks) / pitch) + 1):
            f = (at[0] + n[0] * i * pitch, at[1] + n[1] * i * pitch)
            for color, w, z in (("white", .28, 0), ("red", .14, 1)):
                for q in geom.strip([(f[0] - v[0] * 60, f[1] - v[1] * 60), (f[0] + v[0] * 60, f[1] + v[1] * 60)], w):
                    q = geom.clean(geom.clip_convex(q, z_), .08)
                    if len(q) > 2 and abs(geom.area2(q)) > .04:
                        fill("zona " + name, color, q, group="apron", z_order=z)


ZG = {"G1": ([[(-176.9, -234.35), (-176.85, -236.4), (-174.8, -238.95), (-145.15, -238.95), (-145.15, -234.35)]], 135, (-159.87, -236.70), [[(-176.9, -234.35), (-145.15, -234.35)], [(-176.85, -236.4), (-174.8, -238.95), (-145.15, -238.95)]]),
      "G10": ([box(-163.95, -160.8, -256.9, -238.95)], 135, (-162.41, -248.17), [[(-163.95, -256.9), (-163.95, -234.35)], [(-160.8, -256.9), (-160.8, -234.35)]]),
      "G2": ([[(-176.6, -195.55), (-174.6, -193.6), (-145.15, -193.35), (-145.15, -198.35), (-174.3, -198.5)]], 135, (-159.67, -195.66), [[(-176.6, -195.55), (-174.6, -193.6), (-145.15, -193.35)], [(-174.3, -198.5), (-145.15, -198.35)]]),
      "G4 b": ([[(-179.4, -157.5), (-175.5, -152.65), (-167.6, -152.65), (-167.6, -157.5)], [(-167.6, -157.5), (-167.6, -152.65), (-145.15, -152.65), (-145.15, -162.35), (-162.4, -162.35)]], 135, (-157.83, -157.35),
               [[(-175.5, -152.65), (-145.15, -152.65)], [(-179.4, -157.5), (-167.6, -157.5), (-162.4, -162.35), (-145.15, -162.35)]]),
      "G5": ([box(-197.8, -194.3, -149.6, -126.95)], 45, (-196.01, -138.19), [[(-197.8, -149.6), (-197.8, -126.9)], [(-194.3, -149.6), (-194.3, -127.0)]]),
      "G4": ([box(-175.5, -172.35, -152.65, -127.5)], 45, (-173.63, -140.19), [[(-175.5, -152.65), (-175.5, -127.5)], [(-172.35, -152.65), (-172.35, -127.6)]]),
      "G7": ([[(-245.0, -90.77), (-247.6, -66.3), (-244.3, -65.95), (-241.75, -90.4)]], 51, (-244.98, -78.14), [[(-245.0, -90.77), (-247.6, -66.3)], [(-241.75, -90.4), (-244.3, -65.95)]]),
      "G8": ([[(-226.6, -88.6), (-229.2, -64.3), (-226.1, -63.9), (-223.4, -88.2)]], 51, (-226.13, -76.50), [[(-226.6, -88.6), (-229.2, -64.3)], [(-223.4, -88.2), (-226.1, -63.9)]])}
for n, (parts, angle, at, sides) in ZG.items():
    zone(n, parts, angle, at)
    for j, q in enumerate(sides):                                                                # the frame of G2 is dashed, in step with its strokes
        limit(f"zona {n} {j}", q, .13, .07, *((.80, .756) if n == "G2" else ()))
hatch("zona gastada a", box(-206.6, -202.65, -237.2, -235.0), 135, 1.1, .2, "red_worn", -14)
hatch("zona gastada b", box(-185.9, -182.7, -255.7, -234.8), 135, 1.1, .2, "red_worn", -14)
hatch("zona gastada c", box(-209.7, -207.4, -80, -63), 50, 1.1, .2, "red_worn", -14)
paint_line("linea rosa Golf", [(-206.8, -234.3), (-177, -234.3)], "red_worn", .2, z_order=-14)
for n, q, w in CORE:                                                                             # the red of all the limits, over all their edges
    R(n, q, w, z_order=1)
for n, a, b in (("G1 a", (-188.4, -218.4), (-188.4, -213.7)), ("G1 b", (-177.9, -217.6), (-177.9, -214.8)), ("G2", (-194.1, -185.9), (-194.1, -181.4)), ("G3 a", (-189.5, -177.5), (-189.5, -173.2)), ("G4", (-151.3, -145.7), (-151.3, -143.7)),
                ("G10", (-154.3, -245.7), (-152.35, -245.7)), ("G11", (-172.5, -255.15), (-170.6, -255.15)), ("G12", (-194.4, -255.1), (-192.2, -255.1)), ("G5", (-187.5, -128.96), (-185.6, -128.96)),
                ("G7", (-217, -85.4), (-215, -85.4)), ("G8", (-235.4, -87.6), (-233.4, -87.6)), ("G9", (-253.4, -90.0), (-251.7, -90.0))):
    Y("barra " + n, [a, b], .4, z_order=33)
paint_line("barra G6 vieja", [(-206.6, -125.1), (-204.8, -125.1)], "yellow_worn", .3, z_order=-14)
W("barra G3 b", [(-177.3, -176.3), (-177.3, -174.3)], .4)
for s in (-218.4, -214.0, -177.5, -173.1):
    fill(f"cuadro {s}", "yellow", rot((-177.9 if s < -200 else -177.3, s), (0, 1), 1.1, 1.1), group="apron")
for n, a, b in (("a", (-169.5, -253.6), (-164.15, -253.6)), ("a2", (-191.3, -253.65), (-185.5, -253.65)), ("a3", (-189.3, -257.4), (-185.2, -257.4))):
    W("barra Golf " + n, [a, b], .3)
old("cuadro palido G11", rot((-172.7, -248.0), (.06, 1), 2.1, 2.0), color="patch")
for n, a, b in (("b", (-160.6, -246.9), (-155.3, -246.9)), ("c", (-152.4, -142.3), (-152.4, -136.3)), ("d", (-194.1, -130.0), (-189.0, -130.0))):
    Y("barra Golf " + n, [a, b], .35)
for n, a, b in (("G9", (-250.6, -88.0), (-245.3, -87.5)), ("G8", (-232.8, -86.1), (-226.6, -85.3)), ("G7", (-214.4, -84.1), (-208.3, -83.4))):
    Y("franja " + n, [a, b], .45, z_order=12)
for n, c, e in (("G12", (-193.3, -260.96), (0, -1)), ("G11", (-171.4, -261.0), (0, -1)), ("G10", (-140.6, -244.96), (1, 0)), ("G5", (-186.6, -122.6), (0, 1)), ("G6", (-205.04, -122.25), (0, 1)), ("G4", (-145.3, -144.65), (1, 0))):
    Y("punta " + n, [(c[0] - e[0] * .85 + j * e[1] * .95, c[1] - e[1] * .85 + j * e[0] * .95) if j else c for j in (-1, 0, 1)], .3, z_order=12)          # two open strokes, joined to the line
for i, e in enumerate(((-.9067, .4219), (.4219, .9067))):
    old(f"X tapada {i}", rot((-134.4, -242.8), e, 9.0, 1.5), z=-20 - i)
paint_line("circulo tapado G4", ring((-165.5, -154.8), 7.2), "erased", .45, **OLD)
# lines covered in black or grey (satellite)
for i, (w, p) in enumerate(((.35, [(-248.1, -137.0), (-238.4, -134.5), (-230.2, -132.5), (-218.0, -129.4), (-206.0, -126.4), (-189.1, -122.0)]), (.35, [(-189.1, -120.4), (-168.9, -113.7)]), (.3, [(-255.6, -146.1), (-248.5, -146.1)]),
                            (.3, [(-247.0, -145.2), (-224.7, -139.7), (-218.0, -138.0), (-208.3, -135.4)]), (.3, [(-262.0, -136.1), (-252.9, -133.1)]), (.2, [(-249.3, -141.5), (-224.8, -135.4), (-219.5, -134.1), (-211.0, -131.8)]),
                            (.3, [(-138.2, -232.5), (-144.2, -215.5), (-145.0, -213.1), (-152.9, -191.0), (-155.4, -183.9), (-161.1, -168.0), (-172.0, -137.5)]), (.3, [(-175.5, -127.2), (-177.2, -122.9)]), (.3, [(-178.3, -120.2), (-180.9, -112.4)]),
                            (.3, [(-181.0, -112.2), (-184.4, -104.6), (-185.6, -99.4)]), (.15, [(-165.3, -145.0), (-165.5, -142.6), (-163.9, -138.4), (-160.1, -133.6), (-160.1, -130.0)]),
                            (.2, [(-192.6, -103.9), (-194.9, -102.6), (-196.2, -100.1), (-196.6, -96.0), (-200.6, -56.5)]), (.15, [(-193.8, -106.4), (-188.5, -104.1), (-181.7, -101.6)]), (.15, [(-190.8, -114.4), (-187.6, -108.9), (-186.0, -101.6)]),
                            (.2, [(-193.4, -231.5), (-193.4, -227.3)]), (.2, [(-192.0, -230.8), (-188.3, -230.85)]), (.35, [(-215.2, -77.6), (-209.1, -77.0)]), (.35, [(-233.8, -79.7), (-228.2, -78.9)]), (.35, [(-209.95, -81.35), (-205.9, -81.3)]),
                            (.35, [(-197.2, -75.8), (-191.5, -75.1)]))):
    paint_line(f"linea tapada Golf {i}", p, "erased", w, **OLD)
old("bloque tapado G4 a", rot((-170.3, -136.0), (80, -45), 3.2, 1.3), z=-21)
old("bloque tapado G4 b", rot((-171.2, -132.4), (38, 85), 3.4, .9), z=-22)
old("bloque rosa G10", box(-154.25, -152.55, -239.95, -239.05), color="white_worn")
old("parche G6", rot((-203.7, -124.7), (0, 1), 1.3, 1.3), color="patch")
# white squares with a round dark lid, and beside the first a pale collar with a blue light flush with the ground (V2, 260 to 264 s; the others on the satellite)
for i, (c, w, e) in enumerate((((-142.9, -134.1), 2.45, (0, 1)), ((-173.1, -206.3), 2.1, (0, 1)), ((-172.0, -203.7), 1.5, (.26, .97)), ((-212.9, -111.9), 2.3, (0, 1)), ((-210.2, -110.0), 1.9, (0, 1)), ((-207.5, -108.0), 1.6, (0, 1)), ((-218.2, -97.9), 2.0, (.34, .94)),
                               ((-202.0, -124.1), 1.7, (0, 1)))):
    old(f"tapa cuadrada {i}", rot(c, e, w, w), color="white")
    disc(f"tapa redonda {i}", c, .17 * w, "erased", z_order=-18)
disc("luz azul collar", (-140.5, -136.6), .75, "patch", z_order=-19)
disc("luz azul", (-140.5, -136.6), .28, "blue", z_order=-10)
for i, (c, collar, rad) in enumerate((((-225.1, -149.0), 1.5, .45), ((-215.1, -150.05), 1.5, .45), ((-255.2, -168.85), 1.2, .42), ((-255.2, -228.9), 1.2, .42), ((-242.2, -149.9), 0, .68))):          # manholes, four of them with a pale collar
    if collar:
        old(f"collar {i}", rot(c, (0, 1), collar, collar), color="patch")
    disc(f"tapa carril {i}", c, rad, "erased", z_order=-18)
fill("triangulo G2", "white", [(-198.05, -193.98), (-196.35, -193.98), (-197.2, -192.3)], group="apron")


def speed(n, c, h):
    """White ring with the speed limit, 2 m across. Never without its number: an empty ring on a road is a riddle for whoever sees it."""
    paint_line(f"velocidad {c}", ring(c, .92), "white", .15, group="road")
    text(f"velocidad {c} texto", n, c, h, 1.0, "white", .8, group="road")


speed("10", (-231.1, -150.1), M_T)
speed("10", (-213.25, -176.7), M_S)                                                                # lane between the front row and Golf (satellite, 60 px per metre)
speed("10", (-210.75, -185.3), P_S)
speed("10", (-260.6, -128.5), M_S)
for c, rad in (((-173.8, -213), .8), ((-198.5, -169), .78), ((-204, -144), .7), ((-217.5, -144.5), .85), ((-217.45, -65.45), .8)):                       # round lids with a pale collar
    disc(f"collar redondo {c}", c, rad, "white_worn", z_order=-19)
    disc(f"tapa collar {c}", c, .3, "erased", z_order=-18)
# S1 also shows pale discs without any sign that can be read: 3 m before every stop line of the lanes and at (-184.9, -181), (-245.9, -133.1), (-235.3, -120.5), (-125.2, -174.9), (-123.7, -224.4). An empty circle looks like an error: not drawn.
text("velocidad carril trasero", "10", (-255.2, -174.7), P_S, 1.7, "white", 1.0, group="road")
# corner of Golf by the road behind the terminal (satellite, z 21)
W("pare esquina golf a", FF((-45.67, -107.5), (-43.25, -109.1)), .5, group="road")
W("pare esquina golf b", FF((-44.5, -122.9), (-45.1, -120.75)), .47, group="road")
speed("10", (-264.77, -113.59), M_S)                                                                # the one of the lane to the north; its neighbours in front of the stop lines have no number that can be read
W("borde esquina golf", [(-257.2, -145.0), (-257.7, -140.2)] + FF((-57, -117.85), (-52, -111.83), (-49.5, -108.17), (-46.17, -103.83), (-44.67, -102), (-43.08, -100)) + [(-260.95, -113.0), (-261.33, -110.0), (-262.31, -101.0), (-262.64, -98.0), (-263.0, -93.1)], .12, group="road")     # up to the corner of the red limit of G9 (satellite)
for i, (a, b, k_) in enumerate((((-52.9, -116.5), (-50.7, -113.9), "white"), ((-47.67, -109.8), (-46.33, -108.2), "white_worn"), ((-42.9, -103.67), (-40.83, -101.33), "white"), ((-32, -89.75), (-29.75, -87), "white"), ((-27.25, -83.35), (-25.35, -81), "white"))):
    paint_line(f"guion esquina golf {i}", FF(a, b), k_, .15, group="road")
paint_line("eje via interna oeste", FF((-43, -120), (-32.8, -117.1)), "white_worn", .12, group="road")
# lane between the hangars and Golf, lane of the rear apron
dash("eje carril hangares", [(-211.45, -254.2), (-211.6, -234.0), (-211.85, -205.0), (-212.0, -180.0), (-212.0, -155.4)], .15, 3.2, 4.8, group="road")
W("eje carril curva a", [(-211.45, -260.4), (-211.1, -261.6), (-210.2, -262.5), (-208.9, -262.7)], .15, smooth=True, group="road")
W("eje carril curva b", [(-211.6, -233.6), (-211.3, -235.2), (-210.5, -236.0), (-208.6, -236.15)], .15, smooth=True, group="road")
for i, (a, b) in enumerate(((-219.8, -217.1), (-228.9, -225.6), (-237.1, -233.7), (-245.0, -242.5))):
    W(f"eje carril cabezal {i}", [(a, -148.8), (b, -148.8)], .15, group="road")
W("borde carril", [(-210.9, -264.4), (-212.4, -263.75), (-213.3, -262.3), (-213.8, -259.5), (-213.9, -236.0), (-214.2, -200.0), (-214.5, -153.0), (-214.6, -151.6), (-215.1, -151.15), (-248.3, -151.35)], .12, group="road")
W("borde carril golf a", [(-209.0, -259.2), (-209.0, -240.0), (-208.7, -238.8), (-207.1, -238.3)], .12, group="road")
W("borde carril golf b", [(-207.1, -233.3), (-208.6, -233.2), (-209.0, -232.0), (-209.0, -222.3)], .12, group="road")
W("pare carril golf", [(-208.5, -260.2), (-208.5, -264.3)], .7, group="road")
paint_line("franja carril", [(-213.4, -243.75), (-207.2, -243.75)], "white_worn", .6, **OLD)
for i, (a, b) in enumerate(((-210.0, -200.3), (-198.0, -193.0))):                                 # two newer pieces of concrete in the lane that goes north
    old(f"parche carril {i}", box(-213.75, -211.1, a, b), color="patch")
W("pare carril cabezal", [(-244.5, -149.1), (-244.5, -146.6)], .35, group="road")
# lane along the front of the hangars, metre by metre on the satellite: its edge on the side of the apron, its middle line, and its edge after the corner
W("borde trasero", [(-264.0, -266.0), (-261.5, -264.8), (-259.5, -263.0), (-257.5, -260.0), (-255.85, -256.5), (-255.25, -252.5), (-255.35, -247.0), (-255.5, -238.0), (-255.7, -222.0), (-256.1, -198.0), (-256.5, -182.0), (-256.7, -166.0), (-256.8, -160.8), (-257.5, -156.1),
                    (-259.3, -151.5), (-262.6, -146.5), (-267.2, -141.2), (-274.3, -134.3), (-289.6, -119.0)], .15, smooth=True, group="road")
W("borde trasero b", [(-251.2, -152.4), (-251.8, -150.6), (-254.2, -148.0), (-258.0, -144.1), (-263.4, -137.0), (-271.3, -129.4), (-281.5, -119.0)], .15, smooth=True, group="road")
dash("eje trasero", [(-252.35, -247.6), (-252.95, -206.0), (-253.7, -164.5)], .15, 3.0, 5.0, group="road")
for i, (a, b) in enumerate((((-255.2, -262.6), (-254.0, -260.3)), ((-252.45, -255.8), (-252.3, -252.5)), ((-254.0, -158.6), (-254.0, -156.5)))):
    W(f"eje trasero {i}", [a, b], .15, group="road")
W("pare trasero a", [(-253.8, -158.8), (-250.8, -158.8)], .4, group="road")
W("pare trasero b", [(-265.2, -123.8), (-262.5, -123.8)], .4, group="road")

paint_line("Hangar r2 patio", [(-287.08, -231.28), (-294.4, -231.95)], "yellow_worn", .22, group="taxi")                                              # forecourt of Aviacol: hardly any paint left
paint_line("Eje hangar azul oeste", [(-218.2, -266.97), (-217.0, -266.9)], "yellow_worn", .16, group="taxi")                                         # it goes on for 1.2 m outside the floor (January 2025)

# --------------------------------------------------------------------------------------------------------- main apron, gates 1 to 5
exec(open(os.path.join(HERE, "tools", "puestos.py"), encoding="utf-8").read())


def give_way(name, point, base, half=.67, bar=.5, side=.17):
    """Hollow triangle of "ceda el paso": its point looks at the driver who arrives, its thick base lies on the far side."""
    L = math.dist(point, base)
    dx, dy = (base[0] - point[0]) / L, (base[1] - point[1]) / L
    q = lambda x, y: F(point[0] + dx * x - dy * y, point[1] + dy * x + dx * y)
    k, x1 = half / L, L - bar
    t = side * math.hypot(1, k)
    fill(name + " base", "white", [q(x1, -k * x1), q(L, -half), q(L, half), q(x1, k * x1)], group="road")
    for g in (-1, 1):
        fill(f"{name} lado {g}", "white", [q(0, 0), q(x1, g * k * x1), q(x1, g * (k * x1 - t)), q(t / k, 0)][::1 if g > 0 else -1], group="road")


for n, a, b in (("a", (188.05, -49.75), (188.05, -52.45)), ("b", (239.2, -1.35), (242.0, -1.3)), ("c", (246.05, -12.0), (246.2, -9.25)), ("d", (245.8, -1.3), (248.2, -1.2)), ("e", (248.6, 6.5), (248.65, 3.8)), ("f", (248.55, 54.2), (248.6, 51.4))):
    give_way("ceda " + n, a, b)
for n, a, b, w in (("b", (243.85, -2.5), (243.85, .4), .35), ("c", (244.75, -7.25), (247.55, -7.25), .22), ("e", (247.45, 2.1), (250.1, 2.1), .22), ("f", (247.35, 49.2), (249.9, 49.2), .22)):       # line to stop at, after its triangle
    W("pare anillo " + n, FF(a, b), w, group="road")
W("Via eje oriental cruce", FF((247.5, 2.1), (247.5, 3.8)), .15, group="road")
for i in range(5):                                                                               # crossing to the equipment yard
    v = -4.17 + .985 * i
    fill(f"paso oriental {i}", "white", FF((250.75, v - .23), (252.95, v - .23), (252.95, v + .23), (250.75, v + .23)), group="road")
# old paint covered in black or grey
for i, (w, p) in enumerate(((.5, [(-251.7, -171.1), (-249.7, -169.7), (-242.7, -163.9)]), (.3, [(-258.3, -182.0), (-234.0, -142.5)]))):
    paint_line(f"linea vieja A {i}", FF(*p), "erased", w, **OLD)
for i, p in enumerate(([(-242.7, -163.9), (-223.7, -148.7), (-213.3, -140.2)], [(-251.3, -148.7), (-248.7, -144.7), (-244.0, -142.0), (-240.3, -141.3)], [(-234.3, -142.3), (-237.7, -139.3), (-239.3, -135.3), (-239.5, -131.3), (-238.7, -127.7)])):
    paint_line(f"linea palida A {i}", FF(*p), "white_worn", .2, z_order=-14, smooth=i > 0)
paint_line("linea vieja carril", FF((8, 25.4), (240, 25.4)), "erased", .3, **OLD)
paint_line("linea vieja 50", FF((56, 50.9), (238, 50.9)), "erased", .5, **OLD)
old("losa oscura", FF((6.4, 41.2), (9.4, 41.2), (9.4, 43.8), (6.4, 43.8)), -24)
for c in ((190, -46), (194.4, 5.0), (201, -10.6), (212, -26.4)):
    old(f"mancha {c}", ring(F(*c), 1.0, 0, 345, 24), -24)

# ------------------------------------------------------------------------------------------------- remote stands 6 to 11 and helicopters
D_IN = (.485, .875)                                                                              # direction of the lead-in lines in (u, v)
for i, n in enumerate(("11", "10", "9", "8", "7", "6")):
    c = {"11": (33.7, 27.8), "10": (67.8, 28.0), "9": (102.5, 28.0), "8": (137.0, 27.8), "7": (171.3, 27.7), "6": (205.2, 27.7)}[n]
    k = math.radians(-55)
    sign(f"placa puesto {n}", n, F(*c), uvh(math.sin(-k), math.cos(k)), 1.2, PLATE, size=[2.3, 3.7], narrow=.8)
    t_ = {"11": (59.03, 71.77), "10": (93.72, 71.67), "9": (128.28, 71.63), "8": (162.65, 71.7), "7": (197.5, 71.5), "6": (231.9, 71.56)}[n]         # short bar across the line and a square on its left (satellite, 5 of 6 stands)
    tbar(f"barra puesto {n}", F(*t_), (U[0] * D_IN[0] + V[0] * D_IN[1], U[1] * D_IN[0] + V[1] * D_IN[1]), 1.17, .55)
    fill(f"cuadro puesto {n}", "yellow", FF(*[(t_[0] + D_IN[1] * x + D_IN[0] * y, t_[1] - D_IN[0] * x + D_IN[1] * y) for x, y in ((1.45, -.43), (2.45, -.43), (2.45, .43), (1.45, .43))]), group="apron")
    if n != "11":                                                                                # the board of 11 lies under the circle of the second helicopter stand
        # MAX SPAN with its figure on an open frame that is wider at its head: narrow letters 2 m high, 2.2 m apart, that lean with its sides (satellite, five boards one below the other).
        # The figure can be read at stand 6 (36). The other axes are 30 m apart: 28 is deduced (ATR 72, 27.1 m)
        c, h_ = F(84.85 + 34.6 * (i - 1), 56.3), uvh(*D_IN)
        g_ = up(h_)
        at_ = lambda x, y: (c[0] + g_[1] * x + g_[0] * y, c[1] - g_[0] * x + g_[1] * y)
        a_, b_, c_, d_ = ((-7.48, 2.3), (7.5, 2.5), (7.5, -2.45), (-7.48, -2.75)) if n == "6" else ((-7.95, 2.27), (7.92, 2.52), (7.65, -2.48), (-7.4, -2.75))
        sign(f"envergadura {n} hueco", " ", c, h_, 2.0, [None, "yellow", [], .2], size=[14.3, 4.15], group="apron")          # bare floor: the lead-in line stops at the board
        for e, q in enumerate(geom.strip([at_(*q) for q in (a_, b_, c_, d_)], .2, True)):
            fill(f"envergadura {n} marco {e}", "yellow", q, group="apron")
        for y, row_, xs in ((1.08, "MAXSPAN", (-6.4, -4.1, -1.9, 1.0, 3.3, 5.1, 6.5) if n == "6" else (-6.8, -4.55, -2.38, .44, 2.4, 4.83, 6.92)),
                            (-1.45, "36M" if n == "6" else "28M", (-1.6, .53, 1.9) if n == "6" else (-1.65, .13, 1.58))):
            for e, (x, letter) in enumerate(zip(xs, row_)):
                lean = (a_[0] - d_[0]) + ((b_[0] - c_[0]) - (a_[0] - d_[0])) * (x + 7.5) / 15
                text(f"envergadura {n} {row_} {e}", letter, at_(x, y), h_ + math.degrees(math.atan(lean / 5)), 2.0, "yellow", .52, stroke=.24, group="apron", clear=.05)
for n, c in (("a", (16.4, 63.0)), ("b", (50.2, 63.0))):
    Y("helipuerto " + n, ring(F(*c), 9.0), .5)
    ax, bx = D_IN, (D_IN[1], -D_IN[0])
    R_ = lambda x0, x1, y0, y1: FF(*[(c[0] + bx[0] * x + ax[0] * y, c[1] + bx[1] * x + ax[1] * y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    for j, q in enumerate((R_(-2.75, -1.55, -4.7, 4.7), R_(1.55, 2.75, -4.7, 4.7), R_(-1.55, 1.55, -.6, .6))):
        fill(f"H {n} {j}", "white", q, group="apron", z_order=4)
fill("helipuerto b sector", "yellow_worn", FF((53.8, 60.4), (55.6, 61.0), (58.4, 64.6), (57.0, 68.6), (54.6, 70.4), (53.8, 70.8)), z_order=-24)

# ------------------------------------------------------------------------------------------------------------------------- landside
def stalls(name, a, b, depth, n, color="white"):
    paint.append(dict(kind="stalls", name=name, points=[tuple(a), tuple(b)], depth=depth, pitch=round(math.dist(a, b) / n, 4), color=color))


def bays(name, u0, u1, v0, v1, n):
    """n bays between u0 and u1, open towards v1."""
    a, b = (F(u0, v0), F(u1, v0)) if v1 > v0 else (F(u1, v0), F(u0, v0))
    stalls(name, *((a, b) if geom.area2([a, b, F((u0 + u1) / 2, v1)]) > 0 else (b, a)), abs(v1 - v0), n)
    W(name + " fondo", [a, b], .1, group="road")


# The street, the car park and the yards, line by line on the satellite pictures of zoom 21 (captured on 25 December 2026)
Z_ = lambda name, a, b, w: paint.append(dict(kind="zebra", name="cebra " + name, points=FF(a, b), width=w))
for i, (a, b, n) in enumerate(((84.9, 118.1, 13), (120.2, 128.0, 3), (130.5, 138.0, 3), (144.9, 153.0, 3), (155.2, 208.3, 21))):
    bays(f"parqueo norte {i}", a, b, -169.7, -164.4, n)
for i, (a, b, n) in enumerate(((88.1, 104.8, 7), (107.8, 121.0, 5), (121.9, 134.6, 5), (142.0, 166.8, 10), (171.4, 190.8, 8), (198.0, 205.3, 3))):
    bays(f"parqueo medio {i}", a, b, -153.6, -158.5, n)
for i, (a, b, n) in enumerate(((88.0, 104.6, 7), (107.6, 120.6, 5), (125.2, 166.4, 17), (171.8, 187.6, 7))):
    bays(f"parqueo techo {i}", a, b, -153.4, -148.6, n)
for i, (a, b, n) in enumerate(((84.0, 104.4, 8), (108.2, 120.8, 5), (124.8, 166.6, 17), (171.2, 187.6, 7))):
    bays(f"parqueo sur {i}", a, b, -137.8, -142.8, n)
stalls("parqueo oriente", F(214.4, -149.8), F(214.4, -162.6), 4.7, 5)
stalls("parqueo occidente", F(77.7, -161.4), F(77.7, -144.3), 5.0, 7)
stalls("bahia glorieta", F(218.5, -161.2), F(223.3, -161.2), 5.0, 2)
# no parking in the two round corners of the car park: bars like a fan
for n_, c_, a0, a1, r0, r1 in (("norte", (84.4, -161.8), 184, 266, 1.6, 6.2), ("sur", (84.4, -144.0), 98, 172, 2.4, 6.4)):
    for i in range(9):
        a_ = math.radians(a0 + (a1 - a0) * (i + .5) / 9)
        W(f"abanico {n_} {i}", [F(c_[0] + r_ * math.cos(a_), c_[1] + r_ * math.sin(a_)) for r_ in (r0, r1)], .42, group="road")
W("borde bahias occidente", FF((82.7, -161.4), (83.2, -163.0), (84.9, -164.4)), .12, group="road")
# the ways on foot across the lanes of the car park, with their stop bars
for n_, u_, v0, v1, w in (("parqueo a", 107.9, -164.1, -158.5, 2.2), ("parqueo b", 124.4, -164.1, -158.5, 1.7), ("parqueo c", 168.4, -164.1, -158.5, 1.5), ("parqueo d", 192.0, -166.3, -155.6, 1.5), ("parqueo e", 105.35, -148.5, -142.9, 1.5), ("parqueo f", 121.9, -148.5, -142.9, 1.6),
                          ("parqueo g", 168.2, -148.5, -142.9, 1.6)):
    Z_(n_, (u_, v0), (u_, v1), w)
for n_, u0, u1, v_, w in (("parqueo h", 83.2, 87.8, -152.7, 1.6), ("parqueo i", 192.7, 197.3, -154.9, 1.5), ("parqueo j", 205.6, 209.6, -154.9, 1.5)):
    Z_(n_, (u0, v_), (u1, v_), w)
hatch_band("cebra parqueo k", [[(193.35, -136.65), (198.9, -136.65), (198.9, -134.85), (193.35, -134.85)]], (0, 1), .83, .42, "white")


def wheelchair(name, q, d, size):
    """White wheelchair, upright for somebody who looks towards d = (u, v)."""
    n = math.hypot(*d)
    y_ = (d[0] / n * size, d[1] / n * size)
    x_ = (-y_[1], y_[0])                                                                              # right hand, in the plan of the apron
    at_ = lambda a, b: F(q[0] + x_[0] * a + y_[0] * b, q[1] + x_[1] * a + y_[1] * b)
    fill(name + " cabeza", "white", [at_(-.10 + .08 * math.cos(k * math.pi / 3), .40 + .08 * math.sin(k * math.pi / 3)) for k in range(6)], group="road", z_order=6)
    for j, line in enumerate((((-.10, .30), (-.05, .02), (.17, .02), (.27, -.27), (.37, -.23)), ((-.08, .17), (.13, .17)), [(-.05 + .26 * math.cos(math.radians(a)), -.14 + .26 * math.sin(math.radians(a))) for a in range(120, 341, 20)])):
        W(f"{name} {j}", [at_(*c) for c in line], .075 * size, group="road", z_order=6 + j)


def disabled(name, u0, u1, v0, v1, d, chair=True):
    """Blue bay: with the wheelchair, or with white bars across for the way beside the car."""
    q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    fill(name, "blue", FF(*q), group="road", z_order=-12)
    if chair:
        wheelchair(name + " silla", ((u0 + u1) / 2, (v0 + v1) / 2), d, min(abs(u1 - u0), abs(v1 - v0)) * .62)
    else:
        hatch_band(name + " barras", [q], (.72, .69), 1.35, .62, "white", -6)


disabled("azul parqueo a", 161.75, 164.05, -142.6, -138.0, (0, -1), False)
disabled("azul parqueo b", 164.25, 166.5, -142.6, -138.0, (0, -1))
disabled("azul parqueo c", 171.3, 173.45, -142.6, -138.0, (0, -1))
disabled("azul parqueo d", 173.65, 175.8, -142.6, -138.0, (0, -1), False)
disabled("azul rampa frente b", 168.7, 170.1, -136.0, -134.85, (0, -1))
disabled("azul rampa salida", 198.95, 200.3, -136.4, -135.0, (-1, 0))
fill("rejilla frente", "patch", FF((168.3, -134.62), (199.6, -134.62), (199.6, -134.36), (168.3, -134.36)), group="road", z_order=-8)
fill("rejilla salida", "patch", FF((200.4, -134.7), (201.3, -134.7), (201.3, -133.8), (200.4, -133.8)), group="road", z_order=-8)
for i, (u_, v_) in enumerate(((202.9, -136.9), (203.5, -137.0))):
    fill(f"tapa salida {i}", "patch", FF((u_ - .25, v_ - .2), (u_ + .25, v_ - .2), (u_ + .25, v_ + .2), (u_ - .25, v_ + .2)), group="road")


def footprints(name, q, d, worn=False):
    """Blue disc of the marked way on foot, .9 m across, with two white soles that walk towards d."""
    n = math.hypot(*d)
    y_, white = (d[0] / n, d[1] / n), "white_worn" if worn else "white"
    x_ = (-y_[1], y_[0])
    disc(name, F(*q), .45, "blue", group="road", z_order=-6)
    for j, (a, b) in enumerate(((-.12, .07), (.12, -.09))):
        for k, (c, rx, ry) in enumerate(((.06, .066, .13), (-.16, .060, .062))):
            fill(f"{name} {j}{k}", white, [F(q[0] + x_[0] * (a + rx * math.cos(w)) + y_[0] * (b + c + ry * math.sin(w)), q[1] + x_[1] * (a + rx * math.cos(w)) + y_[1] * (b + c + ry * math.sin(w))) for w in [m * math.pi / 3 for m in range(6)]], group="road")


for i, u_ in enumerate((110.9, 115.3, 118.5, 126.3, 129.4, 133.9, 136.6, 141.0, 171.4, 173.1, 176.3, 178.7)):
    footprints(f"huellas sur {i}", (u_, -137.06), (1 if i % 2 else -1, 0))
for i, u_ in enumerate((154.8, 160.0, 164.8, 172.3, 177.4, 182.6)):
    footprints(f"huellas norte {i}", (u_, -170.1), (1 if i % 2 else -1, 0))
for i, q in enumerate(((77.6, -164.2), (76.4, -160.7), (76.4, -158.0), (76.4, -154.3), (76.4, -151.7), (76.4, -148.8), (76.4, -145.7), (76.9, -142.7))):
    footprints(f"huellas occidente {i}", q, (0, 1 if i % 2 else -1), True)
footprints("huellas oriente", (204.0, -136.4), (-1, 0))
for i, (a, b) in enumerate((((105.5, -164.1), (105.5, -158.6)), ((122.0, -164.1), (122.0, -158.6)), ((137.2, -164.1), (137.2, -158.6)), ((189.5, -164.1), (189.5, -158.6)), ((107.6, -148.4), (107.6, -143.0)), ((124.1, -148.4), (124.1, -143.0)), ((170.5, -148.4), (170.5, -143.0)),
                            ((83.0, -150.4), (87.7, -150.4)), ((192.9, -157.2), (197.8, -157.2)), ((205.8, -152.7), (209.5, -152.7)))):
    W(f"pare parqueadero {i}", FF(a, b), .5, group="road")
dash("cruce parqueadero", FF((140.2, -148.4), (140.2, -143.0)), .2, .6, .6, group="road")
for i, u_ in enumerate((171.2, 193.9)):                                                          # second crossings, nearly gone
    hatch_band(f"paso gastado {i}", [[(u_ - .8, -163.8), (u_ + .8, -163.8), (u_ + .8, -158.4), (u_ - .8, -158.4)]], (1, 0), 1.0, .42, "white_worn", -2)
fill("ceda el paso", "white", FF((141.8, -147.0), (145.2, -146.2), (141.8, -145.4)))
fill("ceda el paso centro", "erased", FF((142.5, -146.6), (144.0, -146.2), (142.5, -145.8)), z_order=2)
# arrows: the lanes of the car park, the street on its three sides and the branch of the taxis
for i, (c, h, n_) in enumerate((((99.6, -161.4), (1, 0), 4.6), ((116.3, -161.2), (1, 0), 4.2), ((132.1, -161.2), (1, 0), 4.8), ((157.3, -161.2), (1, 0), 4.6), ((202.6, -163.4), (-1, .12), 4.2), ((94.9, -146.4), (-1, 0), 4.4), ((112.4, -146.3), (-1, 0), 4.8), ((131.9, -146.2), (-1, 0), 4.6),
                                ((152.9, -146.2), (-1, 0), 4.6), ((183.3, -146.1), (-1, 0), 4.8), ((201.5, -147.1), (1, -.18), 4.4), ((195.6, -144.6), (0, -1), 2.5), ((194.5, -151.0), (0, -1), 4.4),
                                ((85.2, -177.1), (-1, 0), 4.4), ((116.6, -177.2), (-1, 0), 4.7), ((145.6, -178.0), (-1, 0), 4.6), ((167.1, -178.4), (-1, 0), 4.7), ((86.0, -174.0), (-1, 0), 4.0), ((116.5, -174.2), (-1, 0), 4.5), ((167.0, -174.75), (-1, 0), 4.8), ((202.0, -178.5), (-1, 0), 4.6), ((202.0, -175.0), (-1, 0), 4.6),
                                ((74.2, -170.8), (-.7, .7), 3.4), ((68.4, -151.6), (0, 1), 4.4), ((71.75, -151.4), (0, 1), 4.7), ((74.1, -134.9), (.8, .6), 3.6), ((52.5, -159.4), (0, 1), 5.0), ((55.4, -159.4), (0, 1), 5.0), ((58.3, -146.6), (0, 1), 3.4),
                                ((207.2, -130.4), (.95, -.3), 3.8), ((229.6, -143.5), (.92, -.38), 5.6), ((203.0, -119.6), (1, 0), 5.0), ((229.6, -119.6), (1, 0), 5.2), ((231.0, -116.5), (1, 0), 2.6), ((230.2, -113.2), (1, 0), 4.2), ((271.3, -81.6), (-.05, -1), 4.3))):
    arrow(f"flecha via {i}", F(*c), uvh(*h), n_, .22)
for i, (a, b) in enumerate((((56.7, -146.8), (52.6, -140.4)), ((56.7, -142.1), (54.2, -137.7)))):   # change of lane, worn
    paint.append(dict(kind="arrow", name=f"flecha gastada {i}", color="white_worn", group="road", ts=list(F((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)), heading_true=uvh(b[0] - a[0], b[1] - a[1]), length=math.dist(a, b), width=.3))
q_ = F(145.9, -174.5)                                                                             # straight on and to the left
arrow("flecha doble", q_, uvh(-1, 0), 5.2, .22)
paint.append(dict(kind="arrow", name="flecha doble b", color="white", group="road", ts=list(F(144.7, -174.0)), heading_true=uvh(0, 1), length=1.7, width=.22))
W("eje via norte", FF((77.0, -174.9), (100, -175.2), (125.8, -175.6)), .15, group="road")
dash("eje via norte 2", FF((126.7, -175.6), (147.0, -176.3)), .15, 2.3, 2.4, group="road")
dash("eje via norte 3", FF((147.0, -176.3), (168.0, -176.5)), .15, 2.4, 1.6, "white_worn", group="road")
W("eje via norte 4", FF((169.0, -176.5), (184.4, -176.5)), .15, group="road")
W("eje via norte 5", FF((191.4, -176.6), (209.4, -176.8)), .15, group="road")
dash("eje via frente", FF((69.6, -171.5), (69.5, -160), (69.8, -147), (70.2, -142.5), (71.6, -138.2), (74.5, -134.9), (78.9, -132.6), (84, -131.8), (130, -131.7), (201, -131.7), (206, -133.1), (211.7, -134.9), (214.5, -135.9), (219.5, -139.2), (223.9, -142.4), (228.0, -145.0)), .15, 1.8, 3.4, group="road")
for i, (a, b) in enumerate((((188.6, -128.95), (191.7, -129.1)), ((196.7, -129.6), (199.8, -130.1)))):
    W(f"carril salida {i}", FF(a, b), .15, group="road")
W("borde nariz isla", FF((66.9, -169.8), (69.0, -171.5), (73.0, -173.2)), .12, group="road")
fill("nariz isla", "white_worn", FF((64.4, -167.2), (66.4, -169.9), (67.4, -168.8), (66.5, -167.2)), z_order=-4)
W("pare via frente", FF((237.95, -149.42), (240.3, -145.7)), .5, group="road")
for i in range(3):                                                                                      # three rows of studs across the mouth of the lane (August 2023; the satellite of December 2026 shows the same rows)
    for j in range(11):
        q = (236.95 - .92 * i - .17 * j, -145.75 - .33 * j)
        fill(f"tacha {i} {j}", "white", FF((q[0] - .06, q[1] - .05), (q[0] + .06, q[1] - .05), (q[0] + .06, q[1] + .05), (q[0] - .06, q[1] + .05)), group="road")
W("carril frente oriente", FF((224.0, -142.4), (230.0, -147.1)), .15, group="road")
arrow("flecha patio entra", F(15.3, -115.7), uvh(0, 1), 2.6, .2)
arrow("flecha patio sale", F(17.8, -118.2), uvh(0, -1), 2.6, .2)
# lane of the taxis: two files and a third one half as long, stop bar and two words at the avenue
W("eje taxis a", FF((189.3, -117.9), (248.6, -117.9)), .15, group="road")
W("eje taxis b", FF((191.4, -115.2), (233.0, -115.2)), .15, group="road")
dash("eje taxis c", FF((233.0, -115.2), (244.0, -115.0)), .15, 2.0, 2.0, "white_worn", group="road")
W("eje taxis c1", FF((244.0, -115.0), (248.6, -115.0)), .15, group="road")
W("borde taxis", FF((195.0, -112.3), (222.0, -112.2), (241.0, -112.1)), .12, group="road")
W("borde taxis norte", FF((204.6, -120.9), (221.0, -121.0), (244.0, -121.1)), .12, group="road")
W("diagonal taxis", FF((190.1, -119.9), (194.4, -112.6)), .4, group="road")
W("final fila taxis", FF((224.0, -115.0), (224.0, -112.5)), .35, group="road")
W("pare taxis", FF((249.0, -121.0), (249.0, -112.0)), .8, group="road")
for i, v in enumerate((-119.5, -116.45, -113.5)):                                                   # one word in each lane, the lines of the lanes between them (satellite of December 2026, zoom 21)
    text(f"pare taxis {i}", "PARE", F(246.4, v), uvh(1, 0), 2.6, "white", .31, group="road")
W("pare locales", [(-509.9, 53.6), (-507.8, 57.0)], .45, group="road")
fill("resalto taxis", "white_worn", FF((185.4, -121.2), (188.6, -121.2), (188.6, -113.4), (185.4, -113.4)), z_order=-20)
hatch_band("resalto taxis barras", [[(185.8, -120.8), (187.1, -120.8), (187.1, -113.8), (185.8, -113.8)]], (1, 0), 1.0, .45, "black", 2)
for n, a, b, w in (("frente a", (122, -134.5), (122, -127.4), 3.5), ("frente b", (168.6, -134.4), (168.6, -127.4), 4.0), ("frente c", (184.4, -134.4), (184.4, -127.4), 4.4), ("norte", (187.75, -178.4), (187.75, -172.9), 3.0), ("occidente", (51.2, -172.6), (49.6, -160.7), 2.7),
                   ("interna a", (13.05, -110.36), (30.85, -108.42), 2.9), ("interna b", (36.55, -105.92), (48.9, -100.1), 3.2), ("patio", (20.6, -125.4), (13.8, -125.4), 1.9), ("patio 2", (37.3, -123.8), (41.9, -123.9), 1.8), ("avenida", (192.37, -204.68), (189.9, -194.2), 3.4),
                   ("avenida 2", (189.0, -192.6), (188.0, -187.6), 2.9), ("locales", (259.5, -85.0), (259.5, -80.1), 1.8)):
    Z_(n, a, b, w)
# way on foot marked round the yard of the maintenance sheds
for n_, q in (("norte", [(7.4, -155.5), (29.9, -155.5), (29.9, -153.6), (7.4, -153.6)]), ("oriente", [(30.5, -152.8), (32.7, -152.8), (32.7, -142.7), (30.5, -142.7)]), ("occidente", [(7.2, -153.2), (9.0, -153.2), (9.0, -138.1), (7.2, -138.1)]),
              ("muro a", [(43.1, -152.9), (44.8, -152.9), (44.8, -148.6), (43.1, -148.6)]), ("muro b", [(41.3, -139.4), (44.4, -139.4), (44.4, -135.6), (41.3, -135.6)])):
    hatch_band("paso patio " + n_, [q], (0, 1) if n_ == "norte" else (1, 0), .8, .4, "white")
hatch_band("paso patio sur", [[(8.4, -139.6), (12.2, -139.6), (12.2, -137.65), (8.4, -137.65)], [(12.2, -139.6), (20.8, -139.6), (20.8, -134.8), (12.2, -134.8)]], (0, 1), .8, .3, "white_worn")
hatch_band("paso patio esquina", [[(40.6, -157.0), (42.0, -157.4), (43.8, -154.9), (42.6, -154.2)]], (.8, -.6), .9, .4, "white")
W("paso patio borde", FF((41.0, -154.2), (43.1, -152.9)), .3, group="road")
hatch_band("paso patio diagonal", [[(16.9, -124.0), (19.6, -124.0), (18.6, -121.8), (16.4, -121.8)]], (.9, -.42), .9, .45, "white")
# road behind the terminal and under the pier (satellite, z 21, and the photo from the tower of December 2025)
W("pare interna a", FF((42.5, -106.9), (46.3, -104.6)), .55, group="road")
W("pare interna b", FF((43.8, -99.8), (47.7, -97.5)), .5, group="road")
W("carril porteria a", FF((48.0, -107.3), (46.7, -105.5)), .12, group="road")
W("carril porteria b", FF((49.4, -107.3), (48.8, -104.3)), .12, group="road")
W("borde interna a", FF((51.3, -105.1), (49.8, -101.2)), .35, group="road")
dash("carril interna a", FF((47.6, -97.0), (41.4, -90.5)), .35, .8, .9, group="road")
W("carril interna b", FF((41.0, -89.5), (33.5, -82.3)), .4, group="road")
hatch_band("nariz interna a", [[(30.0, -79.7), (33.4, -82.0), (33.8, -77.7)]], (.35, .94), 1.0, .42, "white")
W("eje interna", FF((43.4, -99.5), (25.0, -80.1), (19.4, -75.4), (12.4, -69.4)), .12, group="road")
W("isla interna a", FF((36.9, -99.3), (31.3, -93.0), (26.2, -86.1)), .5, group="road")
W("isla interna b", FF((29.0, -98.0), (31.3, -93.0)), .12, group="road")
hatch_band("isla interna", [[(35.8, -99.2), (31.4, -94.0), (29.4, -97.8)]], (.62, .78), 1.3, .4, "white_worn")
for i, (c, h, n_, k_) in enumerate((((45.5, -108.6), (-.1, 1), 2.2, "white"), ((39.2, -91.4), (-.74, .67), 4.0, "white"), ((34.6, -92.6), (.74, -.67), 4.0, "white"), ((34.0, -101.3), (-.97, -.24), 4.5, "white"), ((37.2, -78.9), (0, -1), 3.0, "white"), ((37.3, -69.8), (0, 1), 3.0, "white"),
                                    ((18.0, -76.4), (-.74, .67), 3.4, "white_worn"), ((22.2, -75.3), (.74, -.67), 3.4, "white_worn"))):
    paint.append(dict(kind="arrow", name=f"flecha interna {i}", color=k_, group="road", ts=list(F(*c)), heading_true=uvh(*h), length=n_, width=.24))
W("linea interna", FF((13.4, -105.5), (27.3, -101.8), (35.7, -99.7)), .12, group="road")
for i, c in enumerate(((34.8, -82.6), (36.4, -83.0), (37.75, -83.7), (39.3, -84.3))):
    W(f"barra interna {i}", FF((c[0] - .1, c[1] - .9), (c[0] + .1, c[1] + .9)), .3, group="road")
paint_line("linea gastada interna", FF((41.1, -88.3), (40.9, -80.5)), "white_worn", .12, group="road", z_order=-6)
W("borde bajo el terminal", FF((42.7, -77.0), (56.5, -76.95), (147.4, -76.95)), .12, group="road")
W("pare salida bajo el terminal", FF((168.4, -62.55), (171.4, -62.3)), .5, group="road")                       # where the service road comes out to the apron, and the nose of the island (satellite z 21)
for i_, q_ in enumerate((((165.0, -62.7), (166.1, -63.7), (167.2, -64.85)), ((165.4, -66.4), (167.2, -65.0)), ((165.2, -65.5), (166.2, -64.8)))):
    W(f"nariz salida {i_}", FF(*q_), .2, group="road")
W("eje bajo el terminal", FF((43.6, -74.55), (70, -74.5), (150, -74.5)), .12, group="road")
for i, (a, b, c) in enumerate((((51.8, -75.5), (49.1, -75.6), (47.5, -76.4)), ((51.8, -73.2), (49.1, -73.3), (47.5, -72.6)))):
    W(f"cola flecha giro {i}", FF(a, b), .22, group="road")
    paint.append(dict(kind="arrow", name=f"flecha giro {i}", color="white", group="road", ts=list(F((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)), heading_true=uvh(c[0] - b[0], c[1] - b[1]), length=1.9, width=.22))
W("carril tienda a", FF((20.3, -78.0), (15.5, -73.4)), .12, group="road")
W("carril tienda b", FF((19.3, -70.9), (13.0, -65.4)), .12, group="road")
# avenue: word before the crossing, bays for vans between two broken lines, speed breaker and round about
AV_ = (-.97, -.24)
text("pare avenida texto", "PARE", F(199.5, -197.0), uvh(*AV_), 2.2, "white", .84, group="road")
AVA, AVB = [(200.0, -198.4), (206.0, -197.0), (212.0, -194.9), (218.0, -192.6), (222.0, -190.7)], [(199.6, -194.9), (204.6, -193.9), (210.0, -192.2), (214.4, -190.4), (217.3, -188.8)]
dash("bahias avenida norte", FF(*AVA), .15, 1.2, 1.0, group="road")
dash("bahias avenida sur", FF(*AVB), .15, 1.2, 1.0, group="road")
for i, (a, b) in enumerate((((203.0, -197.6), (202.7, -194.4)), ((206.5, -196.7), (206.1, -193.6)), ((210.1, -195.5), (209.6, -192.5)), ((214.0, -194.1), (213.4, -191.0)), ((218.0, -192.4), (216.6, -189.3)))):
    W(f"bahia van {i}", FF(a, b), .2, group="road")
for i in range(4):
    c_ = (162.45 + .24 * (i - 1.5) * .84, -202.85 + .84 * (i - 1.5) * .97)
    W(f"reductor {i}", FF((c_[0] - 1.25, c_[1] - .31), (c_[0] + 1.25, c_[1] + .31)), .36, group="road")
for g in (-1, 1):
    W(f"reductor lado {g}", FF((162.45 + g * 1.25 - .3, -202.85 + g * .31 - 1.25), (162.45 + g * 1.25 + .3, -202.85 + g * .31 + 1.25)), .16, group="road", z_order=1)
for i, (a, b) in enumerate((((154.3, -205.2), (150.2, -206.2)), ((175.9, -199.2), (172.9, -199.95)), ((179.2, -202.2), (175.3, -204.0)), ((125.4, -211.6), (122.1, -211.8)))):
    paint.append(dict(kind="arrow", name=f"flecha avenida {i}", color="white", group="road", ts=list(F((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)), heading_true=uvh(b[0] - a[0], b[1] - a[1]), length=math.dist(a, b), width=.22))
speed("30", F(127.7, -212.6), uvh(*AV_))
W("borde avenida norte", FF((134.8, -214.0), (142.0, -212.9), (150.4, -211.0)), .15, group="road")
text("pare obelisco texto", "PARE", F(132.9, -181.7), uvh(0, 1), 1.3, "white", 1.0, group="road")
W("pare obelisco", FF((130.6, -180.4), (135.4, -180.6)), .3, group="road")
C_ = (220.1, -179.6)
dash("circulo rotonda", [F(C_[0] + 9.6 * math.cos(math.radians(a)), C_[1] + 9.6 * math.sin(math.radians(a))) for a in range(25, 336, 5)], .25, .9, .7, group="road")
dash("guia rotonda", FF((211.4, -179.2), (217.0, -175.9), (222.6, -171.8)), .15, 1.5, 1.5, group="road")
W("pare rotonda oriente", FF((224.2, -175.2), (223.8, -170.6)), .3, group="road")
paint.append(dict(kind="arrow", name="flecha rotonda", color="white", group="road", ts=list(F(215.4, -182.0)), heading_true=uvh(.28, -.96), length=3.6, width=.24))
# The satellite shows white collars of manholes here, at (162.5, -207.6) on the avenue and a disc that cannot be read on the north road. Until 1.4.0 they were empty rings: nobody knew what they were.
for i, (a, b) in enumerate((((205.05, -185.75), (206.95, -185.2)), ((207.4, -184.75), (210.3, -183.4)), ((225.0, -182.6), (227.0, -181.5)))):
    W(f"guion rotonda {i}", FF(a, b), .15, group="road")
# yards of the taxis and of the special transport: rows turned 14.4 degrees
RT = (math.cos(math.radians(14.4)), math.sin(math.radians(14.4)))
NT = (-RT[1], RT[0])
turned = lambda p, a, b: (p[0] + RT[0] * a + NT[0] * b, p[1] + RT[1] * a + NT[1] * b)


def row(name, p, length, depth, n, color="white"):
    a, b = F(*p), F(*turned(p, length, 0))
    side = geom.area2([a, b, F(*turned(p, length / 2, depth))]) > 0
    stalls(name, *((a, b) if side else (b, a)), abs(depth), n, color)
    W(name + " fondo", [a, b], .1, group="road")


row("transporte a", (191.1, -225.5), 26.9, -4.7, 10)
row("transporte b", (186.6, -225.4), 26.1, 5.0, 10)
row("transporte c", (176.4, -217.1), 34.2, 5.0, 13)
W("motos transporte", FF((167.3, -216.9), (190.9, -235.9)), .12, group="road")
for i in range(8):
    a_ = (167.3 + (190.9 - 167.3) * i / 11, -216.9 - (235.9 - 216.9) * i / 11)
    W(f"moto {i}", FF(a_, (a_[0] - 2.6, a_[1] - 3.2)), .1, group="road")
LANES = [((200.6, -249.6), (229.4, -242.2)), ((203.4, -251.8), (229.9, -245.0)), ((206.2, -254.0), (230.2, -247.8)), ((209.0, -256.2), (230.4, -250.6)), ((211.4, -258.4), (230.5, -253.5)), ((214.0, -260.6), (230.6, -256.4))]
for i, (a, b) in enumerate(LANES):
    W(f"fila taxis {i}", FF(a, b), .12, group="road")
W("fila taxis borde", FF((230.7, -257.4), (231.0, -243.0)), .15, group="road")
W("fila taxis entrada", FF((200.4, -249.4), (214.2, -261.0)), .15, group="road")
for i, (c, h) in enumerate((((198.6, -230.2), (.97, .25)), ((212.0, -229.0), (-.97, -.25)), ((211.6, -227.0), (.97, .25)), ((181.6, -218.8), (.97, .25)), ((191.7, -216.2), (.97, .25)), ((208.5, -211.9), (.97, .25)), ((220.6, -217.4), (.78, -.62)))):
    arrow(f"flecha transporte {i}", F(*c), uvh(*h), 4.4, .22)
fill("achurado rotonda fondo", "yellow_worn", FF((201.0, -191.3), (212.8, -187.3), (212.4, -186.0), (201.2, -188.9)), group="road", z_order=-20)
hatch_band("achurado rotonda", [[(201.0, -191.3), (212.8, -187.3), (212.4, -186.0), (201.2, -188.9)]], (.62, .78), 1.7, 1.08, "white")
fill("achurado rotonda b fondo", "yellow_worn", FF((203.2, -183.9), (205.4, -183.4), (210.0, -180.4), (203.0, -180.4)), group="road", z_order=-20)
hatch_band("achurado rotonda b", [[(203.2, -183.9), (205.4, -183.4), (210.0, -180.4), (203.0, -180.4)]], (.54, -.84), 1.75, 1.05, "white")
CHEVRON = FF((228.0, -175.4), (231.0, -177.0), (237.4, -170.6), (240.6, -163.9), (243.5, -157.6), (240.4, -161.4), (236.6, -165.9), (232.4, -170.4))
hatch_band("achurado sur", [[(228.0, -175.4), (231.0, -177.0), (237.4, -170.6), (232.4, -170.4)], [(232.4, -170.4), (237.4, -170.6), (240.6, -163.9), (236.6, -165.9)], [(236.6, -165.9), (240.6, -163.9), (243.5, -157.6), (240.4, -161.4)]], (.34, -.94), 1.75, .8, "yellow")
# access road: yellow line on each side of the raised median, one double line after its end, two lanes to the north with a broken line where the road blocks end, white edge lines
Y("separador via sur a", FF(*MED_W), .13, group="road")
Y("separador via sur b", FF(*MED_E), .13, group="road")
dash("carriles via sur", FF((262.1, -124.2), (262.9, -120.6), (264.0, -114.6), (265.4, -107.0), (266.8, -99.6)), .13, 1.6, 2.4, group="road")
BORDE_E = [(237.9, -174.1), (242.2, -169.5), (246.3, -165.0), (249.3, -161.0), (252.2, -156.3), (255.0, -151.2), (258.4, -145.7), (259.8, -143.0), (262.2, -137.4), (265.2, -129.7), (265.6, -127.1), (266.5, -122.4), (267.5, -115), (268.1, -110.1), (269.4, -103.8), (270.1, -100.2), (271.4, -96.1), (272.7, -90.4), (273.9, -84.8),
           (275.25, -76.3), (276.9, -69.7), (278.2, -65.2), (279.4, -62.6), (284.0, -49.8)]
W("borde via sur oriente", FF(*BORDE_E), .13, group="road")
W("borde via sur occidente", FF((256.15, -106.15), (256.5, -105.9), (257.8, -101.9), (258.8, -96.2), (260.3, -90.2), (260.8, -86.9), (263.5, -79.9), (264.6, -72.4), (265.8, -66.6)), .13, group="road")
W("borde cesped via sur", FF((252.75, -125.3), (248.0, -136.4), (245.8, -141.1), (244.6, -143.4)), .13, group="road")
paint_line("pare via sur", FF((250.1, -152.5), (253.2, -154.4)), "white_worn", .45, group="road")
for i, (a, m_, b) in enumerate((((247.7, -149.8), (247.45, -154.0), (249.1, -156.3)), ((253.3, -140.1), (252.85, -143.6), (254.2, -145.9)), ((257.6, -130.2), (257.2, -133.6), (258.6, -136.4)))):    # the inner lane ends: its arrows bend to the right
    W(f"flecha via sur {i} cola", FF(a, m_), .24, group="road")
    paint.append(dict(kind="arrow", name=f"flecha via sur {i}", color="white", group="road", ts=list(F((m_[0] + b[0]) / 2, (m_[1] + b[1]) / 2)), heading_true=uvh(b[0] - m_[0], b[1] - m_[1]), length=round(math.dist(m_, b), 2), width=.24))
arrow("flecha via sur 3", F(262.6, -129.8), uvh(-.18, -1), 4.8, .22)
SUR_D, SUR_N = (.45, .893), (.893, -.45)                                                              # along the road to the south, across it to the east
for i in range(4):                                                                                      # rows of white studs across the inner lane, with a manhole
    for j in range(8):
        x_, y_ = (i - 1.5) * .85, (j - 3.5) * .42
        q = (252.1 + SUR_D[0] * x_ + SUR_N[0] * y_, -145.3 + SUR_D[1] * x_ + SUR_N[1] * y_)
        if math.dist(q, (253.8, -144.1)) > .6:
            fill(f"tacha via {i} {j}", "white", FF((q[0] - .06, q[1] - .05), (q[0] + .06, q[1] - .05), (q[0] + .06, q[1] + .05), (q[0] - .06, q[1] + .05)), group="road")
disc("tapa via sur a", F(253.8, -144.1), .36, "patch", group="road")
fill("tapa via sur b fondo", "white_worn", FF((257.85, -116.05), (259.9, -116.05), (259.9, -113.95), (257.85, -113.95)), group="road", z_order=-20)
disc("tapa via sur b", F(258.85, -115.0), .36, "patch", group="road")
turn_ = lambda c, a, b: FF(*[(c[0] + SUR_D[0] * x + SUR_N[0] * y, c[1] + SUR_D[1] * x + SUR_N[1] * y) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))])
fill("sumidero via sur fondo", "white_worn", turn_((245.8, -153.5), .85, .62), group="road", z_order=-20)
fill("sumidero via sur", "black", turn_((245.8, -153.5), .5, .34), group="road")
for i, q in enumerate(((252.05, -127.1), (251.75, -128.0), (251.4, -128.9))):
    fill(f"sumidero cesped {i}", "patch", turn_(q, .38, .24), group="road", z_order=-4)


def no_parking(name, q, h, r=.95):
    """Ring with a crossed P painted on the road (Street View of August 2023)."""
    W(name, ring(F(*q), r), .16, group="road")
    text(name + " P", "P", F(*q), h, 1.1, "white", 1.0, group="road", z_order=2)
    W(name + " barra", FF((q[0] - .62, q[1] - .62), (q[0] + .62, q[1] + .62)), .13, group="road", z_order=1)


no_parking("no parquear via a", (253.0, -126.1), uvh(*SUR_D))
for i, q in enumerate(((105.4, -133.5), (139.3, -133.55))):
    no_parking(f"no parquear frente {i}", q, uvh(1, 0), .9)
no_parking("no parquear via b", (256.8, -107.8), uvh(*SUR_D))
# access road from gate A1 to the south: edge lines, broken across the mouth of the gate
dash("borde porton A1", FF((266.0, -65.7), (268.0, -60.8), (270.1, -55.8)), .13, .8, .8, group="road")
Y("rampa a1", FF((260.75, -55.12), (262.5, -55.5)), .15, group="road")
Y("rampa a1 baranda", FF((264.05, -55.2), (263.95, -53.9)), .15, group="road")
W("borde via sur occidente 2", FF((270.2, -55.6), (275.1, -45.0), (283.3, -32.5), (290.2, -23.2), (295.6, -16.9)), .13, group="road")
W("borde via sur oriente 2", FF((284.0, -49.8), (292.5, -33.7), (299.6, -24.8)), .13, group="road")
# north road at the roundabout (Street View of March 2023 and satellite): stop bar, word, arrow, yellow line in the middle, crossing between the yards
W("pare via norte", FF((214.25, -200.0), (218.75, -194.25)), .6, group="road")
Y("cruce via norte", FF((221.75, -203.75), (223.75, -200.75)), .25, group="road")
text("pare via norte texto", "PARE", F(218.05, -198.86), uvh(-.78, .62), 1.6, "white", .84, group="road")
arrow("flecha via norte", F(227.6, -205.6), uvh(-.78, .62), 3.0, .22)
Y("eje via norte oriente", FF((222.75, -202.2), (226.1, -203.3), (230.2, -206.4), (233.8, -209.8), (237.9, -213.2), (241.1, -215.8), (244.7, -219.2), (246.4, -221.6)), .13, group="road")
hatch_band("cebra via norte", [[(235.6, -216.5), (239.4, -219.6), (240.5, -218.3), (236.7, -215.2)]], (.63, .77), .80, .42, "white")
W("borde via norte nueva", FF((213.6, -199.8), (217.0, -200.0), (219.6, -201.2), (223.7, -204.9), (227.8, -208.1), (231.4, -211.5), (235.0, -214.5)), .12, group="road")
# raised crossings: pale platform, ochre ramps
for n, (u0, u1, v0, v1), c in (("avenida a", (185.1, 186.2, -178.4, -172.8), "white_worn"), ("avenida b", (189.3, 190.4, -178.4, -172.8), "white_worn"), ("avenida c", (183.2, 185.1, -178.4, -172.8), "yellow_worn"), ("avenida d", (190.4, 191.6, -178.4, -172.8), "yellow_worn"),
                               ("frente a", (118.2, 120.1, -134.5, -127.6), "white_worn"), ("frente b", (123.9, 125.7, -134.5, -127.6), "white_worn"), ("frente c", (117.2, 118.2, -134.5, -127.6), "yellow_worn"), ("frente d", (125.7, 126.7, -134.5, -127.6), "yellow_worn")):
    fill("resalto " + n, c, uvbox(u0, u1, v0, v1) if "uvbox" in globals() else FF((u0, v0), (u1, v0), (u1, v1), (u0, v1)), group="road", z_order=-20)
hatch("achurado acceso", FF((52.0, -133.6), (54.4, -133.6), (54.4, -125.6), (51.6, -125.6)), 20, 1.0, .25, "white")
hatch_band("achurado porteria", [[(60.6, -116.3), (65.0, -122.9), (65.6, -122.4), (65.6, -114.0)]], (.87, .5), .85, .35, "white")
W("diagonal porteria 1", FF((57.5, -120.4), (63.2, -125.2)), .45, group="road")
W("diagonal porteria 2", FF((59.0, -118.0), (64.2, -123.8)), .45, group="road")
W("pare porteria", FF((54.35, -125.0), (55.5, -121.1)), .45, group="road")
text("pare porteria texto", "PARE", F(53.1, -122.35), uvh(.958, -.287), 1.5, "white", .83, group="road")
paint.append(dict(kind="zebra", name="cebra porteria", points=FF((50.5, -116.4), (54.3, -116.4)), width=3.4))           # raised crossing under the roof of the gate, with ochre ramps
for i, (a, b) in enumerate(((-119.0, -118.2), (-114.6, -113.8))):
    fill(f"resalto porteria {i}", "yellow_worn", FF((50.4, a), (54.4, a), (54.4, b), (50.4, b)), group="road", z_order=-20)
W("borde isla rotonda", ring(F(219.7, -178.7), 2.5), .2, group="road")
W("eje avenida a", [(-469.8, -114.5), (-472.17, -117.15), (-479.6, -110.2), (-486.44, -103.02)], .15, group="road")                       # closed at the nose of the divider, solid, then short dashes (satellite, z 21)
dash("eje avenida a1", [(-487.0, -102.5), (-495.3, -93.85)], .15, 1.2, .7, group="road")
W("eje avenida a2", FF((169.0, -202.8), (189.0, -197.9)), .15, group="road")
dash("borde estacionamiento avenida", FF((140.0, -213.7), (158.6, -208.9), (172.9, -205.3), (189.6, -201.7)), .15, 1.6, 1.6, group="road")
W("pare avenida", FF((198.9, -202.0), (196.5, -193.6)), .5, group="road")
along_u = lambda pts, u: next(a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:]) if min(a[0], b[0]) <= u <= max(a[0], b[0]))
SUR_AV = [(120, -203.4), (130, -201.6), (139.3, -199.4), (150, -196.4), (165.7, -192.4), (182.5, -188.5), (189.3, -187.6)]
for i, u_ in enumerate((145.9, 151.6, 156.9, 161.9, 166.6, 170.9, 174.9, 178.4, 182.4)):               # bays on the inner carriageway
    a, b = (u_ + .15, along_u(MEDIANA[8:], u_) + .05), (u_ - .95, along_u(SUR_AV, u_ - .95) - .6)                                # two bars of 0.58 m with a gap between them (satellite, z 21; Street View of August 2023)
    for j, (k0, k1) in enumerate(((0, .35), (.49, 1))):
        W(f"bahia avenida {i} {j}", FF(*[(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k) for k in (k0, k1)]), .58, group="road")
# zigzag of the bus stop along the plaza, with a striped box in the middle
for i, q in enumerate(([(164.72, -193.24), (165.75, -195.11), (166.36, -193.1), (167.65, -194.92), (168.18, -192.61)], [(170.67, -192.32), (171.54, -194.07), (171.99, -191.92), (173.24, -193.76), (173.6, -191.87)])):
    W(f"zigzag paradero {i}", FF(*q), .18, group="road", z_order=-2)
for i in range(5):
    k = i / 4
    W(f"caja paradero {i}", FF((169.17 - .38 * k, -194.5 + 1.95 * k), (169.88 - .38 * k, -194.37 + 1.95 * k)), .2, group="road")
# white frames of the slabs on the divider: two edge lines and a line across every 1.5 m
EJE_M = FF(*[((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(MEDIANA[:8], MEDIANA[:7:-1])])
for g in (-1, 1):
    W(f"separador avenida {g}", geom.offset(EJE_M, g * .68), .11, group="road")
q_ = geom.resample(EJE_M, 1.5)
for i, (a, b) in enumerate(zip(q_, q_[1:] + [q_[-1]])):
    a_ = q_[i - 1] if i == len(q_) - 1 else a
    k = math.dist(a_, b) or 1
    n_ = (-(b[1] - a_[1]) / k * .68, (b[0] - a_[0]) / k * .68)
    W(f"separador avenida cruce {i}", [(a[0] - n_[0], a[1] - n_[1]), (a[0] + n_[0], a[1] + n_[1])], .11, group="road")
for q in ((184.3, -196.9), (171.8, -200.1), (155.4, -204.4)):
    speed("30", F(*q), uvh(*AV_))
W("borde plazoleta", FF((139.4, -199.9), (150, -196.9), (165.7, -192.9), (182.5, -189.0)), .12, group="road")
W("borde via terminal norte", FF((52.4, -178.2), (70, -178.1), (82.5, -178.05), (90, -178.8), (107.5, -179.8), (132.5, -180.3), (157.5, -180.0), (184.5, -179.35)), .12, group="road")
K_ = max((.45, -.45), key=lambda g: abs(geom.area2(geom.offset(FF(*PARK), g, closed=True))))              # outside the kerb: the larger of the two rings
K_ = [q for q in geom.simplify(geom.offset(FF(*PARK), K_, closed=True), .03)]
K_ = K_ + K_[:1]
i_ = max(range(len(K_) - 1), key=lambda i: math.dist(K_[i], K_[i + 1]) if geom.segment_distance(F(140.6, -173.2), K_[i], K_[i + 1]) < .6 else -1)      # the stretch of the north side with the way in
K_ = K_[i_ + 1:] + K_[1:i_ + 1]
K_ = [F(137.4, -173.2)] + (K_ if math.dist(K_[0], F(100, -173.2)) < math.dist(K_[0], F(170, -173.2)) else K_[::-1]) + [F(143.9, -173.2)]
cut_ = [i for i, q in enumerate(K_) if (lambda w: w[0] > 215 and -167.5 < w[1] < -148.0)(((q[0] + 245.6) * U[0] + (q[1] + 8.1) * U[1], (q[0] + 245.6) * V[0] + (q[1] + 8.1) * V[1]))]      # east side: there the kerb borders the lawn and the bay
W("borde parqueo a", K_[:cut_[0]], .12, group="road")
W("borde parqueo b", K_[cut_[-1] + 1:], .12, group="road")
dash("borde parqueo entrada", FF((138.0, -173.2), (143.6, -173.2)), .12, .5, .5, group="road")
fill("rejilla entrada parqueo", "patch", FF((138.1, -171.6), (143.3, -171.6), (143.3, -170.75), (138.1, -170.75)), group="road")
SOUTH = FF((265.55, -93.6), (266.3, -89.4), (268.4, -79), (270.2, -72.5), (271.8, -65.8), (274.1, -60.4), (275.75, -56.25), (278.7, -49.6), (281.6, -44.6), (284.3, -40), (288.6, -33.6))
Y("eje via sur", geom.simplify(geom.smooth_curve(SOUTH, 6), .03) + VIA_SUR[1:-1], .12, gap=.12, style="edge", group="road")
for g in (-1, 1):
    W(f"borde via sur {g}", [q for q in geom.offset(VIA_SUR, g * 3.6) if q[1] > 137][:-1], .12, group="road")
Y("eje via oriente", FF((246.4, -221.6), (247.6, -232), (244.4, -246), (241.6, -256), (236.8, -270), (232.2, -280), (227, -297), (222, -313), (215.8, -334)), .12, smooth=True, group="road")
# road of the air traffic building: white edge line round the turning circle and across the mouth of the branch, yellow axis, yellow stripes in the two noses (satellite, z 21)
Y("eje CGAB", [(-289.3, -383.9), (-289.6, -376.4), (-290.6, -370.7), (-292.4, -364.3), (-294.8, -357.1), (-295.8, -355.0), (-300.6, -343.9), (-305.7, -333.1), (-309.1, -326.1), (-312.1, -320.6), (-321.6, -302.0), (-325.0, -295.8), (-328.7, -290.1), (-333.6, -283.6), (-339.2, -278.2), (-345.5, -271.7)], .12, smooth=True, group="road")
W("borde CGAB", bend([(t - .30 * (s < -404), s + .30 * (s < -404)) if t > -300 or s < -404 else (t, s) for t, s in geom.offset(CG_LOW[2:-1], .30)] + [(-294.5, -350.3), (-296.0, -346.1), (-301.3, -334.4), (-305.66, -326.16)] + geom.offset(CG_LOW2[:-1], .30)[1:]), .12, group="road")
W("borde ramal bomberos", geom.offset(bend(CG_L), .30), .12, group="road")
W("borde ramal bomberos norte", bend([(-305.60, -326.27)] + geom.offset(CG_R, -.30)[1:]), .12, group="road")
W("carril ramal bomberos", [(-294.5, -350.3), (-293.8, -346.7), (-292.3, -342.8), (-289.2, -338.3), (-285.75, -333.2)], .12, smooth=True, group="road")
W("carril ramal bomberos norte", [(-301.3, -334.4), (-297.6, -336.1), (-294.2, -336.4), (-289.8, -335.0), (-285.75, -333.2)], .12, smooth=True, group="road")
for n, q in (("ramal", [(-296.0, -346.1), (-301.3, -334.4), (-292.6, -338.6)]), ("glorieta", [(-290.8, -391.4), (-289.4, -384.3), (-288.5, -390.3)])):
    hatch("nariz " + n, q, 4, 1.9, .85, "yellow")
    W("nariz borde " + n, q + q[:1], .12, group="road")
c = [(-271.1, -324.4)] + [q for q in AXES["bomberos"] if q[0] > -270.6 and q[0] < -192.4]
for g in (-1, 1):
    W(f"borde via bomberos {g}", geom.offset(c, g * 2.12), .12, group="road")
W("eje via bomberos", [(-279.4, -329.4)] + c, .10, group="road")
stalls("CGAB norte", (-344.6, -307.5), (-325.8, -339.0), 5.0, 14)
q_ = [(-344.6 + 18.8 * k_, -307.5 - 31.5 * k_) for k_ in (1 / 14, 4 / 14)]                               # three bays painted blue
n_ = (31.5 / 36.68 * 5.0, 18.8 / 36.68 * 5.0)
n_ = n_ if geom.area2([(-344.6, -307.5), (-325.8, -339.0), (-335.2 + n_[0], -323.2 + n_[1])]) > 0 else (-n_[0], -n_[1])
fill("CGAB azul", "blue", [q_[0], q_[1], (q_[1][0] + n_[0], q_[1][1] + n_[1]), (q_[0][0] + n_[0], q_[0][1] + n_[1])], z_order=-10)
text("pare CGAB texto", "PARE", (-348.27, -268.57), hdg(-.62, .78), 1.6, "white", .9, group="road")
W("pare CGAB", [(-349.6, -267.0), (-348.2, -265.7)], .4, group="road")
W("borde porteria CGAB sur", [(-337.9, -276.5), (-347.5, -266.3)], .12, group="road")
W("borde porteria CGAB norte", [(-340.9, -279.3), (-346.8, -273.0)], .12, group="road")
stalls("CGAB sur", (-311.6, -332.6), (-329.4, -300.9), 4.6, 14)
stalls("CGAB motos", (-338.2, -295.1), (-342.6, -304.4), 3.4, 8)
# fire station
W("bahias borde", [(-158.64, -305.8), (-159.1, -321.75)], .24, group="road")
for i, s_ in enumerate((-305.75, -311.4, -313.8, -316.4, -321.65)):                                      # two wide bays and two narrow ones between them (satellite, z 21)
    W(f"bahia bomberos {i}", [(-164.4, s_), (-158.6 - .028 * (-305.75 - s_), s_ - .1)], .24, group="road")
paint_line("junta patio bomberos", [(-155.86, -302.4), (-155.95, -318.8)], "white_worn", .22, group="road")               # pale line from the lawn to the hut
fill("no entry fondo", "red", box(-140.8, -135.6, -319.8, -304.4), group="taxi", z_order=50)
text("no entry", "NO ENTRY", (-138.2, -312.1), M_T, 2.3, "white", .92, group="taxi", z_order=50)
