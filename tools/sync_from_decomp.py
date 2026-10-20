#!/usr/bin/env python3
"""Regenerates the small export of som-decomp that Mana Tree needs, and records where it came from.

  tools/sync_from_decomp.py [SOM_DECOMP_CHECKOUT]       (default: $SOM_DECOMP, else ../som-decomp)
  tools/sync_from_decomp.py --verify                    checks the exported files against the hashes in data/SOURCE.json

Copies the files listed in EXPORT from a som-decomp checkout into data/decomp/, data/inputs/ and tools/decomp/ and writes data/SOURCE.json
(som-decomp commit hash, whether the working tree was dirty, sha256 and size of every exported file).  Nothing is ever copied back, and the apps
and tests of this repository read only the exported copies.  data/credits.json is owned by this repository and is not synced.
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# (path in som-decomp, path in this repository)
EXPORT = [
    ('data/armors.json', 'data/decomp/armors.json'),                                        # equipment rows (advanced test state builder)
    ('data/wram_companion_map.json', 'data/decomp/wram_companion_map.json'),                # WRAM field map of the companion
    ('data/wram_companion_map_ancientcave.json', 'data/decomp/wram_companion_map_ancientcave.json'),
    ('data/companion_ancientcave_20261017.json', 'data/decomp/companion_ancientcave_20261017.json'),
    ('tools/som_input_newgame.txt', 'data/inputs/som_input_newgame.txt'),                   # button script: title screen to a controllable hero
    ('tools/fidelity_d_inputs/hhs_glitch_bk2_s9x14.txt', 'data/inputs/hhs_glitch_bk2_s9x14.txt'),
    ('tools/romio.py', 'tools/decomp/romio.py'),                                            # ROM loader helpers used by research scripts
    ('tools/names.py', 'tools/decomp/names.py'),
    ('tools/cpu65816.py', 'tools/decomp/cpu65816.py'),                                      # 65816 interpreter used by gameplay/qol_verify.py
    ('tools/zsnes_state.py', 'tools/decomp/zsnes_state.py'),
]


def git(repo, *args):
    return subprocess.run(['git', '-C', str(repo)] + list(args), capture_output=True, text=True, check=True).stdout.strip()


def verify():
    meta = json.loads((ROOT / 'data/SOURCE.json').read_text())
    bad = [f for f, m in meta['files'].items() if hashlib.sha256((ROOT / f).read_bytes()).hexdigest() != m['sha256']]
    for f in bad:
        print('MODIFIED since the export:', f)
    print('data/SOURCE.json: %d files, %d differ' % (len(meta['files']), len(bad)))
    return 1 if bad else 0


def main():
    import os
    if sys.argv[1:] == ['--verify']:
        sys.exit(verify())
    src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get('SOM_DECOMP', str(ROOT.parent / 'som-decomp'))).resolve()
    if not (src / 'data').is_dir():
        sys.exit('not a som-decomp checkout: %s (pass the path or set SOM_DECOMP)' % src)
    files = {}
    for a, b in EXPORT:
        data = (src / a).read_bytes()
        dst = ROOT / b
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(data)
        files[b] = {'from': a, 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
    try:
        commit = git(src, 'rev-parse', 'HEAD')
        dirty = bool(git(src, 'status', '--porcelain', '--', *[a for a, _ in EXPORT]))
    except (subprocess.CalledProcessError, FileNotFoundError):
        commit, dirty = None, None
    meta = {'source': 'som-decomp', 'commit': commit, 'exported_files_modified_since_commit': dirty, 'files': files}
    (ROOT / 'data/SOURCE.json').write_text(json.dumps(meta, indent=1) + '\n')
    print('exported %d files from %s (commit %s%s)' % (len(files), src, commit, ', exported files had uncommitted changes' if dirty else ''))


if __name__ == '__main__':
    main()
