# SKBG: Palonegro International Airport, Bucaramanga

Scenery of the airport of Bucaramanga, Santander (Colombia) for **X-Plane 12 and X-Plane 11**, at 1:1 scale, modelled in Blender from dated photos, videos and satellite images. It shows the airport as it was in December 2026.

## Screenshots

Taken in X-Plane 11.

![Entrance of the terminal](screenshots/01_terminal_entrance.jpg)

| | |
|---|---|
| ![Aprons, terminal, tower and hangars from above](screenshots/02_apron_from_above.jpg)<br>Aprons, terminal, tower and hangars from above | ![Check-in hall](screenshots/03_check_in_hall.jpg)<br>Check-in hall |
| ![Control tower (the aircraft in the hangar is not part of the scenery)](screenshots/04_control_tower.jpg)<br>Control tower (the aircraft in the hangar is not part of the scenery) | ![General aviation hangars](screenshots/05_hangars_from_above.jpg)<br>General aviation hangars |
| ![Aviacol hangar](screenshots/06_aviacol_hangar.jpg)<br>Aviacol hangar | ![Displaced threshold 35](screenshots/07_threshold_35.jpg)<br>Displaced threshold 35 |

## Download

| Simulator | File | What it brings |
|---|---|---|
| X-Plane 12 | [`SKBG_XP12_v1.0.0.zip`](https://github.com/William19D/skbg-bucaramanga-scenery/releases/download/v1.0.0/SKBG_XP12_v1.0.0.zip) | the airport |
| X-Plane 11 (11.30 or later) | [`SKBG_XP11_v1.0.0.zip`](https://github.com/William19D/skbg-bucaramanga-scenery/releases/download/v1.0.0/SKBG_XP11_v1.0.0.zip) | the airport and its custom terrain mesh |

Free to use, share and convert, never for sale: see [License](#license).

## What it includes

- **Terminal with its interior:** check-in hall with 42 desks and the logos of the airlines, waiting hall with its shops, flight boards and passengers.
- **Working jetways** at stands 1 to 5, without plugins. In X-Plane 11 the bridge comes to the door when you set the parking brake and shut down engine 1. In X-Plane 12 they are the jetways of the simulator, called from its ground services.
- **Animated marshallers** at the same five stands, without plugins. They stand still until your aircraft is in front of their gate, then they guide you to the stop bar.
- **Hangars with their interior:** nine start positions inside them, with the gates open. Start the engine and taxi straight out.
- **Custom terrain mesh** in the X-Plane 11 package: the plateau of Palonegro with its slopes and its two lakes, and the road in front of the terminal, one storey above the apron.
- **Runway 17/35, taxiways and aprons** with their own pavement, paint, tyre marks and signs, PAPI at both ends and the ILS of runway 35 (IBGA, 110.70 MHz).
- **Control tower, fire station, cargo building, military base, car park, toll and airport road,** with walls and roofs weathered as on the photos.
- **Own vehicles and ground equipment:** fire engines, pushback tug, tractor, baggage carts, belt loader, stairs and power unit.
- **Own vegetation:** palms, mangos, ficus, hedges and woods, and 3D grass around the runway and the aprons.
- **Night lighting:** floodlights on the apron, street lamps, and light in the halls, the hangars and the windows.
- **34 start positions:** 11 on the main apron, 14 for general aviation in front of the hangars and 9 inside them.

## Install

1. Install these free libraries. They are not included, because their authors do not allow redistribution. Private cars, taxis, passengers, some generic service vehicles and the base texture of the pavement come from them; everything else is in the ZIP.
   - MisterX Library and Static Aircraft Extension ([X-Plane.org forum, file 28167](https://forums.x-plane.org/files/file/28167-misterx-library-and-static-aircraft-extension/))
   - [3D People Library](https://flyawaysimulation.com/downloads/files/24313/3d-people-library/)
   - [ALES Developer Library 1.1.3](https://forums.x-plane.org/files/file/53427-ales-developer-library/)
2. Remove or disable any other scenery of SKBG.
3. Unzip the file of your simulator and copy what it contains to `Custom Scenery`: in X-Plane 11 two folders, the airport and `zzz_SKBG_terrain`; in X-Plane 12 one.
4. Start X-Plane once and close it. In `scenery_packs.ini` the airport must be above Global Airports and above any orthophoto or mesh, and `zzz_SKBG_terrain` below them, as the last line.

## Good to know

- There are no static aircraft: the stands are free for yours.
- The custom mesh is made for X-Plane 11. In X-Plane 12 the airport stands on the default terrain of the simulator.
- In X-Plane 11 the lamps light the ground at night with HDR on.
- While this scenery is installed, the glide path masts of other airports are drawn by a model of this package. Their ILS works as before.
- The flight boards show the real departures of 25 December 2026.

If something looks wrong, [open an issue](https://github.com/William19D/skbg-bucaramanga-scenery/issues) with a screenshot and the file `Log.txt`.

## What is in this repository

| Folder or file | Contents |
|---|---|
| `SKBG_Bucaramanga.blend` | The airport in Blender 5.3, without the 3D grass: its five million corners are over the size limit of GitHub, and the packages have it |
| `bucaramanga/airport.json` | Layout: runway, pavements, paint, objects and lights |
| `bucaramanga/buildings/`, `bucaramanga/objects/` | Code of each building and object; `objects/xplane/` has the finished trees, vehicles, bridges and marshallers |
| `bucaramanga/plants/`, `bucaramanga/forests/` | Own trees, and the woods made of them |
| `bucaramanga/terrain_grid.json`, `bucaramanga/terrain.py` | The relief |
| `bucaramanga/tools/` | Scripts that write the layout and place the objects |
| `bucaramanga/research/` | Where each measurement comes from |
| `bucaramanga/install/` | Text of the `README.txt` of each package |
| `screenshots/` | The pictures of this page |
| `LICENSE.txt` | What you may do with all this, and what not |

The reference photos, the satellite images and the original terrain tile of X-Plane are not here: they belong to their authors. The tool that builds and exports the scenery from these sources is not public.

## License

**Free, and it has to stay free:** [CC BY-NC-SA 4.0](LICENSE.txt), © 2026 William19D.

- **You may** use it, share it, change it, convert it to any other simulator, use its models and textures in other free projects, and use it for education.
- **You must** give credit to William19D and keep this same license in what you publish.
- **You may not** sell the scenery, its models, its textures or a conversion, or ask for money to download them. The author will take legal action against whoever does it.

[LICENSE.txt](LICENSE.txt) also says what is not covered, because it belongs to others: names and logos, map data, the free libraries and the terrain data of X-Plane.

## Credits

Contains data from [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL 1.0. Relief: NASA SRTM and Copernicus DEM, © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA. Names and logos of airlines and companies belong to their owners; they appear because they are at the real airport. This is an unofficial project, not affiliated with the airport or the airlines. Not for real navigation.
