"""Woods around Palonegro: closed dark green canopy on the satellite image of 2026 and on the video of 24 December 2026, bright green scrub at the shores of the lakes and on the
western hills. The trees are the own models of the airport (dark trees beside the tower, ficus, mango, open trees), seen from several sides."""
import sys

from aptkit import forest

OA, OB, FA, FB, MG, AA, AB, BU, BT = ("SKBG_" + n + ".obj" for n in ("Oscuro_A", "Oscuro_B", "Ficus_A", "Ficus_B", "Mango", "Abierto_A", "Abierto_B", "Arbusto", "Arbusto_Torre"))
CELLS = [
    [(OA, 0, 0, 1.00, .82), (OB, 60, 3.6, .66, .9), (BU, 0, -3.0, .8, 1)], [(OB, 20, 0, 1.05, .66), (AA, 40, -3.3, .78, .9), (FB, 0, 3.0, .6, 1)],
    [(FA, 0, -.6, 1.05, .78), (MG, 60, 3.4, .74, .85), (BT, 0, -3.8, .8, 1)], [(AB, 70, .4, 1.15, .9), (OA, 200, -2.9, .62, 1), (OB, 300, 3.1, .56, 1)],
    [(MG, 0, 0, 1.10, .72), (FB, 90, -3.2, .72, .95), (AA, 200, 3.2, .6, 1)], [(OA, 120, -2.6, .92, .8), (FB, 210, 2.6, .98, .8), (OB, 0, 0, .7, 1)],
    [(FA, 140, .8, 1.12, .64), (BU, 90, -2.6, .9, 1), (BT, 90, 2.9, .7, 1)], [(AA, 0, 0, 1.2, .74), (OB, 160, 2.9, .7, .9), (BU, 30, -2.9, 1, 1)],
    [(OB, 250, -.8, 1.0, .74), (FA, 60, 3.0, .7, .9), (AB, 0, -3.6, .7, .9)], [(OA, 300, 1.0, 1.08, .62), (MG, 200, -2.8, .7, 1), (FB, 30, 3.8, .55, 1)],
    [(FB, 0, 0, 1.12, .8), (OA, 60, -3.4, .7, .85), (BU, 200, 3.0, .9, 1)], [(AB, 200, -1.4, 1.1, .8), (AA, 90, 2.2, .95, .8), (BT, 40, .6, .9, 1.1)],
    [(BU, 0, -.8, 1, 1), (BT, 90, 1.4, .55, 1)], [(BU, 90, 0, 1, 1.1), (BU, 200, 1.6, .7, 1)], [(BT, 0, 0, 1, 1), (BU, 60, -1.9, .8, 1)], [(BT, 140, .5, .8, 1.2), (BU, 0, -1.4, .9, 1.1)]]
FORESTS = {
    # groups 9 to 14 m wide every 6 m: the X-Plane 11 of the owner draws a quarter to half of them, and with 8 m between them the wood looked like a park (captures 107 and 108 of 1.4.0)
    "SKBG_Bosque": dict(spacing=6.0, wander=3.0, trees=[(0, 9, 9, 14), (1, 9, 10, 15), (2, 9, 9, 13), (3, 7, 9, 13), (4, 9, 9, 13), (5, 9, 8, 12), (6, 8, 10, 15), (7, 7, 9, 13), (8, 9, 9, 13), (9, 9, 10, 15),
                                                       (10, 8, 8, 12), (11, 4, 8, 12), (12, 1, 3, 5), (14, 2, 3, 6)]),
    "SKBG_Matorral": dict(spacing=3.6, wander=1.8, trees=[(12, 26, 1.8, 3.6), (13, 26, 1.6, 3.4), (14, 22, 2.0, 4.2), (15, 18, 2.0, 4.0), (10, 4, 4, 7), (11, 4, 4, 7)]),
    # steep banks east of head 35: bushes 6 to 11 m wide that nearly touch, a small tree here and there
    "SKBG_Ladera": dict(spacing=5.5, wander=2.7, trees=[(12, 26, 2.4, 4.4), (13, 24, 2.2, 4.0), (14, 18, 2.8, 5.0), (15, 14, 2.8, 4.8), (10, 9, 5, 8), (11, 9, 5, 8)]),
}

if __name__ == "__main__":
    forest.run("SKBG_Arboleda", CELLS, FORESTS, sys.argv[sys.argv.index("--") + 1:])
