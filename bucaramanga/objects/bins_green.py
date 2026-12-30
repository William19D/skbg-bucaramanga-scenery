"""Row of green bins on the lawn beside the tower (video of 22 December 2026, second 280): five containers of .75 m."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("bins_green", PROTOTYPE + "bins_green")
    for i in range(5):
        x = (i - 2) * .80
        m.hexa([(x - .29, -.30, .10), (x + .29, -.30, .10), (x + .29, .30, .10), (x - .29, .30, .10)], [(x - .36, -.37, .98), (x + .36, -.37, .98), (x + .36, .37, .98), (x - .36, .37, .98)], "bin_green")
        m.hexa([(x - .38, -.39, .98), (x + .38, -.39, .98), (x + .38, .39, .98), (x - .38, .39, .98)], [(x - .34, -.34, 1.07), (x + .34, -.34, 1.07), (x + .34, .34, 1.09), (x - .34, .34, 1.09)], "bin_green")
        for s in (-.24, .24):
            m.tube((x + s - .03, .30, .12), (x + s + .03, .30, .12), .12, "black", 10)
    m.done(35)
