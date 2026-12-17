# Breakable Glass and Working Doors Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every glass pane in the school shatters (CS2) or breaks where allowed (TF2), CS2 doors swing open with the use key (main doors start open, room doors closed), TF2 doors are fixed open or shut, and the courtyard walls of A and B blocks lose their windows.

**Architecture:** The generator (`tools/school_build.py` running `school_00` to `school_16`, finishing with `school_13_finish.py`) keeps drawing glass and doors as today; one new final pass, `tools/school_17_glass_doors.py`, turns every glass mesh into a `func_shatterglass`, every door prop into door-leaf `prop_door_rotating` entities plus a static frame, and records for each pane and door whether TF2 keeps it breakable / open. `vmap2vmf.py` reads those records when it converts to TF2. Courtyard windows are removed at their source in `school_14_wings.py`.

**Tech Stack:** Python 3 in `.hammer-mcp/sidecar-venv` (numpy, scipy, srctools), the project's `vmapedit.Map` / `dmxrw` for `.vmap` files, CS2 `resourcecompiler` via `build_cs2.py`, TF2 `vbsp/vvis/vrad` via `build.py`, Blender via `build_props.py` for models.

**Spec:** `docs/2026-12-15-glass-and-doors-design.md` (read it first; this plan argues from it).

## Global Constraints
- `the.vmap` is only ever read; all changes go through the generator scripts, `vmap2vmf.py` and `add_koth.py`.
- A block = B block shifted by y -4544: every wing change is made once in the shared loop and applies to both.
- TF2 players are 49 units wide; an open door leaf must stand clear of its opening (`rooms.hang`: leaf 31 from the centre).
- TF2 limit report (`build.py` prints "limits over 75% used") must stay "none"; edicts under 2048.
- No invisible walls in TF2: a blocked doorway is always a shut, solid door.
- No test framework is installed and none is to be installed: checks are plain Python scripts in `tools/checks/` that `assert` and print `OK`, run with `..\.hammer-mcp\sidecar-venv\Scripts\python.exe` from `tools`.
- The project is not a git repository: instead of commits, copy each file before its first change into `maps/backup/glass_doors/` (once).
- Run commands from `C:\Users\alex2\tf2-mapping\tools`. `PY` below means `../.hammer-mcp/sidecar-venv/Scripts/python.exe`.
- CS2 must be closed for builds; never send settings to CS2 without restoring them (see HANDOFF "CS2 pictures").

## Review Focus
1. A closed CS2 door that cannot open because a wall, desk or the other leaf is in its swing: the player expects every door to open fully. Test: `checks/check_door_swing.py` sweeps each leaf's arc against walls and props (Task 5).
2. A shut TF2 door with breakable glass, or a breakable classroom window, giving a way into a room that is meant to be blocked: expected, no way in. Test: `checks/check_tf2_glass.py` asserts no breakable TF2 glass lies on a wall of a blocked room (Task 6).
3. Glass that shatters but leaves an invisible collision behind or no opening to climb through: expected, a broken pane is a hole. Verified in the spike (Task 1) by walking through a broken pane in game.
4. Panes that were two-sided or doubled in a model (`pane()` draws both sides) turning into two overlapping shatter panels: expected, one pane per window. Test in Task 3: no two shatterglass entities overlap by more than 50% of their area.
5. The control point becoming unfair once rooms are shut: expected, equal walking time. Test: `add_koth.py` prints both distances; Task 7 asserts they differ by under 10%.

---

### Task 1: Spike: shatter glass and doors in CS2 (throwaway)

**Files:**
- Create (throwaway): `tools/scratch_saved/spike_glass.py`
- Create: `docs/2026-12-15-glass-spike-findings.md`

**Interfaces:**
- Produces: the findings file, which must state (a) the exact `.vmap` structure of a `func_shatterglass` entity holding a mesh (copy it from a brush entity already in the map such as `func_buyzone`, node 1806), (b) which keyvalues and which glass material work (`GlassThickness`, `GlassInFrame`, the material used), (c) whether a `func_shatterglass` with `parentname` follows a `prop_door_rotating` (cracks stay, pieces fall, collision follows), (d) the `prop_door_rotating` keyvalues that work with a model of ours (`spawnpos`, `distance`, `speed`, `opendir`, hardware/sounds), (e) frame time while 120 panes break.

- [ ] **Step 1:** Write `spike_glass.py`: load `the_school.vmap` with `vmapedit.Map`, wrap every glass mesh in B block's left wing (x -544..-32, y -672..1216) in a `func_shatterglass`, add one test door: a copy of `door_single` compiled as a dynamic model (`model_archetype = "animated_model"` or whatever resourcecompiler accepts; see `build_props.vmdl`) as `prop_door_rotating` at the wing door (-35,-129) with a glass pane parented to it; save as `maps/the_school_spike.vmap`.
- [ ] **Step 2:** Run it, then `PY build_cs2.py <scratchpad>/spike.log --draft` pointed at the spike map (add a `--map` option to `build_cs2.py` only if it has none; default stays `the_school`).
- [ ] **Step 3:** Open the spike map in CS2 (`open_cs2.py` with the map name), shoot panes, open the door, break the door glass, climb through a broken window; `net_graph`/`cl_showfps 1` while breaking all panes with grenades. Take pictures with `shots_cs2.py`-style console commands.
- [ ] **Step 4:** Write the findings file (a to e above) and show the user pictures. If (c) fails or (e) drops below 60 fps on the user's PC, stop and bring the options to the user (design: "decide together").

### Task 2: vmapedit: brush entities and doors

**Files:**
- Modify: `tools/vmapedit.py` (after `prop`, line ~24)
- Test: `tools/checks/check_vmapedit_entities.py`

**Interfaces:**
- Consumes: Task 1 findings (a) and (d).
- Produces: `Map.brush_entity(mesh_ids: list[int], classname: str, **kv) -> El` (moves the meshes under a new entity, returns it); `Map.door(model: str, pos: tuple, yaw: float, open: bool, **kv) -> El` (a `prop_door_rotating` with `spawnpos` 0/1 and the working keyvalues from the findings).

- [ ] **Step 1: Write the failing check**

```python
M=Map(f"{CS_CONTENT}/maps/the.vmap"); a=M.box((0,0,0),(10,1,10),"glass_clear"); b=M.box((20,0,0),(30,1,10),"glass_clear")
e=M.brush_entity([a["nodeID"],b["nodeID"]],"func_shatterglass",GlassThickness="0.6")
d=M.door("door_leaf_single",(100,0,32),90,open=False)
M.save(T:=SCRATCH+"/t.vmap"); N=Map(T)
E=[x for x in N.ids.values() if x.type=="CMapEntity" and x["entity_properties"].get("classname")=="func_shatterglass"]
assert len(E)==1 and len([c for c in E[0]["children"] if c.type=="CMapMesh"])==2
D=[x for x in N.ids.values() if x.type=="CMapEntity" and x["entity_properties"].get("classname")=="prop_door_rotating" and x["entity_properties"]["model"].endswith("door_leaf_single.vmdl")]
assert len(D)==1 and D[0]["entity_properties"]["spawnpos"]=="0"; print("OK")
```

- [ ] **Step 2:** Run `PY checks/check_vmapedit_entities.py`. Expected: AttributeError `brush_entity`.
- [ ] **Step 3:** Implement both methods in `vmapedit.py`, using the structure from the findings.
- [ ] **Step 4:** Run the check. Expected: `OK`.

### Task 3: Every pane becomes shatter glass (CS2), with a TF2 flag

**Files:**
- Create: `tools/school_17_glass_doors.py` with `glass(M)` (doors come in Task 5)
- Modify: `tools/school_build.py` (run `school_17_glass_doors` after `school_13_finish`)
- Modify: `tools/make_school_props.py` (models that contain panes: `glazed_screen_*`, `hall_window_*`, `pane_*`, door models' `pane(...)`/`mesh("g",...)` calls) so their glass is drawn by the generator as meshes instead
- Test: `tools/checks/check_glass.py`

**Interfaces:**
- Consumes: `Map.brush_entity` (Task 2).
- Produces: every pane is one `func_shatterglass` entity with keyvalue `tf2_breakable` = `"1"` or `"0"`, and `targetname` `glass_<n>`; helper `pane_room(M, lo, hi) -> str|None` returning the name of the blocked room a pane belongs to (rooms: `M.rooms` from `rooms.py`/`school_14_wings.py`, plus the closed-door rooms of Task 5).

- [ ] **Step 1: Write the failing check**

```python
M=Map(f"{CS_CONTENT}/maps/the_school.vmap")
glass=[i for i,e in M.ids.items() if e.type=="CMapMesh" and all("glass" in m for m in e["meshData"]["materials"])]
loose=[i for i in glass if M.par[i].type!="CMapEntity" or M.par[i]["entity_properties"]["classname"]!="func_shatterglass"]
assert not loose, f"{len(loose)} glass meshes not shatter glass"
assert not [e for e in M.ids.values() if e.type=="CMapEntity" and "breakable" in str(e["entity_properties"].get("model",""))], "Valve breakable panes left"
S=[e for e in M.ids.values() if e.type=="CMapEntity" and e["entity_properties"].get("classname")=="func_shatterglass"]
assert all(e["entity_properties"].get("tf2_breakable") in("0","1") for e in S)
assert no_overlap(S)   # no two panes share more than half their area (doubled two-sided panes)
print("OK", len(S), "panes")
```

- [ ] **Step 2:** Run `PY school_build.py` then the check. Expected: FAIL "… glass meshes not shatter glass".
- [ ] **Step 3:** Implement `glass(M)`: each glass mesh → its own `func_shatterglass`; each of the user's 61 Valve breakable props (`*_breakable.vmdl`) is removed and replaced by a glass mesh of its bounding box (thickness 1, material `glass_clear`) as shatter glass; `tf2_breakable` = `"0"` when `pane_room` returns a blocked room, else `"1"`. Move model glass into generator meshes so step 1's count covers it.
- [ ] **Step 4:** Run `PY school_build.py` and the check. Expected: `OK <n> panes` with n about 560.

### Task 4: Courtyard walls of A and B blocks have no windows

**Files:**
- Modify: `tools/school_14_wings.py` (the A/B wings loop around line 172 and the A top row around line 187: `Flat.shell` gets a `plain=("x+",)` style argument naming faces whose window bays become plain wall)
- Test: `tools/checks/check_courtyard_walls.py`

**Interfaces:**
- Consumes: nothing new.
- Produces: `Flat.shell(..., plain: tuple[str,...]=())`: window bays on those faces become `wall_bay_151_plain` / `wall_bay_166_plain` (make the 151 version in `make_school_props.py` if missing), wall inside fully lined; door bays and teal doors untouched.

- [ ] **Step 1: Write the failing check**

```python
M=Map(f"{CS_CONTENT}/maps/the_school.vmap")
def on(axis,v,r0,r1): return [e for e in M.ids.values() if e.type=="CMapEntity" and abs(e["origin"][0 if axis=="x" else 1]-v)<12 and r0<e["origin"][1 if axis=="x" else 0]<r1]
for dy in(0,-4544):
    for x in(-32,864):
        L=on("x",x,-700+dy,1220+dy); assert not [e for e in L if re.search(r"open_bay_(a|b|half|ribbed)|wall_bay_\d+_(a|b)",str(e["entity_properties"].get("model")))], (x,dy)
        assert sum("single" in str(e["entity_properties"].get("model")) or "door" in str(e["entity_properties"].get("model")) for e in L)>=4   # doors kept
L=on("y",-5344,-560,1380); assert not [e for e in L if re.search(r"open_bay_(a|b|half)",str(e["entity_properties"].get("model")))]
assert [e for e in on("y",-5728,-560,1380) if "open_bay" in str(e["entity_properties"].get("model"))]   # street side keeps its windows
print("OK")
```

- [ ] **Step 2:** Run `PY school_build.py` and the check. Expected: AssertionError at x -32.
- [ ] **Step 3:** Add `plain` to `Flat.shell` and pass `("x+",)` / `("x-",)` for the courtyard faces and `("y+",)` for the A top row.
- [ ] **Step 4:** Run `PY school_build.py`, the check (`OK`), and `PY checks/check_glass.py` (still `OK`, fewer panes).

### Task 5: Working doors in CS2

**Files:**
- Modify: `tools/make_school_props.py` (new leaf models `door_leaf_single` 56x112 from `door_single`, `door_leaf_room` and `door_leaf_hall`, `door_leaf_library` from the leaves in `doors(...)`, each hinge at the origin, glass removed; frame-only versions `room_doors_frame`, `hall_doors_wide_frame`, `hall_doors_narrow_frame`, `library_doors_frame`)
- Modify: `tools/build_props.py` (`vmdl()` writes the dynamic archetype from the findings for names starting `door_leaf_`)
- Modify: `tools/school_17_glass_doors.py` (add `doors(M)`)
- Modify: `tools/rooms.py:94-98` `hang` and `tools/school_14_wings.py` outer single doors: record each door as `(model, hinge, yaw, kind)` in `M.doorlist` instead of only placing the open leaf
- Create: `tools/checks/check_door_swing.py`, `tools/checks/check_doors.py`

**Interfaces:**
- Consumes: `Map.door` (Task 2), `M.doorlist`.
- Produces: `door_state(model: str, pos: tuple) -> "open"|"closed"|"static"` in `school_17_glass_doors.py`, the single rule both games use: `"static"` for doors on solid buildings and the doors notes 56, 57, 71, 94, 95 keep closed; `"open"` for foyer, outside corridor, hall, library, canteen, sports shed and passage doors (spec "Definitions"); `"closed"` for every classroom, office, staff room and small room door. Every door entity gets keyvalue `tf2_state` = `open`/`closed`. Door glass is a `func_shatterglass` with `parentname` = the leaf's `targetname` if the spike passed, else (spike failed and user decided) per the user's decision.

- [ ] **Step 1: Write the failing checks.** `check_doors.py`: every prop whose model matches `door_single|room_doors|hall_doors|library_doors` is gone and replaced by leaves+frame; counts of `prop_door_rotating` with `spawnpos` "1" (open) and "0" (closed) are printed and both > 0; the 2 user doors `metal_door_003_low` at (-48,-800) and (960,-800) are unchanged; the deck has 2 `door_leaf_library` leaves at y about -1312, open. `check_door_swing.py`: for every leaf, sample its arc (0 to 90 degrees in 5 degree steps, the side `opendir` allows) and assert no wall mesh or solid prop bounding box intersects it; print the offenders.
- [ ] **Step 2:** Run `PY build.py assets` (new models), `PY school_build.py`, both checks. Expected: FAIL (no `prop_door_rotating` yet).
- [ ] **Step 3:** Implement the leaf models, `doorlist`, `door_state` and `doors(M)`.
- [ ] **Step 4:** Run the three commands again. Expected: both `OK`; fix every swing offender by moving the furniture (`rooms.sweep`) or flipping the hinge side, not by shortening the swing.

### Task 6: TF2 conversion of glass and doors

**Files:**
- Modify: `tools/vmap2vmf.py` (where meshes inside entities are converted, line ~140, and the prop section line ~184-200)
- Create: `tools/checks/check_tf2_glass.py`

**Interfaces:**
- Consumes: `tf2_breakable` on shatter glass (Task 3), `tf2_state` on doors (Task 5), leaf/frame models.
- Produces: in the TF2 `.vmf`: `func_shatterglass` with `tf2_breakable` "1" → `func_breakable_surf` (glass, `fragility` 100, `surfacetype` 0) when the pane is a flat quad, else `func_breakable` with `material` 0 (glass); "0" → plain glass brush (not baked into models, so it stays visible). `prop_door_rotating` → `prop_static` of the leaf model at its open (`tf2_state` open, rotated by its open angle) or closed position, `solid` 6. Frames → `prop_static`.

- [ ] **Step 1: Write the failing check**

```python
v=VMF.parse(...koth vmf...); B=[e for e in v.entities if e["classname"] in("func_breakable_surf","func_breakable")]
assert B, "no breakable glass in TF2"
assert not [e for e in v.entities if e["classname"] in("func_shatterglass","prop_door_rotating")]
blocked=blocked_rooms()          # rooms behind tf2_state closed doors, from the CS2 map
assert not [e for e in B if on_wall_of(e,blocked)], "breakable glass into a blocked room"
assert edicts(v)<1900; print("OK",len(B))
```

- [ ] **Step 2:** Convert a test copy: `PY vmap2vmf.py <the_school.vmap> ../build/tf2_t.vmf`, `PY add_koth.py ../build/tf2_t.vmf ../build/koth_t.vmf`, run the check. Expected: FAIL "no breakable glass".
- [ ] **Step 3:** Implement the conversions.
- [ ] **Step 4:** Run the same commands. Expected: `OK <n>`; `COLLISION WRONG` must not appear.

### Task 7: TF2 layout stays fair and walkable

**Files:**
- Modify: `tools/walk_tf2.py` (read the blocked rooms from the `.vmf`: areas behind closed door statics; threshold 85% applies to the rest)
- Modify: `tools/add_koth.py` (lines 47-49: if the two walking distances to the point differ by 10% or more, search point positions in the courtyard x -200..600 as the non-school branch does, then re-check spawn exits and pickups are reachable)

**Interfaces:**
- Consumes: the TF2 `.vmf` from Task 6.
- Produces: `walk_tf2.py` exit code 1 when a spawn is stuck, the point unreachable, or open areas below 85%; `add_koth.py` prints `point: red <d> blu <d>`.

- [ ] **Step 1:** Run `PY walk_tf2.py ../build/koth_t ../build/walk_t`; note the result (expected: open-area share drops because rooms are shut; the check must not count shut rooms).
- [ ] **Step 2:** Change `walk_tf2.py` so shut rooms are excluded, and `add_koth.py` so the point moves when unfair. Assert in `add_koth.py`: `abs(red-blu)/max(red,blu) < .10`, and every `item_*` and spawn is reachable.
- [ ] **Step 3:** Re-run conversion, `add_koth.py` and `walk_tf2.py`. Expected: distances within 10%, `walk_tf2` exit 0.

### Task 8: Full builds, pictures, notes page, handoff

**Files:**
- Modify: `tools/shots_cs2.py` (new views after index 83: a broken window, an open and a closed classroom door, door glass broken, courtyard wall of B block)
- Modify: `HANDOFF.md`, `README.md` (new pass `school_17`, checks folder)

- [ ] **Step 1:** `bash run_all.sh koth_school_a24 <scratchpad>` with CS2 and TF2 closed. Expected: CS2 `0 failed`, `spawns … blocked 0`; TF2 `problems: none`, `limits over 75% used: none`, walking test passes, `copied into TF2 maps: koth_school_a24.bsp`.
- [ ] **Step 2:** Look at the new CS2 views and the old views 0-83 for frames without glass or doors that look wrong; fix and rebuild if needed.
- [ ] **Step 3:** `PY export_doors.py`, `notes_page/build.py`, republish the notes page (doors changed).
- [ ] **Step 4:** Update HANDOFF.md and README.md; send the user the pictures and tell them TF2 map name a24.
