"""2.4 m of the grey-blue sheet wall round the yard of the antennas, 2.4 m high, with a coil of razor wire (Street View of March 2023). Along +y; the road is on +x."""
import math

from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("wall_sheet", PROTOTYPE + "wall_sheet")
    n = 12
    for i in range(n):                                                                                # ribs of the sheet
        a, b = 2.4 * i / n, 2.4 * (i + 1) / n
        x0, x1 = (.0, .035) if i % 2 else (.035, .0)
        m.face([(x0, a, .02), (x1, b, .02), (x1, b, 2.4), (x0, a, 2.4)], "sheet_wall")
        m.face([(x0 - .012, a, .02), (x0 - .012, a, 2.4), (x1 - .012, b, 2.4), (x1 - .012, b, .02)], "sheet_wall")
    m.box(-.09, -.02, -.035, .035, -.5, 2.85, "metal_grey", "metal_grey")
    m.box(-.05, -.02, 0, 2.4, 2.32, 2.40, "metal_grey")
    p = [(-.03 + .20 * math.cos(t), 2.4 * t / (2 * math.pi * 7), 2.62 + .20 * math.sin(t)) for t in [2 * math.pi * k / 9 for k in range(64)]]
    m.pipe(p, .008, "rail_galv", 3)
    m.done()
