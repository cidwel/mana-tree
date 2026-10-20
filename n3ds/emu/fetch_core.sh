#!/bin/bash
# Fetches and builds the snes9x2005 libretro core for the 3DS (not part of this repository: Snes9x is licensed for non-commercial use only).
#   DEVKITPRO=<dir> fetch_core.sh <empty work dir>     -> <work dir>/snes9x2005/snes9x2005_libretro_ctr.a
# Then: cd n3ds && make CORE_A=<work dir>/snes9x2005/snes9x2005_libretro_ctr.a [RANDO_A=...]
# Use the result for your own console only; do not redistribute binaries that contain it.
set -euo pipefail
W=${1:?usage: fetch_core.sh <empty work dir>}
: "${DEVKITPRO:?set DEVKITPRO}"
COMMIT=a79dfe9
mkdir -p "$W"
git clone --no-checkout https://github.com/libretro/snes9x2005 "$W/snes9x2005"
git -C "$W/snes9x2005" checkout "$COMMIT"
make -C "$W/snes9x2005" platform=ctr -j4
ls -l "$W/snes9x2005"/snes9x2005_libretro_ctr.a
