# Read by place.py: what the buildings bring with them. Names of place.py are at hand (own, put, lib, light, F, HU, d, raw).
# moving part of the five boarding bridges: own animated object in X-Plane 11, rows of apt.dat in X-Plane 12 (tools/puente_movil.py)
for i, q in enumerate(((-298.09, -49.46), (-331.0, -29.48), (-360.49, -11.58), (-403.31, 14.43), (-450.5, 43.08)), 1):
    raw.append(dict(file=f"objects/xplane/SKBG_Puente_{i}.obj", ts=list(q), heading_true=100.672, sims=["xp11"], joins=["Terminal_Comercial" if i == 5 else "Muelle", f"Puente_{i}"]))
d["xplane"]["jetways"] = [dict(ts=list(q), heading_true=h, length=n, cabin_heading_true=116.7, style=1, size=z) for q, h, n, z in (
    ((-298.09, -49.46), 205.2, 18.2, 1), ((-331.0, -29.48), 179.5, 18.0, 1), ((-360.49, -11.58), 169.2, 18.2, 2), ((-403.31, 14.43), 182.8, 18.3, 1), ((-450.5, 43.08), 184.6, 17.8, 1))]

# fire trucks in their bays, nose to the runway (tower worker, 25 December 2026): 573 is the NAFFCO of the photo of 5 October 2026, 411 the older truck of the video of 20 February 2023. The third one of
# that video, another NAFFCO whose number cannot be read, has no model: its bay stays empty
own("Bomberos", -182.47, -313.09, 251.4, glass=True)
own("Bomberos_411", -182.65, -318.29, 251.4, glass=True)
