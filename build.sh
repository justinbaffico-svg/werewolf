#!/bin/bash
# Build every target. Usage: ./build.sh [art] [test] [web] [miyoo]   (no arguments = everything)
set -euo pipefail
cd "$(dirname "$0")"
want() { [[ $# -eq 1 && ( ${#ARGS[@]} -eq 0 || " ${ARGS[*]} " == *" $1 "* ) ]]; }
ARGS=("$@")
[[ ${#ARGS[@]} -eq 0 ]] && ARGS=(art test web miyoo)
src=(src/main.c src/game.c src/phys.c src/player.c src/foes.c src/boss.c src/world.c src/ui.c src/gfx.c src/audio.c)
flags=(-std=c23 -Wall -Wextra -Wno-unused-parameter -ffast-math -fno-finite-math-only)
mkdir -p build
if want art; then (cd art && for f in hero foes bosses folk scenery panels logo; do [[ -f $f.py ]] && python3 $f.py >/dev/null; done); fi
python3 tools/world.py
python3 art/pack.py ${STRICT:+--strict}
if want test; then zig cc -target aarch64-macos -O2 "${flags[@]}" -o build/ww_test "${src[@]}" tests/play.c; fi
if want web; then
  zig cc -target wasm32-wasi -mexec-model=reactor -O3 -s "${flags[@]}" -o build/game.wasm "${src[@]}"
  python3 tools/build_web.py
fi
if want miyoo; then
  zig cc -target arm-linux-gnueabihf.2.28 -D_GNU_SOURCE -mcpu=cortex_a7 -O3 -s "${flags[@]}" -o miyoo/app/werewolf "${src[@]}" -lm
  file miyoo/app/werewolf
fi
