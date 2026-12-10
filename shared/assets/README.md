# Companion UI assets

| Path | Contents |
| --- | --- |
| `ui-src/` | Game font sheets, item and spell icons and the three hero portraits (Square Enix artwork, a stand-in for now). `shared/ux/build_assets.py` turns them into the graphics pack `som_ui_pack.bin` |
| `fonts/IBMPlexSansCondensed-SemiBold.ttf` | Menu face (SIL OFL 1.1), rasterised into the same pack |
| `som_bg.jpg` | Start-menu wallpaper of the Thor app (Square Enix key art, a stand-in for now) |
| `icon/` | App icon: the rabite pixel art (`rabite.png`) and `make_icons.py`, which writes the Android mipmaps, the 3DS icon and the PC `.ico`/`.png` |

`python3 build.py thor` builds the pack (needs Pillow and numpy) and puts it, with the wallpaper, in the APK. Without the pack the renderer
falls back to its built-in 5x7 font and placeholder shapes. `build_assets.py --fonts-only` builds a pack with the IBM Plex face only.

Pack format: `SUXP` v1, described at the top of `build_assets.py`. Rect ids: `0x0100+ch` outlined 8x11 font glyph, `0x0200+ch` small font
glyph, `0x1000+n` icon n of `spr_iconsGeneral`, `0x1100+spell id` spell icon (a cell of `spr_iconsSkills`), `0x2000+h` portrait 98x108,
`0x2010+h` portrait 24x26 (h: 0 boy, 1 girl, 2 sprite).
