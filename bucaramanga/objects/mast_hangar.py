"""Light mast of the hangars, 10.5 m, seven red and white bands and two flat lamps (video of 22 December 2026, seconds 269 and 280)."""
from aptkit.mesh import PROTOTYPE, Mesh

TOP, N = 10.5, 7


def build(ap):
    m = Mesh("mast_hangar", PROTOTYPE + "mast_hangar")
    m.box(-.35, .35, -.35, .35, -.6, .12, "concrete")
    r, h = (lambda z: .11 - .045 * z / TOP), TOP / N
    for i in range(N):
        m.tube((0, 0, h * i), (0, 0, h * (i + 1)), r(h * i), "mast_red" if i % 2 == 0 else "band_white", 12, r(h * (i + 1)))
    m.box(-.62, .62, -.035, .035, TOP - .02, TOP + .05, "metal_dark")
    for x in (-.45, .45):
        lo, hi = [(x - .22, .02, TOP + .02), (x + .22, .02, TOP + .02), (x + .22, .46, TOP + .20), (x - .22, .46, TOP + .20)], [(x - .22, -.04, TOP + .14), (x + .22, -.04, TOP + .14), (x + .22, .40, TOP + .32), (x - .22, .40, TOP + .32)]
        m.hexa(lo, hi, "band_white")
        m.face([(x - .18, .06, TOP + .030), (x - .18, .42, TOP + .177), (x + .18, .42, TOP + .177), (x + .18, .06, TOP + .030)], "lamp_flood")
    m.done(35)
