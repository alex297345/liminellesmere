"""Builds the_school.vmap from the.vmap by applying each finished area. the.vmap is only read."""
from vmapedit import *; from paths import *; import school_00_align, school_01_yard, school_02_hall, school_03_north, school_04_west, school_05_centre, school_06_court, school_07_front, school_08_west, school_09_courtyards, school_10_drive, school_11_rooms, school_12_blocks, school_13_finish, school_14_wings, school_15_edges, school_16_entrance, school_17_glass_doors, school_18_notes
M=Map(f"{CS_CONTENT}/maps/the.vmap")
for a in(school_00_align,school_01_yard,school_02_hall,school_03_north,school_04_west,school_05_centre,school_06_court,school_07_front,school_08_west,school_09_courtyards,school_10_drive,school_11_rooms,school_12_blocks,school_14_wings,school_15_edges,school_16_entrance,school_18_notes,school_13_finish,school_17_glass_doors): a.build(M)
out=f"{CS_CONTENT}/maps/the_school.vmap"; M.save(out); load(out); print(M.log,"| re-read ok")
