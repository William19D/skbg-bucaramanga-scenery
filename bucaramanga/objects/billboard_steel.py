"""Advertising board of the lawn between the lane of the terminal and the airport road: 12.85 x 4.55 m of sheet on seven black lattice posts, 2 m apart (Street View of August 2023, solved with the length seen
on the satellite of December 2026). +y is the side of the road: a green block at one end, a pale picture with a white band below. The picture and the logos are not copied; its headline can be read."""
from aptkit.mesh import PROTOTYPE, Mesh

W, LOW, TOP = 6.42, 1.85, 6.40


def build(ap):
    m = Mesh("billboard_steel", PROTOTYPE + "billboard_steel")
    m.box(-W, W, .0, .04, LOW, TOP, "sheet_back", "sheet_back")
    for i in range(1, 8):                                                                             # joints of the sheets, seen from behind
        x = -W + 2 * W * i / 8
        m.box(x - .012, x + .012, -.02, .0, LOW + .02, TOP - .02, "body_black")
    y, cut, band = .046, W - 3.45, LOW + 1.12                                                         # local x to the right of +y: from the road the green block is the left end
    face = lambda x0, x1, z0, z1, mat, e=0.0: m.face([(x1, y + e, z0), (x0, y + e, z0), (x0, y + e, z1), (x1, y + e, z1)], mat)
    face(cut, W, LOW, TOP, "sign_green")
    face(-W, cut, LOW, band, "board_white")
    face(-W, cut, band, band + .95, "box_grey")
    face(-W, cut, band + .95, TOP, "board_white")
    for i, line in enumerate(("Equidad es", "mejores aeropuertos", "para todos")):
        m.text(line, .30, (W - 1.66, y + .004, TOP - 1.18 - .40 * i), (0, 1, 0), "band_white", align="CENTER", bold=.010, resolution=2)
    for i, line in enumerate(("Obras: Modernización, Ampliación y", "Actividades de Mantenimiento Mayor", "Aeropuerto Internacional Palonegro de Lebrija", "y que sirve a Bucaramanga - Santander", "Fecha entrega de obras: Septiembre de 2019", "Inversión total: $70.582 millones de pesos")):
        m.text(line, .135, (W - 1.66, y + .004, LOW + 1.86 - .21 * i), (0, 1, 0), "band_white", align="CENTER", bold=.006, resolution=1)
    for z in (LOW - .05, TOP):
        m.box(-W, W, -.05, .055, z, z + .05, "body_black", "body_black")
    for i in range(7):
        x = -W + .32 + (2 * W - .64) * i / 6
        for y0 in (-.025, -.62):
            m.box(x - .035, x + .035, y0 - .035, y0 + .035, -1.1, TOP + .02 if y0 > -.3 else TOP - .55, "body_black", "body_black")
        n = 9
        for k in range(n):
            z0, z1 = .12 + (TOP - .75) * k / n, .12 + (TOP - .75) * (k + 1) / n
            m.box(x - .02, x + .02, -.60, -.04, z0, z0 + .035, "body_black", "body_black")
            m.tube((x, -.60 if k % 2 else -.04, z0 + .02), (x, -.04 if k % 2 else -.60, z1), .017, "body_black", 5, caps=False)
        m.tube((x, -.62, TOP - .57), (x, -.03, TOP), .025, "body_black", 5)
    m.done()
