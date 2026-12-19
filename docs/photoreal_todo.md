# Making the CS2 map look more like a photograph: ideas (2026-12-19)

Brainstormed with the user on 2026-12-19. **These are possible to-dos, not agreed work**: build one only when the user picks it.
The user picked a first trial on the street front (items 1, 4, 6, 7), then said "keep this look and extend it": those four are now map-wide (`tools/look.py`, `tools/school_21_look.py`). State and what is left of each: `HANDOFF.md`.

State when this was written: all 105 textures in `shared/textures` have colour, bump and roughness maps, but every one is computer-generated (`make_*_textures.py`).
The build adds no fog and no camera effects. Reflections: 31 probes (`school_13_finish.py`).

| # | Idea | Carries over to TF2? | State |
|---|------|----------------------|-------|
| 1 | **Scanned real materials** (Poly Haven, free, CC0) instead of generated asphalt, grass, concrete, brick, weatherboard, corrugated iron, carpet | yes | **built map-wide**: ground swapped for scans; walls, roofs, timber, carpet keep their own colour and pattern and take detail from scans. Left: brick, glass, furniture |
| 2 | **Textures cut from the user's own video** for things unique to the school: wall colours, signs, noticeboards, hall floor (crop frames, no people) | yes | **not done, on purpose**: the saved video frames are 259x414 px and almost all angled outdoor walking shots; a wall or sign is a few dozen pixels. Needs sharper, straight-on photos |
| 3 | **Less repetition**: blend two materials over big areas (grass into worn dirt at path edges, old asphalt into new) | partly | **built with overlays**: 321 dry-grass and worn-dirt patches on every big lawn and field. A true two-material blend is not built |
| 4 | **Decals**: stains under gutters, dirt at the foot of walls, cracks, oil spots in car parks, tyre marks, moss on the shaded side, leaf litter under trees | yes, as overlays (not built for TF2 yet) | **built on the ground map-wide**; also a dirty strip along the walls of the pitched-roof wings and moss on their south side. Left: marks ON walls (streaks under gutters), TF2 |
| 5 | **Slightly wrong geometry**: sagging fence lines, uneven kerbs, ground that is not perfectly flat | yes | **partly**: 179 poles, signs, lamp posts lean about a degree; bins, benches, tables are turned a little. Fences, kerbs and the ground are still dead straight |
| 6 | **A photographed sky** that fits Canterbury, sun angle and colour matched to it; fixes the black band at the horizon properly | CS2 only (TF2 needs its own sky) | **built, both games** (TF2: six faces `school_sky`). Left: a real horizon (item 13) |
| 7 | **Haze and camera effects**: light distance fog, gentle bloom, exposure that adapts indoors, slight colour grade | CS2 only | **built**: haze, adaptive exposure, and Valve's Overpass grade (`de_overpass_prefab.vpost`) on the master volume. The grade's effect is subtle |
| 8 | **Indoor lights as real fittings**: fluorescent tubes that light the rooms, daylight through the windows | mostly CS2 | **already there**: every room has tube fittings with their own lights (332), daylight comes from the sky. Nothing added |
| 9 | **More reflection probes indoors**: one per room everywhere | CS2 only | **built**: 71 probes (was 31), one per room in the flat-roofed buildings too |
| 10 | **Small building parts**: gutters, downpipes, eaves, window sills with depth, door handles, vents, light switches, skirting boards | yes | **partly**: gutters and downpipes on the 7 pitched-roof wings. Not built: flat-roof buildings, sills, handles, vents, switches, skirting |
| 11 | **Better plants**: trees with leaf cards that sway, grass tufts on lawns and verges | partly | **sway tried and switched off (2026-12-20)**: with Valve's foliage shader every leaf flickered in the game instead of swaying (user). Needs tree models with per-vertex sway data. Tree models unchanged; no grass tufts |
| 12 | **Real water**: CS2's own water shader for the ponds and the drain | CS2 only | **tried, reverted**: Valve's `overpasswater` came out black on our thin pond slabs. Ponds stay on `water_still` |
| 13 | **Distant scenery**: low-detail paddocks, shelter belts and the Alps beyond the map edge | yes | **partly**: 98 ragged tree-line cut-outs in front of the dark boxes at the map edges. No far paddocks, no Alps (the belts would hide them from the ground) |
| 14 | **Sound and motion**: birds, wind, a distant tractor, drifting leaves, dust in sunbeams | partly | **built, sound NOT checked by ear**: 20 particle emitters (blowing leaves at trees, dust motes in rooms), 23 sound points (wind, birds, tree rustle, tube hum; Valve's own sound events). `SOUND=False` in `school_21_look.py` switches the sounds off |

Things to keep in mind:
- Scanned textures make the download bigger.
- A scanned material is someone else's asphalt. Where the user's video or pictures show the real surface, match colour and pattern to that.
- Street View pictures are Google's: use them to compare, never as texture sources.
