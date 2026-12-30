"""Blue water tank on a block base under a small roof with blue posts, yard of the antennas (Street View of March 2023)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("tank_yard", PROTOTYPE + "tank_yard")
    m.box(-.62, .62, -.62, .62, -.5, 1.0, "concrete_old", "concrete_old")
    m.tube((0, 0, 1.0), (0, 0, 2.05), .53, "shed_blue", 24, .50)
    m.tube((0, 0, 2.05), (0, 0, 2.18), .50, "shed_blue", 24, .24)
    m.tube((0, 0, 2.18), (0, 0, 2.24), .18, "ink_black", 16)
    for x in (-.74, .74):
        for y in (-.74, .74):
            m.box(x - .12, x + .12, y - .12, y + .12, -.4, .12, "concrete", "concrete")
            m.box(x - .035, x + .035, y - .035, y + .035, .12, 2.62 + .06 * (y < 0), "shed_blue", "shed_blue")
    m.hexa([(-1.05, -1.05, 2.68), (1.05, -1.05, 2.68), (1.05, 1.05, 2.58), (-1.05, 1.05, 2.58)], [(-1.05, -1.05, 2.72), (1.05, -1.05, 2.72), (1.05, 1.05, 2.62), (-1.05, 1.05, 2.62)], "sheet_back")
    m.done(35)
