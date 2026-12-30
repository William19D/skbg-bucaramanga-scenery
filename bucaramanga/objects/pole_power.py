"""Concrete pole of the power line beside the road of the CGAB, 10.7 m, with one cross arm along x and three insulators (Street View of August 2023; height solved from the panorama)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("pole_power", PROTOTYPE + "pole_power")
    m.tube((0, 0, -.6), (0, 0, 10.7), .165, "concrete_old", 12, .095)
    m.box(-1.1, 1.1, -.17, -.08, 10.15, 10.25, "metal_grey")
    for x in (-1.0, .40, 1.0):
        m.tube((x, -.125, 10.24), (x, -.125, 10.50), .05, "dark_grey", 8, .03)
    for x in (-.55, .55):
        m.tube((x, -.09, 10.17), (0, -.12, 9.55), .014, "metal_grey", 6)
    m.done(35)
