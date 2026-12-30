"""Red pillar hydrant on a concrete base in front of the letters (Street View August 2023)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("hydrant", PROTOTYPE + "hydrant")
    m.box(-.28, .28, -.28, .28, -.25, .10, "concrete")
    m.tube((0, 0, .08), (0, 0, .30), .15, "concrete_dark", 14, .13)
    m.tube((0, 0, .08), (0, 0, .82), .10, "red", 14, .10)
    m.tube((0, 0, .80), (0, 0, .87), .14, "red", 14)
    m.tube((0, 0, .86), (0, 0, 1.04), .12, "red", 14, .03)
    m.tube((-.20, 0, .58), (.20, 0, .58), .055, "red", 10)
    m.tube((0, 0, .50), (0, .19, .50), .065, "red", 10)
    m.done(35)
