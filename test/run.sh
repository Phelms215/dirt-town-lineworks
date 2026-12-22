#!/bin/bash
# Usage: LUAU=/path/to/luau test/run.sh   (runtime: github.com/luau-lang/luau/releases)
cd "$(dirname "$0")/.." && python3 src/build.py && T=$(mktemp) && cat test/mock.luau dist/lineworks/bucket_truck.luau test/run.luau > "$T" && "${LUAU:-luau}" "$T"; R=$?; rm -f "$T"; exit $R
