# Breakable glass and working doors: design (2026-12-15)

Project: the user's recreation of a demolished school (Ellesmere College, NZ) as a CS2 map and a TF2 koth map, built from their own CS2 map `the.vmap` by the Python pipeline in `tools/` (see `HANDOFF.md` and `README.md`). Accuracy to the real place comes first; the user checks every step in game.

## Intent
- **Glass** is for realism and looks: shooting a window should shatter it convincingly. A broken window is a real way in, a noisy shortcut that competes with the doors (user's words).
- **Doors change how a CS2 match plays**: main doors start open so main routes are clear; classroom doors start closed and must be opened (taking time and making noise).
- The user's original map had both (about 110 breakable glass pieces and 4 working doors); later generated additions replaced or skipped them, and everything added since (about 500 panes, every door) is solid and fixed. TF2 has never had either.

## Goals
1. CS2: every window pane in the map is CS2's procedural shattering glass (`func_shatterglass`): cracks where shot, falls out, leaves the frame open so players can climb through.
2. CS2: doors swing with the use key (`prop_door_rotating`), made from the project's own door models. Main doors start open, all others start closed.
3. TF2: glass players can reach outside classrooms breaks (`func_breakable_surf` or `func_breakable` glass); classroom windows do not.
4. TF2: no moving doors. Main doors are fixed open; classroom (and office, staff room, small room) doors are fixed shut and solid, so those rooms are blocked off in TF2.
5. Both games: the courtyard-facing walls of A and B blocks have no windows (user correction, they did not exist): the classroom wings at x = -32 and x = 864 (B block y -700..1220, A block the same shifted by y -4544), and the top row of A block (offices and staff room) on its courtyard side y = -5344. These become plain wall; the doors in those walls stay. Windows on the outer sides of the wings and on the street side of A block's top row (y -5728) stay.

## Non-goals
- CS2 bots (the nav mesh is still empty; separate task).
- New doors or windows that are not already in the map, apart from goal 5's removals.
- Locked or keyed doors in CS2.

## Anti-goals (would be a failure even if it works)
- Invisible walls in TF2 (the user just had a map full of them). Every blocked TF2 doorway must look closed: a shut door, never an open doorway with a clip brush.
- Frames that no longer line up with the glass, or glass that looks different from today's glass before it is shot.
- CS2 or TF2 slowing down noticeably when many panes break.
- Regressions of the walking fix: `tools/walk_tf2.py` must still pass for everything that is meant to be reachable.

## Definitions (the user agreed to these)
- **Main doors (start open in CS2, fixed open in TF2):** foyer double doors, outside doors into corridors and hallways, hall doors (`hall_doors_wide`, `hall_doors_narrow`), library doors (`library_doors`, including the two on the deck that replaced the user's original working metal doors), passage doors such as the double doors to the hall (note 72).
- **Closed doors (start closed in CS2, fixed shut in TF2):** every classroom, office, staff room and small room door, inside or outside: `door_single` and scaled copies placed by `rooms.hang`, the outer single doors of the wings (`school_14_wings.py` Flat.shell, currently folded flat against the wall), the "back" doors and side doors in `school_14_wings.py` lines ~217 and ~220, the single doors of the bathrooms, sports offices and changing rooms.
- Doors the user already asked to be closed and blocked (infirmary side rooms notes 94 and 95, bathrooms notes 56, 57, 71) stay shut in both games; in CS2 they also stay non-opening (static).

## Constraints
- `the.vmap` is only ever read. Everything is done by the generator scripts (`school_build.py` runs `school_00` to `school_16`) and the converter (`vmap2vmf.py`) and `add_koth.py`.
- Each change needs a full CS2 build (~16 min) and a TF2 build (~20 min); use `build_cs2.py --draft` while iterating.
- TF2 limits: edicts (2048) and brush entities; glass that breaks cannot be baked into the models that `vmap2vmf.bake` makes, so it must stay as brushes. Count before building and keep the TF2 limit report under 75%.
- TF2 players are 49 units wide (CS2 32): an open CS2 door must not stand in a doorway (see `rooms.hang`, leaf at 31 from the centre).
- The CS2 `prop_door_rotating` needs a model compiled as a dynamic prop with collision and a hinge at its origin; the shared door models are currently static props (`build_props.py`, `make_school_props.py` `doors(...)` and `door_single`).
- The A and B blocks are the same building twice (A = B with y -4544): every change to one is mirrored.

## Approaches (glass in CS2; the user chose A)
- **A. `func_shatterglass` on the existing panes (chosen).** Each glass mesh the generator already draws becomes a shatter-glass entity: it fits every window exactly and cracks progressively. Unknown: the cost of about 500 of them. Mitigation: a performance spike first (below).
- B. Valve's breakable shop-front models, as in the user's original. Proven, but fixed sizes do not fit the 151/166 bays, half windows and door panels; frames line up worse and panes break all at once.
- Doors and TF2 had one sensible way each: own door models as `prop_door_rotating` in CS2 (Valve's look out of place); TF2 doors as static solid props; TF2 glass as TF2 breakable brushes, classroom windows non-breakable.

## Design
1. **Spike first (throwaway):** put `func_shatterglass` on all panes of one classroom block in a draft CS2 build; break many at once and watch the frame rate. Also confirm the panes still render the same before they are shot, and that a broken frame can be climbed through. If cost is too high, bring options back to the user (e.g. only exterior panes shatter) before going on.
2. **Glass in the generator:** wherever the generator makes a glass pane (`rooms.py` window bays and foyers, `school_14_wings.py` holes, glazed screens, hall windows, door glass), tag it so it becomes a shatter-glass entity in CS2. Panes inside props (`glazed_screen_*`, `hall_window_*`, `pane_*` models) need to become meshes or be replaced by meshes. The 36 deck panes and the porch glass at x -1800..-1576 that replaced the user's breakable pieces are covered by this.
3. **Courtyard walls (goal 5):** in `school_14_wings.py` Flat.shell / the A-B wings loop and the A top row, courtyard-side window bays become a plain wall bay (existing `wall_bay_*_plain` or `cream_panel` wall), keeping door bays and teal doors where the notes put them.
4. **Doors in CS2:** make dynamic versions of `door_single` and the double doors (`room_doors`, `hall_doors_*`, `library_doors`) with the hinge at the origin; every placed door becomes `prop_door_rotating` with open/closed state per the definitions. Closed doors sit in their frames (not folded back). Bring back the user's 2 original working doors at the deck as the library doors there (main, open).
5. **TF2 conversion:** `vmap2vmf.py` turns `prop_door_rotating` into a static prop in its starting state (open or shut) with collision; shatter glass becomes `func_breakable_surf` outside classrooms and plain (unbreakable) glass inside or facing classrooms. Classroom = any room behind a closed door.
6. **Checks:** `walk_tf2.py` gets a list of rooms that are meant to be blocked so its threshold still means something; a CS2 check that every `prop_door_rotating` can swing without hitting walls or furniture; TF2 limit report; pictures of open and closed doors and broken glass in both games for the user.

## Left to the builder
- Exact entity settings (glass thickness, health, door speed and sounds), how the door models are made dynamic, which TF2 glass entity type, and how the generator tags panes.
- Order of work after the spike, and when to run full builds.

## Settled after the builder check (my calls, for the user to check)
- **Glass in doors that swing (the user wants it to shatter):** `func_shatterglass` accepts a parent, so the door glass becomes a shatter-glass mesh parented to its `prop_door_rotating` (door models lose their own glass). The spike tests this first: cracks stay on the pane while the door swings, pieces fall properly, collision follows the door. If it fails, show the user what goes wrong and decide together. In TF2 doors do not move: door glass is breakable, except in doors that are fixed shut (classrooms etc.), where it is plain glass.
- **The user's own 61 remaining Valve breakable panes** (hall and canteen area x -1900..-1200 y -2700..-1700, library front x 700..1500 y -1300..-1000, the covered link x 2000..2800 y -5000..-4300) **are replaced by shatter glass of the same size and place (user's decision)**, so all glass looks and breaks the same way. The **2 remaining working doors** (`metal_door_003_low` at (-48,-800) and (960,-800)) stay as the user made them in CS2 and become static props in their starting state in TF2. The other 2 original doors were replaced by `library_doors` on the deck (accuracy, from the video); those become working library doors, main, open.
- **TF2 balance (user's decision):** if blocking rooms makes the control point unfair (walking distance from each team, as `add_koth.py` measures it) or puts a spawn exit or pickup in a blocked room, move the point, spawns or pickups until it is fair again.
- **Furnished buildings that are not classrooms** (canteen, hall, library, sports shed): main doors, open in both games (my proposal; the user did not object yet).
- **Scope of "every pane"** is every glass pane any generator script makes (`school_02`, `05` to `16`, `rooms.py`), not only the two files named in Design step 2.
- **Doors on buildings that are still solid inside** (unlabelled wings, annex, sheds, the front block closed on purpose, note 13) stay static and closed in both games.
