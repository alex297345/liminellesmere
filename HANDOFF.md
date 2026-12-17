# School map: where things stand (2026-12-14)

Read this first, then `README.md` for the pipeline. The goal: finish the user's recreation of a demolished school for **CS2 and TF2**, from their walkthrough video and 2024 aerial photos. Accuracy to the real place comes before gameplay. The user gives feedback after every area.

## RIGHT NOW (2026-12-14, 17:00)

**2026-12-18, midday: site notes 3 and 4, pickups, game switch on the site.** TF2 **koth_school_a38** and **cp_school_a3** (both modes).
- **Orange blocks** (site notes 3, 4): CS2 objects without a TF2 model became orange test blocks, 40 of them. `vmap2vmf.standin()` now gives each a simple real shape (railings, gates, crates, table, chair) or leaves it out (record sleeves, hostage); an unknown object stops the build instead.
- **Pickups:** new `tools/tf2_pickups.py` (runs after add_koth/add_cp) adds health+ammo pairs wherever the nearest is too long a walk: KOTH 4 -> 20 pairs, 3 points 8 -> 27. Tune with `GAP` and the two limits in the `ok&=` line.
- **Notes site:** CS2 / TF2 switch and TF2 mode switch; spawns, points, pickups and shut doors per mode come from `tools/export_modes.py` -> `notes_page/modes.json` (newest finished maps). Notes can carry `game` (cs2, tf2, koth, cp; none = both). A TF2 school build now updates the site by itself, like a full CS2 build.

**2026-12-18: the project is a git repository** (branch `main`; copy at https://github.com/alex297345/liminellesmere, PUBLIC since 2026-12-18 at the user's request (the first one, with uncropped frames, is the private `liminellesmere-old`: never make it public; the user may delete it): check what a commit holds before pushing, anyone can read it). Video frames in `reference/walk/f` are cropped above the call strip and 19 frames with people are out; the full set is only on this PC in `reference/walk/originals` (ignored): never commit it, and crop any new frame. Commits use GitHub's private address (set in this folder). Built maps go under its Releases with `tools/publish_release.py`. `tools/release_cs2.py` makes ONE CS2 file with all our own materials, models and the radar (the built .vpk only points at the loose ones): opened on 2026-12-18 in plain CS2 from `game/csgo/maps` with `map the_school` (started with -insecure), all looked right. CS2 logs `env_cubemap_array` missing: the build has no reflection pictures, not new. The compressed TF2 copies were opened in TF2 the same day, both fine. What is left out and why: `README.md`, section Git. `source/the.vmap` is a copy of the user's original: refresh it before a commit if they edited the real one. Never force-add `notes_site/private`, `.dev.vars` or `backup_cs2_settings`.

**2026-12-18, night: notes 124, 125, and TF2 speed.** TF2 **koth_school_a37** and **cp_school_a2** (a36/a1 are the slow ones). Old notes 124 (one long canteen ramp, `school_08_west.py`, from video 41:48/43:59) and 125 (library back doors open in TF2) are done.
- **Friends had 30 fps:** the whole school counts as visible from everywhere, so TF2 drew all 4,311 props (7,000 draw calls). `tools/tf2_fast.py` (last step before compiling) merges neighbouring props into one model per area, fades furniture out, gives plants two simple far shapes. Draw calls in a middle spot 7,000 -> 1,500. Measure: `perf_tf2.py map.bsp` (counts) and `fps_tf2.py map...` (real game; `CPUS=3000 TAG=_slow` = two slow cores only; `VIEWS=` takes pictures). Slow-PC worst directions: 20-35 fps -> 61-97.
- **Light on TF2 models:** a `$bumpmap` makes TF2 ignore the baked light and light the whole model from one point (the old "weird lighting", note 108). Bump maps are off for models (`build_textures.py`), and `tf2_light.py` repairs corners baked black because they sit inside a neighbour.
- With the library doors open BLU had a short cut to the middle point: it moved to (620,-2180), walks RED 4840 / BLU 4716.
- `build_cs2.py` now refuses while Steam has a CS2 update waiting: a build blocked one half way and CS2 was broken until it was resumed.
- C: is tight (8 GB free on 2026-12-18). Finished maps now live only in TF2's own folder on F: (`build.py` moves them there); the 34 duplicates on C: were deleted with the user's OK. `maps/` still has ten old ones that exist nowhere else.
- While a test runs the user must not use the PC: tell them before starting one, and that it pops up.

**2026-12-17: public notes site ONLINE: https://liminellesmere.alex297345.workers.dev.** `notes_site/README.md` has everything; read and answer its notes with `tools/notes.py`. The old private page keeps the 119 old notes (the owner does not want them on the public site). `build_cs2.py` now updates the site after a full build (only once online). Retake picture 0 (overlay of a clip recorder) and 59 (black).


**2026-12-17, 21:00: everything up to note 123 is built in both games; second TF2 mode; server handover.** TF2 **koth_school_a36** and **cp_school_a1**; CS2 full build 18:42. All notes on the page are done except 108 (TF2 lighting, waits for the user). Not played yet.
- **`SERVER.md` is the brief for the user's server session.** `tools/release_tf2.py <maps>` writes compressed copies to `release/tf2` (281 -> 74 MB).
- **cp_school** (3-point control points): `tools/add_cp.py`, chosen by name in `build.py --koth cp_school_aN`. RED spawns in the staff room + its bathroom (ONE exit, 96 wide), BLU in the two classrooms behind the back courtyard (two exits 56 wide); their door leaves are removed in this mode only. Order: front courtyard, library yard (the KOTH point), back courtyard. Walks: own point 1612/1912, middle 5532/5024. If RED gets trapped, cut a way from the bathroom into the offices corridor (wall brush at x 302..310, but its wood panelling is in a baked model).
- **Doors:** the user watched the in-game test and says they work; do NOT test doors or windows by script any more (their words: slow and clumsy).
- **Radar** was drawn twice too big: the scale counts per pixel of the real picture (2048), so it is 6.3477. Fixed in the loose files, not looked at in game since.
- Notes page: pictures and top views are from before notes 118-123; republish when there is more to show.
- play_school_cp_in_tf2.bat opens the newest cp version.

**2026-12-17 night: notes 121-123 redesigned from the user's pictures (`reference/notes_2026-12-17/`), in the map files, NOT yet built for CS2 (user had CS2 open; they want changes batched, no 15-minute builds for small things).** TF2 a36 built the same evening (next a37).
- New `tools/school_19_photos.py` (runs after school_18): `annex()` 121 = flat-roofed alcove building beside the red porch (blue wall, cage, lockers, drum, black steps, door, long white wall on block base); `skillion()` 122 = single-slope roofs on the two blocks by the hall (the aerial's dark strip is the shadow of the tall edge) and a garden in front; `front()` 123 = BLANK navy board (the user had the printed site map taken off) in a timber bed, block wall, bin, plain gable end on the staff room block (its 2 bays and 2 posts removed, one window).
- The map's red porch stands ~230 units further +y than on the aerial (the user's own walkway), so the annex's long white wall is stretched by that much; the open part is true size. `school_05` canopies now meet at y -1736.
- New props cage_front, locker_steel, drum_steel, table_folding_white, sign_map; textures sign_map (plain navy) and mural_blue.
- **Try things on a copy:** `SCHOOL_OUT=C:/.../build/try.vmap python school_build.py`, then `scratch_saved/look.py views.json out.jpg` renders it (same env var). `preview.py` now respects prop scale. Views: `reference/views/notes_121_123.json`; shots_cs2 views 116-124.
- **Doors that stand open (CS2):** a leaf spawned open can NOT be closed (user confirmed). Now all start shut, named `odoor_*`, and a `logic_auto` sends Open on OnMapSpawn and OnMultiNewRound (`school_17.open_doors`). Untested in game: run `scratch_saved/door_pair_test.py` after the next CS2 build.
- After the CS2 build: door test, `make_radar.py`, shots 105-124, notes page republish, mark 121-123 done.

**2026-12-17 late: doors, radar style, notes 118-120.** Latest TF2 **koth_school_a35** (next a36); CS2 built 17:40 (9.9 min). NOT seen in game by me: the user had CS2 open (tools mode, their own session), so `scratch_saved/door_pair_test.py` (closes and reopens the open library deck pair) and the pictures never ran. Run them when CS2 is closed.
- **Double doors** (user: open pairs had one leaf in, one out, a stray pane, and would not close): `spawnpos` 1 = open forward, 2 = open back, and must equal `opendir`; both leaves of a pair shared one targetname, so both glass panes (parented by name) hung on the first leaf. Now leaves are `door_Na` / `door_Nb`, `a` has `slavename` = b. `check_doors.py` checks all of it ("OK door pairs"). Whether open doors now CLOSE is unproven.
- **Radar** (user: simplified like Valve's, then "missing many details", then "remove the trees"): `make_radar.py` now draws from the vmap, no render: grounds by material, decks/steps by height, lines, furniture footprints from model sizes (`bounds.json` + `build/<n>/<n>.json`), shrubs/hedges, walls, bays, windows (blue), doors (tan), fences, cover roofs overlay, bomb zones + letters. 2048 px, scale still per 1024. No trees. Compiled; in-game look not checked since the restyle.
- **118** planter = rounded triangle from the user's outline (school_10), **119** posts under the library deck roof corners (school_18), **120** sail corners below their fixings, poles 40 out and 22 up, sag 26 (make_school_props). Marked done on the page with "not seen in game yet".

**2026-12-17 evening: notes 100 to 117, TF2 lighting, CS2 minimap, notes page refreshed.** Latest TF2 map **koth_school_a34** (next a35); CS2 built the same evening (9.5 min, no nav). Nothing played yet.
- **Notes 101-117** are in the new `tools/school_18_notes.py` (runs after school_16) plus: `band()` in school_14 (114/115: empty room with `mirror` panels, long room sealed), `make_school_props.py` (102 sail anchors at the wall; `flag_nz` prop), `vmap2vmf.py` SKIP (113: no stand-in blocks for Valve bushes). All marked done on the page except **108** (TF2 lighting: reply left, waiting for the user to look in TF2).
- **Note 100 + the user's six video frames (2026-12-17):** court block far side (y<132): ramp from the west corner (`SB.ramp(2078,...)` in school_06), POINTED garden (log wall at the tip, brick patch) and asphalt path east along the building in `school_10_drive.py`. The round planter and its cabbage tree are gone.
- **TF2 lighting** (user: "lighting is weird in TF2"): TF2 lights models per corner only. `export_prop.py` and `vmap2vmf.bake()` now split big triangles (`bary`, max edge 72, up to 6x6); sail, umbrellas and flag get `disablevertexlighting`; `env_tonemap_controller` + `logic_auto` set exposure .8..1.1 and bloom .3. `TF2_ONLY=1 python build_props.py` rebuilds only the TF2 models. NOT yet seen in TF2 by anyone.
- **CS2 bot navigation:** cause of the empty mesh was "NAVGEN: Skipped... no walkable seeds present"; `school_17.nav_seeds()` puts a `point_nav_walkable` at every spawn -> 33,133 areas. BUT the analysis after it took 18 min + 3 h 9 min, then bomb damage baking never finished (stopped after an hour: Steam was updating CS2 and my resourcecompiler held it up, `gameinfo.gi` and `pak01_dir.vpk` were missing meanwhile). `build_cs2.py` now builds nav only with `--nav`. **No usable nav exists yet.** Next: shrink the mesh (nav clip round the school?) and run `--nav` as a long job with the user's OK, with Steam's CS2 auto-update out of the way.
- **CS2 minimap:** `tools/make_radar.py` (top view from `mapview.py`, rotated so the street is at the bottom; `panorama/images/overheadmaps/the_school_radar_psd.vtex` + `resource/overviews/the_school.txt`, pos_x -5500 pos_y 5300 scale 12.6953). Seen working in game (`reference/cs2_radar_test`). Re-run it after layout changes. Whether the radar files get into the map vpk for sharing is not checked: they sit loose in the addon folder.
- **Notes page** republished (version 1797479319-2d35): new roofs/inside views, 116 pictures (`shots_cs2.py` views 0-115, `KEEP_HUD=1` keeps the HUD), 125 doors. Pictures: `reference/cs2_2026-12-17b/`.

**2026-12-17: use koth_school_a33 (next a34) and the CS2 build of the same day. a30, a31 and a32 have a HOLLOW RECEPTION: do not use them.** A comment added after the reception `wing(...)` call in `school_12_blocks.py` swallowed `; reception(M,r)` on the same line (second time this kind of mistake happened: never put a comment in the middle of a line that carries on with `;`). `checks/check_rooms.py` now fails if reception's signs are missing. Also removed, on the user's yes: the cover that ran west from the hallway steps to the car park side (the path it met is gone, note 99). Pictures `reference/cs2_2026-12-17/`.

**2026-12-16: notes 96 to 99 done (all 99 notes on the page are now done).** Latest TF2 map **koth_school_a31** (next a32), full CS2 build done, not played. Pictures `reference/cs2_2026-12-16/` (views 94-103 in `shots_cs2.py`).
- 96: picnic table at (2236,806) removed (`school_06_court.py`).
- 97: the court block at y 132..676 is rebuilt like the block across the court (`school_12_blocks.py`): wing now runs from y 132 (porch door in section 4, foyer, classroom each side, partition at X(8), two offices split at t 254). Outside: `SB.porch/ramp/steps` in `school_06_court.py`; the ramp starts at x 2380 to clear the round garden. On the notes page +y is DOWN, so the user's "south" is +y.
- 98: reception has double doors on the car park side (section 2 of the far list) and `ramp(M)` in `school_16_entrance.py` (landing, ramp west, corner landing, ramp south, rails, red canopy). Raised garden split in two.
- 99: the path stops at y -5214. The covered walk at y -4352..-4250, x -1800..-1345 is still there and now leads onto grass: asked the user.
- `tools/scratch_saved/near.py x0 x1 y0 y1` lists props and meshes in a rectangle.

**2026-12-15 night:** latest TF2 map **koth_school_a29** (next a30), full CS2 build done, not played. Door frames that were dark green are white (school_12 line 80, school_14 lines 57 and 177). Glazed double-door leaves are drawn 0.42 wider so the pair meets with no gap (collision unchanged). Pictures: `reference/cs2_2026-12-15e/`.

**2026-12-15 late: every door is the white door; door glass shatters clear (user asked).** Latest TF2 map is now **koth_school_a28** (next a29); full CS2 build done. Not yet played by the user.
- `school_17_glass_doors.py`: kind "teal" now uses `door_leaf_single` (no Valve teal model); the user's two library doors (nodes 7851/7852, names libdoor3/4 kept) become `door_leaf_wide` (60x110); fixed teal doors on shut rooms become the fixed `door_single`, which is now built from the same parts (`leaf(...,fixed=True)`); the open teal door at the end of the reception hallway swings and starts open. Nodes 7851, 7852, 8207, 8261 are removed at the very end (they are the clone templates until then).
- Door glass is a `glasswin` window model parented to the door (no func_shatterglass left). `vmap2vmf.py` passes the parent on so glass in doors that start open is turned in TF2.
- Checks updated (`check_doors`, `check_glass`): 85 doors, 654 windows of which 85 in doors.
- Tested in CS2 (`tools/scratch_saved/door_glass_test.py`, pictures `reference/cs2_2026-12-15d/`): one shot breaks door glass clear. NOT tested: glass riding on a door as it opens (the test's +use was too far away to open the door).
- Door frames that were round the teal doors are still dark green.

**2026-12-15 evening: better white doors (user asked from phone).** Latest TF2 map is now **koth_school_a27** (next a28); full CS2 build done too. Not yet played by the user.
- `tools/make_door_textures.py` makes `door_white` (laid ONCE over a 56x112 door face: grime at the handle, scuffs at the bottom) and `brushed_steel` (metal=0 on purpose: full metal renders black in CS2).
- `make_school_props.py` area 17: `slab()` (one bevelled mesh with the window cut out), `lever()`, `pull()`; `leaf()` adds dark glazing bead, steel kick plate, hinge knuckles. Collision boxes unchanged. Modelled on the real door at video 28:50.
- Bug fixed: doors of the Low rooms (west block) hung 30 too high; `rooms.door_rec` now drops them with the room.
- `shots_cs2.py` views 90-93 are door close-ups; pictures in `reference/cs2_2026-12-15c/`.
- The teal doors (Valve's model) are untouched.
**2026-12-15 19:00: windows are now clear breakable window MODELS** (user's choice: CS2 shatter glass always turns grey where cracked, tested with 6 materials and DamagedMaterial). `tools/glass_windows.py` writes one model per pane size from Valve's example (`shared/breakable_window_template.vmdl`, intact `shared/glass_clear`, pieces `shared/glass_shatter_clear`), placed as prop_dynamic by `school_17_glass_doors.window()`; one hit breaks the whole pane into falling pieces. Door glass stays func_shatterglass (parented). 569 windows in 48 sizes + 55 door panes. TF2 converts the window models into breakable glass as before. Full CS2 build 9 min, TF2 a26 4 min, all checks OK.
**2026-12-15 17:30: a25 built and checked** (CS2 full 15 min, 0 failed, 44 spawns clear; TF2 a25 5 min, all checks pass; 90 CS2 views in `reference/cs2_2026-12-15b`). New check `checks/check_rooms.py`: the rooms between classrooms exist (a24 lost them through a comment that swallowed the `strip(...)` call). `school_17` keeps the user's Valve pane sizes itself (bounds.json is rebuilt from the finished map without them). Nobody has played a25 or the new CS2 build yet.
**TF2 lighting now uses VRAD++** (ficool2, GPU ray tracing on the RTX 4060; official download github.com/ficool2/misc_tools release v1, asset tools++_windows.zip, sha256 ac2ec622..., unpacked in `external/tools_plusplus`). `build.py` uses it when the file exists, else TF2's own vrad. vrad went from 2 x 8.4 min (HDR and LDR) to 17 s (one pass serves both); whole TF2 build 20 min -> 4 min. Light map checked against a23: same. Known VRAD++ GPU bug: detail props can come out black (this map has none); `-cpu` falls back.
**2026-12-15 evening: breakable glass and working doors** (design `docs/2026-12-15-glass-and-doors-design.md`, plan `docs/2026-12-15-glass-and-doors-plan.md`, spike findings `docs/2026-12-15-glass-spike-findings.md`). The user does NOT want the superpowers skills used in this project.
- `tools/school_17_glass_doors.py` runs last: every see-through pane (glass_clear/glass_pale, the user's 59 Valve breakable panes, the glass of the glazed screens and door frames from `shared/props/<n>.panes.json`) becomes a `func_shatterglass`: ONE flat face (`Map.sheet`) with `materials/glass/glass_generic_shatter.vmat`; boxes or our own material do not break. Fake reflective `window_glass` on solid buildings stays. 541 window panes + door glass.
- Doors: `rooms.door_rec` records hinge, shut direction and opening direction where a door is built (`hang`, wing walls, west blocks). Leaves: `door_leaf_single`, `door_leaf_low` (0.86 high inside doors), `door_leaf_hidden` (collision only, the user's teal overpass door rides on it as a parented prop_dynamic), `door_leaf_<double>` with frames `<double>_frame`. Main doors (foyers, hall, library, open double doors) start open, everything else shut; notes 94/95 rooms stay static. Door glass is shatter glass parented to the leaf (works, tested). `checks/check_door_swing.py` sweeps every leaf.
- Courtyard walls of A and B blocks and A block's top row: `Flat.shell(plain=...)` -> `open_bay_plain` / `open_bay166_plain`.
- TF2: `vmap2vmf.py` turns shatter panes into thin `func_breakable` glass (doors that start open turn their glass with them), doors into prop_static in their start state; `tools/tf2_glass_sides.py` (in build.py) makes glass plain where players cannot stand on both sides (shut rooms). `walk_tf2.py` counts shut doors as walls and also checks pickups; `add_koth.py` moves the point if it gets unfair (it did not: 3278/3271).
- TF2 collision gotcha #2: studiomdl welds collision pieces that touch or overlap into one lump. `export_prop.py` now pulls each TF2 collision piece in by a hair, and `build_props.py` fails if a TF2 model has fewer pieces than it should.
- Checks (plain scripts, run from tools): `checks/check_vmapedit_entities.py`, `check_glass.py`, `check_courtyard_walls.py`, `check_doors.py`, `check_door_swing.py`. `make_school_props.py` and `build_props.py` take `ONLY_PROPS="a b"` to build just some props.
- Not done / open: TF2 decals, CS2 bots, climbing through broken windows not tested (user: not important), the user's 2 original working doors stay out of TF2 (were never converted).
**2026-12-15, later: TF2 a14 to a21 were full of invisible walls (the user reported it). Use a23.** Cause: `vmap2vmf.py bake()` wrote the collision mesh of the baked railings and trims with flat corners; studiomdl only separates pieces with smooth corners, so 177 of 185 models became one solid lump, up to 500 times too big. Sheets under 1 unit thick do the same. Fixed in `bake` (`solidshape`), and the converter now stops if any baked model has the wrong collision. Shared props without a collision shape are now solid 0.
- **New test `tools/walk_tf2.py`** (runs inside `build.py` before compiling): floods from the spawns with the real collision files and a 49-wide player. a21: 1%, now 91%. Picture: `build/walk_<map>.png` (red = blocked by props, blue = cut off by walls). `scratch_saved/whatblocks.py` names the model that closes a room. `tools/phy.py` reads .phy files.
- **TF2 players are 49 wide, CS2 players 32**: open doors stood in their openings. `hang` now puts leaves at 31 from the centre, outer single doors are folded flat against the wall (`school_14_wings.py`), the two foyers by the hall have doors that open inwards (`school_12_blocks.py`), kitchenette and fridge moved away from the staff bathroom door. Old sources: `maps/backup/doors_a22`.
- Built 2026-12-15: TF2 a23 (walking test on the finished bsp 91%, 0 of 32 spawns stuck) and full CS2 (0 failed, 44 spawns, 0 blocked). NOT looked at in either game, because the user had TF2 open: take CS2 pictures of the moved doors next time. Notes page still shows the old door positions (export_doors.py).
- Closed on purpose: infirmary side rooms (notes 94, 95), bathrooms (56, 57, 71). The western classroom's desk rows can only be jumped over.
The user played the CS2 version, is very impressed, and now marks changes on a private web page: https://claude.ai/artifact/RLboRcyJdr8ucMtzaAXUzm (slug c517e7ef-15f8-49a1-846f-7cac3e19b582, title "School map notes").
- **Read the notes** with the claude-artifacts tool `db_list` (collection `notes`). Each note: num, t (pin, area, draw, photo), pts in game units {x,y}, kind, text, layer, pics (asset ids), `photo` = index in `notes_page/shots.json` with `uv` on that picture, done, reply. When a note is handled: `db_write` update with `done: true` and a short `reply` (shown as "Claude: ..."). Give `ifVersion`.
- All 24 notes of 2026-12-14 are copied in `reference/user_notes_2026-12-14.md`; the user also asked to finish the areas the video missed: places without roofs, and the outer edges of the map.
- **2026-12-15 02:45: notes 25 to 95 done.** TF2 `koth_school_a21` built clean (checked by light map only, not in game). Notes page republished (84 pictures, 122 doors), all notes marked done with replies. Final full CS2 build done 02:57 (16 min, 1156 compiled, 0 failed, 0 invalid spawns), views 60 to 71 checked. Next: new notes have num > 95; still open: CS2 bot navigation (0 nav areas), TF2 decals, furniture guesses, old classroom photos. If a build is stopped with TaskStop, also end its resourcecompiler.exe: it survives and writes the same map file.
- **2026-12-15: all notes 25 to 95 are built in the sources** (list: `reference/user_notes_2026-12-15.md`). Where: foyers, reception block and the covered walk in `school_12_blocks.py` (`reception`), north block foyer in `school_11_rooms.py`, A and B block wings (one loop, B + dy -4544 = A), offices, pantry, steps, western doors, sports offices in `school_14_wings.py`, the way in from the street in `school_16_entrance.py`, shared wall helpers (`part`, `lengthwise`, `hang`, `sweep`) in `rooms.py`. Old copies: `maps/backup/notes2`. Draft checked, problems fixed (slivers under .25 units crash TF2's vbsp: `vmapedit.box` now refuses them; lights scale with the room). then (done) `bash run_all.sh koth_school_a21 <scratchpad>`, top views with mapview.py, `export_doors.py`, republish the page (all pictures), mark notes 25 to 95 done with replies.
- **In progress (2026-12-15, 00:00):** the user answered: rest of the art room wing stays blank; the timber-floored room (and the long room beside it) was a music/band practice room; the two-roofed space by the hall was boys' and girls' changing rooms. Built in `school_14_wings.py` (`changing`, `band`), draft CS2 build was stopped before it did anything, because the user wanted CS2 open: run `build.py assets` (new props!) and a build when they are done marking, views 58 to 63 show the new rooms. `tools/open_cs2.py` opens CS2 for the user with noclip on. The notes page now has a **Doors** tool and a **Walls** tool (note types door, nodoor, wall, nowall; `dir` 0 = wall runs along x, 1 = along y; `w` = width of the door: 58 single, 118 double, 90 plain opening; walls have two end points). The page knows existing doors and walls from `notes_page/plan.json`, made by `tools/export_doors.py`: run it, `notes_page/build.py` and republish index.html after every layout change.
- **The user finished marking (2026-12-15).** All notes 25 to 95 with what each needs: `reference/user_notes_2026-12-15.md`. Build them, then CS2 and TF2 `koth_school_a21`, reply on the page, re-export doors, republish.
- **Done 2026-12-14 23:20:** full CS2 build (11.6 min, 1164 compiled, 0 failed, 0 invalid spawns) and `koth_school_a20` with all 24 notes; all 58 CS2 views looked at (`reference/cs2_2026-12-14d`); notes page republished with new maps and pictures, notes marked done with replies. TF2 a20 checked only by its light map, not in game. Next: read new notes on the page (`db_list`), answers to the open questions (rest of the art room wing, annex and timber-floored room beside backstage, what was under the two roofs by the hall), old classroom photos, CS2 bot navigation (0 nav areas), TF2 decals. Whole cycle: `bash tools/run_all.sh koth_school_aNN <scratchpad>`.
- Bug found and fixed on the way: a floor laid 1 unit high buried all 11 Terrorist spawns. `check_spawns_cs2.py` now runs before every `build_cs2.py`. koth_school_a19 exists but has dark rooms and a flat lid over the spawn roof: use a20.
- Rooms are in `school_14_wings.py`, edges and the far side of the street in `school_15_edges.py`, new furniture at the end of `make_school_props.py`, 'shots_cs2.py' views 34 to 55 show them.
- Not labelled by the user, still solid or empty: west wing of the red-roofed building y -2524..-1631 and its bump x 1824..2016, front block x -545..300 (closed on purpose, note 13), annex beside backstage x -3340..-2912, the brown-floored room behind it, the two sheds x 4386..5173 and 4480.., storage buildings east.
- Page source: `notes_page/` (src.html, build.py -> index.html, img, shots). After a bigger change, render new top views with `mapview.py` and republish img and shots (files must be copied into the session folder first). Keep the db and assets declarations.
- **TF2 a17 and earlier had black ground**: without `-StaticPropPolys`, vrad treats every prop, and the baked map pieces (since a14), as a solid lump that blocks light. `build.py` now always uses `-both -StaticPropLighting -StaticPropPolys -TextureShadows`, writes a .rad file for cut-out leaves, skips the extra tf2_the_school compile, and copies the map into TF2. `koth_school_a18` has this: light map checked with `scratch_saved/lightplan.py`, the user has not confirmed it in game. Build takes 14 minutes.
**Build times (the user asked):** 17 of the 21 minutes were CS2's visibility step, not lighting (lighting uses the graphics card). `cd tools; python build_cs2.py <log> --draft` skips visibility and takes 2 minutes: use it to look at things. The full build uses coarser `visibility_hint` types (8 and 9, set in `school_13_finish.py`): visibility alone took 3 minutes on a test copy instead of 17. `--lm 4096 --q 1` is the better lighting (about 3 minutes more); at 2048 black shadow bleeds onto the ground beside the deck.
- Trees: `make_foliage_textures.py` draws cut-out twig sheets (`sprig_*`), `sprigs()` in `make_school_props.py` puts them on cards shaded as one rounded canopy. Old versions: `maps/backup/make_school_props_before_sprigs.py` and `maps/backup/props_before_sprigs`. `scratch_saved/plantsheet.py` renders plants side by side.
- `school_13_finish.py`: probes, the lighting-detail volume (toolslightmapres), ground and shelter belts at the far edges, and planters that shared coplanar walls.
- Confirmed in CS2 already: classrooms at 1200 lm look right, metal is no longer black.
## CS2 pictures: how
`tools/shots_cs2.py outdir [first [last]]` works. It needs `-tools` (otherwise the addon is not mounted) and `map_workshop the the_school`, minimises the Asset Browser, and puts the user's window size and crosshair back afterwards. Never send archived settings (such as `crosshair 0`) without restoring them: CS2 saves them to the user's Steam account. A copy of the settings is in `backup_cs2_settings`.
## Still open
The user may bring old classroom photos from home; nobody has played a9 to a16; the old test maps may only be deleted if the user says so (they never answered); CS2 bots cannot move (empty nav mesh); 119 decals are missing in TF2; the plywood library shelves are empty in the original too.
One-off helper scripts are in `tools/scratch_saved` (dump.py lists pieces in a rectangle; stray.py finds leftover blocks; lib.py compares the original and generated map in a rectangle; sheet.py and pick.py show video frames; az.py crops the aerial; part.py extracts the last section of make_school_props.py so only new props are rebuilt, run from `tools`, output `part_out.py`; final16.sh is the asset + map build). `render_views.py views.json out` renders viewpoints (PREVIEW_SAMPLES, PREVIEW_SIZE).

## State
- Source: `the.vmap` (the user's own map, only ever read) -> `tools/school_build.py` -> `the_school.vmap` -> TF2.
- **Latest TF2 map: `koth_school_a26`** (a24 is broken: the rooms between the classrooms were missing) (all outdoor areas, every stand-alone classroom block, the user's furnished rooms restored in TF2). Next name: `koth_school_a27`.
- **Last checked full CS2 build: everything up to a16, 2026-12-14 14:30**, exit 0, 732 compiled, 0 failed (20 minutes). Opened in CS2 for pictures only. Its nav mesh came out empty (0 areas), so bots cannot move: look into it. No lightmap resolution volume is set, so lighting detail is lower than it could be. Next full build due after area 15, or when asked.
- The user has not tried a9 to a13 in game: they were on their phone (2026-12-14).
- Done: 0 alignment, 1 yard, 2 hall, 3 north side and courts, 4 playground, nets and west buildings, 5 centre, 6 asphalt court and the lane beside the long building, 7 front path, lawn, driveway and street, 8 garden walk, canteen, woodchip yard, car park classroom and field sheds, 9 courtyards, sports shed walk, mural wall, timber porch, 10 street side, driveway, office and classrooms, big tree garden.
- The user approved area 6 (a9). Its three questions (painted square colours, what the white building was, gate open or shut) are unanswered. Area 7 (a10) was approved; still unanswered: which buildings really had eaves, where the ivy hedge and diagonal fence stood. Area 8 (a11) was approved; unanswered: was the white corner room the canteen, what were the field sheds. Area 9 (a12) was approved from the pictures only: the user was on their phone, has not tried it in game, and said they will come back later and add details. Ask for those details before starting interiors.

## Area 6 as built (`school_06_court.py`)
- Video route 26:06 to 35:25. The sun is in the map's +x, +y, so the north block's court side, and the long building's lane side, are in shade.
- `Side` gives each wall its own (s along, d out) coordinates; `porch`, `ramp`, `steps`, `bed` and `rail` work on any side.
- North block (y 1440..1984): concrete ramp from the west corner to a porch in bay 4, hedge bed with seats, timber-step porch in bay 8, tall flowering hedge at the east corner. South block (y 132..676): tree fern corner, porch in bay 8, glazed doors in bays 7 and 2. Long building (x 4004..4468): timber ramp and porch in bay 1, shrub bed, concrete ramp and porch in bay 8.
- South yard: lawn, concrete block wall, white weatherboard building (red roof), block building (yellow roof). The flue beside the storage shed is placed from its shadow on the aerial; its height (900) is an estimate from the video.
- Not settled: were the painted squares coloured (the aerial suggests two reddish, two greenish)? What was the white building?
- Interiors seen through windows: dartboard room 28:59, music room 29:59, workbench room 31:00 (all long building), classroom with blue chairs 34:40 (north block).

## Area 7 as built (`school_07_front.py`)
- Video 45:57 to 50:15. The map now extends south to y -8396 and the sky box is taller (1536); `vmap2vmf.py` reads the sky box size from the map.
- Front path x 1564..1948 up to the covered walkway (ramp, steps, curved cabbage-tree bed), outside walls of the front H block, lawn with trees traced from the aerial, log-edged bed, driveway with angle parks, west car park lines, street with footpath.
- Guesses to confirm: exact place of the ivy hedge and diagonal-board fence (x 1500, y -5730..-5990); neighbours' houses and the far side of the street are simple.
- Left out: parked cars, and a white object on the aerial at about (2420..2920, -5540..-5380), perhaps a bus.

## Area 8 as built (`school_08_west.py`)
- Video 35:25 to 35:54 (garden walk) and 40:14 to 44:18 (rest). The user's own `the.vmap` already had the canteen's inside (vending machines, counters) and fence outlines that match building footprints on the aerial.
- Building 11 on the overlay is a red-post classroom (x -1500..-930, y -5700..-4350) with a glass entry booth and a boarded ramp. A covered link joins it to the front corridor.
- Removed the user's two brick barrier walls at y -3616 (2279, 2280): neither the video nor the aerial shows them.
- The two long sheds at x -2912..-2460 are solid blocks around the fence outlines; nobody filmed them closely.
- Previews slow down a lot while the user plays TF2. Never start a second render while one is running; `PREVIEW_SAMPLES` lowers quality for speed.

## Area 9 as built (`school_09_courtyards.py`)
- The video never enters the courtyards. The layout (raised beds, benches, ramps) is the user's own; I added surfaces, corridor windows, red posts and trees. The front courtyard's two round trees come from the aerial.
- `prop_map.json` now turns the CS2 bench, rail, shrub, hedge and door models into shared props in TF2 (`court_bench`, `rail_128`, `shrub_viburnum`, `hedge_156`, `door_single`). The CS2 map keeps the originals.
- Sports shed walk 0:09 to 0:47, mural wall 0:56, porch 51:40 to 51:52.

## Area 10 as built (`school_10_drive.py`, and corrections in `school_07_front.py`)
- The user suggested **Google Street View** (captured with Claude in Chrome). July 2023 is best: before demolition, bare trees. Captures are in `reference/streetview`; other dates are 2008, 2009, 2012 and January 2026.
- `compare_photo.py` renders the map from a Street View position. Calibrated cameras are in `reference/views/street_view.json`. Compass heading h looks along map (-sin h, -cos h); the car stands at about y -7560 to -7650, z 128.
- From the photos: diagonal fence along the front building at y -5880 with a gap at x 668..770, white open-fronted shelter, white and green walls with benches, gates, birches, redwood, blue entrance wall and kerb gardens. The flue position was confirmed by a second bearing.
- The entrance wall reads **LIMINELLESMERE COLLEGE** ("liminal Ellesmere College"), the user's choice. Prop `sign_liminellesmere`.
- Lawns and planting behind the office and by the big tree come from the aerial only.

## Interiors (`rooms.py`, `school_11_rooms.py`)
- `Wing` hollows a solid wing: `roof`, `side` (walls with window holes and `glass_clear`), `partition`, `frames` (beams), `light` (clones one of the user's room lights). The outside skin comes from the `open_bay_*` props, which have no collision; the walls are map geometry. Swap a wing's opaque `wall_bay_*` props for these.
- From the video: long building (dartboard, music, workbench rooms) and north block sections 0 to 4.
- Guesses (`school_12_blocks.py`): rest of the north block, south block, both blocks by the hall, car park classroom, long driveway classroom. `furnish(wing, a, b, style, seed, board end, doors)` styles: rows, groups, computers, art, store, empty. Change a room by changing its line in the `rooms` list.
- Still solid: the front H block, the yard building's side wings, the red-roofed building's wings (all have complicated joined roofs: hollow them with a flat ceiling at z 176 and keep the roof), and the small driveway classroom (x 4505..5074).
- **The user furnished these rooms in `the.vmap`: library (x -544..1432, y -1312..-800), office, sports shed building, hall, canteen, both foyers. Do not rebuild or restyle them.** I once wrongly called the library solid: always check `the.vmap` first. Nothing is missing in CS2. TF2 lost the furniture because `prop_map.json` had no match, so about 50 models now have shared stand-ins with the same size and facing (props under "furnished rooms" in `make_school_props.py`).
- The converter also honours props scaled in Hammer (compiles a copy at that size) and the user's gold and sky-blue cushions (`rendercolor`). `preview.py` shows these stand-ins too.
- Still lost in TF2: 119 decals (posters, graffiti, stains), and small clutter such as food, cups and single books. The plywood library shelves are empty in the original as well.
- Interior previews need `"exposure": 1.1` in the view file; `preview.py` adds the room lights by itself.
- The user said to start on the insides now. They expect simple later changes (colours, textures) and may find old classroom photos at home: ask for them, and prefer them over guesses.

## Next
1. The user's photos and detail changes.
2. The other wings with the same system; corridor doors as in 36:22 to 37:10.

## What the user has told us
- Three umbrellas. Building sizes feel right at the current scale. Yard colours look great.
- Classroom doors: middle of the west block, towards the west end of the east block. Lawn trees north of the hall are fine.
- Four courts. The caged area is a playground, with cricket nets beside it.
- On the aerial overlay: 8 and 10 were classrooms, 9 was a storage shed they never entered. Not answered yet: 11 (beside the car park) and 12 (along the field edge).
- Nothing in the aerial photos belongs to the new school.
- Approved moving both north classroom blocks and the H11 building. **Leave the library entrance and deck where they are**, although the photo puts them about 5 m further west.
- Centre: no table tennis table. Handball court of 8 boxes (2x4) in the notch of a **U-shaped lawn of uniform width**, with both lawn-side sail poles on corners of the grass. Their drawing (`reference/centre_plan_user.png`) is from memory: a rough idea, not exact.
- Not confirmed: was the hall's south end the same as its north end (it is mirrored)? Are the hall trees tall enough? Was the hall interior right?

## Build routine for each area
1. Study: frames in `reference/walk` (named by second), the aerial mosaic, and the existing geometry.
2. Textures and props: edit `make_school_textures.py` and `make_school_props.py`, run both, then `build.py assets`.
3. Write `school_0N_name.py` with `build(M)` and add it to `school_build.py`. Helpers are in `vmapedit.py` (paint, box, beam, slab, prism, poly, resize, move, prop); `wall()` and `rail()` are in `school_03_north.py`.
4. `python school_build.py`, `python check_plants.py`, then `python compare.py ../reference/views/X.json out.png`, fix, repeat. `topview.py` compares with the aerial.
5. `python build.py map --map the_school --koth koth_school_aN`. Give the user the Copy-Item command, questions, and the next step.
6. Full CS2 build only every five areas (about 9 minutes, in the background):
   `resourcecompiler.exe -nop4 -threads 12 -fshallow -maxtextureres 256 -quiet -unbufferedio -noassert -i <the_school.vmap> -world -bakelighting -lightmapMaxResolution 2048 -lightmapVRadQuality 0 -phys -vis -nav -entities`
   For a quick check use only `-world -phys`. **Read the exit code in the output**: "task completed" does not mean the build worked.

Python: `.hammer-mcp/sidecar-venv/Scripts/python.exe`, run from `tools`.

## Pitfalls already hit
- Plants need `bakelighting 0` in CS2 (done in `M.prop`), or lighting fails with "Too many charts".
- CS2 turns FBX +90 degrees and drops pinched quads; `export_prop.py` and `build_props.py` handle and check this.
- TF2 needs VTF 7.4. It cannot scale static props.
- Cloth uses `glow` in `texture.json`, or its shaded side is black in TF2.
- No `#` comment in the middle of a one-line statement; it has silently disabled code twice.
- Two surfaces on the same plane flicker. Overlap or inset them.
- Don't run two builds at once. If the user has `the_school` open in Hammer, they must close it without saving and reopen it after each rebuild.
- The plan floor scale is about 1.55x real size and heights are about 1.3x; furniture uses 1.3.
- KOTH: spawn rooms, pickups and the point are in `add_koth.py`. The school's point is at (200, -1908), equally far from both teams.
- Grey boxes in TF2 mean a CS2 model with no entry in `prop_map.json`; add a shared prop and map it.
- `tools/patch.py`, `q.py`, `ref.py`, `info.py`, `survey*.py` are old one-off scripts. Do not run `patch.py`.

- `Map.poly` used to leave a stray block when a shape had to be flipped; fixed. `try: poly(...) except AssertionError` is now safe.
- The building at x 4577..5253, y -1969..-931 is the storage shed from area 4. Check `school_04_west.py` before adding buildings.

- TF2's "max t-junctions" limit (`waterindices` in the log) was exceeded in area 7; solved by the baked models, see TF2 limits below.
- Run `python check_plants.py` after `school_build.py`: it finds plants poking into roofs and walls. Only `hedge_block` touching the walkway posts is accepted.
- **When something clips, check the video for which object is wrong before moving things.** The user corrected this: the building by the cabbage trees has no eaves, so the roof was wrong, not the trees. `M.slide` trims a roof edge to the wall. Other roofs from the user's map still overhang (the hall, yard and library sides, and the rest of the front block): compare each with the video.

- **TF2 limits:** `vmap2vmf.py` bakes small pieces (rails, frames, trims, glass, painted lines) into models `map_the_school_NNN` (one per 1024-unit square, up to 60 pieces) and leaves hidden surfaces undrawn. That took corner points from 86% to 29% and the ambient light table from 119% to 33% in a15. Do not move them to func_brush: that adds ambient samples. Each model takes its light from one open point near it, so look for frames that are too bright or too dark in game. `build.py` prints `*** OVER A TF2 LIMIT` when something overflows.

## Housekeeping
- C: had 11 GB free. Old maps in `maps` (about 850 MB) could go, with the user's OK.
- `C:\pv` holds five stray preview images; the user was told they can delete it.
- There is no version control or backup of this folder.
- The aerial photos show the school's name. Keep it out of anything shared or published.
