# Third-party components

Mana Tree's own code is GPL-3.0-or-later (`LICENSE`). Everything below is either linked, used at build time, or deliberately kept out of the
repository. Nothing here bundles a ROM, game graphics, music or text.

| Component | Licence | Used for | In this repository? | How it is obtained |
|---|---|---|---|---|
| **libsomrando** (C port of Moppu/SecretOfManaRandomizer v1.49, own work derived from it) | LGPL-2.1-or-later (+ upstream notices, MIT notice for the `System.Random` re-implementation) | run generator on all platforms | git submodule `libsomrando/` | `git submodule update --init`; linked statically or as a shared library (LGPL section 6: sources of the program and the library are in the release archive) |
| **Moppu/SecretOfManaRandomizer** (upstream C#) | LGPL-2.1 | two build-time resources of libsomrando (pokedex text, 68 nesoberi images, fan art by third parties) and the C# reference for tests | **no** | `git clone https://github.com/Moppu/SecretOfManaRandomizer` at commit `1404b7b`, path in `SOM_RANDO_SRC` |
| Ancient Cave dialogue quotes (inside libsomrando `data/`) | text of third parties, redistributed by upstream; not covered by the LGPL (`libsomrando/data/README.quotes.md`) | Ancient Cave dialogue | in the submodule | libsomrando builds with `SOMRANDO_QUOTES=OFF` use neutral placeholders instead |
| **Snes9x 1.63** (commit `1bcc369e`) | Snes9x licence: **non-commercial use only**, not GPL-compatible | emulator core of PC and Android | **no**, only our patch `shared/widescreen/ws_snes9x.patch` (our additions are GPL-3.0-or-later; context lines remain Snes9x's) | `python3 shared/widescreen/build_core.py <dir>` clones upstream and applies the patch locally |
| **snes9x2005** (libretro, commit `a79dfe9`) | Snes9x non-commercial licence | emulator core of the 3DS app | **no** | `n3ds/emu/fetch_core.sh <dir>`; release builds on CI are made without it |
| libretro API | MIT (libretro.h) | cores are loaded through `dlopen` / linked statically and driven through the libretro C API; no libretro source is included | no | |
| **SDL2** | zlib | PC window, audio, input | no (system package; the Linux/Windows release folders bundle the shared library with its licence file `licenses/SDL2-zlib.txt`) | `libsdl2-dev` / MSYS2 `mingw-w64-x86_64-SDL2` |
| **devkitPro** (devkitARM, libctru, 3dsxtool, smdhtool, newlib) | GPL with runtime exception (toolchain), zlib (libctru), BSD (newlib) | 3DS build | no | `devkitpro/devkitarm` Docker image, or `n3ds/emu/fetch_devkitpro.sh` |
| Android SDK / NDK, Android Gradle Plugin, Gradle | Apache-2.0 | Thor app build | no | Android Studio / `sdkmanager`, Gradle 8.9 |
| **IBM Plex Sans Condensed** SemiBold | SIL Open Font License 1.1 | rasterised by `shared/ux/build_assets.py` into the locally built graphics pack | yes, `shared/assets/fonts/` with `OFL.txt` | |
| Pillow, NumPy | HPND / BSD | research and ROM-dependent test scripts only | no | `pip install pillow numpy` |
| Azahar (Citra fork) | GPL-2.0 | optional headless 3DS emulator for the `n3ds/emu/azahar_*.sh` smoke tests | no | downloaded by the scripts / from upstream |
| qemu-user, gcc-arm-linux-gnueabihf | GPL / LGPL | optional ARM test runs | no | distribution packages |

## Not in the repository, on purpose

* The Secret of Mana ROM and anything derived from it (`.sfc`, `.smc`, save states, WRAM dumps, savegames, screenshots of the game).
* The graphics pack (`som_ui_pack.bin`), the enemy sprite pack and the start-menu wallpaper: built locally from the owner's own assets by
  `shared/ux/build_assets.py`, `shared/enemysprites/build_atlas.py`; the apps run with built-in placeholder art without them.
* Emulator cores and any binary that contains one (APK, `.3dsx`, `.so`).

## Quality-of-life credits

The gameplay toggles are written from the project's own disassembly. Ideas and research they follow are credited in `data/credits.json`
(shown in the in-game Credits screen): Moppleton, Zhade, Masterflow, Binarynova, AdmiralStiff, Kethinov, Faydgamer. No patch bytes were copied.
