"""Leaf sheets of SKBG (Palonegro). Colours measured on Street View of August 2023 (access road, west end of the terminal, roundabout, south road): the sunlit fifth of each plant.
The dark trees beside the tower are seen only at dusk (video of 22 December 2026): a shade under the ficus."""
import sys

from aptkit import leaf_sheets as ls
from aptkit.leaf_sheets import Sheet, cell, dim, finish, frond, render, spray


def palma():
    """Royal palm: two halves of a leaf in rows 0 and 1, bark with rings and the green shaft in row 2, a drier leaf in row 3."""
    HOJA, SECA = [(98, 115, 78), (86, 104, 68), (110, 125, 85), (118, 129, 90)], [(126, 128, 84), (138, 132, 88), (112, 120, 76)]
    s = Sheet()
    frond(s, 0, HOJA)
    frond(s, 1, HOJA, leaflets=100, angle=(78, 24), droop=.24, gaps=.07, jitter=7.)
    frond(s, 3, SECA, leaflets=84, angle=(72, 24), droop=.30, gaps=.14, jitter=9.)
    finish(render(s, "SKBG_Palma"), "SKBG_Palma", set(), {(0, 2): ((172, 168, 157), .5, 11, .30, 6, .55), (1, 2): ((116, 140, 74), .25, 12, .12, 0, .45), (2, 2): ((156, 150, 136), .6, 13, .35, 6, .7), (3, 2): ((136, 128, 112), 1., 14)},
           strips=(0, 1, 3))


def arboles():
    """Ficus with several trunks, dark trees beside the tower, open trees with fine leaves."""
    FICUS, OSCURO, ABIERTO = [(92, 110, 58), (78, 96, 48), (108, 122, 68)], [(74, 90, 50), (62, 78, 43), (86, 102, 58)], [(124, 138, 84), (108, 122, 72), (142, 152, 96)]
    s = Sheet()
    for i in range(2):
        spray(s, cell(i, 0), 74, .61, FICUS, (.075, .11), .048, 11, gap=.105)
    spray(s, cell(2, 0), 74, .61, dim(FICUS, .52), (.075, .11), .048, 11, gap=.105)
    spray(s, cell(3, 0), 120, .74, dim(FICUS, .56), (.075, .11), .052, 11, gap=.085, dome=.05)
    for i in range(2):
        spray(s, cell(i, 1), 54, .60, OSCURO, (.12, .18), .060, 9, gap=.12, hang=.3)
    spray(s, cell(2, 1), 54, .60, dim(OSCURO, .54), (.12, .18), .060, 9, gap=.12, hang=.3)
    spray(s, cell(3, 1), 95, .74, dim(OSCURO, .58), (.12, .18), .064, 9, gap=.095, dome=.05)
    for i in range(2):
        spray(s, cell(i, 2), 48, .60, ABIERTO, (.050, .075), .026, 18, gap=.13, hang=.1, reach=.36, thick=.004)
    spray(s, cell(2, 2), 48, .60, dim(ABIERTO, .56), (.050, .075), .026, 18, gap=.13, hang=.1, reach=.36, thick=.004)
    spray(s, cell(3, 2), 20, .57, ABIERTO, (.055, .085), .032, 9, gap=.19, hang=.2, wood=(140, 130, 110), reach=.38, thick=.006)
    spray(s, cell(0, 3), 95, .74, dim(ABIERTO, .55), (.060, .085), .034, 13, gap=.095, dome=.05)
    finish(render(s, "SKBG_Arboles"), "SKBG_Arboles", {(3, 0), (3, 1), (0, 3)}, {(1, 3): ((138, 130, 116), 1., 21), (2, 3): ((92, 84, 72), 1., 22), (3, 3): ((158, 150, 134), 1.2, 23)})


def setos():
    """Clipped hedges: yellow-green with pale shoots (west end of the terminal, access road), and the darker one of the car park. The figures are twice the real ones: the cell is 0.75 m."""
    AMARILLO, VERDE = [(132, 141, 68), (116, 127, 57), (150, 157, 84), (170, 172, 98)], [(104, 119, 64), (90, 105, 55), (120, 133, 74)]
    s = Sheet()
    for j, (c, long) in enumerate(((AMARILLO, 1.), (VERDE, .9))):
        for i in range(2):
            spray(s, cell(i, j), 60, .62, c, (.10 * long, .15 * long), .058, 11, gap=.12, hang=.0)
        spray(s, cell(2, j), 24, .60, c, (.10 * long, .16 * long), .056, 10, gap=.17, hang=-.1, reach=.42)
        spray(s, cell(3, j), 100, .74, dim(c, .60), (.10, .15), .058, 11, gap=.09, dome=.05)
    finish(render(s, "SKBG_Setos", 2), "SKBG_Setos", {(3, 0), (3, 1)}, {})


ls.run({"Palma": palma, "Arboles": arboles, "Setos": setos}, sys.argv[sys.argv.index("--") + 1:])
