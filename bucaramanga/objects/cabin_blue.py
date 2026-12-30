"""Blue cabin of the weather station, 2.6 x 2.6 x 2.3 m, video of 24 December 2026 (WlmFC5Kps80): white lower panel, open door, thin flat roof; its pale square roof is seen on the satellite. Front towards -y."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("cabin_blue", PROTOTYPE + "cabin_blue")
    m.box(-1.5, 1.5, -1.5, 1.5, -.5, .08, "concrete_light", "concrete_light")
    m.box(-1.3, 1.3, -1.3, 1.3, .08, 2.22, "cab_blue")
    m.box(-1.55, 1.55, -1.55, 1.55, 2.22, 2.31, "tin_white")
    m.box(-1.22, -.10, -1.335, -1.295, .18, 1.02, "tin_white")
    m.box(-1.22, -.10, -1.32, -1.295, 1.16, 1.86, "glass_dark")
    m.box(.18, 1.08, -1.32, -1.295, .10, 2.05, "void")
    m.box(1.08, 1.14, -2.12, -1.30, .10, 2.05, "cab_blue")
    m.done(35)
