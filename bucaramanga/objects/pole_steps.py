"""Galvanised steel pole with climbing steps, 13.5 m (Street View of March 2023: behind the wall of the yard of the antennas; height within a metre)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m, H = Mesh("pole_steps", PROTOTYPE + "pole_steps"), 13.5
    m.box(-.35, .35, -.35, .35, -.8, .12, "concrete_old", "concrete_old")
    m.tube((0, 0, .1), (0, 0, H), .16, "rail_galv", 14, .09)
    for i in range(26):
        z, s = 2.6 + .40 * i, 1 if i % 2 else -1
        m.box(min(0, s * .32), max(0, s * .32), -.012, .012, z, z + .024, "rail_galv")
    m.tube((0, 0, H), (0, 0, H + 1.2), .02, "metal_grey", 6)
    m.done(35)
