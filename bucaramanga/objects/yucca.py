"""Yucca of the lawn beside gate A1 (Street View of August 2023): bare trunk that leans a little and one ball of stiff pointed leaves, 4.4 m in all."""
import math
import random

from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m, r = Mesh("yucca", PROTOTYPE + "yucca"), random.Random(7)
    path = [((0, 0, -.35), .15), ((.02, .0, .5), .12), ((.07, .02, 1.5), .10), ((.14, .03, 2.55), .09), ((.17, .03, 2.95), .08)]
    for (a, ra), (b, rb) in zip(path, path[1:]):
        m.tube(a, b, (ra + rb) / 2, "yucca_trunk", 8)
    for i in range(150):
        k = (i + .5) / 150
        tilt = math.radians(8 + 112 * k ** .8 + r.uniform(-7, 7))                                    # from upright to hanging; the lowest tips end 1.9 m over the ground
        az = i * 2.39996 + r.uniform(-.2, .2)
        z0 = 2.98 - .70 * k
        long = r.uniform(.95, 1.25) * (1 - .22 * k)
        c, s = math.cos(az), math.sin(az)
        def at(d, side, drop):
            out, up = d * math.sin(tilt), d * math.cos(tilt) - drop
            return (.16 + .05 * c + out * c - side * s, .03 + .05 * s + out * s + side * c, z0 + up)
        w, bend = r.uniform(.024, .032), .10 * long
        mat = "yucca_leaf" if k < .72 else "yucca_leaf_low"
        m.double([at(0, -w * .7, 0), at(0, w * .7, 0), at(long * .45, w, bend * .2), at(long * .45, -w, bend * .2)], mat)
        m.double([at(long * .45, -w, bend * .2), at(long * .45, w, bend * .2), at(long, 0, bend)], mat)
    m.done()
