"""Ground classes. The number is the value stored in surface.tif, surface.bin and the terrain tiles. Never renumber; add at the end.
(id, name, engine Surface, hard paving?, mean linear albedo in high summer)"""
C = [
 (0,  "none",        "grass", 0, (.09, .11, .05)),
 (1,  "lawn",        "grass", 0, (.060, .095, .030)),   # mown campus grass
 (2,  "rough",       "grass", 0, (.080, .105, .042)),   # rough, long or sparse grass on banks and verges
 (3,  "meadow",      "grass", 0, (.110, .115, .055)),   # tall field grass
 (4,  "woodland",    "dirt",  0, (.095, .075, .050)),   # leaf litter and duff under trees
 (5,  "bed",         "dirt",  0, (.070, .050, .035)),   # mulched planting bed, ground cover, shrubs
 (6,  "dirt",        "dirt",  0, (.160, .120, .085)),   # bare earth, worn ground
 (7,  "rock",        "stone", 0, (.150, .145, .135)),   # gorge walls, ledges, bare creek bed
 (8,  "gravel",      "path",  1, (.260, .250, .230)),
 (9,  "concrete",    "path",  1, (.360, .340, .305)),   # broom-finished concrete walk
 (10, "asphaltpath", "path",  1, (.130, .127, .122)),
 (11, "road",        "road",  1, (.095, .094, .092)),
 (12, "parking",     "road",  1, (.105, .104, .102)),
 (13, "brick",       "path",  1, (.200, .105, .075)),   # brick or red clay paver
 (14, "bluestone",   "stone", 1, (.210, .215, .220)),   # bluestone and other flagstone
 (15, "slab",        "road",  1, (.330, .315, .290)),   # heavy concrete: docks, bus pads, plates
 (16, "turf",        "grass", 0, (.045, .085, .035)),   # artificial turf
 (17, "track",       "path",  1, (.230, .075, .055)),   # running track rubber
 (18, "court",       "path",  1, (.080, .130, .120)),   # tennis and ball courts
 (19, "infield",     "dirt",  0, (.260, .165, .110)),   # baseball clay
 (20, "sand",        "dirt",  0, (.480, .420, .330)),
 (21, "green",       "grass", 0, (.060, .110, .035)),   # golf greens and tees
 (22, "water",       "water", 0, (.030, .040, .035)),
 (23, "building",    "stone", 1, (.200, .200, .200)),   # under a building footprint
 (24, "steps",       "stone", 1, (.300, .290, .270)),   # footprint of a built staircase
 (25, "deck",        "wood",  1, (.200, .160, .120)),
 (26, "crop",        "dirt",  0, (.130, .105, .070)),   # tilled or planted research field
 (27, "paver",       "path",  1, (.270, .255, .235)),   # grey concrete unit paving
]
ID = {n: i for i, n, *_ in C}; NAME = {i: n for i, n, *_ in C}; HARD = {i for i, _, _, h, _ in C if h}; ALB = {i: a for i, _, _, _, a in C}
VEG = {ID[n] for n in ("lawn", "rough", "meadow", "green")}
if __name__ == "__main__":
    import json, os
    o = os.path.expanduser("~/far-above/web/public/gen/ground"); os.makedirs(o, exist_ok=True)
    json.dump([dict(id=i, name=n, surface=s, hard=bool(h), albedo=a) for i, n, s, h, a in C], open(o+"/classes.json", "w"), indent=1)
