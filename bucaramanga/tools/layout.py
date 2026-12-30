"""Stands, taxi network, limits, buildings and clear zones of SKBG. Read by plan.py. Outlines in (u, v), the frame of the main apron, or in (t, s) for the runway side; all of them
measured on the captures of research/satellite (research/evidence.md)."""
IN = (U[0] * D_IN[0] + V[0] * D_IN[1], U[1] * D_IN[0] + V[1] * D_IN[1])                          # remote stands: direction of the lead-in lines
at = lambda q: [round(q[0], 2), round(q[1], 2)]

# ---------------------------------------------------------------------------------------------------------------- stands
# every mark is painted in marks.py, with the shapes read on the captures: no automatic label, bar or lead-in line
S = lambda name, q, h, size, kind, *air: dict(name=name, ts=at(q), heading_true=h, size=size, kind=kind, airlines=list(air), label=False, lead_in=False, stop_bar=False)
JETS, PROPS = ("ava", "are", "cmp", "jec", "rpb"), ("efy", "nse")
d["stands"] = [S(n, F(u, -44.3), uvh(0, -1), "C", "gate", *JETS) for n, u in GATE.items()]
d["stands"] += [S(n, F(59.7 + 34.5 * i, 71.4), hdg(*IN), "C", "tie_down", *PROPS) for i, n in enumerate(("11", "10", "9", "8", "7", "6"))]
# G10 has its tail towards the lane of the blue hangar: an aircraft of 25 m (letter B) would stand 1.6 m from the line, one of 12 m (letter A) leaves 13 m
d["stands"] += [S(n, q, h, "A" if n == "G10" else "B", "tie_down") for n, q, h in (
    ("G1", (-188.4, -216.1), M_T), ("G2", (-194.1, -183.6), M_T), ("G3", (-189.5, -175.3), M_T), ("G4", (-151.4, -144.6), P_T), ("G5", (-186.4, -126.6), P_S), ("G6", (-205.05, -126.0), P_S),
    ("G7", (-216.0, -85.4), hdg(-5.8, 50.1)), ("G8", (-234.4, -87.6), hdg(-5.6, 49.1)), ("G9", (-252.5, -90.0), hdg(-4.0, 37.5)), ("G10", (-153.35, -245.6), P_S), ("G11", (-171.5, -255.1), M_S), ("G12", (-193.3, -255.1), M_S))]
d["stands"] += [S(n, F(*c), hdg(*IN), "A", "misc") for n, c in (("H1", (16.4, 63.0)), ("H2", (50.2, 63.0)))]
# inside the hangars, for the aircraft of the person who flies: X-Plane never puts its own traffic on the kind "hangar". ts = nose wheel; `largest` = span and length that really fit through
# the mouth. The rear row and the blue hangar look west, as the aircraft of the videos (September 2023, January 2025); the names say what the hangar shows or how it looks, nobody has read their numbers
d["stands"] += [dict(S(n, q, h, size, "hangar"), largest=big) for n, q, h, size, big in (
    ("Hangar LANS", (-219.55, -266.97), P_T, "B", [16.6, 13.4]), ("Hangar FCV", (-245.0, -242.88), M_T, "A", [15, 12]), ("Hangar rayado", (-243.5, -223.6), M_T, "A", [12, 9]),
    ("Hangar abovedado", (-243.5, -201.91), M_T, "A", [14, 12]), ("Hangar rojo", (-243.5, -183.51), M_T, "A", [15, 12]), ("Hangar gris", (-243.5, -163.86), M_T, "A", [15, 12]),
    ("Hangar TAR Tadema", (-289.06, -253.25), P_T, "A", [13, 9.5]), ("Hangar Aviacol", (-297.5, -231.95), P_T, "A", [11, 9]), ("Hangar de cuadros", (-294.0, -193.45), P_T, "B", [15.4, 11]))]

# ---------------------------------------------------------------------------------------------------------- taxi network
N, ED = {}, []


def way(name, *q, kind="taxi"):
    """Chain of edges. q: names of nodes; a new one is (name, (t, s))."""
    ids = []
    for x in q:
        if isinstance(x, tuple):
            assert x[0] not in N, f"taxi node {x[0]} exists already"
            N[x[0]] = at(x[1])
            x = x[0]
        ids.append(x)
    ED.extend({"from": a, "to": b, "name": name, "kind": kind} for a, b in zip(ids, ids[1:]))


way("17/35", *[(f"r{i}", (C, s)) for i, s in enumerate((-1190, -1040, -698, -578, -395, -313.6, -66, -21, 406.7, 465.3, 1040, 1066, 1143.4, 1166))], kind="runway")
way("A", "r2", ("x1", (-35.8, -658.0)), ("x2", (-78.8, -615.1)), ("x3", (-97.1, -596.0)), ("a0", (-107.95, -560)), ("a1", (-107.8, -346.3)), ("a2", (-107.8, -306.3)), ("a3", (-107.8, -269)), ("a4", (-107.8, -227.3)), ("a5", (-107.8, -204.7)),
    ("a6", (-107.8, -194.1)), ("a7", (-107.8, -173.1)), ("a8", (-107.8, -148.5)), ("a9", (-107.7, -117.3)), ("a10", (-107.7, -100.6)), ("a11", (-107.7, -55.6)), ("a12", (-107.7, -40.3)), ("a13", (-107.7, -18.3)), ("a14", (-107.8, 5.5)),
    ("a15", (-107.8, 408.3)), ("a16", (-107.8, 475)), ("a17", (-107.8, 905)), ("a18", (-101.4, 936.2)))
way("A", "x1", ("x4", (-6.5, -653.9)), "r3")
way("A1", "a18", ("k1", (-55.4, 1070.4)), ("k2", (-44.4, 1082.8)), ("k3", (-19.1, 1084.1)), ("k4", (-6.0, 1076.6)), "r11")
way("A2", "a18", ("m1", (-94.0, 968.6)), ("m2", (-92.9, 1126.7)), ("m3", (-89.8, 1153.8)), ("m4", (-78.9, 1163.0)), ("m5", (-24.1, 1163.3)), ("m6", (-6.5, 1155.6)), "r12")
way("B", "a1", ("b1", (-98.8, -331.2)), ("b0", (-80.7, -326.4)), ("b3", (-24.7, -334.6)), ("b4", (-5.0, -345.7)), "r4")
way("B", "a2", ("b2", (-99.2, -321.5)), "b0")
way("B", "b3", ("b5", (-9.1, -328.7)), "r5")
way("C", "a11", ("c1", (-99.2, -41.7)), ("c0", (-89.0, -36.4)), ("c3", (-21.9, -42.4)), ("c4", (-8.4, -49.4)), "r6")
way("C", "a13", ("c2", (-100, -30.9)), "c0")
way("C", "c3", ("c5", (-6.9, -34.5)), "r7")
way("C1", "a12", ("e1", (-116.3, -27.2)), ("e2", (-137.2, -14.2)), ("e3", (-201.9, 23.0)), ("p0", F(4.2, 22.6)))
way("C1", "e2", ("e4", (-117.1, -10.3)), "a14")
way("C2", "a10", ("f1", (-137.3, -77.1)), ("f2", (-217.9, -23.2)), "p0")
way("C2", "f1", ("f3", (-118.3, -73.9)), "a11")
way("D", "a15", ("d1", (-98.4, 428.8)), ("d0", (-76.8, 439.2)), ("d3", (-31.3, 438.9)), ("d4", (-11.1, 429.0)), "r8")
way("D", "a16", ("d2", (-98.4, 451.0)), "d0")
way("D", "d3", ("d5", (-12.3, 448.1)), "r9")
way("", "p0", *[(f"p{n}", F(u, 22.5)) for n, u in GATE.items()], ("p6", F(244.0, 22.4)))
for n, u in GATE.items():
    way("", f"p{n}", (f"g{n}", F(u, -20)))
for i, (n, a) in enumerate((("11", "p0"), ("10", "p1"), ("9", "p2"), ("8", "p3"), ("7", "p4"), ("6", "p4"))):
    way("", a, (f"q{n}", F(50.0 + 34.5 * i, 54.5)))
way("G", "a3", ("g10", (-153.3, -269)), ("g11", (-175.3, -269)), ("g12", (-197.1, -269)))
way("G", "a4", ("h1", (-136.0, -216.0)), ("h1b", (-180, -216.1)))
way("G", "a5", "h1")
way("G", "a6", ("h2", (-142.4, -183.8)), ("h2b", (-184, -183.6)))
way("G", "a7", "h2")
way("G", "a7", ("h3", (-134.6, -175.4)), ("h3b", (-182, -175.3)))
way("G", "a8", ("h4", (-150.0, -138.0)))
way("G", "a9", ("h5", (-119.3, -106.8)), ("h6", (-182.7, -104.8)), ("h7", (-204.3, -104.1)), ("h8", (-240, -112)), ("h9", (-262.2, -147.5)), ("l5", (-267.8, -162.7)), ("l4", (-270.4, -178.7)), ("lc", (-270.4, -189.5)),
    ("l3", (-270.3, -197.3)), ("l2", (-270.0, -219.3)), ("la", (-269.9, -225.8)), ("l1", (-269.7, -238.1)), ("lt", (-269.5, -248.2)), ("lz", (-269.3, -262.1)), ("lz1", (-265.8, -266.6)), ("lz2", (-249.5, -266.97)))
# from the lane to the mouth of every hangar, along the painted curves; the blue one also opens to Golf, and the two ways into it do not meet, or the traffic control would send aircraft through it
for n, q, s_, t_ in (("1", (-266.5, -242.4), -242.88, -249.5), ("2", (-266.8, -223.0), -223.6, -249.5), ("3", (-266.6, -201.7), -201.91, -249.5), ("4", (-267.0, -183.1), -183.51, -249.5), ("5", (-265.6, -163.8), -163.86, -249.5),
                     ("a", (-273.0, -230.4), -231.6, -287.0), ("c", (-273.4, -192.4), -193.45, -288.0), ("t", (-272.6, -252.3), -253.2, -287.2)):
    way("G", f"l{n}", (f"u{n}", q), (f"w{n}", (t_, s_)))
way("G", "g12", ("g13", (-208.9, -267.0)), ("g14", (-216.0, -266.97)))
way("G", "a10", "h5")
# lanes of the service vehicles, on the painted axes (marks.py): in front of the pier, round the corner and along the eastern edge of the apron to the yard. Without a lane X-Plane parks a tug of its own
# in front of every stand of kind `gate`; with one, the tug waits in the yard (place.py) and comes when it is called
way("servicio", ("s0", F(20.0, -58.6)), *[(f"s{n}", F(u, -58.6)) for n, u in GATE.items()], ("s6", F(243.0, -58.6)), ("s7", F(246.2, -57.0)), ("s8", F(247.5, -53.5)), ("s9", F(247.5, 7.3)), ("s10", F(263.5, 7.3)), kind="truck")
d["taxi_network"] = {"nodes": N, "edges": ED, "clear": {"G": 18}}                      # Golf: general aviation, the woods behind the hangars are nearer there

# -------------------------------------------------------------------------------------------------- limits and fences
# lawn of the airfield: two metres beyond the fence, the garden of the lake up to the wood, and the front up to the avenue
out = lambda line: geom.offset(line, -2.0)
FRENTE = FF((6, -172), (49, -186), (90, -184.6), (117, -198), (119.6, -215.6), (145, -217), (178, -244.6), (212, -271), (234, -262), (236.6, -240), (240.4, -222.4), (252, -229.6), (253.4, -217.6), (248.6, -209.0), (248.4, -196.0), (240.2, -189.6), (239.8, -181.2), (246.0, -174.2), (252.4, -163.4), (258.6, -155.0), (264.5, -145.0), (270.5, -133.0), (274.5, -119.5), (277.5, -105.0), (281.5, -88.0), (285.5, -72.0), (291, -53), (286, -14), (279.4, 23), (267.6, 30.4), (267.6, 86), (2.6, 86))
CGAB = [(-255.5, -403.6), (-268, -417), (-282, -423), (-300, -424.5), (-318, -422), (-341, -421), (-347, -419), (-349, -408.5), (-343.5, -383), (-337, -371), (-341, -368), (-347, -364), (-347, -352), (-342, -336), (-345, -322), (-349, -309), (-350, -297), (-348.6, -285),
        (-349.6, -274.4), (-355, -262), (-359, -252), (-352, -254), (-346.4, -266), (-343.6, -268), (-336, -273.6), (-333.6, -275.5), (-328.7, -280.6), (-324, -286.1), (-320, -292.5), (-310.3, -311.8), (-306.2, -320.6), (-303.6, -324.4), (-301.2, -327.5), (-298.4, -329.9), (-295.6, -331),
        (-292.6, -330.8), (-288.7, -329.3), (-283.5, -326.8), (-276.9, -323.6), (-269, -319.4), (-256, -312), (-244, -304), (-233, -296.4), (-246, -294), (-264, -291), (-282, -287), (-302, -289), (-313, -287), (-313, -266), (-315, -250), (-324, -246), (-325, -168)]     # meadow, building, car park and gate on the hill, the verge of the road, and back to the hangars: the wood between them stays out
SHORE = [(-132.4, 104), (-137, 100), (-154, 99), (-163, 92), (-174, 87), (-184, 82.5), (-198, 77), (-205.6, 70.4)]
FENCE = CERCA
EJE_N, EJE_W = [q for q in PERIM if q[1] < -1159 or q[0] > -60] + PERIM_W[1:], [q for q in flow(OCCIDENTE) if q[1] < -92 and q[0] < 137]       # the lawn reaches the axis of the roads beside the fence: no strip of foreign ground between them
d["boundary"] = r(EJE_N + EJE_W[1:] + BORDE_W + out(CERCA["sur"])[2:] + [q for q in out(CERCA["oriente"]) if q[0] > -134 and q[1] > 106] + SHORE + FRENTE[::-1] + CGAB[::-1]
                  + [q for q in out(CERCA["nororiente"]) if -595 < q[1] < -404] + [(-172, -640), (-161.6, -699.4), (-146.6, -692.6), (-135, -695.6), (-120, -701.6), (-104, -708.4), (-91.6, -716.6)] + BORDE_N)
d["tools"] = {"fence": {k: r(v) for k, v in FENCE.items()}, "railing": [r(q) for q in BARANDA],
              "kerb": {"parqueo": r(FF(*PARK, PARK[0])), "isla": r(FF(*ISLA_K)), "separador": r(FF(*MEDIANA, MEDIANA[0])),
                       "jardin": r(FF((203.6, -127.3), (205, -128.0), (210, -130.3), (215, -133.4), (220, -136.6), (225, -139.5), (230, -142.2), (233.5, -144.2), (236.7, -145.25), (238.6, -145.4), (240.4, -145.3), (242.6, -144.5), (244.0, -143.2), (245.3, -140.9), (247.5, -136.2), (252.2, -125.2))),
                       "anden oriente": r(FF(*ANDEN_E)), "anden via norte": r(FF((195, -204.1), (200, -202.6), (204, -201.8), (208.5, -201.1), (213.8, -200.3), (217.2, -200.5), (219.9, -201.7), (224, -205.3), (228.1, -208.5), (231.7, -211.9), (235.8, -215.3), (239, -217.8), (243.5, -221.7))), "via sur oriente": r(FF((229.2, -183.9), (233.5, -179.6), (238.2, -174.6), (242.6, -169.9), (246.7, -165.3), (249.7, -161.3), (252.6, -156.6), (255.4, -151.5), (258.8, -146.0), (260.2, -143.3), (262.7, -137.6), (265.7, -129.8), (266.1, -127.2), (267, -122.5), (268.0, -115), (268.6, -110),
                                              (269.9, -103.7), (270.6, -100), (271.9, -96), (273.2, -90.3), (274.4, -84.7), (275.75, -76.25), (277.4, -69.6), (278.7, -65), (279.9, -62.5), (284.5, -49.6))),
                       "via sur occidente": r(FF((256.0, -106.3), (257.3, -102.0), (258.3, -96.3), (259.8, -90.3), (260.3, -87.0), (263.0, -80.0), (264.1, -72.5), (265.5, -65.4), (264.7, -64.1), (263.7, -63.1), (262.4, -62.45), (260.6, -61.98))),
                       "jardin patio": r(FF((26.4, -125.6), (37.2, -123.2))), "jardin patio 2": r(FF((36.9, -122.6), (36.9, -138.0))),
                       "isla avenida": r(FF((190.6, -187.2), (194.6, -186), (202.8, -183.9), (202.65, -180.5), (195, -180.4), (190.6, -180.2))),
                       "plazoleta": r(FF((139.3, -199.4), (150, -196.4), (165.7, -192.4), (182.5, -188.5), (186.2, -188.2))), "via interna": r(FF(*JARDIN_K)), "isla muelle": r(FF((86.5, -71.9), *ISLA_M[:-1], (54.9, -62.5))), "isla muelle 2": r(FF((56.7, -62.5), (61.1, -62.5))), "isla muelle 3": r(FF((62.7, -62.5), (68.6, -62.5))),
                       "isla muelle 4": r(FF((71.6, -62.5), (86.5, -62.5))), "isla muelle 5": r(FF(*SALIDA_O[::-1], (90.8, -71.9))), "isla muelle 6": r(FF((90.8, -62.5), (95.6, -62.5))),
                       "isla muelle 7": r(FF((119.9, -62.5), *SALIDA_E, (119.9, -71.9))), "isla muelle 8": r(FF((145.7, -62.5), (122.3, -62.5))), "isla muelle 9": r(FF(*ISLA_E, (121.3, -71.9))), "isla muelle 10": r(FF((162.4, -62.5), (147.3, -62.5))), "muelle de carga": r(FF((56.4, -80.3), (43.0, -80.3), (41.9, -80.0), (41.2, -79.0), (42.0, -77.7), (43.4, -77.3), (147.4, -77.3))),
                       "via norte": r(FF((52, -178.8), (70, -178.7), (82.5, -178.6), (90, -179.4), (107.5, -180.3), (132.5, -180.8), (157.5, -180.5), (182.5, -179.5), (186.0, -179.1)))},
              "gates": [[r([a])[0], r([b])[0]] for a, b in PUERTAS], "axes": {**{k: r(q) for k, q in AXES.items()}, "norte": r(PERIM + PERIM_W[1:])},
              "median": r(FF(*MED_AXIS)), "tachas": r(FF(*TACHAS)), "isla": r(FF(*ISLA)), "muro": r(FF(*MURO)), "jardines": [r(FF(*q)) for q in JARDINES]}

# ------------------------------------------------------------------------------------------------------------- buildings
BL = []


def Bl(name, outline, height, module, origin=None, **k):
    o = r(outline)
    BL.append(dict(name=name, outline=o, height=height, module=f"buildings/{module}.py" if module and os.path.isfile(os.path.join(HERE, "buildings", module + ".py")) else "",
                   origin_ts=at(origin or (sum(q[0] for q in o) / len(o), sum(q[1] for q in o) / len(o))), **k))


uvbox = lambda u0, u1, v0, v1: FF((u0, v0), (u1, v0), (u1, v1), (u0, v1))
Bl("Terminal", FF((70.9, -123.15), (186.6, -123.15), (186.6, -112.6), (187.5, -112.6), (187.5, -93.98), (177.7, -104.1), (157.2, -84.3), (153.3, -80.5), (147.6, -80.5), (147.6, -76.6), (56.5, -76.6), (56.5, -110.2), (57.2, -110.2), (57.2, -112.2),
    (70.9, -112.2)), 15.0, "terminal", F(121, -98))
# the rooms that are seen from inside have an atlas of their own: check-in hall, departures hall, passage to the pier. The outline lies 5 cm inside the walls of the shell
Bl("Terminal_Interior", FF((98.15, -123.1), (186.55, -123.1), (186.55, -109.05), (147.5, -109.05), (147.5, -76.7), (63.2, -76.7), (63.2, -80.5), (88.65, -80.5), (88.65, -95.0), (98.15, -95.0)), 11.4, "terminal", F(121, -98), inside="Terminal")
Bl("Terminal_Cuadrado", FF((177.7, -104.1), (199.0, -82.1), (178.5, -62.3), (157.2, -84.3)), 11.0, "terminal_cuadrado", F(178.1, -83.2))
Bl("Terminal_Comercial", FF((186.6, -118.05), (191.4, -113.2), (223.9, -112.9), (237.3, -98.5), (225.0, -86.1), (225.0, -76.0), (214.1, -75.3), (214.1, -65.9), (207.9, -65.9), (206.5, -64.9), (192.4, -64.9), (187.1, -70.6), (199.0, -82.1), (187.5, -94.0), (187.5, -112.5), (186.6, -112.5)), 10.7, "terminal_comercial", F(210, -92))
Bl("Anden_Oriental", uvbox(186.6, 204.4, -126.9, -121.4), 5.9, "terminal_comercial", lawn=True)
Bl("Caseta_LATAM", FF((228.2, -78.25), (234.6, -78.35), (235.6, -74.65), (233.9, -71.85), (229.1, -73.55)), 3.1, "terminal_comercial")
Bl("Muelle", FF((21.9, -68.4), (57.5, -68.4), (57.5, -71.4), (64.0, -71.4), (64.0, -76.6), (151.4, -76.6), (155.3, -80.3), (157.0, -78.9), (159.9, -81.5), (161.3, -80.0), (148.6, -68.4), (152.6, -68.4), (152.6, -64.0), (21.9, -64.0)), 11.3, "muelle", F(87, -66))
Bl("Muelle_Oriental", uvbox(208.5, 253.1, -65.6, -62.1), 4.2, "muelle_oriental", F(230, -64), lawn=True)
Bl("Cubierta_Patio", uvbox(250.3, 253.7, -50.6, -22.2), 3.0, "muelle_oriental", lawn=True)
Bl("Porteria", uvbox(36.3, 56.6, -120.3, -110.3), 7.0, "porteria", lawn=True)
Bl("Torre", [(-293.4, -75.0), (-290.84, -75.0), (-290.84, -76.42), (-288.92, -78.34), (-284.08, -78.34), (-282.16, -76.42), (-282.16, -71.58), (-284.08, -69.66), (-289.25, -69.66), (-290.84, -71.58), (-290.84, -72.05), (-293.4, -72.05)], 36.0, "torre", (-286.5, -74.0))
Bl("Bomberos", [(-191.89, -327.72), (-164.9, -328.67), (-163.93, -300.88), (-163.87, -298.99), (-165.18, -298.94), (-164.86, -289.65), (-193.62, -288.64), (-193.72, -291.44), (-197.12, -291.32), (-197.45, -300.71), (-195.75, -300.77), (-195.95, -306.42), (-201.64, -306.22), (-201.97, -315.66), (-202.97, -315.63), (-203.14, -320.33), (-196.44, -320.56), (-196.63, -325.86), (-191.83, -326.02)], 13.3, "bomberos", (-178.0, -314.0))
Bl("Bomberos_Azul", [(-204.67, -302.76), (-197.58, -303.01), (-197.17, -291.37), (-204.27, -291.12)], 4.2, "bomberos", (-201.0, -297.0))
Bl("Bomberos_Caseta", box(-157.2, -149.0, -331.2, -324.8), 3.5, "bomberos", (-153.1, -328.0))
Bl("CGAB", [(-343.9, -408.16), (-329.94, -369.39), (-322.53, -368.49), (-318.18, -373.64), (-315.51, -376.54), (-302.76, -391.63), (-304.42, -395.48), (-307.6, -404.33), (-308.78, -408.35), (-328.22, -411.85), (-332.12, -412.39), (-338.77, -413.58)], 6.6, "cgab", (-321.3, -394.4))
Bl("CGAB_Norte", FF((-122.3, -319.2), (-112.8, -332.1), (-104.3, -326.2), (-113.7, -313.6)), 2.7, "norte")
Bl("Bloque_CGAB", FF((-124.3, -322.2), (-132.7, -328.4), (-127.5, -334.8), (-119.1, -328.6)), 3.3, "norte")
Bl("Porteria_CGAB", FF((-60.0, -286.3), (-62.7, -276.5), (-60.9, -276.0), (-61.2, -274.9), (-52.7, -272.6), (-52.8, -272.3), (-52.6, -272.2), (-52.5, -272.5), (-47.3, -271.1), (-46.7, -273.4), (-51.9, -274.8), (-50.5, -280.0), (-50.3, -281.5), (-53.9, -282.5), (-53.3, -284.7), (-59.6, -286.4)), 5.7, "norte", lawn=True)
Bl("Restaurantes_Oeste", [(246.0, 44.0), (241.0, 41.6), (252.0, 19.0), (258.0, -24.0), (276.0, -34.0), (306.0, -32.0), (334.0, -22.0), (334.0, 4.0), (322.0, 10.0), (308.0, 27.0), (290.0, 40.0), (273.0, 48.0)], 30.0, "occidente", (270.0, 10.0), lawn=True)
Bl("Finca_Oeste", [(142.0, 965.0), (176.0, 951.0), (188.0, 952.0), (190.0, 965.0), (168.0, 999.0), (151.0, 1012.0), (142.0, 1011.0)], 5.0, "occidente", (165.0, 982.0))
Bl("Hangares_Frente", box(-249.2, -216.2, -283.6, -153.5), 8.4, "hangares", (-232.7, -218.7))
Bl("Hangar_Tadema", [(-306.8, -262.4), (-288.3, -262.4), (-288.3, -245.0), (-317.2, -245.0), (-317.2, -249.8), (-306.8, -249.8)], 5.2, "hangares", (-300.0, -253.0))
Bl("Hangares_Traseros", [(-322.4, -244.6), (-289.0, -244.6), (-289.0, -172.7), (-290.7, -172.7), (-290.7, -169.3), (-322.4, -169.3)], 8.7, "hangares", (-306.0, -207.0))
Bl("Combustible", box(-312.2, -284.4, -289.4, -266.9), 10.5, "combustible", (-298.0, -276.0), lawn=False)
Bl("Techo_Parqueo_1", uvbox(88.0, 205.0, -152.9, -147.7), 4.1, "parqueadero", lawn=True)
Bl("Techo_Parqueo_2", uvbox(83.6, 206.8, -143.0, -137.8), 4.1, "parqueadero", lawn=True)
Bl("Bodega_1", uvbox(7.5, 23.0, -164.5, -155.7), 3.8, "servicios")
Bl("Bodega_2", uvbox(29.0, 37.9, -167.9, -155.2), 3.7, "servicios")
Bl("Caseta_Morada", uvbox(17.0, 23.3, -134.2, -128.2), 3.2, "servicios")
Bl("Subestacion", uvbox(-8.7, 4.6, -156.8, -127.3), 4.3, "servicios", lawn=True)
Bl("Casa_Lote", uvbox(-24.6, -12.2, -147.3, -136.0), 2.8, "servicios")
Bl("Caseta_Torre_1", FF((-16.4, -105.4), (-12.2, -107.7), (-9.4, -102.8), (-13.4, -100.3)), 4.5, "servicios")
Bl("Caseta_Torre_2", FF((-6.6, -88.9), (-1.8, -91.1), (-0.2, -88.8), (-4.5, -86.3)), 1.5, "servicios")
Bl("Caseta_Azul", uvbox(246.3, 251.9, -108.6, -105.5), 6.1, "oriente")
Bl("Contenedor", uvbox(249.1, 255.3, -104.5, -101.85), 7.3, "oriente")
Bl("Caseta_Planta", uvbox(241.7, 252.3, -98.7, -93.8), 3.3, "oriente")
Bl("Edificio_Oriental", uvbox(260.0, 268.8, -46.5, -36.2), 4.4, "oriente")
Bl("Casa_Oriental", FF((275.27, -21.6), (281.8, -25.5), (285.18, -19.83), (278.65, -15.94)), 3.6, "oriente")
Bl("Porton_A1", FF((260.7, -68.9), (260.95, -68.9), (260.95, -64.9), (260.6, -64.5), (260.6, -55.2), (263.6, -49.6), (270.9, -49.4), (270.9, -49.0), (263.3, -49.0), (260.25, -55.1), (260.25, -64.6), (260.7, -65.1)), 3.1, "oriente", F(262.5, -58.0), lawn=True)
Bl("Cubierta_Taxis", FF((211.55, -242.5), (226.05, -238.8), (224.75, -233.4), (210.65, -236.8)), 3.1, "norte", lawn=True)
Bl("Cubierta_Azul_Norte", FF((186.0, -214.4), (198.5, -211.3), (197.1, -206.3), (185.6, -209.2)), 3.2, "norte", lawn=True)
Bl("Meson", FF((16.5, -255.7), (22.4, -262.4), (39.2, -246.8), (33.4, -240.9)), 6.4, "norte")
Bl("Base_Militar", FF((-8.4, -216.4), (.35, -219.4), (6.1, -200.1), (16.65, -202.4), (19.4, -192.4), (9.0, -189.3), (9.25, -188.5), (.7, -185.8)), 3.3, "norte")
Bl("Casas_Antenas", FF((250.4, -217.4), (264.6, -217.4), (264.6, -159.4), (250.4, -159.4)), 6.2, "casas", F(255, -188), lawn=True)
Bl("Casetas_Norte", FF((54.2, -199.9), (60.9, -203.0), (63.9, -194.8), (55.7, -193.1)), 3.0, "norte")
Bl("Edificio_Carga", uvbox(237.1, 260.3, -78.3, -66.0), 3.6, "oriente")
for i, (u, back) in enumerate(((23.4, -64.1), (61.9, -64.1), (96.4, -64.1), (146.5, -64.1), (201.7, -65.0)), 1):                   # fixed part of the boarding bridges
    Bl(f"Puente_{i}", uvbox(u - 1.7, u + 1.5, back, -61.1), 7.0, "puentes", F(u, -62.6))
# the ground under each origin, from the same table as the mesh: objects stand on it in the simulator
scope = {"__name__": "terrain", "__file__": os.path.join(HERE, "terrain.py")}
if os.path.isfile(os.path.join(HERE, "terrain_grid.json")):
    exec(compile(open(scope["__file__"], encoding="utf-8").read(), scope["__file__"], "exec"), scope)
    for b in BL:
        b["z0"] = round(scope["ground_z"](*b["origin_ts"]), 2)
d["buildings"] = BL

# ------------------------------------------------------------------------------------------------------- clear zones and data
ZONE = [(-330, -1240), (120, -1262), (130, 1240), (-150, 1262), (-240, 960), (-330, 860), (-450, 480), (-560, 290), (-575, 60), (-560, -160), (-520, -330), (-480, -440), (-400, -480), (-330, -700)]
# the woods are planted again from the satellite (xplane.forests), so the ones of the simulator go in the whole area that the captures cover
WOODS = [(-715, -1262), (-160, -1495), (345, -1495), (470, -1240), (470, 150), (358, 165), (358, 500), (470, 520), (470, 1495), (-690, 1495), (-715, 1420)]
# hill of the restaurants, outside the airport: houses and roads of the simulator would stand between the tents; its bare earth is drawn there although it lies far from the lawn
CERRO = [(206, -56), (345, -62), (346, -26), (400, -8), (440, 20), (480, 58), (534, 80), (536, 126), (470, 124), (420, 74), (392, 50), (350, 48), (320, 62), (312, 184), (252, 184), (226, 118), (208, 66)]
d["clear"] = {"vegetation": [{"name": "bosques", "outline": r(WOODS)}], **{k_: [{"name": "aeropuerto", "outline": r(ZONE)}, {"name": "cerro de los restaurantes", "outline": r(CERRO)}] for k_ in ("objects", "roads")}}
d["ground"]["bare"] = [r(CERRO)]
# X-Plane 11 removes a whole road when one of its vertices lies inside a box: one vertex of every road that the traced ones replace
d["xplane"]["roads_xp11"] = [[-333, 442], [-297, -690], [-378, -195], [-393, -66], [103, -771], [78, -1220], [139, -377], [-530, -48], [113, -1201], [275, -24]]
d["xplane"]["base_tile"] = "research/terrain/+07-074.dsf"                              # terrain of the owner's X-Plane 11: the check looks for roads of it that stay on our ground
d["bake_sizes"] = {"CGAB": 2048, "Terminal_Interior": 4096, "Torre": 4096, "Techo_Parqueo_2": 2048, "Restaurantes_Oeste": 2048}         # CGAB: 250 m from the nearest apron; halls and tower are looked at from close by
with open(os.path.join(HERE, "research", "bosques.json"), encoding="utf-8") as f_:
    d["xplane"]["forests"] = [{"def": "forests/SKBG_" + {"wood": "Bosque", "scrub": "Matorral", "slope": "Ladera"}[w_["kind"]] + ".for", "density": 1, "outline": w_["outline"], "holes": w_["holes"]} for w_ in json.load(f_)["areas"]]
d["frequencies"] = [{"kind": "tower", "mhz": 118.3, "name": "Palonegro TWR"}, {"kind": "approach", "mhz": 119.0, "name": "Bucaramanga APP"}, {"kind": "atis", "mhz": 127.75, "name": "Palonegro ATIS"}]
d["terrain"] = {}
# what each building brings: rooms lit at night, ways that somebody walks, and posts that really stand on the asphalt
d["links"], d["sense_ok"], d["edges_ok"] = [], [], []
for f_ in sorted(os.listdir(os.path.join(HERE, "tools", "entregas"))):
    if f_.endswith(".json"):
        with open(os.path.join(HERE, "tools", "entregas", f_), encoding="utf-8") as h_:
            e_ = json.load(h_)
        d["links"] += e_.get("links", [])
        d["sense_ok"] += e_.get("sense_ok", [])
        d["edges_ok"] += e_.get("edges_ok", [])
        for b_ in BL:
            if b_["name"] in e_.get("rooms", {}):
                b_["rooms"] = e_["rooms"][b_["name"]]
