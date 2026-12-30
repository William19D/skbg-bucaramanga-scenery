"""Two metres of the raised concrete median of the access road, 1.1 m wide between its kerbs, along +y (Street View of August 2023)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("median", PROTOTYPE + "median")
    m.hexa([(-.55, -.02, -.3), (.55, -.02, -.3), (.55, 2.02, -.3), (-.55, 2.02, -.3)], [(-.52, -.02, .17), (.52, -.02, .17), (.52, 2.02, .17), (-.52, 2.02, .17)], "kerb_pale")
    m.flat([(-.37, .0), (.37, .0), (.37, 1.99), (-.37, 1.99)], .178, "concrete_old")
    m.done()
