#!/bin/bash
# Usage: LUAU=/path/to/luau test/run.sh   (runtime: github.com/luau-lang/luau/releases)
cd "$(dirname "$0")/.." && python3 src/build.py || exit 1
R=0
for v in bucket_truck; do
    echo "== $v"; T=$(mktemp); cat test/mock.luau dist/lineworks/$v.luau test/run.luau > "$T"; "${LUAU:-luau}" "$T" || R=1; rm -f "$T"
done
python3 test/zfight.py dist/lineworks/bucket_truck.mesh || R=1
python3 test/bare.py dist/lineworks/bucket_truck.toml dist/lineworks/bucket_truck.mesh || R=1
exit $R
