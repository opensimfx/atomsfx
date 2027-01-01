<h1><img src=".github/logo.png" alt="AtmosFX logo" width="64" height="64" align="absmiddle">&nbsp;AtmosFX</h1>

**Physically based skies, stars, moon, clouds and fog for Blender** — part of [OpenSimFX](https://www.opensimfx.in),
alongside BlastFX, RainFX and FlowFX.

![Golden hour over ocean waves with FlowFX and RainFX](img/golden_ocean.png)

| | |
|---|---|
| ![Blue hour from the same camera with FlowFX and RainFX](img/blue_ocean.png) | ![Milky Way dust lanes above the ridge](img/milky_way_dark_site.webp) |
| ![Faint stars above a moonless valley](img/starry_night.png) | ![Low fog settling into a valley](img/valley_fog.webp) |
| ![Storm cell with a wind-sheared rain curtain over the valley](img/storm_cell.webp) | ![Fair-weather cumulus above the hills](img/fair_weather_cumulus.webp) |
| ![Golden light through haze over the hills](img/golden_hour.webp) | ![Sunset light across the cloud deck and hills](img/sunset_clouds.png) |

![A lighthouse reflected in the sea at blue hour](img/beacon.png)

_The lighthouse and rocky coast are custom scene geometry. AtmosFX lights the sky and FlowFX supplies the water._

_Development preview rendered in Blender 5.3.1 with Cycles. The ocean views share one camera, FlowFX water and RainFX precipitation. The hill scenes use AtmosFX alone, with the cumulus and storm cell shown as Draft cloud studies. The night skies combine catalog stars, simulated faint stars and procedural galactic dust._

AtmosFX builds a complete atmosphere in one click: a Nishita sky driven by a real sun position, a star field with
recognisable constellations, a Milky Way, a moon with correct phase and lit limb, volumetric cloud layers, a cheap 2D
cirrus deck, and fog or haze whose density comes from a meteorological visibility. The sun, moon and stars follow a
real **place, date and time** (or you place them by hand), and every number the add-on computes is derived from
documented physics you can read in [docs/PHYSICS.md](docs/PHYSICS.md).

## Get AtmosFX

AtmosFX is a paid add-on for Blender 5.2 LTS:

- Superhive (formerly Blender Market): coming soon

Every purchase is the complete add-on, including its full Python source under GPL-3.0-or-later, and its updates.
Product page: [opensimfx.in](https://www.opensimfx.in/products/atmosfx/) · Documentation: [opensimfx.in/docs](https://www.opensimfx.in/docs/atmosfx/)

## What this repository holds

This is the public part of AtmosFX: its documentation, its presets and its physics core, the pure-Python
models the add-on is built on, with their tests. The core covers sun, moon and star positions for any place and time, the star catalogue, cloud and fog densities from meteorological quantities, sky light for the auto exposure, eclipses and lightning.

The Blender add-on itself (operators, interface, scene, node and shader setup, simulation and bake code) is not in
this repository, so the add-on cannot be built or installed from here. Get it from a store above.

| Path | What it is |
|---|---|
| [docs/USER_GUIDE.md](docs/USER_GUIDE.md) | How to use the add-on |
| [docs/PRESETS.md](docs/PRESETS.md) | Every preset and its settings |
| [docs/PHYSICS.md](docs/PHYSICS.md) | The physics behind it, with sources |
| [docs/VALIDATION.md](docs/VALIDATION.md) | What is verified, how, and what is not |
| [docs/REFERENCES.md](docs/REFERENCES.md) | Papers and data used |
| [docs/ROADMAP.md](docs/ROADMAP.md) | What is planned |
| [CHANGELOG.md](CHANGELOG.md) | What changed in each release |
| `atmosfx/core/` | The physics core |
| `tests/` | Tests of the physics core |

## Run the tests

```bash
python -m pip install pytest numpy
python -m pytest
```

## Bugs and questions

Open an [issue](../../issues) in this repository. Say which AtmosFX version and Blender build you use, and
attach a small .blend file if you can.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
