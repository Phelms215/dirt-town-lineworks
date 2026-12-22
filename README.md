# Lineworks - High Voltage

A line work mod for [Dirt Town](https://store.steampowered.com/app/5275590/). Early days: so far it adds a bucket truck.

**Status:** the control script passes its simulated tests, but the truck is still being tested in the game.

## Bucket truck

Four outriggers, a slewing two-section boom with an extending tip, and a bucket that keeps itself level. The booms
stay locked until the truck is stopped and the outriggers are down.

There are two versions: one driven from the cab, and one where you sit in the bucket.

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

## Install

Copy the `dist/lineworks` folder to `%APPDATA%\Dirt Town\<your id>\mods\lineworks` and start the game.
It does not need a mod loader.

## Build and test

The model and item files are generated. Edit `src/`, not `dist/`. You need Python 3 and numpy.

    python3 src/build.py
    python3 src/preview.py dist/lineworks/bucket_truck.mesh preview.png
    LUAU=/path/to/luau test/run.sh

The tests need the [Luau](https://github.com/luau-lang/luau/releases) runtime.

## Ideas for later

- Poles, crossarms, insulators and transformers
- Wire strung between poles
- Jobs: de-energize, ground, repair and re-energize a line

## License

MIT. This is an unofficial fan project, not affiliated with the makers of Dirt Town.
