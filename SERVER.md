# Putting the school on a server: what the server session needs to know

Written 2026-12-17. Project folder: `C:\Users\alex2\tf2-mapping`. Map building happens in another session (`HANDOFF.md`); this file is only about hosting.
Items marked **CHECK** were not tested or come from general knowledge: confirm them before relying on them.

## Ask the user first
1. Which game is the server for: CS2, TF2 or both? They are separate server programs.
2. Where does it run: a rented game host (which one?), their own machine, or a VPS? Windows or Linux? What access is there (control panel, FTP, SSH)?
3. Who plays: friends only or public? How many players? Are bots wanted?
Publishing to the Workshop, accepting Steam's terms, creating server login tokens and opening ports are the user's own steps. Never ask for tokens or passwords in chat.

## TF2: ready to copy
| File (in `release\tf2`) | Mode | Size |
|---|---|---|
| `koth_school_a37.bsp` | King of the Hill | about 79 MB |
| `cp_school_a2.bsp` | 3-point control points | about 79 MB |

- Each map is ONE file. All custom models, textures and light data are packed inside; nothing else has to be uploaded. It goes in the server's `tf/maps/`.
- These copies are compressed with TF2's own tool (`bspzip -repack -compress`). The ones in the user's own TF2 folder are the same maps at 394 MB: do not upload those. Both compressed copies were opened in TF2 on 2026-12-18 and looked right (on a home PC, not on a server).
- Players must download the map. At this size use FastDL: a web address holding `maps/<name>.bsp.bz2` (also made in `release\tf2`) with `sv_downloadurl "https://.../"` and `sv_allowdownload 1`. **CHECK**: the game's built-in download is very slow and limited in size (commonly 64 MB), so do not rely on it. The other way is the TF2 Steam Workshop.
- Never replace a map under the same name: players who have the old file get a "map differs" error. Each new version gets a new number (a37, a2...).
- Mode is decided by what is in the map. No special settings are needed. Suggested size 12 to 24 players; 32 spawn points (16 a team).
- `sv_lan 1` is in the user's launcher (`play_school_in_tf2.bat`) only because it stops a "Invalid STEAM UserID Ticket" kick on a home test server. A real server must NOT use it.
- Bots: no navigation file exists for any version. `nav_generate` on a map this size could take very long (**CHECK**).

## CS2: needs one more step before it can be hosted
- Map name `the_school`, addon name `the`. Built file: `E:\SteamLibrary\steamapps\common\Counter-Strike Global Offensive\game\csgo_addons\the\maps\the_school.vpk` (100 MB).
- **That file alone is NOT enough.** It has the map's geometry and lighting but none of our own models, textures or the minimap. Those are loose in the addon folder (`materials`, `models`, `panorama`, `resource`). A server or player with only the .vpk would see missing models and textures.
- `tools/release_cs2.py` makes one file with everything inside (`release/cs2/the_school.vpk`, 266 MB): it opened in plain CS2 on 2026-12-18 from `game/csgo/maps` with `map the_school`. Good for friends looking round on their own PC; for a server the Workshop way below still holds.
- CS2 servers get custom maps from the Steam Workshop. DatHost's guide says CS2 does not use FastDL or uploaded map files, that the server downloads the map by its Workshop ID, and that players are asked to accept the download when they join. Commands: `host_workshop_map <id>`, or `host_workshop_collection <id>` (a collection must be public). Several guides say the server must also start on an official map (`+map de_dust2`) and have a Steam game server login token (`+sv_setsteamaccount`).
- So the order is: the user publishes the addon from CS2's Workshop Tools, then the server is given the Workshop ID. **CHECK** whether "unlisted" works for a server (not confirmed; private does not).
- **Publish from a clean addon, not from `the` as it is.** `the` also holds the user's original map (`the.vpk`), three `untitled_*` tests, about 1 GB of lighting cache (`_vrad3`) and round backups. Copy only what the_school needs into a new addon (about 100 MB map + 193 MB materials + 13 MB models + minimap). Do not delete anything from `the`.
- After publishing, test as a stranger would: subscribe on another account or machine, or look inside the downloaded file for `materials/shared`, `models/shared` and `panorama/images/overheadmaps/the_school_radar_psd.vtex_c` with `resource/overviews/the_school.txt`.
- Mode: bomb defusal (2 bomb sites, 2 buy zones). Spawns: 11 T, 10 CT, 11 deathmatch. More than 10 a side needs more spawns: ask the map session.
- **Bots cannot move**: the map has no usable bot navigation. Set `bot_quota 0`. Building it takes hours; the user said "not yet".
- Players already on an old version get the update from the Workshop when the user publishes again.

## Both
- The map is still being changed most days. Suggest a private or friends-only test first.
- The sign in the map says "Liminellesmere College", a changed name. The real school is named in the project notes only: do not put it in a public title or description unless the user asks.
- If a map has to change (spawns, size, modes, textures), do not edit the .bsp or .vpk. Write down what is needed for the map session.

## Making new server copies
TF2, after a new build: `cd tools`, then `..\.hammer-mcp\sidecar-venv\Scripts\python.exe release_tf2.py koth_school_aNN cp_school_aN`
