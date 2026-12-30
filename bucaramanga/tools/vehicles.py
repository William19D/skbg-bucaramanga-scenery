"""Own ramp vehicles of El Eden (SKAR) for SKBG -> objects/xplane/SKBG_*.  Run once:  python3 bucaramanga/tools/vehicles.py SKAR_OBJECTS
December 2026 (V1, V2 in research/evidence.md): the equipment on the apron is blue. Talma bought SAI, the handler of this airport, so its blue models of SKAR are used.
Fire truck: the ministry of transport announced one of five NAFFCO 6x6 for Bucaramanga (10 March 2020); it is the sister of the Falcon of SKAR. Its number,
573, is read on the photo of the fire station that Aerocivil published on 5 October 2026 (research/notes_torre.md): the last digit of the texture changes from 4 to 3."""
import os
import shutil
import subprocess
import sys

SKAR = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "objects", "xplane")
NAMES = {"Carro_Talma": "Carro", "Tractor_Talma": "Tractor", "Tractor_Talma_vidrio": "Tractor_vidrio", "Planta_Talma": "Planta", "Banda_Talma": "Banda", "Escalera_Talma": "Escalera",
         "Pushback_Talma": "Pushback", "Pushback_Talma_vidrio": "Pushback_vidrio", "Barra_Remolque": "Barra_Remolque", "Cono": "Cono", "Bomberos_574": "Bomberos", "Bomberos_574_vidrio": "Bomberos_vidrio", "Bomberos_Striker": "Bomberos_411", "Bomberos_Striker_vidrio": "Bomberos_411_vidrio"}
os.makedirs(OUT, exist_ok=True)
for src, dst in NAMES.items():
    a, b = "SKAR_" + src.replace("_vidrio", ""), "SKBG_" + dst.replace("_vidrio", "")
    with open(os.path.join(SKAR, f"SKAR_{src}.obj")) as f:
        t = f.read()
    t = t.replace("SKAR_vidrio", "SKBG_vidrio")
    for e in ("_NML.png", "_LIT.png", ".png"):
        t = t.replace(a + e, b + e)
    with open(os.path.join(OUT, f"SKBG_{dst}.obj"), "w") as f:
        f.write(t)
    if "_vidrio" not in src:
        for e in ("_NML.png", ".png"):
            shutil.copyfile(os.path.join(SKAR, a + e), os.path.join(OUT, b + e))
for e in ("", "_NML"):
    shutil.copyfile(os.path.join(SKAR, f"SKAR_vidrio{e}.png"), os.path.join(OUT, f"SKBG_vidrio{e}.png"))
png = os.path.join(OUT, "SKBG_Bomberos.png")                                        # 574 -> 573
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
run = lambda *a: subprocess.run(["magick", *a], check=True, capture_output=True, text=True).stdout.strip()
k = int(run("identify", "-format", "%w", png)) / 1600
pick = lambda x, y: run(png, "-format", "%%[pixel:p{%d,%d}]" % (x * k, y * k), "info:")
# box that hides the digit, box of the new one, a clean spot beside it, colour, joint of the panels that crosses the digit
for hide, box, near, ink, joint in (((497.4, 132.6, 515.0, 148.4), (499.3, 134.6, 512.3, 146.1), (520, 141), "rgb(28,46,102)", None), ((1479.4, 223.6, 1518.4, 260.0), (1482.0, 225.7, 1514.5, 257.1), (1524, 240), "rgb(208,32,42)", 1495.4),
                                      ((114.2, 684.8, 152.2, 719.2), (116.3, 686.2, 148.8, 717.6), (158, 700), "rgb(208,32,42)", None), ((1072.6, 592.4, 1091.4, 608.6), (1075.0, 594.9, 1088.0, 606.5), (1096, 600), "rgb(28,46,102)", None),
                                      ((326.4, 965.6, 337.0, 977.6), (327.4, 966.2, 335.5, 976.3), (341, 971), "rgb(178,44,32)", None)):
    hide, box = [q * k for q in hide], [q * k for q in box]
    ops = ["-fill", pick(*near), "-stroke", "none", "-draw", "rectangle %.1f,%.1f %.1f,%.1f" % tuple(hide)]
    if joint:                                                                       # the joint comes back from the strip above the number
        x, y, n = round(joint * k) - 4, round(hide[1]), round(hide[3]) - round(hide[1]) + 1
        ops += ["(", png, "-crop", "8x4+%d+%d" % (x, y - 5), "+repage", "-resize", "8x%d!" % n, ")", "-geometry", "+%d+%d" % (x, y), "-composite"]
    w, h = 8 * (box[2] - box[0]), 8 * (box[3] - box[1])
    digit = png[:-4] + "_digit.png"
    run("-background", "none", "-fill", ink, "-font", FONT, "-pointsize", "600", "label:3", "-trim", "+repage", "-resize", "%dx%d!" % (w, h), "-background", "none", "-resize", "12.5%", digit)
    run(png, *ops, digit, "-geometry", "+%d+%d" % (round(box[0]), round(box[1])), "-composite", "-depth", "8", png)
    os.remove(digit)
# the older yellow truck beside it carries 411 under its front side windows (video of 20 February 2023, research/notes_torre.md); its make cannot be read, the Oshkosh of SKAR has the same cab
png = os.path.join(OUT, "SKBG_Bomberos_411.png")
k = int(run("identify", "-format", "%w", png)) / 2048
for x, y in ((1737.7, 780.3), (251.9, 260.3)):
    run(png, "(", "-background", "none", "-fill", "rgb(158,38,48)", "-font", FONT, "-pointsize", "400", "label:411", "-trim", "+repage", "-resize", "%dx%d!" % (122 * k, 54 * k), ")", "-gravity", "NorthWest",
        "-geometry", "+%d+%d" % ((x - 61) * k, (y - 27) * k), "-composite", "-depth", "8", png)
print(sorted(os.listdir(OUT)))
