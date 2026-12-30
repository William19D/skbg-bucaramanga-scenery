# Apron sheet - Aeropuerto Internacional Palonegro (SKBG)

Ids of the evidence: `evidence.md`. S1 = satellite image, V1 and V2 = videos of December 2026 (second), D1 = AIP. Coordinates (t, s) of the plan.

## Videos and photos looked at
| Id | Link | Uploaded | Recorded (how known) | This airport? (two fixed features) | Useful seconds |
|----|------|----------|----------------------|------------------------------------|----------------|
| V1 | YouTube WlmFC5Kps80 | 24 Dec 2026 | works that are not on S1 | tower with dotted panels, pier with white blocks | 60 to 111 apron and taxiway; 118 to 198 backtrack, mounds, 35; 198 to 268 take-off, western side |
| V2 | YouTube rO9GLXoJZiQ | 22 Dec 2026 | dusk, same bridges and plates | tower, plate "35-17" | 150 to 200 landing; 200 to 290 taxiway, hold line, apron, stand 1 |
| V3 | YouTube ImusIXb0XyE | about 2025 | - | pier | corridors |
| P2 | photo from the tower | Dec 2025 | date of the photo | all of the main apron | - |

## General
| Item | What it is really like | Evidence | In airport.json |
|------|------------------------|----------|-----------------|
| Pavement type and joints | main apron of concrete, straight grid, fine joints, single slabs paler or darker; Golf apron of concrete and asphalt | S1, P2 | `ground.slabs` from `tools/losas.py` |
| Asphalt | runway and taxiways grey with paler repairs; very black and fresh at 35, bend of A1 and lane of A2; old, pale and dusty in the closed area | V1 118 to 198, S1 | `ground.tones_map` from `tools/tonos.py`, tints of the pavements |
| Service road | two lanes in front of the pier, white edges, dashes, arrows, "10" discs, zebras | S1, P2 | paint `via servicio` |
| Red zones | red strokes .14 on white ones .28 every 1.10, inside a red line with a white edge on both sides (G1 to G11); angle and phase of each area measured on S1 | S1, V2 253 to 266 | paint `zona`, `Rojo` |
| Taxiway edge | double yellow, continuous, on A, exits, A1, A2 and the closed area | V1 60 to 118, V2 205 to 235 | paint `edge` |
| Hold lines and red panels | pattern A at A, B, C, D, A1, A2, Golf; plates "35-17" red with white letters; stop bars lit | V2 212 (plate read), D1 | paint and `lights` |
| Axes | yellow, no black border | V1, V2 | - |
| Grass or soil beside the pavement | grass; works of December 2026 on the western strip not shown (see "Which source won") | S1, V1 | - |
| Masts, lamps | apron masts with ring 21.5 m, floodlights white; orange posts in the car park, single and double arms on the roads | G1, P1 | `lights` |
| Ground handling | blue tugs, ground power unit with a red and white chequered square, air start unit, yellow portable generator, orange cones with a white band; crew in yellow-green vests | V1 60 to 111 | `xplane.raw_objects`, `objects` |
| Spots for the end of the pushback | no numbered discs: D1 says that jets are towed to points in the centre of the apron, and no disc is seen on S1 | D1, S1 | none |

## Per stand
| Stand | Number as painted | Lead-in line | Stop mark | Zones | Aircraft seen | Evidence |
|-------|-------------------|--------------|-----------|-------|---------------|----------|
| 1 to 5 | yellow number on a black plate at the bridge, two plates at the branch of the taxi line | yellow, from the lane of the pier | bar at the nose wheel, v -44.3 | red line of the envelope, red hatching under the bridge | A319, A320, ATR 72 | S1, V1 60 to 111, V2 240 to 290, P2 |
| 6 to 11 | plate with the number; "MAX SPAN" and its figure on an open yellow frame, bare floor inside, the lead-in line stops at the frame | yellow .25 from the southern lane | short bar 2.34 x .55 with a yellow square on its left | red line between two white edges | AerCaribe B737 | S1, P2 |
| G1 to G4 | one row, the number, turned to who arrives | yellow, that of G2 dashed | bar | red line between white edges, red strokes between white ones | ATR, business jets | S1, V2 253 to 266 |
| G5 to G12 | yellow number on black | yellow | bar | the same | business jets, turboprops | S1, V2 255 |
| H1, H2 | H in a circle | - | - | - | - | S1, D1 |

## Still unknown
| Mark on the satellite image | What is missing | Which picture would solve it |
|-----------------------------|-----------------|------------------------------|
| wide plates G10 to G12, G5 to G9, C2-1 to 5 | exact text | photo from a cockpit on taxiway A in front of the Golf apron |
| "MAX SPAN" of stands 7 to 10 | the figure: 36 can be read at stand 6; 28 is deduced from the 30 m between their axes | photo of the southern stands |
| speed discs of the avenue | 30; the ones of the aprons 10 | photo of the avenue; V2 at 288 and 304 s |
