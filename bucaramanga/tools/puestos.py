"""Paint of stands 1 to 5 of SKBG and of the lanes around them. Executed by marks.py; everything in metres of the apron frame: u along the terminal, v across it (runway side positive).

Sources (research/evidence.md, "Paint of the stands"): frames of two videos of 22 and 24 December 2026 turned into apron coordinates with the joints of the slabs as grid, the photo
from the tower of December 2025 laid flat, and the satellite. Seen from above a thin red line with a white edge looks white: colours come from the videos, places from the three."""
left = lambda q, d: geom.offset([tuple(p) for p in q], d, False)                                 # to the left of the line on the plane where u points right and v up


def edged(name, q, side, z=0):
    """Thin red line with a white edge on its left (side 1) or right (-1)."""
    R(name, FF(*q), .13, z_order=z)
    W(name + " filo", FF(*left(q, side * .125)), .11, z_order=z)


def guarded(name, q, side, inner=None):
    """Red line and, 0.45 m inside, a row of short white dashes: the limit of the areas for vehicles between two stands. inner: where the dashes run if not along all of it."""
    R(name, FF(*q), .19)
    dash(name + " guiones", FF(*left(inner or q, side * .45)), .12, .70, .27)


def stripes(name, area, k0, step, w, color="red", z=-8):
    """Stripes at 45 degrees (u + v constant) over any outline; k0: u + v of one of them, step: from one to the next measured along v. They end under the line around the area."""
    lo, hi = min(sum(q) for q in area), max(sum(q) for q in area)
    for j in range(math.ceil((lo - k0) / step), math.floor((hi - k0) / step) + 1):
        k, cut = k0 + j * step, []
        for a, b in zip(area, area[1:] + area[:1]):
            fa, fb = sum(a) - k, sum(b) - k
            if (fa > 0) != (fb > 0):
                x = fa / (fa - fb)
                cut.append((a[0] + (b[0] - a[0]) * x, a[1] + (b[1] - a[1]) * x))
        cut.sort()
        for i, (a, b) in enumerate(zip(cut[::2], cut[1::2])):
            if math.dist(a, b) > .25:
                paint_line(f"{name} {j} {i}", FF(a, b), color, w, z_order=z)


# ------------------------------------------------------------------------------------- areas under the bridges: red stripes with a red outline
BAY = [(-2.1, -56.0), (-2.1, -49.1), (-6.7, -44.3), (-7.8, -44.65), (-9.2, -44.8), (-10.1, -45.1), (-12.75, -45.9), (-13.5, -46.7), (-14.9, -48.7), (-15.6, -49.5), (-21.8, -55.2), (-22.5, -56.0)]        # stand 4, from its axis
for n, c in (("2", 72.8), ("3", 114.2), ("4", 156.8)):
    area = [(c + du, v) for du, v in BAY]
    stripes(f"zona puente {n}", area, c - 51.2, 1.566, .16)
    R(f"borde zona {n}", FF(*area), .18, z_order=-6)
area = [(189.95, -56.0), (209.8, -56.0), (209.8, -50.4), (206.35, -45.3), (204.0, -44.85), (198.85, -44.8), (190.0, -36.4)]
stripes("zona puente 5", area, 211.9 - 51.2, 1.566, .16)
R("borde zona 5", FF(*area[1:]), .18, z_order=-6)
R("borde zona 5 dentro", FF((190.1, -55.5), (198.87, -45.9)), .15, z_order=-6)
area = [(8.2, -56.0), (27.4, -56.0), (22.6, -43.6), (19.5, -40.4), (7.96, -29.0)]                # stand 1: thinner stripes farther apart, nearly gone
stripes("zona puente 1", area, -21.3, 1.99, .12, "red_worn")
guarded("borde zona 1", [(19.4, -40.3), (7.96, -29.0)], -1)
paint_line("linea zona 1", FF((9.2, -46.0), (19.8, -40.65)), "white_worn", .12)
# ring where the wheels of a parked bridge stand: seen at stands 1 (satellite) and 4 (video), at the others under their own parked bridge
for n, (c, k) in {1: ((23.4, -62.6), -14.5), 2: ((61.9, -62.6), 11.2), 3: ((96.4, -62.6), 21.5), 4: ((146.5, -62.6), 7.9), 5: ((201.7, -62.6), 6.1)}.items():
    a = (math.sin(math.radians(k)), math.cos(math.radians(k)))
    c = (c[0] + 13.6 * a[0], c[1] + 13.6 * a[1])
    W(f"rueda puente {n}", ring(F(*c), 1.33), .12)
    R(f"rueda puente {n} fuera", ring(F(*c), 1.44), .09)
    W(f"rueda puente {n} marca", FF((c[0] - .1 * a[0], c[1] - .1 * a[1]), (c[0] + .5 * a[0], c[1] + .5 * a[1])), .12)

# -------------------------------------------------------- areas for vehicles between the stands, and the striped strips that lead from them to the front lane
LANE = -6.15                                                                                     # edge of the front lane
for n, q, x, tip, end in (("1-2", [(38.6, -56.0), (38.6, -45.9)], (51.4, 54.43), ((51.4, -33.1), (54.43, -30.07), (51.4, -35.5)), [(58.1, -42.9), (58.0, -43.9)]),
                          ("2-3", [(82.8, -56.0), (83.1, -49.0), (83.7, -47.1)], (93.05, 95.1), ((94.07, -36.73), (95.1, -35.7), (93.05, -35.7)), [(101.8, -44.45), (101.45, -45.9)]),
                          ("3-4", [(124.6, -56.0), (124.9, -49.0), (125.5, -47.1)], (134.8, 136.85), ((135.82, -36.75), (136.85, -35.7), (134.8, -35.7)), [(143.9, -44.85), (144.05, -45.9)])):
    cross, tr, tl = tip
    guarded(f"area {n} a", [*q, cross, tr, (x[1], LANE)], -1, [*q, cross])
    guarded(f"area {n} b", [*end[::-1], tl, (x[0], LANE)], 1, [*end[::-1], tl if n == "1-2" else cross])
    stripes(f"franja {n}", [(x[0], LANE), (x[1], LANE), (x[1], tr[1]), cross if n != "1-2" else (x[1], tr[1]), (x[0], tl[1] if n != "1-2" else cross[1])], x[0] - 11.1, 1.55, .15)
guarded("area 4", [(166.6, -56.0), (166.8, -49.0), (167.6, -47.2), (178.3, -36.5), (179.0, -34.8), (179.1, LANE)], -1)
guarded("area 5", [(221.8, -56.0), (221.95, -49.5), (222.6, -47.6), (232.9, -37.3), (234.1, -36.6), (235.3, -37.6), (236.25, -39.5), (236.35, -55.5)], -1)
edged("area 5 oeste", [(193.4, -39.5), (201.8, -31.05)], -1)
paint_line("area 5 oeste b", FF((201.9, -31.1), (206.2, -35.4)), "white_worn", .12)
fill("tapa amarilla 1-2", "yellow_worn", FF((53.0, -36.0), (54.0, -36.0), (54.0, -35.2), (53.0, -35.2)), group="apron")
R("marca puesto 4", FF((148.2, -28.3), (148.35, -26.75), (149.7, -26.9), (149.75, -28.35)), .15)

# ------------------------------------------------------------------------------- lines between stands and lanes: red towards the stand, white towards the lane
edged("Lado u7", [(8.26, -56.0), (7.91, -29.0), (7.4, LANE)], 1)
edged("Via v6", [(7.4, LANE), (179.1, LANE)], 1)
edged("Lado u189", [(190.05, -55.5), (189.74, -6.34)], 1)
W("Lado u183", pts("Lado u183"), .15)
W("Via v6 cruce", FF((179.1, LANE), (189.7, LANE)), .12)
for i, (a, b) in enumerate(((8.26, 38.6), (50.3, 82.8), (91.8, 124.6), (134.3, 166.6), (190.0, 221.8))):
    edged(f"Via v56 {i}", [(a, -56.02), (b, -56.02)], -1, 1)                                      # over the outlines of the zones, which end on it
for i, (a, b) in enumerate(((7.4, 8.26), (38.6, 50.3), (82.8, 91.8), (124.6, 134.3), (166.6, 190.0), (221.8, 233.3))):       # vehicles cross here: white alone
    W(f"Via v56 blanca {i}", FF((a, -56.1), (b, -56.1)), .13)
p = [q for q in geom.resample(pts("Via v56"), .5)]
q = [((x - O[0]) * U[0] + (y - O[1]) * U[1], (x - O[0]) * V[0] + (y - O[1]) * V[1]) for x, y in p]
i, j = next(k for k, a in enumerate(q) if a[0] > 233.3), next(k for k, a in enumerate(q) if a[0] > 233.3 and a[1] > -8)
j = next(k for k in range(j, len(q)) if q[k][0] < 234.2)
W("Via v56 curva", geom.simplify(FF(*([(233.3, -56.1)] + q[i:j + 1])), .02), .15)
paint_line("Via v6 oriente", geom.simplify(p[j:], .02), "white_worn", .15)
paint_line("Via v6 oriente vieja", FF((190.0, -6.36), (234.0, -6.33)), "erased", .17, **OLD)

# -------------------------------------------------------------------------------------------------------------------- lanes: axes, old ones, speed discs
dash("Via eje pier", FF((9.87, -58.6), (243, -58.6)), .15, 3.0, 5.0, group="road")
dash("Via eje frente", FF((9.6, -3.2), (232.5, -3.2)), .15, 3.0, 4.58, group="road")
dash("Via eje frente viejo", FF((10.47, -2.52), (236.9, -2.52)), .17, 3.6, 4.357, color="erased", **OLD)                # the former axis, covered in black: 8 m from one dash to the next
dash("Via eje oriental a", FF((247.5, -55), (247.5, -3.7)), .15, 3.2, 4.8, group="road")
dash("Via eje oriental b", FF((247.4, 9), (247.35, 68.3)), .15, 3.2, 4.8, group="road")
dash("Via eje perimetral", FF((54, 78.7), (230.3, 78.7)), .15, 2.8, 4.73, group="road")
for i, q in enumerate((((236.3, 78.55), (237.7, 78.35), (239.0, 77.9)), ((243.4, 75.3), (244.7, 74.3), (245.7, 73.2)))):          # the axis turns the corner in two short pieces
    W(f"Via eje esquina {i}", FF(*q), .15, group="road")
W("Via eje cruce a", FF((186.6, -51.1), (186.6, -46.8)), .15, group="road")                    # road between stand 4 and stand 5
dash("Via eje cruce b", FF((186.6, -42.45), (186.65, -8.9)), .15, 3.2, 4.95, group="road")
dash("Via eje norte", FF((4.6, -49.1), (3.6, -6.4)), .15, 2.6, 5.4, group="road")
W("Via borde oriental", FF((250.0, -61), (250.15, -14), (250.15, 8), (249.95, 46), (249.9, 81.4)), .15, group="road")
for i in range(8):                                                                               # path from under the pier to the front lane, between stands 1 and 2
    W(f"Via eje 1-2 {i}", FF((44.62, -4.4 - 5.95 * i), (44.58, -5.6 - 5.95 * i)), .13, group="road")
W("Via eje 1-2 giro", FF((45.55, -2.2), (46.4, -1.1)), .13, group="road")
W("Via eje 1-2 salida", FF((47.15, 1.35), (48.3, 1.7)), .13, group="road")
for i, q in enumerate((((51.7, -10.3), (52.7, -8.7)), ((54.2, -7.75), (55.95, -6.6)))):          # two dashes of an older curve, under the red strip
    W(f"Via curva vieja 1-2 {i}", FF(*q), .14, group="road", z_order=-9)
for u0, v0, v1 in ((82.6, -58.5, -56.4), (98.6, -61.1, -58.7), (122.1, -61.1, -58.7), (168.5, -58.5, -56.4)):       # each on the lane of its own direction (satellite, zoom 21)
    W(f"pare pier {u0}", FF((u0, v0), (u0, v1)), .4, group="road")
# speed discs: "10" is read on the videos at the two of the northern road and at the one of the front lane; the others have the same size and place. Three are filled with white
for c, h, white in (((5.8, -19.8), uvh(0, -1), 0), ((2.35, -28.7), uvh(0, 1), 0), ((89.0, -1.7), uvh(1, 0), 0), ((107.8, -4.5), uvh(-1, 0), 0), ((208.7, -4.35), uvh(-1, 0), 1), ((185.1, -50), uvh(0, 1), 1),
                    ((188.1, -15.7), uvh(0, -1), 1), ((78.8, -59.7), uvh(1, 0), 0), ((102, -57.3), uvh(-1, 0), 0), ((166.2, -59.7), uvh(1, 0), 0), ((181.1, -57.5), uvh(-1, 0), 0), ((246, -47.3), uvh(0, -1), 0),
                    ((248.7, -33.9), uvh(0, 1), 0), ((78.8, 77.5), uvh(1, 0), 0), ((108.5, 80.1), uvh(-1, 0), 0), ((167.9, 77.3), uvh(1, 0), 0)):
    disc(f"velocidad {c} fondo", F(*c), .97, "white" if white else "erased", z_order=-3, over_lines=True)
    if white:
        text(f"velocidad {c} texto", "10", F(*c), h, 1.0, "black", .8, group="road")
    else:
        speed("10", F(*c), h)
disc("velocidad vieja", F(85.7, -1.7), .97, "erased", z_order=-18)

# ------------------------------------------------------------------------------------------------ marks where the aircraft stop
def plate(name, u0, u1, v0, v1, rows, pilot):
    """Yellow plate with one type of aircraft per row, the longest farthest from the terminal. pilot: read from the cockpit; otherwise by the marshaller, who looks at the runway.
    rows: from the runway side to the terminal; an empty one keeps its place."""
    sign(name, "\n".join(rows[::-1] if pilot else rows), F((u0 + u1) / 2, (v0 + v1) / 2), uvh(0, -1 if pilot else 1), .38, ["yellow", "black", [], .1], size=[round(u1 - u0, 2), round(v1 - v0, 2)], narrow=.74 if u1 - u0 < 1.3 else .86)


for n, u_ in GATE.items():
    B = lambda du0, du1, v0, v1: FF((u_ + du0, v0), (u_ + du1, v0), (u_ + du1, v1), (u_ + du0, v1))
    sign(f"numero puerta {n}", n, F(u_, -55.3), uvh(0, -1), .85, ["black", "white", [], .1], size=[1.2, 1.4])
    if n == "1":                                                                                 # photo from the tower: one pair of longer plates, two pale bars, the worn bar of before
        for g in (-1, 1):
            plate(f"rotulo 1 {g}", *sorted((u_ + g * 1.5, u_ + g * 2.95)), -45.0, -41.65, (" ", " ", "B737", "A320", "A319", " "), g < 0)
        for v in (-42.5, -43.8):
            paint_line(f"barra 1 {v}", FF((u_ - 1.1, v), (u_ + 1.1, v)), "white_worn", .34, z_order=33)
        paint_line("barra 1 vieja", FF((u_ - 3.8, -46.75), (u_ + 3.8, -46.75)), "yellow_worn", .55, **OLD)
    else:                                                                                        # stand 4 on the video; the satellite shows the same pattern at 5
        for g in (-1, 1):
            plate(f"rotulo {n} {g} a", *sorted((u_ + g * 1.42, u_ + g * 2.66)), -45.1, -42.78, ("B737", "A320", "A319", " "), g < 0)
            plate(f"rotulo {n} {g} b", *sorted((u_ + g * 1.45, u_ + g * 2.7)), -39.2, -37.95, ("ATR72", "ATR42"), g < 0)
            fill(f"rotulo viejo {n} {g}", "white_worn", B(*sorted((g * 1.42, g * 2.68)), -41.4, -40.75), z_order=-22)
        fill(f"rotulo viejo {n} c", "patch", B(-2.62, -1.45, -42.65, -41.85), z_order=-22)
        for v, w in ((-38.92, .33), (-43.97, .35)):
            Y(f"barra T {n} {v}", FF((u_ - 1.02, v), (u_ + 1.02, v)), w)
        for v in (-41.05, -42.45):
            paint_line(f"barra vieja {n} {v}", FF((u_ - 1.05, v), (u_ + 1.05, v)), "white_worn", .48, z_order=-10)
    for g, a, q, w in ((-1, 40, (-3.8, 19.62), {"2": -6.85, "5": -7.6}.get(n, -7.05)), (1, 44, (3.82, 19.6), {"1": 7.4, "3": 6.97}.get(n, 7.15))):
        k = math.radians(a)                                                                      # numbered plate on each curve from the lane, upright for a pilot who turns in; the pale one of before beside it
        sign(f"placa puerta {n} {g}", n, F(u_ + q[0], q[1]), uvh(-g * math.cos(k), -math.sin(k)), 1.9, PLATE, size=[2.2, 3.95])
        old(f"placa vieja {n} {g}", FF((u_ + w - 1.8, 16.5), (u_ + w + 1.8, 16.5), (u_ + w + 1.8, 18.6), (u_ + w - 1.8, 18.6)), -22, "patch")
k = math.radians(40)                                                                             # stand 4: a covered plate shows beside the new one
old("placa vieja 4 negra", geom.rect(F(GATE["4"] - 1.97, 19.87), [U[i] * math.cos(k) - V[i] * math.sin(k) for i in (0, 1)], 3.95, 2.2), -21, "erased")
# remote stands: axes, curves, lane and spot of an older plan, covered in black (S1)
for n, *q in (("6", (206.4, 29.0), (227.9, 71.5)), ("7 a", (165.5, 32.2), (174.1, 47.9)), ("7 b", (176.4, 51.5), (184.3, 65.8)), ("8 a", (132.7, 44.0), (135.5, 48.5)), ("8 b", (135.9, 50.4), (145.5, 66.1)),
              ("9", (89.1, 37.2), (95.0, 49.0)), ("curva 8", (142.3, 30.8), (143.0, 29.2), (143.8, 28.1), (145.0, 27.0), (146.4, 26.3), (148.3, 25.7), (150.5, 25.4)), ("rama 8", (150.5, 22.8), (151.4, 25.2)),
              ("rama 6", (218.6, 22.8), (217.7, 24.9)), ("barra 6", (227.1, 71.9), (228.7, 71.1)), ("barra 8", (144.7, 66.5), (146.3, 65.7))):
    paint_line(f"Eje viejo {n}", FF(*q), "erased", .25, **OLD)
disc("punto viejo", F(156.8, 25.4), .95, "erased", z_order=-19)
