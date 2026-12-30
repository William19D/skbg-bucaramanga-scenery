"""Tilted solar panel of the weather station, 2.4 x 1.4 m, video of 24 December 2026 (WlmFC5Kps80). It looks at the runway (-y)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("solar_panel", PROTOTYPE + "solar_panel")
    m.hexa([(-1.2, -.62, .42), (1.2, -.62, .42), (1.2, .62, 1.02), (-1.2, .62, 1.02)], [(-1.2, -.65, .47), (1.2, -.65, .47), (1.2, .59, 1.07), (-1.2, .59, 1.07)], "aluminium", "panel_pv")
    for x in (-1.0, 1.0):
        m.tube((x, -.52, -.3), (x, -.52, .46), .03, "pole_grey", 6)
        m.tube((x, .50, -.3), (x, .50, .98), .03, "pole_grey", 6)
    for x in (-.4, .4):
        m.box(x - .008, x + .008, -.655, -.645, .47, .48, "aluminium")
    m.done(35)
