# One map, two games

Resuming the school map? Read `HANDOFF.md` first.

Edit the **layout in CS2 Hammer** (`the.vmap`), **props in Blender**, **textures as PNGs**. Save, then run `build_everything.bat`.

| You change | Where | Then |
|---|---|---|
| Layout, texture alignment, prop placement | CS2 Hammer, `the.vmap` | `build_maps_only.bat` |
| A texture | `shared/textures/<name>/` with `color.png`, optional `normal.png` (OpenGL/Y+), `rough.png`, `ao.png`, `texture.json` | `build_assets_only.bat` |
| A prop | `shared/props/<name>.blend` | `build_assets_only.bat` |
| Which TF2 material replaces a CS2 one | `shared/material_map.json` | `build_maps_only.bat` |
| Which TF2 model replaces a CS2 one | `shared/prop_map.json` (`tf2` empty = placeholder box or left out) | `build_maps_only.bat` |
| TF2-only gameplay | `tools/add_koth.py` | `build_maps_only.bat` |

In CS2 the results appear as `materials/shared/<name>.vmat` and `models/shared/<name>.vmdl`. Used in the map, they carry over to TF2 automatically.

**Blender rules:** 1 Blender unit = 1 Hammer unit. Z is up, origin at floor level. Material names must match a folder in `shared/textures`. Simple convex objects named `col_...` become the collision shape; with none, players walk through it.

**Map rules:** walls and floors as closed, simple meshes. One material and one alignment per flat side. TF2 cannot scale static props, so size them in Blender.

**Don't hand-edit** `maps/tf2_the.vmf` or `maps/koth_*.vmf` for lasting changes: they are regenerated. (Hand-edited copies are saved to `maps/backup` first.)

Release build: `build_everything.bat --final` (slow, full lighting). New version name: `--koth koth_the_a3`.

## Rebuilding the school from the video
`the.vmap` is the hand-made original and is only read. `tools/school_build.py` reads it and writes **`the_school.vmap`**, replacing it each time. Make hand edits in `the.vmap`; they carry over. TF2 build: `build_maps_only.bat --map the_school --koth koth_school_a16`.
`tools/make_school_textures.py` and `tools/make_school_props.py` recreate the starter textures and props, overwriting edits to those files. Previews: `tools/preview.py`. Video frames: `reference/walk`.

`open_school_in_hammer.bat` opens the CS2 map straight in Hammer. Areas are built by `tools/school_build.py` (area 1: yard, area 2: hall, area 3: north side and courts, area 4: playground, nets and west buildings, area 5: library, deck and walkways, area 6: asphalt court and lane, area 7: front and street, area 8: canteen, woodchip yard and west sheds, area 9: courtyards and porch, area 10: street side and driveway, 11 and 12: classroom interiors; step 0 moves three buildings to match the aerial).

### Aerial photo
`reference/aerial/mosaic.png` is the 2024 aerial, stitched by `tools/aerial.py` (10.45 px per metre, real north up). The map is turned 180 degrees. Conversion used in `tools/findings.py`: map x = 437.5 - (X - 1072) * 5.83, map y = 194 + (Y - 1371) * 5.83, about 61 units per metre (1.55x real inches).

### Street View
`reference/streetview` holds captures from the street. `python compare_photo.py ../reference/views/street_view.json out.png` puts the map beside them from the same spots.

## Glass and doors (2026-12-15)
`tools/school_17_glass_doors.py` runs last in `school_build.py`: shatter glass and swinging doors in CS2; `vmap2vmf.py` and `tools/tf2_glass_sides.py` make TF2 breakable/plain glass and fixed doors. Checks: `tools/checks/*.py` (plain scripts, print OK). Walking test for TF2: `tools/walk_tf2.py` (runs in build.py).

## Git
This folder is a git repository (since 2026-12-18) with a **public** copy on GitHub (everything committed and pushed can be read by anyone): https://github.com/alex297345/liminellesmere. Save a step:

```
git add -A
git commit -m "What changed"
git push
```

**Built maps of both games** are on GitHub under Releases. Only when the owner says "publish": commit, then in `tools` (this also puts the TF2 maps on the owner's TF2 server): `..\.hammer-mcp\sidecar-venv\Scripts\python.exe publish_release.py "What is new"` (`--dry` shows it without uploading).

**`source/the.vmap` is a copy** of the hand-made original. The builds read the real one in CS2's `content/csgo_addons/the/maps`, so copy it into `source/` again before committing if it was edited in Hammer.

**What git does not keep** (`.gitignore`), so these exist only on this PC (the newest finished maps are also in the GitHub releases):
- Made again by the tools: `build/`, `release/`, finished maps and their `.vmf` in `maps/` (but `maps/backup` is kept), `the_school.vmap`, pictures in `reference/cs2_*` and `reference/area*.png`.
- Private: `notes_site/private/` and `notes_site/.dev.vars` (keys of the notes site), `backup_cs2_settings/` (holds a saved password).
- Downloaded: `hammer-mcp/` (https://github.com/Sycatle/hammer-mcp at commit 9120c7b), `external/tools_plusplus` (ficool2's VRAD++), the Python in `.hammer-mcp/sidecar-venv` (3.13; packages in `tools/requirements.txt`), `notes_site/node_modules` (`npm install`).

Worth knowing, since it is public: `reference/` holds Street View and aerial pictures and photos of the real school, and the notes name it.
