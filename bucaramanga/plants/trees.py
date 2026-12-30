"""Palms, trees and hedges inside the airport of Palonegro. Sizes from Street View of August 2023 (cameras solved in research/evidence.md), from the plan on the satellite and from the video
of 22 December 2026 for the dark trees beside the tower. The woods around the airport are X-Plane's own."""
import sys

from aptkit import plants
from aptkit.plants import crown, hedge, light, palm

P, A, H = "SKBG_Palma", "SKBG_Arboles", "SKBG_Setos"
FICUS, OSCURO, ABIERTO = [(0, 0), (1, 0)], [(0, 1), (1, 1)], [(0, 2), (1, 2), (1, 2)]
GRIS, NEGRO, CLARO = (1, 3), (2, 3), (3, 3)


def trunk(h, base, mid, top):
    """Royal palm: swollen foot, slight belly, thinner under the shaft."""
    return [(-.4, base * 1.12), (.05, base), (.5, base * .80), (h * .30, mid * .93), (h * .58, mid), (h * .85, (mid + top) / 2), (h, top)]


JOBS = {
    "Palma_Joven": lambda: palm("SKBG_Palma_Joven", "Young royal palm at the west end of the terminal, Street View August 2023", P, trunk(2.2, .26, .19, .13), (1.05, .125, .070), 12, 2.75, 3, up=74, down=-8, curve=(52, 86)),
    "Palma_Baja": lambda: palm("SKBG_Palma_Baja", "Low palm behind the brick wall of gate A1, Street View August 2023", P, trunk(1.35, .13, .11, .09), (.45, .075, .045), 14, 1.7, 23, up=80, down=2, curve=(48., 80.)),
    "Palma_Media_A": lambda: palm("SKBG_Palma_Media_A", "Royal palm of the access road, Street View August 2023", P, trunk(4.7, .29, .20, .145), (1.30, .140, .075), 16, 3.15, 5),
    "Palma_Media_B": lambda: palm("SKBG_Palma_Media_B", "Royal palm of the access road, Street View August 2023", P, trunk(5.3, .30, .205, .150), (1.35, .145, .075), 15, 3.05, 8, lean=.12),
    "Palma_Alta_A": lambda: palm("SKBG_Palma_Alta_A", "Tall royal palm of the south road, Street View August 2023", P, trunk(8.3, .34, .235, .165), (1.55, .160, .085), 17, 3.6, 13),
    "Palma_Alta_B": lambda: palm("SKBG_Palma_Alta_B", "Tall royal palm of the south road, Street View August 2023", P, trunk(9.4, .35, .240, .165), (1.60, .160, .085), 16, 3.7, 17, lean=.18),
    # dense dark green ficus with several trunks (roundabout, car park), 7 to 8 m high and 9 to 10 m wide
    "Ficus_A": lambda: crown("SKBG_Ficus_A", "Ficus with several trunks, Street View August 2023", A, FICUS, (2, 0), (1, 0), (3, 0),
                             [((0, 0, 4.7), (3.3, 3.2, 3.0)), ((1.0, -.6, 5.6), (2.3, 2.3, 2.2)), ((-1.1, .9, 5.3), (2.4, 2.4, 2.4))],
                             [([(.2, .1, -.4), (.35, .15, .8), (.8, .1, 2.2), (1.6, -.4, 4.2)], (.30, .23, .18, .10)), ([(-.3, .1, -.4), (-.4, .25, .9), (-1.0, .7, 2.4), (-1.7, 1.2, 4.2)], (.28, .21, .17, .10)),
                              ([(.0, -.35, -.4), (.05, -.45, .9), (.1, -1.2, 2.3), (.2, -2.2, 4.0)], (.24, .18, .15, .09)), ([(.05, .3, -.4), (.1, .5, .9), (.3, 1.4, 2.4), (.5, 2.4, 4.0)], (.22, .17, .14, .08))], GRIS, 101, zmin=1.75),
    "Ficus_B": lambda: crown("SKBG_Ficus_B", "Smaller ficus, Street View August 2023", A, FICUS, (2, 0), (1, 0), (3, 0),
                             [((0, 0, 4.1), (3.4, 3.3, 2.7)), ((.7, .6, 4.9), (2.4, 2.5, 1.9))],
                             [([(.1, 0, -.4), (.2, .05, .8), (.6, .2, 2.0), (1.0, .4, 3.6)], (.24, .18, .14, .08)), ([(-.15, .1, -.4), (-.25, .1, .8), (-.8, -.1, 2.1), (-1.2, -.3, 3.6)], (.21, .16, .13, .08))], GRIS, 103, zmin=1.6),
    "Mango": lambda: crown("SKBG_Mango", "Mango tree behind the wall of gate A1, Street View August 2023; its crown lies over the corner of a roof, on the side of +x", A, FICUS, (2, 0), (1, 0), (3, 0),
                           [((0, 0, 4.25), (2.15, 2.2, 1.55)), ((.3, .4, 4.75), (1.6, 1.6, 1.15))],
                           [([(0, 0, -.4), (.02, .03, .8), (.0, .1, 1.9), (-.1, .25, 3.9)], (.21, .16, .13, .08)), ([(.0, .05, 1.3), (-.55, .45, 2.4), (-1.0, .9, 3.9)], (.12, .10, .06))], GRIS, 105, small=(.65, 1.05), step=.62, card=(.75, 1.02), zmin=2.0, core=.60,
                           keep=lambda p: not (p[0] > .1 and p[1] < 2.1 and p[2] < 4.25)),
    # dark band of trees between the hangars and the tower, 8 to 10 m high (video of 22 December 2026, seconds 266 to 281)
    "Oscuro_A": lambda: crown("SKBG_Oscuro_A", "Dark tree beside the tower, video of 22 December 2026", A, OSCURO, (2, 1), (1, 1), (3, 1),
                              [((0, 0, 5.4), (4.5, 4.4, 4.0)), ((1.0, -.8, 7.4), (3.2, 3.1, 2.5)), ((-1.3, 1.1, 6.6), (3.3, 3.3, 2.8))],
                              [([(0, 0, -.4), (0, 0, .9), (.1, .05, 2.4), (.2, 0, 6.0)], (.36, .28, .23, .13)), ([(.05, .05, 1.6), (-.9, .8, 3.2), (-1.5, 1.2, 5.6)], (.19, .15, .08))], NEGRO, 111, zmin=1.5),
    "Oscuro_B": lambda: crown("SKBG_Oscuro_B", "Dark tree beside the tower, video of 22 December 2026", A, OSCURO, (2, 1), (1, 1), (3, 1),
                              [((0, 0, 4.6), (3.6, 3.7, 3.4)), ((-.6, .9, 6.0), (2.7, 2.6, 2.2))],
                              [([(0, 0, -.4), (0, 0, .8), (-.05, .1, 2.2), (-.1, .2, 5.0)], (.29, .22, .18, .11)), ([(0, .05, 1.4), (.8, -.6, 2.9), (1.2, -1.0, 4.6)], (.16, .13, .07))], NEGRO, 113, zmin=1.4),
    # open crowns with fine leaves: verge, rock cut, car park
    "Abierto_A": lambda: crown("SKBG_Abierto_A", "Open tree with fine leaves, Street View August 2023", A, ABIERTO, (2, 2), (3, 2), (0, 3),
                               [((0, 0, 5.5), (3.1, 3.0, 2.2)), ((1.5, .6, 6.7), (2.3, 2.2, 1.5)), ((-1.4, -.8, 6.2), (2.2, 2.3, 1.5))],
                               [([(0, 0, -.4), (.05, 0, 1.2), (.1, .1, 2.8), (.3, .2, 5.6)], (.24, .18, .15, .09)), ([(.08, .05, 2.2), (.9, .5, 4.0), (1.6, .7, 6.0)], (.12, .10, .05)), ([(.08, .05, 2.5), (-.8, -.5, 4.2), (-1.5, -.8, 5.8)], (.11, .09, .05))],
                               CLARO, 121, zmin=3.0, core=.50, pockets=.10, step=1.05),
    "Abierto_B": lambda: light("SKBG_Abierto_B", "Small open tree, Street View August 2023", 4.4, 4.2, 4, [(3, 2), (1, 2), (0, 2)], (.80, 1.15), 130, CLARO, 123, .32, .065, sheet=A),
    "Arbusto": lambda: light("SKBG_Arbusto", "Round shrub of the car park, Street View August 2023", 1.5, 2.0, 8, [(0, 0), (1, 0)], (.55, .80), 120, GRIS, 125, .20, .022, sheet=A),
    "Arbusto_Torre": lambda: light("SKBG_Arbusto_Torre", "Dark shrub beside the entrance of the tower, video of 22 December 2026", 2.05, 1.75, 10, [(0, 1), (1, 1)], (.50, .75), 190, GRIS, 129, .12, .022, sheet=A),
    "Conifera": lambda: crown("SKBG_Conifera", "Clipped conifer of the garden in front of the eastern wing, Street View August 2023", A, FICUS, (2, 0), (1, 0), (3, 0),
                              [((0, 0, .62), (.86, .86, .60)), ((0, 0, 1.12), (.70, .70, .62)), ((0, 0, 1.62), (.50, .50, .58)), ((0, 0, 2.10), (.30, .30, .48))],
                              [([(0, 0, -.3), (0, 0, .4), (0, 0, 1.6)], (.07, .06, .03))], GRIS, 127, small=(.26, .38), step=.21, card=(.34, .46), zmin=.10, core=.66),
    "Seto_Amarillo_A": lambda: hedge("SKBG_Seto_Amarillo_A", "Two metres of the yellow-green hedge, Street View August 2023", 2.06, .95, .78, 0, 131, .5, .055, .16, sheet=H),
    "Seto_Amarillo_B": lambda: hedge("SKBG_Seto_Amarillo_B", "Two metres of the yellow-green hedge, Street View August 2023", 2.06, 1.00, .72, 0, 133, .5, .060, .20, sheet=H),
    "Seto_Verde": lambda: hedge("SKBG_Seto_Verde", "Two metres of the darker hedge of the car park, Street View August 2023", 2.06, .90, .80, 1, 135, .5, .045, .10, sheet=H),
}
plants.run(JOBS, sys.argv[sys.argv.index("--") + 1:])
