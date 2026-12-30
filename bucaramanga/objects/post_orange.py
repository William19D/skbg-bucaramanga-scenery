"""Lamp of the car park: thin square orange post, 7.9 m, with a dark flat luminaire towards +y (Street View of August 2023, west end of the car park)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("post_orange", PROTOTYPE + "post_orange")
    m.hexa([(x, y, -.5) for x, y in ((-.075, -.075), (.075, -.075), (.075, .075), (-.075, .075))], [(x, y, 7.9) for x, y in ((-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05))], "pole_orange")
    m.box(-.17, .17, -.17, .17, -.3, .04, "concrete")
    m.box(-.035, .035, .04, .16, 7.80, 7.87, "ink_black")
    m.hexa([(-.09, .12, 7.80), (.09, .12, 7.80), (.13, .66, 7.83), (-.13, .66, 7.83)], [(-.08, .12, 7.90), (.08, .12, 7.90), (.11, .66, 7.90), (-.11, .66, 7.90)], "ink_black")
    m.face([(-.10, .22, 7.793), (-.115, .62, 7.815), (.115, .62, 7.815), (.10, .22, 7.793)], "lamp_white")
    m.done()
