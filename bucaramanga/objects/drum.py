"""Orange road drum with white bands, 1 m (Street View of August 2023, access road)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("drum", PROTOTYPE + "drum")
    m.tube((0, 0, 0), (0, 0, .07), .33, "black", 18)
    z = .07
    for h, mat, r in ((.24, "water_orange", .27), (.15, "drum_white", .262), (.15, "water_orange", .255), (.15, "drum_white", .248), (.20, "water_orange", .24)):
        m.tube((0, 0, z), (0, 0, z + h), r, mat, 18, r - .008)
        z += h
    m.box(-.09, .09, -.03, .03, z - .01, z + .10, "water_orange", "water_orange")
    m.done(35)
