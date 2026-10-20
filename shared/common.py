"""Shared paths and helpers for the companion prototype tests (no ROM data is stored anywhere)."""
import json
import os
import pathlib
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent                      # repository root
STATE = pathlib.Path(os.environ.get('SOM_COMPANION_STATE', str(pathlib.Path.home() / '.local/state/mana-tree/companion-20261017')))
BUILD = STATE / 'build'
WORK = STATE / 'work'
# The ROMs are never part of this repository: point SOM_ROM (US v1.0) and optionally SOM_ROM_MAGNO at your own copies.
_MISSING = '/nonexistent/set-SOM_ROM'
ROM_VANILLA = pathlib.Path(os.environ.get('SOM_ROM', _MISSING))
ROMS = pathlib.Path(os.environ.get('SOM_ROM_DIR', '/nonexistent/set-SOM_ROM_DIR'))
ROM_MAGNO = pathlib.Path(os.environ.get('SOM_ROM_MAGNO', _MISSING + '_MAGNO'))
CORE = pathlib.Path(os.environ.get(
    'SOM_CORE', str(pathlib.Path.home() / '.var/app/org.libretro.RetroArch/config/retroarch/cores/snes9x_libretro.so')))
ROUTE = ROOT / 'data/inputs/hhs_glitch_bk2_s9x14.txt'
NEWGAME = ROOT / 'data/inputs/som_input_newgame.txt'


def build_host():
    BUILD.mkdir(parents=True, exist_ok=True)
    out = BUILD / 'som_companion_host'
    srcs = [HERE / 'som_companion.c', HERE / 'som_companion_host.c']
    if not out.exists() or out.stat().st_mtime < max(s.stat().st_mtime for s in srcs + [HERE / 'som_companion.h']):
        subprocess.run(['gcc', '-std=gnu99', '-Wall', '-Wextra', '-O2', '-o', str(out)] + [str(s) for s in srcs] + ['-ldl'],
                       check=True)
    return out


def run_host(script_text, rom=ROM_VANILLA, opts=(), name='script', timeout=600):
    """Runs the host on a script; returns the parsed JSON lines."""
    host = build_host()
    WORK.mkdir(parents=True, exist_ok=True)
    path = WORK / (name + '.txt')
    path.write_text(script_text)
    cmd = [str(host), str(CORE), str(rom), str(path)]
    for o in opts:
        cmd += ['--opt', o]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError('host failed (%d): %s' % (r.returncode, r.stderr[-500:]))
    out = []
    for ln in r.stdout.splitlines():
        if ln.startswith('{'):
            out.append(json.loads(ln))
    return out
