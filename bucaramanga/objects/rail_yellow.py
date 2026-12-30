"""Yellow tube railing at the culverts of the sidewalk beside the road of the CGAB: three posts, two rails, 1 m high (Street View of August 2023). First post at the origin, 4.8 m towards +y."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("rail_yellow", PROTOTYPE + "rail_yellow")
    for y in (.03, 2.4, 4.77):
        m.tube((0, y, -.45), (0, y, 1.0), .028, "hg_yellow", 7)
    for z in (.50, 1.0):
        m.tube((0, 0, z), (0, 4.8, z), .025, "hg_yellow", 7)
    m.done(35)
