"""What is known about particular buildings: type, period, walls, windows. Hand-made landmarks are not listed, they hide the automatic version anyway.
Keys go to masonry.hall / block / houses.house ("as"). `sure`: False marks what I remember only roughly; the aerial colour then decides about the wall."""
import re
RED, OLD, BUFF, BROWN, ORANGE = ("brick_red_new", (1, 1, 1)), ("brick_red_old", (1, 1, 1)), ("brick_buff", (1, 1, 1)), ("brick_brown", (1, 1, 1)), ("brick_orange", (1, 1, 1))
STONE, ROCK, LIME, PRE = ("llenroc_ashlar", (1, 1, 1)), ("llenroc_rockface", (1, 1, 1)), ("limestone_panel", (1, 1, 1)), ("concrete_precast", (1, 1, 1))
H = lambda period, wall=None, **k: dict({"as": "hall", "period": period}, **({"wall": wall} if wall else {}), **k)
B = lambda **k: dict({"as": "block"}, **k)
GLASSY = dict(bay=3.2, W=2.95, H=3.1, sill=.35, H0=3.4, dark=True)
K = {
 # Collegetown
 "breazzano-center": H("new", ("metal_panel_grey", (.45, .47, .5)), **GLASSY, panel="#2c3338"), "the-student-agencies-building": H("new", ("metal_panel_grey", (.6, .62, .64)), **GLASSY, panel="#39444a"),
 "312-college-ave": B(year=1984, wall=("brick_red_new", (.86, .84, .86)), style="pair", shop=False), "eddygate-apartments": B(year=1986, wall=("stucco", "#cdb79a"), accent=("brick_red_new", (.95, .95, .95)), style="pair", shop=True),
 "collegetown-crossing": B(year=2016, wall=("brick_brown", (1.05, 1, .98)), accent=("metal_panel_grey", (.8, .82, .84)), style="big", shop=True), "ithaca-fire-department-east-hill-fire-station": H("mid", RED, ribbon=False), "st-luke-lutheran-church": H("gothic", STONE, nx=2, W=1.1, H=2.6, gfh=7, h=5), "schuyler-house": H("georgian", OLD),
 "dryden-rd-garage": {"as": "parking"}, "hoy-road-garage": {"as": "parking"}, "seneca-street-garage": {"as": "parking"}, "green-street-parking-garage": {"as": "parking"}, "cayuga-street-parking-garage": {"as": "parking"},
 # Collegetown Terrace, 2012 to 2014: long curved blocks in white, greys and a warm wood tone, wide windows
 **{s: B(year=2013, wall=("enamel_panel", w), accent=("wood_cladding" if a == "wood" else "enamel_panel", "#8a5a35" if a == "wood" else a), style="big", shop=False) for s, w, a in (("120-valentine", "#d9dad6", "#5d666b"), ("112-valentine", "#d9dad6", "wood"), ("106-valentine", "#c9ccca", "#5d666b"), ("113-valentine", "#d9dad6", "#b08a3a"), ("quarry-arms", "#cfd2cf", "wood"), ("111", "#d9dad6", "#5d666b"), ("109", "#c9ccca", "wood"))},
 **{s: B(year=2012, wall=("enamel_panel", w), accent=("enamel_panel", a), style="big", shop=False) for s, w, a in (("905", "#d6d8d4", "#6c7478"), ("911", "#8f979a", "#d6d8d4"), ("915", "#d6d8d4", "#a88338"), ("901", "#8f979a", "#d6d8d4"), ("715", "#d6d8d4", "#6c7478"), ("703", "#d6d8d4", "#a88338"), ("707", "#8f979a", "#d6d8d4"), ("711", "#d6d8d4", "#6c7478"), ("801", "#d6d8d4", "#a88338"), ("805", "#8f979a", "#d6d8d4"), ("809", "#d6d8d4", "#6c7478"))},
 # North Campus
 **{f"townhouse-{c}": {"as": "house", "style": "Townhouse", "year": 1989, "body": p} for c, p in zip("abcdefgh", ["#a9b0b3", "#8f9a9c", "#b7b3a6", "#a9b0b3", "#8f9a9c", "#b7b3a6", "#a9b0b3", "#8f9a9c"])}, "townhouse-community-center": {"as": "house", "style": "Townhouse", "year": 1989, "body": "#a9b0b3"},
 **{f"hasbrouck-apts-{i}": H("mid", ("brick_red_new", (.9, .85, .85)), ribbon=False, bay=3.4, W=2.1, H=1.35, sill=.9, gfh=2.8, h=2.75, panel="#d8d3c4", sash="#e4e2da", dark=False) for i in range(1, 30)},
 **{s: H("mid", ("brick_brown", (1.15, 1.02, .95)), ribbon=False, bay=2.9, W=1.35, H=1.5, sill=.8, gfh=3., h=2.85, dark=True) for s in ("just-about-music-jam", "ujamaa-residential-college", "jerome-holland-international-living-center", "low-rise-6", "low-rise-7", "george-jameson-hall", "high-rise-5")},
 **{s: H("georgian", ("brick_red_new", (.97, .95, .95)), W=1.5, H=1.75, bay=3.1, roof="standing_seam") for s in ("kay-hall", "bauer-hall", "court-hall")}, "ecology-house": H("mid", RED, ribbon=False, bay=3.6, W=2.2, H=1.4, sill=.85, gfh=2.8, h=2.8),
 # Ag Quad and east
 "riley-robb-hall": H("mid", ("brick_buff", (1.02, 1, .96)), ribbon=False, bay=3.0, W=1.9, H=1.9, dark=False), "wing-hall": H("early", ("brick_buff", (.95, .92, .88))), "stocking-hall": H("new", BUFF, bay=3.4, W=2.2), "morrison-hall": H("mid", ("brick_red_new", (.9, .88, .88)), ribbon=True, panel="#b9b4a6"), "boyce-thompson-institute": H("brutal", ("brick_brown", (1.6, 1.5, 1.4)), bay=3.4, W=2.6, H=1.5), "computing-and-communications-center": H("early", BUFF), "vet-medical-center": H("new", ("brick_brown", (1.25, 1.1, 1.05)), bay=3.6, W=2.1), "vet-research-tower": H("brutal", PRE, bay=3.2, W=1.4), "schurman-hall": H("mid", ("brick_buff", (1.05, 1.03, 1)), ribbon=False), "vet-education-center": H("new", ("brick_brown", (1.25, 1.1, 1.05))), "nys-veterinary-diagnostic-lab": H("new", ("metal_panel_light", "#b8bdbf"), ribbon=True), "east-campus-research-facility": H("new", ("brick_brown", (1.2, 1.1, 1.05))), "humphreys-service-building": H("mid", BROWN, ribbon=False), "hughes-hall": H("mid", STONE, ribbon=False, panel="#cfc8b4"), "king-shaw-hall": H("new", BUFF), "kinzelberg-hall": H("new", ("brick_buff", (.98, .95, .9))), "newman-laboratory": H("mid", BUFF, ribbon=False), "atkinson-hall": H("new", ("brick_brown", (1.3, 1.15, 1.05)), bay=3.4, W=2.3), "grumman-hall": H("mid", ("brick_orange", (.85, .85, .85))), "wilson-synchrotron-laboratory": H("mid", PRE, ribbon=False), "beebe-hall": H("mid", ("brick_red_new", (.95, .95, .95)), ribbon=False), "surge-3": H("shed"), "academic-surge-facility-a": H("shed", ("metal_panel_light", "#c9bfa8")), "academic-surge-facility-b": H("shed", ("metal_panel_light", "#c9bfa8")), "calsj-surge-facility": H("shed"), "friedman-wrestling-center": H("new", RED), "reis-tennis-center": H("shed", ("metal_panel_light", "#d6d2c4")), "sage-house": H("gothic", ("brick_red_old", (.92, .85, .85)), trim="sandstone_red", nx=2, W=1.2, H=2.1, roof="slate_mixed"), "the-foundry": H("shed", ("wood_weathered", "#6b4433"), bay=4), "graphic-arts-services-building": H("mid", BROWN, ribbon=False), "ithaca-high-school": H("mid", ("brick_red_new", (1, .95, .92)), ribbon=True, panel="#4f7f8a"), "boynton-middle-school": H("mid", RED, ribbon=True, panel="#8a8f86"), "belle-sherman-elementary-school": H("early", OLD),
 # town
 "tompkins-county-public-library": H("mid", BROWN, ribbon=False), "center-ithaca": B(year=1981, wall=("brick_red_new", (.95, .9, .9)), style="pair", shop=True), "the-dewitt-mall": H("early", ("brick_red_old", (1, .95, .92))), "hotel-ithaca": B(year=1970, wall=BUFF),
 # fraternities whose walls I am sure of
 "sigma-chi": H("tudor", ROCK), "delta-kappa-epsilon-fraternity": H("gothic", ("sandstone_red_rockface", (1.1, 1, 1)), trim="sandstone_red", nx=2, W=1.2, H=1.8, roof="slate_red"), "telluride-house": H("early", ("brick_brown", (1.3, 1.1, 1))),
}
def find(m):
    s = m.get("slug") or ""
    if s in K: return dict(K[s])
    s2 = re.sub(r"-(fraternity|sorority|house|hall)$", "", s)
    if s2 in K: return dict(K[s2])
    n = m.get("name") or ""
    if "reenhouse" in n: return {"as": "greenhouse"}
    return None
