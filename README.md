# Lineworks - High Voltage

A line work mod for [Dirt Town](https://store.steampowered.com/app/5275590/). Early days: so far it adds a bucket truck.

**Status:** early. The truck loads and works in the game, with plenty still to improve.

## Bucket truck

Four outriggers, a slewing two-section boom with an extending tip, and a bucket that keeps itself level. The booms
stay locked until the truck is stopped and the outriggers are down.

Drive it from the cab, then press U to step into the bucket and work the booms from there. U works only while the booms are stowed.

| Action | Keys |
|---|---|
| Drive / handbrake | W A S D / Space |
| Outriggers down / up | End / Home |
| Turn boom left / right | J / L |
| Lower boom up / down | I / K |
| Upper boom raise / fold | Up / Down |
| Extend / retract | Right / Left |
| Fine movement | M |
| Stow the booms | P |
| Go to the bucket / back to the cab | U |

In the bucket, the tools hang on hooks. You start with the boom remote in hand, and the booms only move while you hold it.
You can turn around and slide to either end. So far the tools have nothing to work on.

| In the bucket | Keys |
|---|---|
| Next tool: remote, drill, wire cutters, empty hand | T |
| Take / hang up the fastener bag | Y |
| Use the tool in hand | G |
| Take or hang up the tool that glows | Face it, left click |
| Slide along the bucket, the way you face / back | W / S |
| Turn around | A / D, or hold the right mouse button and move the mouse |

## Install

Copy the `dist/lineworks` folder to `%APPDATA%\Dirt Town\<your id>\mods\lineworks` and start the game.
It does not need a mod loader.

For a flat 1 km test map, copy `sites/lineworks_test_yard.toml` to
`%APPDATA%\Dirt Town\<your id>\sites\lineworks_test_yard\`.

## Build and test

The model and item files are generated. Edit `src/`, not `dist/`. You need Python 3 and numpy.

    python3 src/build.py
    python3 src/preview.py dist/lineworks/bucket_truck.mesh preview.png
    LUAU=/path/to/luau test/run.sh

The tests need the [Luau](https://github.com/luau-lang/luau/releases) runtime.

## Ideas for later

See [ROADMAP.md](ROADMAP.md).

## License

MIT. This is an unofficial fan project, not affiliated with the makers of Dirt Town.
