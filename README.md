# Mana Tree

**Secret of Mana on PC, AYN Thor (Android) and Nintendo 3DS**, with widescreen, save states, display filters, quality-of-life toggles and an
Ancient Cave / randomizer run generator, all built around **your own copy of the game**.

* **PC** (`pc/`, `som-pc`): SDL2 frontend, 1080p widescreen (extra world on each side of the picture), start menu, battery saves, 10 save state
  slots, filters (sharp bilinear, scanlines, CRT-lite, LCD grid), gameplay tweaks, in-process run generator.
* **Thor / Android** (`android/`): dual-screen app (game on top, ring-menu companion UI on the bottom screen), widescreen core, shaders,
  save states, touch name entry, start menu, run generator.
* **3DS** (`n3ds/`): `.3dsx` with a bottom-screen companion, direct control, save states, start menu, filters, credits and the on-device generator.
* **Quality-of-life toggles** (`gameplay/`): faster chests, 7 items per stack, MP on level-up, XP for fallen heroes, tighter scrolling, charge
  and recharge options, ring speed... applied to a *copy* of your ROM when the game starts; the original is never modified.
* **Ancient Cave run generator**: [libsomrando](https://github.com/cidwel/libsomrando), a C port of Moppleton's Secret of Mana Randomizer,
  makes byte-identical ROMs to the original program (Ancient Cave, Open World, Randomizer, Boss Rush, Chaos) on all three platforms.

![Mana Tree on the AYN Thor: start menu](docs/images/thor-start-menu.jpg)

![In game on the AYN Thor: the game on top, map and enemies on the second screen](docs/images/thor-game.jpg)

## What you need to supply

**Your own legally obtained US v1.0 Secret of Mana ROM** (2 MiB `.sfc` / `.smc`). This repository contains no ROM and no music or game text;
`libsomrando/tests/scan_tree.py` and `tools/rom_guard.py` check that no ROM bytes are in any file of the tree.
For now the menu art in `shared/assets/` (game font sheets, item and spell icons, hero portraits and the start-menu key art) is
Square Enix artwork, included as a stand-in; it belongs to its owners and is not covered by this repository's licence.

The emulator core is also yours to build: it is [Snes9x](https://github.com/snes9xgit/snes9x) (PC, Android) and
[snes9x2005](https://github.com/libretro/snes9x2005) (3DS), both under the Snes9x **non-commercial** licence, so this repository keeps only
our patch against upstream (`shared/widescreen/ws_snes9x.patch`) and scripts that fetch and build the core (`shared/widescreen/build_core.py`,
`n3ds/emu/fetch_core.sh`). See `THIRD_PARTY.md`.

## Get it

```sh
git clone --recurse-submodules https://github.com/cidwel/mana-tree
# or, after a plain clone:  git submodule update --init
```

`libsomrando/` is a git submodule. Of [som-decomp](https://github.com/cidwel/som-decomp) (the decompilation project this grew out of) only a small
export is vendored in `data/decomp/`, `data/inputs/` and `tools/decomp/`; `tools/sync_from_decomp.py` regenerates it and `data/SOURCE.json`
records the som-decomp commit it came from.

## Build

Common to everything that links the generator: libsomrando needs a checkout of the upstream randomizer for two non-ROM, build-time resources
(pokedex text, nesoberi art):

```sh
git clone https://github.com/Moppu/SecretOfManaRandomizer && git -C SecretOfManaRandomizer checkout 1404b7b
export SOM_RANDO_SRC=$PWD/SecretOfManaRandomizer/SoMRandomizer
```

**PC (Linux)**: `gcc`, `pkg-config`, `libsdl2-dev`.

```sh
python3 shared/widescreen/build_core.py ~/som-core          # builds the widescreen Snes9x core (needs git, g++, make, network)
pc/som-pc --menu --rom /path/to/your.sfc --core ~/som-core/snes9x/libretro/snes9x_libretro.so     # builds on first use
pc/package_release.sh --bundle-sdl --version dev            # portable release folder (Windows: --platform windows, see the script)
```

**Android / Thor**: JDK 17, Android SDK + NDK 28.2.13676358, Gradle 8.9.

```sh
cd android && gradle assembleDebug -PsomRandoSrc=$SOM_RANDO_SRC \
  [-PsomCorePath=<arm64 libretro core .so>] [-PsomWsCorePath=<widescreen core .so>]     # without a core the app runs in demo mode
```

**3DS**: devkitPro (devkitARM + libctru; the `devkitpro/devkitarm` Docker image works, `n3ds/emu/fetch_devkitpro.sh` fetches it without Docker).

```sh
n3ds/emu/fetch_core.sh ~/core3ds                             # snes9x2005 for the 3DS, built locally
n3ds/emu/build_libsomrando.sh ~/rando3ds                     # on-device generator
cd n3ds && make CORE_A=~/core3ds/snes9x2005/snes9x2005_libretro_ctr.a RANDO_A=~/rando3ds/libsomrando.a
```

### One command: build.py

`build.py` builds every app with one command. It fetches the emulator cores (Snes9x, snes9x2005) and the upstream randomizer sources at pinned
commits into `.deps/`, and writes the results to `dist/`. No ROM is needed. Run `git submodule update --init` first for `libsomrando/`.

```sh
python3 build.py thor        # dist/mana-tree-thor.apk   (JDK 17, ANDROID_HOME with NDK 28.2.13676358 and CMake 3.22.1)
python3 build.py 3ds         # dist/mana-tree.3dsx       (DEVKITPRO with devkitARM and libctru)
python3 build.py pc          # dist/som-pc-latest-*      (Linux: gcc, make, pkg-config, libsdl2-dev; Windows: MSYS2 MINGW64)
python3 build.py all
```

Add `--docker` to build inside the image of `docker/Dockerfile` instead, so only Docker, Git and Python 3 are needed (the first run downloads
the toolchains, a few GB; on Apple Silicon the image runs under emulation). Add `--no-rando` to leave out the generator. The menu graphics
pack is built from `shared/assets/ui-src` plus the IBM Plex menu face, and the Thor start menu uses `shared/assets/som_bg.jpg`;
`SOM_GODOT_ASSETS` and `SOM_WALLPAPER` point them somewhere else.

### Getting a device ready: som-ds.py

`som-ds.py` takes your ROM and puts the app and the ROM on your device. Without arguments it opens a small window; it also works from a
terminal (Python 3.8 or newer):

```sh
python3 som-ds.py "Secret of Mana (USA).sfc" --target thor                     # installs over USB with adb, or writes APK + ROM to a folder
python3 som-ds.py "Secret of Mana (USA).sfc" --target 3ds --out /path/to/sd    # 3ds/mana-tree/mana-tree.3dsx and som/rom.sfc
python3 som-ds.py "Secret of Mana (USA).sfc" --target pc --out ~/Games/mana-tree
```

It takes the apps from the latest GitHub release, or compiles them with `build.py` when you add `--build`. The ROM is only copied to your
own devices and folders; nothing is uploaded. Releases are made by `.github/workflows/release.yml` on every `v*` tag, with no ROM inside.

### No ROM in commits

`tools/rom_guard.py` refuses ROM and save files, files of 1 MiB or more, the game's SNES header and, when `SOM_ROM` points to your ROM, any
run of 64 bytes copied from it, raw or written as hex in source. The `rom-guard` workflow runs it on every push; run it on your staged
changes before a commit with `python3 tools/rom_guard.py --staged`.

## Test

```sh
SOM_ROM=/path/to/your.sfc SOM_RANDO_SRC=... ci/run_host_tests.sh      # without SOM_ROM the tests that need the game are skipped
```

Needs gcc, SDL2 development files, python3, a JDK, and optionally qemu-user + `gcc-arm-linux-gnueabihf`. CI (`.github/workflows/`, see
`ci/README.md`) runs the same without a ROM and builds the PC release, the Android APK and the 3DS `.3dsx` (all without emulator cores).

## Structure

```
pc/        som-pc: SDL2 frontend, release packaging, PC tests
android/   Thor app: Java + JNI, gradle build, Thor tests
n3ds/      3DS app (libctru), emulator test scripts, 3DS tests
shared/    code shared by the three apps: companion decoder (som_companion), UX layer (ux/), direct control (direct/), start menu (launcher/),
           C gameplay patcher (gameplay_c/, som_gameplay_apply.c), enemy sprites, widescreen core patch and build scripts (widescreen/),
           preset catalogue (randomizer/), bindings, Ancient Cave compatibility checks (ancientcave/)
gameplay/  som_gameplay.py (the reference patcher and option menu), gameplay_menu.json, QOL harness
libsomrando/  submodule: the generator (LGPL-2.1+)
data/      credits.json, SOURCE.json and the small export of som-decomp (decomp/, inputs/)
tools/     sync_from_decomp.py and the few research modules of som-decomp that scripts import (tools/decomp/)
docs/      design notes, measurements and test reports of the apps (written during development; paths inside them may refer to the old layout)
ci/        CI notes and the host test runner; the workflows are in .github/workflows/
```

Some research scripts (`shared/ancientcave/make_report.py`, `shared/enemysprites/rip_shim.py`, art building from the author's local Godot project)
need a full som-decomp checkout (`SOM_DECOMP`) or local assets; they are not part of any build or test.

## Status

Developed 2026-10; on the author's machines: PC (Linux) tested in full, Windows cross-checked with mingw only, the Thor app tested on the device
in earlier rounds (round 4 not yet installed), the 3DS app tested **only in the Azahar emulator and on the host**, never on a console, and the
speed on an old 3DS is unmeasured. Generation of all 17 menu presets is verified byte-identical to the C# generator (see
`libsomrando/docs/c-port-progress.md`). Widescreen is a Snes9x patch; edge cases in scenes with scaling effects are documented in
`docs/companion-widescreen-core-20261017.md`.

## Special thanks

* **Moppleton and the contributors of the [Secret of Mana Randomizer](https://github.com/Moppu/SecretOfManaRandomizer)**: the randomizer and
  the Ancient Cave mode, ported here as libsomrando, and several quality-of-life ideas. Without their work none of the run generation exists.
* **The authors of the quality-of-life patches and research** behind the gameplay toggles, as listed in `data/credits.json` (also shown in the
  in-game Credits screen): Moppleton, Zhade (chest animation research), Masterflow (Item Limit 9), Binarynova (Better Scrolling), AdmiralStiff
  (dead party members gain EXP), Kethinov (faster spell and weapon grinding), Faydgamer (Stamina Removed). Only ideas are used; no patch bytes
  are copied.
* **The Secret of Mana reverse-engineering and documentation community**: disassemblies, data maps, tools and write-ups
  (see `docs/external-reverse-engineering-sources.md`).
* The [Snes9x](https://github.com/snes9xgit/snes9x) and [libretro](https://www.libretro.com/) teams, [SDL](https://libsdl.org),
  [devkitPro](https://devkitpro.org) and the IBM Plex font.

## Related projects

* [libsomrando](https://github.com/cidwel/libsomrando): the C port of the randomizer generator (submodule).
* [som-decomp](https://github.com/cidwel/som-decomp): the Secret of Mana decompilation project this was split from.

## Licence

The code of this repository is **GPL-3.0-or-later** (`LICENSE`), except `libsomrando/` (LGPL-2.1-or-later, its own `COPYING.LIB` and `NOTICE`),
`shared/assets/fonts/` (SIL OFL 1.1) and the other third-party components listed in `THIRD_PARTY.md`.
Secret of Mana is a trademark and work of its owners; this project is not affiliated with them.
