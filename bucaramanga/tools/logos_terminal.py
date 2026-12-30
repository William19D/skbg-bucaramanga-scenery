"""Marks of the terminal -> buildings/logos.json. Run once: python3 bucaramanga/tools/logos_terminal.py [PREVIEW.svg]

copa, wingo          official vectors (research/logos, read on Wikipedia and Wikimedia Commons on 2026-12-25; trademarks of their owners)
aerocivil, aero_a    the disc with the A and the star, and the letter alone, from the vector used in El Edén (skar/logos.json)
ani, st, cannon      the other black marks of the steel plate under the name of the airport: no vector was found, drawn here by hand as outlines after Street View of August 2023"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logos_hangares import FILE, HERE, arc, disc, stroke, svg, unit  # noqa: E402


def box(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ani():
    a = [[(.10, .27), (.25, 1), (.41, 1), (.56, .27)], [(.25, .39), (.33, .80), (.41, .39)]]
    return [["ink_black", a], ["ink_black", [[(0, 0), (.07, .15), (.59, .15), (.66, 0)]]],
            ["ink_black", [[(.71, 0), (.71, 1), (.86, 1), (1.02, .43), (1.02, 1), (1.15, 1), (1.15, 0), (1.01, 0), (.84, .60), (.84, 0)]]],
            ["ink_black", [box(1.24, 1.38, 0, .77), box(1.24, 1.38, .86, 1)]]]


def st():
    s = arc(-.20, .115, .125, .115, 20, 250, 9) + arc(-.20, -.115, .125, .115, 70, -160, 9)
    t = [(.02, .20), (.10, .235), (.40, .235), (.35, .12), (.265, .12), (.19, -.23), (.075, -.23), (.145, .12), (.045, .12)]
    return [["ink_grey", [disc(.5, n=36)]], ["ink_black", [disc(.468, n=36)]], ["ink_white", [stroke(s, .105)]], ["ink_white", [t]],
            ["ink_white", [box(-.005, .025, y, y + .045) for y in (-.23, -.14, -.05)]]]


def cannon():
    return [["ink_black", [[(-.50, .02), (-.44, .08), (-.36, .05), (.34, .19), (.38, .24), (.50, .20), (.47, .02), (.36, .00), (.32, .04), (-.34, -.06), (-.40, -.10), (-.49, -.06)]]],
            ["ink_black", [disc(.15, .14, -.06, 18)]], ["ink_black", [stroke([(.04, .02), (-.30, -.24)], .035)]]]


if __name__ == "__main__":
    with open(FILE, encoding="utf-8") as f:
        data = json.load(f)
    data["copa"] = unit(svg("Copa_airlines_logo.svg", {"#0060a9": "logo_copa_globe", "#0060aa": "logo_copa"}))
    data["wingo"] = unit(svg("Wingo_logo_2016.svg", {"#62358b": "ink_white"}))
    with open(os.path.join(HERE, "..", "skar", "logos.json"), encoding="utf-8") as f:
        round_, letter = (o for _, o in json.load(f)["aerocivil"]["capas"])
    data["aerocivil"], data["aero_a"] = unit([["ink_black", round_], ["ink_white", letter]]), unit([["ink_black", letter]])
    for name, make in (("ani", ani), ("st", st), ("cannon", cannon)):
        data[name] = unit(make())
    with open(FILE + ".new", "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
    os.replace(FILE + ".new", FILE)
    if len(sys.argv) > 1:                                                          # sheet to look at
        ink = {"logo_copa_globe": "#2f74b5", "logo_copa": "#123f78", "ink_white": "#fff", "ink_black": "#121214", "ink_grey": "#606266"}
        body = []
        for i, k in enumerate(("copa", "wingo", "aerocivil", "ani", "aero_a", "st", "cannon")):
            x, y = 220 + 420 * (i % 3), 150 + 280 * (i // 3)
            for m, o in data[k]:
                body.append(f'<path fill="{ink[m]}" fill-rule="evenodd" d="' + " ".join("M" + " L".join(f"{x + 240 * a:.2f},{y - 240 * b:.2f}" for a, b in q) + "Z" for q in o) + '"/>')
        with open(sys.argv[1], "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="860"><rect width="1280" height="860" fill="#a4aab2"/>{"".join(body)}</svg>')
    print({k: [len(v), sum(len(q) for _, o in v for q in o)] for k, v in data.items()})
