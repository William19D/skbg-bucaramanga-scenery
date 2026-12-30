"""White square board .9 m on a white post beside the access road (Street View of August 2023). Only its back is seen in the pictures: the front is left plain."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("sign_back", PROTOTYPE + "sign_back")
    m.tube((0, -.035, -.5), (0, -.035, 2.95), .030, "band_white", 8)
    m.box(-.45, .45, -.006, .008, 2.05, 2.95, "band_white", "band_white")
    for z in (2.27, 2.68):
        m.box(-.40, .40, -.03, -.006, z, z + .045, "metal_grey", "metal_grey")
    m.done()
