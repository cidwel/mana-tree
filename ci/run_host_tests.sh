#!/bin/bash
# Runs every host test of the repository.  No ROM is needed: tests that need the game skip themselves unless SOM_ROM points at your own
# US v1.0 image.  Optional: SOM_RANDO_SRC (checkout of Moppu/SecretOfManaRandomizer, build-time resources of libsomrando; without it the
# generator steps are skipped), SOM_ROM_MAGNO, SOM_ROM_EXTRA.  Needs gcc, python3, SDL2 development files (pc tests), a JDK (Thor key test).
# Scratch output goes to $MANA_TREE_STATE (default ~/.local/state/mana-tree), never into the repository.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
R="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
export HOME="${HOME:?}"
[ -f "$R/libsomrando/include/somrando_api.h" ] || { echo "libsomrando submodule missing: git submodule update --init"; exit 2; }
cd "$R"
step() { echo; echo "=== $*"; }
step "export of som-decomp is untouched (data/SOURCE.json)";  python3 tools/sync_from_decomp.py --verify
step "preset catalogue equals the copy used by libsomrando's tests"; cmp shared/randomizer/presets.json libsomrando/tests/presets.json
step "gameplay tool unit tests";   python3 gameplay/test_som_gameplay.py
step "shared C unit tests (companion decoder, status screen, enemy sprites, UX layer)"
T="${MANA_TREE_STATE:-$HOME/.local/state/mana-tree}/ci"; mkdir -p "$T"
F="-std=c99 -Wall -Wextra -O1 -g -fsanitize=address,undefined"
gcc $F -Ishared -o "$T/t_comp" shared/test_som_companion.c shared/som_companion.c -lm && "$T/t_comp"
gcc $F -Ishared -o "$T/t_status" shared/test_status_draw.c shared/som_status_draw.c shared/som_companion.c -lm && "$T/t_status"
gcc $F -o "$T/t_es" shared/enemysprites/test_som_enemy_sprite.c shared/enemysprites/som_enemy_sprite.c && "$T/t_es"
gcc $F -Ishared/ux -Ishared -o "$T/t_ux" shared/ux/test_som_ui_draw.c shared/ux/som_ui_draw.c shared/ux/som_ui_state.c shared/ux/som_ui_sel.c shared/ux/som_ui_zone.c shared/som_companion.c -lm && "$T/t_ux"
step "binding tests (PC, and ARM under qemu when available)"; TMPDIR="$T" shared/run_bind_tests.sh
step "start menu tests";           shared/launcher/run_launcher_tests.sh "$T/launcher"
step "PC frontend tests (ASan/UBSan, SDL dummy drivers)"; pc/run_pc_tests.sh
step "3DS host tests";             n3ds/test/run_n3ds_tests.sh "$T/n3ds"
step "Thor host tests (save states, start pages, gameplay applier parity, RunKeys)"; android/tests/run_thor_tests.sh "$T/thor"
step "no ROM bytes anywhere in the tree (skips without SOM_ROM)"; python3 libsomrando/tests/scan_tree.py .
echo; echo "HOST TESTS PASSED"
