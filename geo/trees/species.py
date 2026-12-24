"""Botanic or common names -> our model keys (docs/notes/forest.md), and what each key is."""
import re
EVER = {"norway_spruce", "white_pine", "austrian_pine", "hemlock", "arborvitae", "yew", "boxwood", "rhododendron"}
KEYS = ["red_oak", "crabapple", "norway_spruce", "white_pine", "austrian_pine", "red_maple", "sugar_maple", "norway_maple", "honeylocust", "london_plane", "hemlock",
        "arborvitae", "elm", "linden", "pin_oak", "cherry", "birch", "ginkgo", "ash_walnut", "beech", "magnolia"]
RULES = [  # first match wins; regex on "botanic common", lower case
 (r"quercus (palustris|bicolor|imbricaria|phellos|lyrata)|pin oak|swamp white|shingle oak|willow oak", "pin_oak"),
 (r"quercus|oak(?!leaf)", "red_oak"),
 (r"malus|crab|crataeg|hawthorn|cornus|dogwood|cercis|redbud|amelan|serviceb|syringa|lilac|viburnum|hamamel|cotinus|smoke ?tree|sorbus|mountain.?ash|chionanth|fringe|halesia|stewartia|koelreut|goldenrain|aralia|euonymus|forsythia|styrax|oxydend|lagerst|heptacod|maackia|elaeagn|rose-of|rhamnus|sambucus|ptelea|asimina|franklinia|parrotia|corylus|hazelnut|laburnum|syring|apple", "crabapple"),
 (r"magnolia grandiflora|southern magnolia", "magnolia"), (r"magnolia", "magnolia"),
 (r"prunus serotina|black cherry", "ash_walnut"), (r"prunus|cherry|plum|pyrus|pear|peach|apricot", "cherry"),
 (r"tsuga|hemlock", "hemlock"), (r"pinus (strobus|flexilis|cembra|parviflora|koraiensis|monticola|wallichiana|peuce)|white pine|limber pine", "white_pine"), (r"pinus|\bpine\b", "austrian_pine"),
 (r"picea|abies|spruce|\bfir\b|pseudotsuga|cedrus|cryptomeria", "norway_spruce"),
 (r"thuja|juniper|chamaecy|arborvit|cypress(?!.*bald)|taxus|\byew\b|ilex|holly|white cedar|cupress|sciadopitys|microbiota", "arborvitae"),
 (r"metaseq|taxodium|larix|larch|redwood|bald", "ginkgo_c"),
 (r"acer (rubrum|x freemanii|saccharinum|freemanii)|red maple|freeman|silver maple|autumn blaze|armstrong|amrstrong|gerling", "red_maple"),
 (r"acer (saccharum|nigrum)|sugar maple|sugar cone|legacy|green mountain", "sugar_maple"),
 (r"acer (palmatum|griseum|tataricum|ginnala|buergerianum|pensylv|triflorum|pseudosieb|japonicum|truncatum|circinatum|mandshuricum|spicatum)|japanese maple|amur maple|paperbark", "crabapple"),
 (r"acer|maple", "norway_maple"),
 (r"gleditsia|honey ?locust|gymnoclad|coffee|robinia|locust|styphnolob|sophora|pagoda|albizia|cladrastis|yellowwood", "honeylocust"),
 (r"platan|sycamore|plane", "london_plane"),
 (r"ulmus|elm|zelkova|celtis|hackberry", "elm"),
 (r"tilia|linden|basswood|aesculus|chestnut|buckeye|catalpa|cercidiphyllum|katsura|liriodend|tulip|paulown|davidia|liquidamb|sweetgum|nyssa|tupelo|morus|mulberry|populus deltoides|cottonwood|eucommia|idesia", "linden"),
 (r"betula|birch|populus|aspen|poplar", "birch"),
 (r"ginkgo", "ginkgo"),
 (r"fraxinus|\bash\b|juglans|walnut|carya|hickory|pecan|ailanthus|pterocarya|phellodend|corktree|toona|butternut|rhus|tree of heaven|xanthocer", "ash_walnut"),
 (r"fagus|beech|carpinus|ostrya|hornbeam|hophorn", "beech"),
 (r"salix|willow", "willow"), (r"rhododend|azalea", "crabapple"),
]
FIX = {"ginkgo_c": "norway_spruce", "willow": "elm"}          # deciduous conifers and willows have no model of their own
def key(bot, com=""):
    """Returns (model key, exact group). The group keeps deciduous conifers and willows apart."""
    s = (bot+" "+com).lower()
    for r, k in RULES:
        if re.search(r, s): return FIX.get(k, k), k
    return ("norway_spruce", "conifer") if "evergreen" in s or "conif" in s else ("red_maple", "other")
if __name__ == "__main__":
    import collections, inv
    c = collections.Counter(); un = collections.Counter()
    for a in inv.load():
        k = key(a["bot"], a["com"]); c[k] += 1
        if k[1] in ("other", "conifer"): un[a["bot"]+"|"+a["com"]] += 1
    print(c.most_common()); print(un.most_common(60))
