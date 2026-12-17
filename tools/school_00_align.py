"""Step 0: shift three buildings to where the 2024 aerial photo puts them (approved by the user)."""
P=lambda X,Y:(437.5-(X-1072)*5.83,194+(Y-1371)*5.83)                                # aerial mosaic pixel -> map position
WEST,EAST,H11=(291,-169),(122,-175),(163,-192)
def build(M):
    M.move(M.within(-2470,-800,2400,3000),*WEST); M.move(M.within(130,1770,2400,3000),*EAST); M.move(M.within(1740,2760,-4850,-3960),*H11)
