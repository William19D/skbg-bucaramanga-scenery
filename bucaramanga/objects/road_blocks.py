"""Row of four yellow road blocks, one every .85 m along +y, between the two northbound lanes of the access road (Street View of August 2023)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("road_blocks", PROTOTYPE + "road_blocks")
    for i in range(4):
        y = .425 + .85 * i
        m.hexa([(-.075, y - .20, -.05), (.075, y - .20, -.05), (.075, y + .20, -.05), (-.075, y + .20, -.05)], [(-.045, y - .17, .055), (.045, y - .17, .055), (.045, y + .17, .055), (-.045, y + .17, .055)], "delineator")
        for s in (-1, 1):
            m.box(min(s * .062, s * .072), max(s * .062, s * .072), y - .10, y + .10, .005, .035, "band_white")
    m.done()
