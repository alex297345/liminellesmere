# Making the CS2 map look more like a photograph: ideas (2026-12-19)

Brainstormed with the user on 2026-12-19. **These are possible to-dos, not agreed work**: build one only when the user picks it.
The user picked a first trial on the street front (items 1, 4, 6, 7), then said "keep this look and extend it": those four are now map-wide (`tools/look.py`, `tools/school_21_look.py`). State and what is left of each: `HANDOFF.md`.

State when this was written: all 105 textures in `shared/textures` have colour, bump and roughness maps, but every one is computer-generated (`make_*_textures.py`).
The build adds no fog and no camera effects. Reflections: 31 probes (`school_13_finish.py`).

| # | Idea | Carries over to TF2? | State |
|---|------|----------------------|-------|
| 1 | **Scanned real materials** (Poly Haven, free, CC0) instead of generated asphalt, grass, concrete, brick, weatherboard, corrugated iron, carpet | yes | **built map-wide**: ground swapped for scans; walls, roofs, timber, carpet keep their own colour and pattern and take detail from scans. Left: brick, glass, furniture |
| 2 | **Textures cut from the user's own video** for things unique to the school: wall colours, signs, noticeboards, hall floor (crop frames, no people) | yes | idea |
| 3 | **Less repetition**: blend two materials over big areas (grass into worn dirt at path edges, old asphalt into new) | partly | idea |
| 4 | **Decals**: stains under gutters, dirt at the foot of walls, cracks, oil spots in car parks, tyre marks, moss on the shaded side, leaf litter under trees | yes, as overlays (not built for TF2 yet) | **built on the ground map-wide** (road, all asphalt, leaves under trees). Left: anything on walls (stains under gutters, dirt at the foot of walls, moss), TF2 |
| 5 | **Slightly wrong geometry**: sagging fence lines, uneven kerbs, ground that is not perfectly flat | yes | idea |
| 6 | **A photographed sky** that fits Canterbury, sun angle and colour matched to it; fixes the black band at the horizon properly | CS2 only (TF2 needs its own sky) | **built** (CS2). Left: TF2 sky; a real horizon (item 13) |
| 7 | **Haze and camera effects**: light distance fog, gentle bloom, exposure that adapts indoors, slight colour grade | CS2 only | **built**: haze and adaptive exposure. Left: bloom and colour grade (Valve's own .vpost files can be named in the volume) |
| 8 | **Indoor lights as real fittings**: fluorescent tubes that light the rooms, daylight through the windows | mostly CS2 | idea |
| 9 | **More reflection probes indoors**: one per room everywhere | CS2 only | idea |
| 10 | **Small building parts**: gutters, downpipes, eaves, window sills with depth, door handles, vents, light switches, skirting boards | yes | idea |
| 11 | **Better plants**: trees with leaf cards that sway, grass tufts on lawns and verges | partly | idea |
| 12 | **Real water**: CS2's own water shader for the ponds and the drain | CS2 only | idea |
| 13 | **Distant scenery**: low-detail paddocks, shelter belts and the Alps beyond the map edge | yes | idea |
| 14 | **Sound and motion**: birds, wind, a distant tractor, drifting leaves, dust in sunbeams | partly | idea |

Things to keep in mind:
- Scanned textures make the download bigger.
- A scanned material is someone else's asphalt. Where the user's video or pictures show the real surface, match colour and pattern to that.
- Street View pictures are Google's: use them to compare, never as texture sources.
