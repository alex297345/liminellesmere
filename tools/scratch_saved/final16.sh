$PY build.py assets > $S/as.log 2>&1; echo assets $?; grep -iE "mismatch|WRONG|FAILED|[1-9][0-9]* failed|MISSING" $S/as.log | head -8 | cut -c1-300; tail -1 $S/as.log
$PY build.py map --map the_school --koth koth_school_a16 > $S/map.log 2>&1; echo map $?; grep -E "MISSING|point:|FINAL|bad spawns|problems|limits|packed|done in|prop map|lights" $S/map.log | cut -c1-260; ls -la ../maps/koth_school_a16.bsp
grep -E "^(brushes|faces |vertexes|waterindices|models|entdata)" ../maps/koth_school_a16.log | tail -6; grep -oE "hidden faces not drawn': [0-9]+|props swapped': [0-9]+|stand-ins': [0-9]+" $S/map.log
grep -oE "sizes made for scaled props.: [0-9]+|.*failed.*|.*FAILED.*" $S/map.log | head
