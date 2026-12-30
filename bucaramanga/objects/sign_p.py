"""Tall blue board with a white P over a white panel, on a blue post, at the way into the car park (Street View of March 2023). The symbol of the lower panel cannot be read: it is left out."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("sign_p", PROTOTYPE + "sign_p")
    m.tube((0, -.045, -.5), (0, -.045, 3.05), .035, "sign_blue", 8)
    m.box(-.34, .34, -.008, .010, 1.95, 3.05, "sign_blue", "sign_blue")
    m.box(-.26, .26, .010, .014, 2.38, 2.96, "band_white", "band_white")
    m.text("P", .62, (0, .018, 2.67), (0, 1, 0), "sign_blue", bold=.012)
    m.done()
