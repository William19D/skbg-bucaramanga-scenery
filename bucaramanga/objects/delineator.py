"""Yellow road post beside the gate, .95 m (Street View of August 2023)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("delineator", PROTOTYPE + "delineator")
    m.tube((0, 0, 0), (0, 0, .05), .13, "black", 12)
    m.tube((0, 0, .05), (0, 0, .95), .045, "delineator", 10, .040)
    m.tube((0, 0, .68), (0, 0, .78), .047, "band_white", 10)
    m.done(35)
