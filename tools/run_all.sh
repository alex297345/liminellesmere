#!/bin/bash
# full CS2 build, all pictures, then the TF2 map.  bash run_all.sh koth_name scratch_dir
PY=../.hammer-mcp/sidecar-venv/Scripts/python.exe; S="$2"
tasklist | grep -iE "cs2.exe" && { echo "CS2 OPEN: close it first"; exit 1; }
$PY build_cs2.py "$S/cs2.log" --q 1; date
if tasklist | grep -qiE "cs2.exe|tf_win64"; then echo "GAME OPEN, no pictures"; else rm -rf "$S/z1"; timeout 900 $PY -u shots_cs2.py "$S/z1" 2>&1 | tail -2 | cut -c1-150; $PY "$S/contact.py" "$S" "$S/z1"; grep -c "Invalid .* spawnpoint" "/e/SteamLibrary/steamapps/common/Counter-Strike Global Offensive/game/csgo/console.log"; fi
$PY build.py map --map the_school --koth "$1" > "$S/map.log" 2>&1; echo "tf2 $?"; grep -E "MISSING|FINAL|bad spawns|problems|limits|OVER|packed|copied|done in|FAILED|Error|Trace" "$S/map.log" | grep -v import | cut -c1-260; $PY scratch_saved/lightplan.py "../maps/$1.bsp" "$S/rad/last.png"; date
