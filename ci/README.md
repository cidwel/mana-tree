# CI

The GitHub Actions workflows live in `.github/workflows/` (GitHub only reads them there):

| Workflow | What it does | Artifact |
|---|---|---|
| `host-tests.yml` | `ci/run_host_tests.sh`: every host test (shared C units, launcher, PC, 3DS host, Thor host, gameplay tool, ROM-bytes scan) | none |
| `pc-release.yml` | som-pc portable release for Linux and Windows (SDL2 bundled, no emulator core, no ROM) | `.tar.gz`, `.zip` |
| `android.yml` | Thor / Android debug APK without emulator core | `.apk` |
| `n3ds.yml` | 3DS `.3dsx` in the `devkitpro/devkitarm` image, with libsomrando, without emulator core | `.3dsx` |

No workflow needs a ROM: tests that need the game skip themselves when `SOM_ROM` is unset. Artifacts never contain the Snes9x / snes9x2005
cores (non-commercial licence, see `THIRD_PARTY.md`): the builds are the app without an emulator. Build a core yourself for a playable build.

`libsomrando` is a submodule of a private repository: while it is private, create a read-only token for it and store it as the secret
`SUBMODULE_TOKEN` of this repository; when it becomes public the secret is not needed.

`ci/run_host_tests.sh` can be run locally the same way (`SOM_ROM=... SOM_RANDO_SRC=... ci/run_host_tests.sh`).
`pc/ci/crosscheck_windows.sh` is a mingw cross-compile check without the SDL2 mingw package.
