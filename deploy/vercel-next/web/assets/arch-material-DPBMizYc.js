import{t as e}from"./rolldown-runtime-P3Pd_6ND.js";import{Bn as t,Ct as n,D as r,Dt as i,E as a,K as o,O as s,Ot as c,Pn as l,Qt as u,_r as d,dt as f,ft as p,h as m,hr as h,kn as g,sr as _,v}from"./three.core-H9HhZSc1.js";import{c as y,i as b,o as x,s as S}from"./uploads-C6GdiD_I.js";var C={_:"The single list of material names. `id` is what goes into _MATID and NEVER changes; new names are appended at the end. Everything else (tile, roughness, how layers are packed) may be tuned. UVs are metres, so exporters only need `id`; `course`, `module` and `joint` are for lining things up. See docs/notes/materials.md.",fields:{id:`index written to _MATID`,tile:`metres covered by one texture tile, [u, v]`,course:`metres between bed joints (or slate/board exposure) when regular; v = 0 is always a bed joint`,module:`metres per unit along u when regular (brick length, slab, panel); u = 0 is a joint on even courses`,joints:`true if the texture shows joints. Trim, sills, mouldings and carved pieces want a jointless one`,tint:`true = near white, the vertex colour gives the real colour`,albedo:`mean base colour, linear rgb, before vertex tint. Use it for LOD2, impostors and light bakes`,rough:`mean roughness`,metal:`metalness`,relief:`depth of the height map in millimetres`,surface:`footstep and ground class from core/types.ts`,snow:`how readily snow settles, 0..1`},version:1,materials:[{id:0,name:`llenroc_ashlar`,kind:`wall`,tile:[3.6,3.6],joints:!0,tint:!1,albedo:[.205,.19,.158],rough:.86,metal:0,relief:22,surface:`stone`,snow:.6,use:`Collegiate Gothic: Straight, West Campus Gothics, Myron Taylor, Balch, Anabel Taylor, Olin/Baker. Split-face random ashlar, blue-grey, olive and rust`},{id:1,name:`llenroc_rockface`,kind:`wall`,tile:[3.6,3.6],joints:!0,tint:!1,albedo:[.185,.175,.15],rough:.9,metal:0,relief:55,surface:`stone`,snow:.8,use:`Quarry-faced Llenroc of the Stone Row: Morrill, McGraw, White, basements and buttresses`},{id:2,name:`sandstone_buff_rockface`,kind:`wall`,tile:[4,4],joints:!0,tint:!1,albedo:[.345,.285,.2],rough:.9,metal:0,relief:70,surface:`stone`,snow:.8,use:`McGraw Tower shaft and Uris Library: pitched, rock-faced buff blocks in courses`},{id:3,name:`sandstone_buff_smooth`,kind:`wall`,tile:[3,3],joints:!1,tint:!1,albedo:[.4,.33,.235],rough:.84,metal:0,relief:2,surface:`stone`,snow:1,use:`Buff sandstone trim, sills, string courses, columns, carving. No joints`},{id:4,name:`sandstone_red`,kind:`wall`,tile:[3,3],joints:!1,tint:!1,albedo:[.215,.1,.072],rough:.86,metal:0,relief:3,surface:`stone`,snow:1,use:`Red-brown sandstone bands, arches and trim (Uris Library, Sage, Lincoln). No joints`},{id:5,name:`limestone_ashlar`,kind:`wall`,tile:[3.6,3.6],joints:!0,tint:!1,albedo:[.455,.415,.34],rough:.82,metal:0,relief:6,surface:`stone`,snow:.8,use:`Coursed Indiana limestone walls with fine joints`},{id:6,name:`limestone_smooth`,kind:`wall`,tile:[3,3],joints:!1,tint:!1,albedo:[.475,.435,.36],rough:.8,metal:0,relief:1.5,surface:`stone`,snow:1,use:`Limestone trim, tracery, copings, quoins, sills. No joints`},{id:7,name:`limestone_panel`,kind:`wall`,tile:[4.8,4.8],joints:!0,tint:!1,course:.8,module:1.2,albedo:[.48,.44,.37],rough:.78,metal:0,relief:8,surface:`stone`,snow:.8,use:`Thin sawn limestone cladding with sealant joints: Olin Library and other mid-century blocks`},{id:8,name:`granite_grey`,kind:`wall`,tile:[2,2],joints:!1,tint:!1,albedo:[.33,.325,.312],rough:.62,metal:0,relief:1,surface:`stone`,snow:1,use:`Bush-hammered to honed grey granite: plinths, steps, kerbs, memorials`},{id:9,name:`marble_white`,kind:`wall`,tile:[3,3],joints:!1,tint:!1,albedo:[.62,.61,.58],rough:.42,metal:0,relief:.5,surface:`stone`,snow:1,use:`White veined marble: Milstein Hall bands, statues' bases, interiors`},{id:10,name:`brick_red_old`,kind:`wall`,tile:[3.456,3.456],joints:!0,tint:!1,course:.064,module:.216,albedo:[.205,.088,.06],rough:.88,metal:0,relief:7,surface:`stone`,snow:.5,use:`Victorian soft red brick, thin light joints, repairs: Sage Hall, Barnes, Sibley infill`},{id:11,name:`brick_red_new`,kind:`wall`,tile:[3.2512,3.2512],joints:!0,tint:!1,course:.067733,module:.2032,albedo:[.215,.085,.056],rough:.85,metal:0,relief:6,surface:`stone`,snow:.5,use:`Modular red brick with 10 mm joints, 20th century and later`},{id:12,name:`brick_buff`,kind:`wall`,tile:[3.2512,3.2512],joints:!0,tint:!1,course:.067733,module:.2032,albedo:[.39,.295,.19],rough:.84,metal:0,relief:6,surface:`stone`,snow:.5,use:`Buff and yellow brick: Bailey, Stimson, Ag Quad`},{id:13,name:`brick_brown`,kind:`wall`,tile:[3.2512,3.2512],joints:!0,tint:!1,course:.067733,module:.2032,albedo:[.125,.076,.055],rough:.84,metal:0,relief:6,surface:`stone`,snow:.5,use:`Dark brown and purple-brown brick`},{id:14,name:`brick_orange`,kind:`wall`,tile:[3.2512,3.2512],joints:!0,tint:!1,course:.067733,module:.2032,albedo:[.295,.128,.068],rough:.85,metal:0,relief:6,surface:`stone`,snow:.5,use:`Orange-red brick, flashed ends`},{id:15,name:`corten`,kind:`metal`,tile:[3.6,3.6],joints:!1,tint:!1,albedo:[.118,.052,.029],rough:.82,metal:.15,relief:.6,surface:`stone`,snow:.6,use:`Weathering steel: Uris Hall frame and spandrels`},{id:16,name:`concrete_board`,kind:`wall`,tile:[4.8,4.8],joints:!0,tint:!1,albedo:[.335,.31,.27],rough:.88,metal:0,relief:9,surface:`stone`,snow:.7,use:`Board-marked cast concrete: Johnson Museum, Uris basement, brutalist blocks. Boards run along u; rotate UV for vertical boards`},{id:17,name:`concrete_precast`,kind:`wall`,tile:[3,3],joints:!1,tint:!1,albedo:[.415,.39,.345],rough:.84,metal:0,relief:1.5,surface:`stone`,snow:.9,use:`Precast panels, light exposed aggregate. No joints`},{id:18,name:`concrete_smooth`,kind:`wall`,tile:[4.8,4.8],joints:!0,tint:!1,course:2.4,module:1.2,albedo:[.35,.335,.305],rough:.8,metal:0,relief:4,surface:`stone`,snow:.9,use:`Smooth cast in place with form joints and tie holes`},{id:19,name:`stucco`,kind:`wall`,tile:[3,3],joints:!1,tint:!0,albedo:[.72,.71,.69],rough:.9,metal:0,relief:3,surface:`stone`,snow:.6,use:`Rendered walls, EIFS, plaster infill`},{id:20,name:`half_timber`,kind:`wall`,tile:[3.6,3.6],joints:!0,tint:!1,course:1.8,module:.6,albedo:[.42,.38,.31],rough:.85,metal:0,relief:25,surface:`wood`,snow:.5,use:`Dark timbers with plaster between, as one flat texture. For real beams use wood_weathered tinted dark over stucco`},{id:21,name:`terracotta`,kind:`wall`,tile:[3.6,3.6],joints:!0,tint:!1,course:.3,module:1.2,albedo:[.4,.205,.125],rough:.7,metal:0,relief:8,surface:`stone`,snow:.5,use:`Terracotta rainscreen planks`},{id:22,name:`metal_panel_light`,kind:`metal`,tile:[3.6,3.6],joints:!0,tint:!0,course:.9,module:.9,albedo:[.76,.76,.75],rough:.42,metal:0,relief:10,surface:`stone`,snow:.5,use:`White porcelain or painted metal panels with open joints: Weill Hall`},{id:23,name:`metal_panel_grey`,kind:`metal`,tile:[3.6,3.6],joints:!0,tint:!0,course:.6,module:1.8,albedo:[.42,.43,.435],rough:.38,metal:.6,relief:10,surface:`stone`,snow:.5,use:`Silver-grey composite metal panels: Duffield, Rhodes, labs`},{id:24,name:`metal_dark`,kind:`metal`,tile:[2,2],joints:!1,tint:!0,albedo:[.045,.043,.042],rough:.42,metal:.3,relief:.2,surface:`stone`,snow:.6,use:`Dark anodised frames, mullions, louvres. No joints`},{id:25,name:`zinc`,kind:`metal`,tile:[3,3],joints:!1,tint:!1,albedo:[.3,.32,.33],rough:.5,metal:.6,relief:.5,surface:`roof`,snow:.8,use:`Pre-weathered zinc sheet. No joints`},{id:26,name:`aluminium`,kind:`metal`,tile:[2,2],joints:!1,tint:!0,albedo:[.62,.63,.64],rough:.36,metal:.9,relief:.2,surface:`stone`,snow:.6,use:`Mill or clear-anodised aluminium, stainless steel, gutters. No joints`},{id:27,name:`slate_grey`,kind:`roof`,tile:[3.6,3.6],joints:!0,tint:!1,course:.2,albedo:[.098,.104,.112],rough:.62,metal:0,relief:14,surface:`roof`,snow:1,use:`Blue-grey slate roof. v runs up the slope`},{id:28,name:`slate_mixed`,kind:`roof`,tile:[3.6,3.6],joints:!0,tint:!1,course:.2,albedo:[.112,.112,.104],rough:.64,metal:0,relief:16,surface:`roof`,snow:1,use:`Vermont slate in grey, green and purple, graduated look`},{id:29,name:`slate_red`,kind:`roof`,tile:[3.6,3.6],joints:!0,tint:!1,course:.2,albedo:[.15,.07,.058],rough:.66,metal:0,relief:14,surface:`roof`,snow:1,use:`Red slate bands and roofs`},{id:30,name:`copper_patina`,kind:`metal`,tile:[3,3],joints:!1,tint:!1,albedo:[.19,.335,.27],rough:.72,metal:.05,relief:.6,surface:`roof`,snow:.8,use:`Green copper with dark run-off: cupolas, flashings, domes. No joints`},{id:31,name:`copper_brown`,kind:`metal`,tile:[3,3],joints:!1,tint:!1,albedo:[.11,.06,.04],rough:.5,metal:.55,relief:.4,surface:`roof`,snow:.8,use:`Aged brown copper: gutters, downpipes, bays. No joints`},{id:32,name:`standing_seam`,kind:`roof`,tile:[3.6,3.6],joints:!0,tint:!0,module:.45,albedo:[.6,.6,.6],rough:.45,metal:.2,relief:30,surface:`roof`,snow:.7,use:`Painted standing-seam metal roof. Seams run along v (up the slope)`},{id:33,name:`asphalt_shingle`,kind:`roof`,tile:[4,4],joints:!0,tint:!0,course:.142857,module:.333333,albedo:[.3,.295,.285],rough:.94,metal:0,relief:6,surface:`roof`,snow:1,use:`Architectural asphalt shingles, mid grey; tint for black, brown, green`},{id:34,name:`roof_membrane`,kind:`roof`,tile:[6,6],joints:!0,tint:!0,module:3,albedo:[.62,.615,.6],rough:.7,metal:0,relief:3,surface:`roof`,snow:1,use:`White or grey membrane flat roof with lapped seams, ponding stains. Tint 0.12 for black EPDM`},{id:35,name:`roof_gravel`,kind:`roof`,tile:[3,3],joints:!1,tint:!1,albedo:[.27,.255,.23],rough:.95,metal:0,relief:14,surface:`roof`,snow:1,use:`Ballasted flat roof`},{id:36,name:`green_roof`,kind:`roof`,tile:[3,3],joints:!1,tint:!1,albedo:[.095,.11,.05],rough:.95,metal:0,relief:30,surface:`grass`,snow:1,use:`Sedum roof: Milstein, Weill, Human Ecology`},{id:37,name:`clapboard`,kind:`wood`,tile:[3.6576,3.6576],joints:!0,tint:!0,course:.1143,albedo:[.74,.735,.72],rough:.62,metal:0,relief:13,surface:`wood`,snow:.6,use:`Painted wood clapboard`},{id:38,name:`shingle_siding`,kind:`wood`,tile:[3.6,3.6],joints:!0,tint:!0,course:.15,albedo:[.42,.38,.33],rough:.86,metal:0,relief:13,surface:`wood`,snow:.6,use:`Wood wall shingles`},{id:39,name:`wood_door`,kind:`wood`,tile:[1.5,1.5],joints:!1,tint:!0,albedo:[.165,.085,.042],rough:.48,metal:0,relief:.6,surface:`wood`,snow:.4,use:`Varnished oak for doors, panels, handrails. Grain runs along v. No joints`},{id:40,name:`wood_weathered`,kind:`wood`,tile:[1.92,1.92],joints:!0,tint:!0,module:.128,albedo:[.265,.225,.18],rough:.86,metal:0,relief:6,surface:`wood`,snow:1,use:`Silvered boards, 128 mm, grain along v: benches, decks, fences, beams`},{id:41,name:`paint_smooth`,kind:`metal`,tile:[2,2],joints:!1,tint:!0,albedo:[.8,.795,.78],rough:.45,metal:0,relief:.2,surface:`stone`,snow:.8,use:`Any painted thing: window frames, doors, trim, signs. No joints`},{id:42,name:`iron_black`,kind:`metal`,tile:[1.5,1.5],joints:!1,tint:!1,albedo:[.028,.028,.029],rough:.5,metal:.4,relief:.4,surface:`stone`,snow:.8,use:`Black painted iron: railings, lamp posts, grilles`},{id:43,name:`bronze_patina`,kind:`metal`,tile:[1.5,1.5],joints:!1,tint:!1,albedo:[.105,.115,.08],rough:.48,metal:.6,relief:.4,surface:`stone`,snow:.8,use:`Statues, plaques, door fittings`},{id:44,name:`asphalt_road`,kind:`ground`,tile:[4,4],joints:!1,tint:!1,albedo:[.075,.074,.073],rough:.9,metal:0,relief:5,surface:`road`,snow:.9,use:`Worn road asphalt with crack seal`},{id:45,name:`asphalt_path`,kind:`ground`,tile:[4,4],joints:!1,tint:!1,albedo:[.095,.092,.088],rough:.92,metal:0,relief:4,surface:`path`,snow:.9,use:`Finer path asphalt, lighter and greyer`},{id:46,name:`concrete_walk`,kind:`ground`,tile:[3.048,3.048],joints:!0,tint:!1,course:1.524,module:1.524,albedo:[.36,.34,.3],rough:.88,metal:0,relief:6,surface:`path`,snow:1,use:`Broomed sidewalk, 5 ft slabs, tooled joints`},{id:47,name:`bluestone_paver`,kind:`ground`,tile:[3.6,3.6],joints:!0,tint:!1,albedo:[.175,.18,.175],rough:.78,metal:0,relief:7,surface:`stone`,snow:1,use:`Cleft bluestone flags in random rectangles`},{id:48,name:`brick_paver`,kind:`ground`,tile:[2.4384,2.4384],joints:!0,tint:!1,course:.1016,module:.2032,albedo:[.185,.085,.06],rough:.86,metal:0,relief:5,surface:`stone`,snow:1,use:`Brick paving, running bond`},{id:49,name:`cobble`,kind:`ground`,tile:[2.4,2.4],joints:!0,tint:!1,albedo:[.185,.178,.165],rough:.8,metal:0,relief:18,surface:`stone`,snow:1,use:`Granite setts and drainage cobbles`},{id:50,name:`gravel`,kind:`ground`,tile:[2,2],joints:!1,tint:!1,albedo:[.24,.228,.205],rough:.94,metal:0,relief:18,surface:`path`,snow:1,use:`Crushed grey stone`},{id:51,name:`dirt`,kind:`ground`,tile:[3,3],joints:!1,tint:!1,albedo:[.12,.088,.058],rough:.96,metal:0,relief:18,surface:`dirt`,snow:1,use:`Bare trodden soil`},{id:52,name:`mulch`,kind:`ground`,tile:[2,2],joints:!1,tint:!1,albedo:[.075,.048,.032],rough:.95,metal:0,relief:35,surface:`dirt`,snow:1,use:`Shredded bark in planting beds`},{id:53,name:`grass_lawn`,kind:`ground`,tile:[3,3],joints:!1,tint:!1,albedo:[.07,.105,.032],rough:.92,metal:0,relief:30,surface:`grass`,snow:1,use:`Mown lawn seen from above, summer green; shift with season`},{id:54,name:`grass_rough`,kind:`ground`,tile:[3,3],joints:!1,tint:!1,albedo:[.085,.098,.04],rough:.94,metal:0,relief:60,surface:`grass`,snow:1,use:`Unmown grass and weeds, straw mixed in`},{id:55,name:`leaf_litter`,kind:`ground`,tile:[2.5,2.5],joints:!1,tint:!1,albedo:[.175,.095,.04],rough:.86,metal:0,relief:35,surface:`dirt`,snow:1,use:`Fallen maple and oak leaves`},{id:56,name:`forest_floor`,kind:`ground`,tile:[3,3],joints:!1,tint:!1,albedo:[.082,.064,.04],rough:.94,metal:0,relief:50,surface:`dirt`,snow:1,use:`Duff, twigs, old leaves, moss`},{id:57,name:`shale_rock`,kind:`ground`,tile:[5,5],joints:!0,tint:!1,albedo:[.13,.122,.108],rough:.84,metal:0,relief:160,surface:`stone`,snow:.9,use:`Gorge wall: thin horizontal beds of grey shale and siltstone. v is up, across the bedding`},{id:58,name:`turf_artificial`,kind:`ground`,tile:[4,4],joints:!1,tint:!1,albedo:[.045,.105,.035],rough:.85,metal:0,relief:20,surface:`grass`,snow:1,use:`Schoellkopf and field turf`},{id:59,name:`running_track`,kind:`ground`,tile:[2,2],joints:!1,tint:!1,albedo:[.23,.07,.05],rough:.92,metal:0,relief:3,surface:`path`,snow:1,use:`Red granular track`},{id:60,name:`sand`,kind:`ground`,tile:[3,3],joints:!1,tint:!1,albedo:[.36,.29,.2],rough:.95,metal:0,relief:20,surface:`dirt`,snow:1,use:`Volleyball courts, infields when tinted`},{id:61,name:`sandstone_buff_ashlar`,kind:`wall`,tile:[4,4],joints:!0,tint:!1,albedo:[.395,.325,.232],rough:.84,metal:0,relief:7,surface:`stone`,snow:.8,use:`Smooth sawn buff sandstone laid in courses with fine joints: Goldwin Smith, Bailey trim walls`},{id:62,name:`llenroc_rubble`,kind:`wall`,tile:[3,3],joints:!0,tint:!1,albedo:[.165,.152,.128],rough:.9,metal:0,relief:70,surface:`stone`,snow:.9,use:`Dry-laid thin flat stones: retaining walls, gorge trail walls, garden walls`},{id:63,name:`bluestone_smooth`,kind:`ground`,tile:[2.4,2.4],joints:!1,tint:!1,albedo:[.185,.19,.185],rough:.74,metal:0,relief:2,surface:`stone`,snow:1,use:`One-piece sawn or cleft bluestone: stair treads, copings, sills, thresholds. No joints`},{id:64,name:`concrete_block`,kind:`wall`,tile:[3.2512,3.2512],joints:!0,tint:!0,course:.2032,module:.4064,albedo:[.38,.37,.345],rough:.92,metal:0,relief:7,surface:`stone`,snow:.5,use:`Concrete masonry units: backs, service blocks, Collegetown`},{id:65,name:`metal_perforated`,kind:`metal`,tile:[2.4,2.4],joints:!0,tint:!0,course:1.2,module:1.2,albedo:[.34,.345,.35],rough:.34,metal:.85,relief:4,surface:`stone`,snow:.4,use:`Perforated stainless screens: Gates Hall. Holes are dark in the texture`},{id:66,name:`enamel_panel`,kind:`metal`,tile:[2.4,2.4],joints:!1,tint:!0,albedo:[.78,.78,.775],rough:.22,metal:0,relief:.3,surface:`stone`,snow:.4,use:`Glossy porcelain enamel or spandrel panels in strong colours. No joints`},{id:67,name:`spandrel_glass`,kind:`metal`,tile:[3,3],joints:!1,tint:!0,albedo:[.055,.062,.066],rough:.08,metal:0,relief:.1,surface:`stone`,snow:.3,use:`Opaque back-painted glass between floors. Real windows go in the glass mesh`},{id:68,name:`roof_tile_clay`,kind:`roof`,tile:[3,3],joints:!0,tint:!1,course:.3,module:.25,albedo:[.265,.115,.068],rough:.82,metal:0,relief:45,surface:`roof`,snow:.9,use:`Clay roof tiles`},{id:69,name:`wood_cladding`,kind:`wood`,tile:[2.8,2.8],joints:!0,tint:!0,course:.14,albedo:[.3,.17,.092],rough:.68,metal:0,relief:8,surface:`wood`,snow:.4,use:`Modern cedar or ipe boards, 140 mm, running along u`},{id:70,name:`precast_paver`,kind:`ground`,tile:[2.4,2.4],joints:!0,tint:!1,course:.3,module:.6,albedo:[.33,.315,.285],rough:.86,metal:0,relief:5,surface:`stone`,snow:1,use:`Concrete unit paving on plazas`},{id:71,name:`canvas`,kind:`wood`,tile:[1.5,1.5],joints:!1,tint:!0,albedo:[.7,.69,.67],rough:.92,metal:0,relief:1,surface:`stone`,snow:.8,use:`Awnings, umbrellas, banners, tents`},{id:72,name:`gold_leaf`,kind:`metal`,tile:[1.5,1.5],joints:!1,tint:!1,albedo:[.78,.52,.17],rough:.34,metal:1,relief:.3,surface:`stone`,snow:.6,use:`Weather vanes, clock hands, lettering`},{id:73,name:`lead`,kind:`metal`,tile:[2,2],joints:!1,tint:!1,albedo:[.18,.185,.19],rough:.68,metal:.35,relief:.8,surface:`roof`,snow:.9,use:`Lead flashing, rainwater heads, window cames`},{id:74,name:`copper_seamed`,kind:`roof`,tile:[3.6,3.6],joints:!0,tint:!1,module:.45,albedo:[.19,.33,.265],rough:.72,metal:.05,relief:28,surface:`roof`,snow:.7,use:`Green copper roof with standing seams along v`},{id:75,name:`shale_moss`,kind:`ground`,tile:[5,5],joints:!0,tint:!1,albedo:[.085,.092,.05],rough:.92,metal:0,relief:140,surface:`stone`,snow:.9,use:`Shaded, dripping gorge wall: shale with moss and ferns' roots on the ledges`},{id:76,name:`creek_bed`,kind:`ground`,tile:[4,4],joints:!1,tint:!1,albedo:[.135,.125,.105],rough:.72,metal:0,relief:60,surface:`stone`,snow:.8,use:`Flat shale slabs and rounded stones under shallow water`},{id:77,name:`snow_ground`,kind:`ground`,tile:[3,3],joints:!1,tint:!1,albedo:[.8,.815,.835],rough:.8,metal:0,relief:30,surface:`snow`,snow:0,use:`Settled snow with soft drifts and prints`},{id:78,name:`limestone_rockface`,kind:`wall`,tile:[3.6,3.6],joints:!0,tint:!1,albedo:[.35,.325,.27],rough:.9,metal:0,relief:55,surface:`stone`,snow:.8,use:`Rock-faced grey limestone or light sandstone blocks: plinths, retaining walls, Barnes and Sage base courses`},{id:79,name:`brick_painted`,kind:`wall`,tile:[3.2512,3.2512],joints:!0,tint:!0,course:.067733,module:.2032,albedo:[.7,.69,.67],rough:.7,metal:0,relief:5,surface:`stone`,snow:.5,use:`Painted brick, common in Collegetown`},{id:80,name:`sandstone_red_rockface`,kind:`wall`,tile:[4,4],joints:!0,tint:!1,albedo:[.205,.098,.072],rough:.9,metal:0,relief:65,surface:`stone`,snow:.8,use:`Rock-faced red-brown sandstone in larger courses, 0.25 to 0.45 m high: the base storey of Uris Library, its loading dock and west side (asked for by the tower job)`},{id:81,name:`sandstone_buff_rock`,kind:`wall`,tile:[3,3],joints:!1,tint:!1,albedo:[.345,.285,.2],rough:.9,metal:0,relief:22,surface:`stone`,snow:.8,use:`The broken face of one big buff sandstone block, no joints: modelled blocks such as the base of McGraw Tower, rock-faced voussoirs, quoins and lintels. Same colours as sandstone_buff_rockface (asked for by the tower job)`},{id:82,name:`copper_leaded`,kind:`metal`,tile:[3,3],joints:!1,tint:!1,albedo:[.265,.31,.325],rough:.52,metal:.35,relief:.5,surface:`roof`,snow:.7,use:`Old lead-coated copper sheet: pale grey-green bloom with dark brown runs down the slope (v). The herringbone spire of McGraw Tower. No joints (asked for by the tower job)`},{id:83,name:`flagstone_cleft`,kind:`ground`,tile:[2.4,2.4],joints:!1,tint:!0,albedo:[.56,.56,.55],rough:.8,metal:0,relief:5,surface:`stone`,snow:1,use:`Face of one natural cleft bluestone flag in neutral light grey, tinted per stone: shallow split terraces with thin ragged edges, faint plumose lines along u, a few iron spots, no joints. Paving of Bailey Plaza and all terraces that are laid stone by stone (asked for by sites-a)`},{id:84,name:`concrete_paving`,kind:`ground`,tile:[3,3],joints:!1,tint:!0,albedo:[.56,.545,.51],rough:.88,metal:0,relief:2,surface:`path`,snow:1,use:`Cast walking concrete without joints, neutral light grey, tinted: very fine broom hairs 2 to 4 mm apart along u and only 0.3 mm deep, worn through to fine sand and here and there a pea of aggregate, pinholes, faint tide marks (asked for by sites-a)`}]}.materials,w=new Map(C.map(e=>[e.name,e]));function T(e){let t=w.get(e);if(!t)throw Error(`"${e}" is not in art/materials.json`);return t.id}var E=e=>C[T(e)],D=new Set([`granite_grey`,`bluestone_smooth`,`bluestone_paver`,`concrete_walk`,`brick_paver`,`precast_paver`]);function O(e){let t=e.name;return e.kind===`ground`?[0,0,0,0]:t.startsWith(`copper`)?[.5,0,0,2]:t===`corten`||t===`iron_black`?[.45,0,0,1]:t.startsWith(`limestone`)||t.startsWith(`sandstone`)||t===`marble_white`?[.85,.35,.35,0]:t.startsWith(`llenroc`)?[.55,.45,.55,0]:t.startsWith(`brick`)?[.55,.3,.1,3]:t.startsWith(`concrete`)?[.9,.3,.15,0]:t.startsWith(`slate`)||t===`asphalt_shingle`||t===`roof_tile_clay`?[.4,.5,.5,0]:e.kind===`roof`?[.4,.1,.05,0]:e.kind===`wood`?[.45,.15,0,0]:[.35,0,0,0]}function k(){let e=()=>Array.from({length:96},()=>new d(1,1,0,0)),t=e(),n=e(),r=e(),i=e();for(let e of C)t[e.id].set(e.tile[0],e.tile[1],e.relief/1e3,e.id),n[e.id].set(e.rough,e.metal,+!!e.joints,e.module??0),r[e.id].set(...e.albedo,e.snow*(D.has(e.name)?.3:/rock|rubble/.test(e.name)?.55:1)+(e.kind===`roof`||e.kind===`ground`?2:0)),i[e.id].set(...O(e));return{A:t,B:n,C:r,D:i}}function A(e){let t=e>>>0;return()=>{t=t+0x6d2b79f5|0;let e=Math.imul(t^t>>>15,1|t);return(((e=e+Math.imul(e^e>>>7,61|e)^e)^e>>>14)>>>0)/4294967296}}function j(e,t,n,r,i,a){let o=new Float32Array(e*e),s=A(a),c=1;for(let a=0;a<r&&!(t>e/2&&n>e/2);a++,t*=2,n*=2,c*=i){let r=new Float32Array(t*n);for(let e=0;e<r.length;e++)r[e]=s();let i=new Int32Array(e),a=new Float32Array(e);for(let n=0;n<e;n++){let r=n/e*t,o=Math.floor(r),s=r-o;i[n]=o,a[n]=s*s*(3-2*s)}for(let s=0;s<e;s++){let l=s/e*n,u=Math.floor(l),d=l-u,f=d*d*(3-2*d),p=u%n*t,m=(u+1)%n*t;for(let n=0;n<e;n++){let l=i[n]%t,u=(l+1)%t,d=a[n];o[s*e+n]+=c*((r[p+l]*(1-d)+r[p+u]*d)*(1-f)+(r[m+l]*(1-d)+r[m+u]*d)*f)}}}let l=Float32Array.from(o).sort(),u=l.length-1;for(let e=0;e<o.length;e++){let t=0,n=u,r=o[e];for(;t<n;){let e=t+n>>1;l[e]<r?t=e+1:n=e}o[e]=t/u}return o}var M=null;function N(){if(M)return M;let e=new Uint8Array(262144);return[j(256,4,4,6,.5,11),j(256,24,2,4,.62,12),j(256,9,9,3,.35,13),j(256,48,48,2,.7,14)].forEach((t,n)=>{for(let r=0;r<t.length;r++)e[r*4+n]=Math.round(t[r]*255)}),M=new r(e,256,256,u),M.name=`arch-noise`,M.wrapS=M.wrapT=l,M.minFilter=p,M.magFilter=f,M.generateMipmaps=!0,M.anisotropy=4,M.needsUpdate=!0,M}var P=e=>Math.round(255*(e<=.0031308?e*12.92:1.055*Math.min(e,1)**(1/2.4)-.055));function F(e,t){let[n,r]=e.tile,i=[],a=0,o=0;for(;a<r-1e-4;){let s=e.course??[.1,.15,.2,.2,.3][Math.floor(t()*5)]*(/rockface/.test(e.name)?1.5:1);r-a-s<.08&&(s=r-a);let c=[];if(e.module){let t=e.kind===`metal`||/panel|concrete|block/.test(e.name)?0:o%2*.5;for(let r=t*e.module;r<n-1e-4;r+=e.module)c.push(r)}else if(/clapboard|wood_cladding|board/.test(e.name))c.push(t()*n);else{let e=t()*.3,r=e;for(;e<n+r-.1;)c.push(e%n),e+=s*(1.1+t()*2.2);c.sort((e,t)=>e-t)}i.push([a,Math.min(r,a+s),c]),a+=s,o++}return i}function ee(){let e=new Uint8Array(25165824),n=new Uint8Array(25165824),r=new Uint8Array(25165824),i=j(256,6,6,5,.6,21),o=j(256,40,40,2,.8,22),s=new Float32Array(65536),c=new Float32Array(65536),d=new Float32Array(65536);for(let t of C){let a=A(t.id*977+5),l=t.tile[0]/256,u=t.relief>=14,f=t.joints?/^brick/.test(t.name)?.01:/llenroc|rockface|cobble|shale/.test(t.name)?.014:.006:0;if(t.joints)for(let[e,n,r]of F(t,a)){let o=r.map(()=>a()),p=r.map(()=>a());for(let a=Math.round(e/t.tile[1]*256);a<Math.round(n/t.tile[1]*256);a++){let m=(a+.5)/256*t.tile[1],h=Math.min(m-e,n-m);for(let e=0;e<256;e++){let n=(e+.5)*l,m=r.length-1,g=9;for(let e=0;e<r.length;e++){r[e]<=n&&(m=e);let i=Math.abs(n-r[e]);g=Math.min(g,i,t.tile[0]-i)}let _=Math.min(g,h),v=a*256+e,y=Math.min(1,Math.max(0,(_-f/2)/l+.5)),b=Math.min(1,_/(u?.05:.012));d[v]=1-y,c[v]=o[m],s[v]=y*(.45+.35*p[m]*u+(u?.2*b*i[v]:.4*b))}}}else for(let e=0;e<s.length;e++)d[e]=0,c[e]=.5,s[e]=.5+.35*(i[e]-.5)+.15*(o[e]-.5);let p=t.id*256*256*4,m=t.albedo[1]<.3?1.5:.72,h=t.joints?.36:.12,g=0,_=new Float32Array(65536);for(let e=0;e<_.length;e++)_[e]=(1+h*(c[e]-.5)+.1*(i[e]-.5)+.08*(o[e]-.5))*(1-d[e])+m*d[e],g+=_[e];g/=_.length;let v=t.relief/1e3/(2*l);for(let i=0;i<256;i++)for(let a=0;a<256;a++){let l=i*256+a,u=p+l*4,f=_[l]/g,m=(s[i*256+(a+1)%256]-s[i*256+(a+256-1)%256])*v,h=(s[(i+1)%256*256+a]-s[(i+256-1)%256*256+a])*v,y=1/Math.hypot(m,h,1);for(let n=0;n<3;n++)e[u+n]=P(t.albedo[n]*f*(1+(c[l]-.5)*.08*(1-n)));e[u+3]=Math.round(c[l]*255),n[u]=Math.round((-m*y*.5+.5)*255),n[u+1]=Math.round((-h*y*.5+.5)*255),n[u+2]=n[u+3]=255,r[u]=Math.round(255*(1-.45*d[l])),r[u+1]=Math.round(255*Math.min(1,Math.max(.04,t.rough+.08*(o[l]-.5)))),r[u+2]=Math.round(255*s[l]),r[u+3]=255}}let m=(e,n,r=!1)=>{let i=new a(e,256,256,96);return i.format=u,i.type=_,i.colorSpace=r?t:``,i.name=n,i.wrapS=i.wrapT=l,i.minFilter=p,i.magFilter=f,i.generateMipmaps=!0,i.anisotropy=8,i.needsUpdate=!0,i};return{color:m(e,`arch-standin-color`,!0),normal:m(n,`arch-standin-normal`),orh:m(r,`arch-standin-orh`)}}var I=`
#ifndef ARCH_MATERIAL_GLSL
#define ARCH_MATERIAL_GLSL
uniform highp sampler2DArray uMatColor, uMatNormal, uMatOrh;
uniform sampler2D uArchNoise;             // R clouds, G tall streaks, B blotches, A grain; evenly spread 0..1, 256 px, repeats
uniform vec4 uMatA[96];            // tile u, tile v, relief in metres, first layer
uniform float uSharp;                     // the scene is drawn smaller than the picture: read textures as finely as the picture shows them
uniform vec4 uMatB[96];            // roughness, metalness, variants (0 jointless, 1 one tile, 4 edge-matched), module
uniform vec4 uMatSoft[24];     // four materials each: finest mip level that is on the card yet, 0 when all of it is
uniform float uMatWait;                   // 0 once every material is complete
/** The finest level material id may show. It slides to 0 when its file has come in. */
float archSoft(int id) { return uMatWait > 0. ? uMatSoft[id / 4][id % 4] : 0.; }
/** Widens screen derivatives (in tiles) so that nothing finer than that level is read. */
void archWait(int id, inout vec2 dx, inout vec2 dy) { float l = archSoft(id); if (l > 0.) { float k = exp2(l) / 1024. / max(min(length(dx), length(dy)), 1e-7); if (k > 1.) { dx *= min(k, 1e4); dy *= min(k, 1e4); } } }
struct Mat { vec3 color; vec3 normal; float ao, rough, height, metal, share; };

vec3 archRnd(ivec3 k) {                   // three even random numbers for a cell
  uvec3 v = uvec3(k + 32768) * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  return vec3(v) / 4294967295.;
}
/** Metres on the surface to array coordinates. Rows of tiles are shifted sideways, and tiles with variants are laid like dominoes, so a long wall never repeats. */
vec3 archTile(int id, vec2 m, float lod) {
  vec4 a = uMatA[id], b = uMatB[id]; vec2 q = m / a.xy; float row = floor(q.y), s = archRnd(ivec3(int(row), id, 7)).x;
  if (b.w > 0.) s = floor(s * a.x / b.w) * b.w / a.x;
  q.x += s; float layer = a.w;
  if (b.z > 3.5) {
    int c = int(floor(q.x)), r = int(row), l = int(archRnd(ivec3(c, r, id)).y > .5), e = int(archRnd(ivec3(c + 1, r, id)).y > .5);
    layer += l == 0 ? float(e) : float(3 - e);   // left and right edges 0-0, 0-1, 1-1, 1-0
    float edge = min(.5, .5 * exp2(lod) / float(textureSize(uMatOrh, 0).x)); q.x = float(c) + clamp(q.x - float(c), edge, 1. - edge);   // the neighbour is another layer: never filter round to the far side of this one
  }
  return vec3(q, layer);
}
vec3 archUnpackNormal(vec2 n) { n = n * 2. - 1.; return vec3(n, sqrt(max(1. - dot(n, n), .0025))); }

/** m: metres on the surface, dx and dy: its screen derivatives. */
Mat matSampleGrad(int id, vec2 m, vec2 dx, vec2 dy) {
  vec4 a = uMatA[id], b = uMatB[id]; dx *= uSharp / a.xy; dy *= uSharp / a.xy; archWait(id, dx, dy); Mat o; vec4 c; vec3 n, p;
  if (b.z > .5) {
    vec2 px = max(abs(dx), abs(dy)); vec3 t = archTile(id, m, max(0., log2(max(px.x, px.y) * float(textureSize(uMatOrh, 0).x))));
    c = textureGrad(uMatColor, t, dx, dy); n = textureGrad(uMatNormal, t, dx, dy).xyz; p = textureGrad(uMatOrh, t, dx, dy).xyz;
  } else {                                // no joints: slide between shifted copies, led by a slow noise
    vec2 q = m / a.xy; float k = texture2D(uArchNoise, q * .11).r * 7., i = floor(k), f = smoothstep(.25, .75, k - i);
    vec3 t0 = vec3(q + fract(vec2(.754877, .569840) * i), a.w), t1 = vec3(q + fract(vec2(.754877, .569840) * (i + 1.)), a.w);
    c = mix(textureGrad(uMatColor, t0, dx, dy), textureGrad(uMatColor, t1, dx, dy), f); n = mix(textureGrad(uMatNormal, t0, dx, dy).xyz, textureGrad(uMatNormal, t1, dx, dy).xyz, f); p = mix(textureGrad(uMatOrh, t0, dx, dy).xyz, textureGrad(uMatOrh, t1, dx, dy).xyz, f);
  }
  o.color = c.rgb; o.share = c.a; o.normal = archUnpackNormal(n.xy); o.ao = p.x; o.rough = p.y; o.height = p.z; o.metal = b.y;
  return o;
}
/** The simple way in: fragment stage only. Colour is linear, normal in the frame of (u, v, outwards). */
Mat matSample(int id, vec2 m) { return matSampleGrad(id, m, dFdx(m), dFdy(m)); }
#endif
`,L=new WeakMap;function R(e){let t=L.get(e.renderer);if(t)return t;let n=k(),r=ee(),i={source:`stand-in`,tall:!1,ready:Promise.resolve(),uniforms:{uMatColor:{value:r.color},uMatNormal:{value:r.normal},uMatOrh:{value:r.orh},uArchNoise:{value:N()},uSharp:e.globals.uSharp,uMatA:{value:n.A},uMatB:{value:n.B},uMatC:{value:n.C},uMatD:{value:n.D},uMatSoft:{value:Array.from({length:24},()=>new d(0,0,0,0))},uMatWait:{value:0}}};return L.set(e.renderer,i),y(i.uniforms),i.ready=z(e,i).catch(e=>{console.warn(`arch: stand-in textures only,`,e.message)}),i}async function z(e,n){let[r,i]=await Promise.all([e.assets.json(`tex/arrays.json`),e.assets.json(`tex/packs.json`).catch(()=>null)]);if(i&&i.version===r.version)return ne(e,n,r,i);let a=n.uniforms,o=Math.max(...Object.values(r.files).map(e=>e.length)),s=e.quality===`low`||e.quality===`medium`;for(let i=0;i<o;i++){let o=[`color`,`normal`,`orh`].map(e=>r.files[e][Math.min(i,r.files[e].length-1)]),[c,u,d]=await Promise.all(o.map(t=>e.assets.ktx2(`${t}${t.includes(`?`)?``:`?v=${r.version}`}`)));if(s){for(let e of[u,d])if(e.mipmaps.length>9){e.mipmaps=e.mipmaps.slice(1);let t=e.image;t.width>>=1,t.height>>=1}}for(let e of[c,u,d])e.wrapS=e.wrapT=l,e.minFilter=p,e.magFilter=f,e.needsUpdate=!0;c.colorSpace=t,u.colorSpace=d.colorSpace=``,c.anisotropy=8,u.anisotropy=4,d.anisotropy=2;{let t=e.assets;t.pending!==void 0&&t.pending++;try{for(let t of[c,u,d])await x(e.renderer,t,2)}finally{t.pending!==void 0&&t.pending--}}let m=[a.uMatColor.value,a.uMatNormal.value,a.uMatOrh.value];a.uMatColor.value=c,a.uMatNormal.value=u,a.uMatOrh.value=d;for(let e of m)e.dispose();for(let e of C){let t=r.materials[e.name];t?(a.uMatA.value[e.id].w=t.layer,a.uMatB.value[e.id].z=e.joints?t.variants<4?1:4:0):console.warn(`arch: no texture for ${e.name}`)}n.source=o[0],n.tall=r.height===`normal`}}var te=14;async function ne(e,n,r,i){let a=n.uniforms,o=e.renderer,s=e.assets,c=[`color`,`normal`,`orh`],u=`?v=${r.version}`,d=await Promise.all(c.map(e=>s.ktx2(r.files[e][0]+u))),m=[2,1,1],h=d.map((e,n)=>{let r=e.image.width<<m[n],i=[];for(let e=r;e>=1;e>>=1)i.push({data:new Uint8Array,width:e,height:e});let a=new v(i,r,r,e.image.depth,e.format,e.type);return a.name=`walls `+c[n],a.wrapS=a.wrapT=l,a.minFilter=p,a.magFilter=f,a.colorSpace=n?``:t,a.anisotropy=[8,4,2][n],a.source.dataReady=!1,a.needsUpdate=!0,o.initTexture(a),a}),g=(e,t,n,r)=>b(o,e,t,n,r);for(let e=0;e<3;e++)await g(h[e],d[e],0,m[e]);for(let e of c)s.forget?.(r.files[e][0]+u);let _=a.uMatSoft.value,y=e=>C.find(t=>t.name===e)?.id??-1;for(let e of C)r.materials[e.name]&&_[e.id>>2].setComponent(e.id&3,2);a.uMatWait.value=1;let x=[a.uMatColor.value,a.uMatNormal.value,a.uMatOrh.value];a.uMatColor.value=h[0],a.uMatNormal.value=h[1],a.uMatOrh.value=h[2];for(let e of x)e.dispose();for(let e of C){let t=r.materials[e.name];t?(a.uMatA.value[e.id].w=t.layer,a.uMatB.value[e.id].z=e.joints?t.variants<4?1:4:0):console.warn(`arch: no texture for ${e.name}`)}n.source=r.files.color[0],n.tall=!1;let S=i.order.filter(e=>r.materials[e]),w=async e=>{let t=performance.now(),n=_[e>>2].getComponent(e&3);for(;;){let r=Math.min(1,(performance.now()-t)/1200),i=1-r*r*(3-2*r);if(_[e>>2].setComponent(e&3,n*i),r>=1)return;await new Promise(e=>requestAnimationFrame(e))}},T=0,E=async e=>{let t=await s.bin(`tex/w/${e}.bin${u}`),n=new Uint32Array(t.slice(0,12)),i=16,a=await Promise.all(c.map((e,r)=>{let a=t.slice(i,i+n[r]);return i+=n[r],s.parseKtx2(a)})),o=y(e);if(a.some((e,t)=>e.format!==h[t].format))throw Error(e+`: another format than the coarse array`);for(let t=0;t<3;t++)await g(h[t],a[t],r.materials[e].layer,0);o>=0&&await w(o),performance.mark(`walls sharp: `+e),++T===te&&(performance.mark(`walls in view`),s.wallsDone?.())},D=async()=>{for(;;){let e=S.shift();if(!e)return;await E(e).catch(e=>console.warn(`arch: `+e.message))}};await Promise.all([D(),D(),D(),D()]),s.wallsDone?.(),_.every(e=>e.x+e.y+e.z+e.w===0)&&(a.uMatWait.value=0),n.source=r.files.color.at(-1)}var re=[255,0,89,128],ie=`
uniform sampler2D uWeather;               // R fine occlusion, G dark, B metal stain < .35 < moss and damp, A sheltered < .5 < washed and worn
uniform vec4 uWeatherP;                   // 1 with a map, age 0..1, tone of metal stain (0 rust, 1 copper), spare
float aCave = 1.;                         // fine occlusion from the map

/** Turns a soft amount into patches with an edge, without changing how much there is of it. A little stays an even tone, much breaks up. n: noise around .5, k: how crisp. */
float archPatch(float d, float n, float k) { return clamp(d + (n - .5) * k * 5.5 * d * d * (1. - d), 0., 1.); }

/** Broken stone faces: soot and lichen settle on what looks up and turn it dark, the undercut stays clean and pale. Some stones take more than others.
    n: normal in the frame of the wall, y up. open: how much weather gets here. lod: mip level the material is read at (far away only the mean is left). */
float archCrust(inout vec3 col, vec3 n, float share, float relief, float lod, float open, float age, vec4 fine, vec4 n2) {
  float rock = smoothstep(.012, .045, relief), far = smoothstep(2.5, 5.5, lod), s = share > 0. ? share : .5, own = fract(s * 13.7), tilt = n.y + (fine.b - .5) * .35;
  col *= 1. + rock * (1. - far) * smoothstep(.1, .5, -n.y) * .16 * open;
  return clamp(mix(smoothstep(.08, .5, tilt), .34, far) * rock * open * (.35 + .75 * age) * (.45 + .75 * own + .7 * step(.86, fract(s * 5.31))) * (.6 + .8 * n2.b), 0., .8);
}
vec3 archFilm(vec3 col) { return vec3(.036, .034, .033) + col * .17; }
/** col, rough: the clean surface. n: its normal in the frame of the wall (y up the wall). hgt, ao, share: from the material. w: metres along the wall and height, uv: metres on the surface.
    up: how far the surface itself faces up (-1..1), north: 1 on the north side. A: tile and relief, D: how this material ages. n1..n3: noises the caller has read already. */
void archWeather(vec4 M, inout vec3 col, inout float rough, vec3 n, float hgt, float ao, float share, vec2 w, vec2 uv, float up, float north, float lod, vec4 A, vec4 D, vec4 n1, vec4 n2, vec4 n3) {
  float age = uWeatherP.y, dark = M.g, green = max(M.b - .36, 0.) / .64, metal = clamp((.34 - M.b) / .34, 0., 1.), wash = max(M.a - .51, 0.) / .49, dry = max(.49 - M.a, 0.) / .49;
  vec4 f = texture2D(uArchNoise, uv * 1.13 + n2.rg * .6), t = texture2D(uArchNoise, vec2(w.x * .37, w.y * .045));     // fine grain, pushed about so that it never repeats; tall streaks
  float grey = dot(col, vec3(.3, .55, .15)), own = fract((share > 0. ? share : .5) * 13.7), pit = clamp(1. - ao, 0., 1.) + .5 * clamp(.5 - hgt, 0., .5);
  vec3 film = archFilm(col);

  // Under shelter stone keeps the warm colour it came with; rain takes it out and leaves it paler and greyer.
  col *= mix(vec3(1.), vec3(1.05, .965, .83), dry * (.7 + .6 * n1.b));
  col = mix(col, (mix(vec3(grey), col, .5) * 1.16 + .012) , wash * (.7 + .3 * n2.r) * (.8 + .4 * own));

  float crust = archCrust(col, n, share, A.z, lod, 1. - .75 * dry, age, f, n2);

  // Run-off, soot and dark film. Joints and hollows first; threads inside a streak.
  float d = dark * mix(1., .62 + .76 * own, step(.001, share)); d = clamp(d + .35 * d * pit, 0., 1.);
  float thread = mix(f.r * .45 + n3.b * .25 + n2.b * .3, t.g * .6 + f.r * .4, smoothstep(.75, .3, abs(up))); d = archPatch(d, thread, 1.25);
  d = 1. - (1. - d) * (1. - crust * .8);
  col = mix(col, film, d * .92); rough = mix(rough, .93, d * .6);

  // Metal stain, then damp and what grows in it: a film on walls, cushions on ledges.
  float m = archPatch(metal, t.g * .55 + f.r * .45, 1.); vec3 mc = uWeatherP.z < .5 ? vec3(.19, .072, .024) : vec3(.13, .27, .20); col = mix(col, mix(col * mc * 3.1, mc, .45), m * .8);
  float g = archPatch(green, n3.b * .5 + f.b * .3 + n2.b * .2 + (pit - .15) * .5 + .3 * n.y, 1.5), lawn = smoothstep(.35, .8, g) * smoothstep(-.2, .5, up + .5 * n.y + pit); vec3 algae = vec3(.052, .060, .034) + col * vec3(.34, .37, .27), moss = mix(vec3(.030, .043, .010), vec3(.085, .105, .026), f.r * .7 + f.a * .3);
  col = mix(col, algae, g * .75); col = mix(col, moss, lawn * .9); rough = mix(rough, 1., g * .6);

  // Lichen: small round spots on old stone in sun and rain.
  float li = D.z * age * wash * (.35 + .65 * smoothstep(-.1, .6, up)) * smoothstep(.80, .90, n3.b * .62 + f.b * .38) * smoothstep(.3, .75, n1.b + n2.r * .3); col = mix(col, mix(vec3(.33, .34, .27), vec3(.36, .27, .09), step(.72, n2.g)), clamp(li * 1.6, 0., .75));
  aCave = M.r;
}
/** Occlusion as light sees it: pale stone fills its own corners. */
vec3 archCave(vec3 albedo) { float a = aCave; vec3 x = 2.0404 * albedo - .3324, y = -4.7951 * albedo + .6417, z = 2.7552 * albedo + .6903; return max(vec3(a), ((a * x + y) * a + z) * a); }
`,B=null,V=()=>({uWeather:{value:(B||(B=new r(new Uint8Array(re),1,1,u),B.name=`weather-none`,B.needsUpdate=!0),B)},uWeatherP:{value:new d(0,.5,0,0)}});function H(e,t,n){let r=e.clone(),i={uWeather:{value:t},uWeatherP:{value:new d(1,n.age??.5,n.tone??0,0)}};return r.name=`arch-opaque `+n.map,Object.defineProperty(r,"onBeforeCompile",{configurable:!0,get:()=>(t,n)=>{e.onBeforeCompile(t,n),Object.assign(t.uniforms,i)},set:()=>{}}),Object.defineProperty(r,"customProgramCacheKey",{configurable:!0,get:()=>()=>e.customProgramCacheKey(),set:()=>{}}),r.userData={...r.userData,weather:n},r}var U=new Map;async function W(e,t,n){if(!n?.map||e.flags.get(`weathering`)===`0`)return t;let r=U.get(n.map);return r||U.set(n.map,r={n:0,m:e.assets.ktx2(n.map).then(async r=>(r.wrapS=r.wrapT=m,r.minFilter=p,r.magFilter=f,r.colorSpace=``,r.anisotropy=4,r.needsUpdate=!0,await S(e.renderer,r),H(t,r,n))).catch(e=>(console.warn(`weathering:`,e.message),t))}),r.n++,r.m}async function G(e,t){let n=t.userData.weather,r=n&&U.get(n.map);if(!n||!r||--r.n>0)return;U.delete(n.map);let i=await e.assets.ktx2(n.map);e.assets.forget?.(n.map),i.dispose(),t.dispose()}var K=`
uniform vec4 uSeason; uniform float uLeaf; uniform vec3 uSunDir, uSunE, uSkyE;
vec3 archSky(vec3 d, float rough) {
  #if defined(USE_ENVMAP) && defined(ENVMAP_TYPE_PMREM)
    return textureLod(envMap, envMapRotation * d, roughnessToMip(rough)).rgb * envMapIntensity;
  #else
    return uSkyE * RECIPROCAL_PI * mix(vec3(2.1, 1.9, 1.7), vec3(.75, .85, 1.), pow(max(d.y, 0.), .4));
  #endif
}
vec3 archWorldLite(vec3 P, vec3 R, float rough) {
  vec3 low = mix(vec3(.10, .095, .07), vec3(.45, .47, .5), uSnow * .7) * RECIPROCAL_PI * (uSkyE * .6 + uSunE * (.4 * max(dot(-R, uSunDir), 0.) + .3 * max(uSunDir.y, 0.)));
  return mix(low, archSky(normalize(vec3(R.x, max(R.y, .012), R.z)), rough), smoothstep(-.04, .06, R.y) * smoothstep(.15, .75, faSkyVis(P, R)));
}
`,q=K+`
uniform sampler2D uSurH;                  // r = top of whatever stands there, minus 240 m, g = share of leaves that fall; smaller mips keep the highest top
uniform highp sampler2DArray uSurC;       // colour seen from the side: summer, autumn, bare
uniform vec4 uSur;                        // west edge, north edge (scene z), 1 / width, 1 / depth in metres
uniform vec2 uSurOn;                      // 1 once loaded, highest top minus 240
vec2 surUv(vec2 p) { return (p - uSur.xy) * uSur.zw; }
/** Patterns on far things are laid out over the height and a sideways measure. Taken from the ray (g x R is the same as P x R) that measure would not change with distance, and leaves smear into bands.
    So there are two fixed ones, along the mirroring wall (surT) and away from it, and the ray's direction decides which counts (surK, 0..1): one of them always runs across the line of sight. */
vec2 surT; float surK;
/** Noise n times per metre on something at that distance. The blur is stated: inside the march, neighbouring pixels are at different places and the card would guess. */
vec4 surNoise(vec2 g, float y, float n, float dist) {
  float lod = max(log2(dist * n * .35), 0.); vec4 a = vec4(0.), b = a;
  if (surK < .99) a = textureLod(uArchNoise, vec2(dot(g, surT), y) * n, lod); if (surK > .01) b = textureLod(uArchNoise, vec2(dot(g, vec2(surT.y, -surT.x)) + 17., y) * n, lod); return mix(a, b, surK); }
/** Crowns are not columns: clumps of leaves, large to small, push the measured top in and out. q in metres. */
float surLump(vec2 q, float y, float dist) { return (surNoise(q, y, .055, dist).r + surNoise(q + 3.1, y, .16, dist).b * .5 - .75) * 5. + (surNoise(q, y, .55, dist).r - .5) * 2.2; }
/** The nearest thing along the ray: rgb its radiance, a how much of the sky it hides. */
vec4 archTrace(vec3 P, vec3 R, float wide) {
  P.y -= 240.; float flatR = length(R.xz), t = .5, end = R.y > .001 ? min(900., (uSurOn.y - P.y) / R.y) : 900., cov = 0., hit = -1., last = 0.; vec2 h = vec2(0.);
  for (int i = 0; i < 26; i++) {
    if (t > end || hit > 0.) break;
    float s = max(1.6, t * .24), lo = P.y + min(R.y * t, R.y * (t + s)); vec2 m = surUv(P.xz + R.xz * (t + s * .5));
    if (m.x < 0. || m.y < 0. || m.x > 1. || m.y > 1.) break;
    if (lo < textureLod(uSurH, m, log2(max(s * flatR * .5, 1.)) + .6).r + 1.) for (int j = 0; j < 4; j++) {
      float q = t + s * (float(j) + 1.) * .25, y = P.y + R.y * q; vec2 g = P.xz + R.xz * q; h = textureLod(uSurH, surUv(g), 0.).rg; float gap = y - h.r; if (h.g > .02 && gap < 4.) gap -= surLump(g, y, q) * min(h.g * 2., 1.);
      if (gap < 0.) {                                                    // inside: step back to the skin
        float a = q - s * .25, b = q; for (int k = 0; k < 5; k++) { float c = .5 * (a + b), v = P.y + R.y * c; vec2 f = P.xz + R.xz * c, z = textureLod(uSurH, surUv(f), 0.).rg; float e = v - z.r; if (z.g > .02) e -= surLump(f, v, c) * min(z.g * 2., 1.); if (e < 0.) { b = c; h = z; } else a = c; }
        hit = b; cov = 1.; break;
      }
      float w = .15 + q * wide; if (gap < w) { cov = max(cov, 1. - gap / w); last = q; }                          // a near miss softens the edge
    }
    t += s;
  }
  if (cov <= 0.) return vec4(0.);
  if (hit < 0.) { hit = last; h = textureLod(uSurH, surUv(P.xz + R.xz * hit), 0.).rg; }
  // The height map steps along a wall that does not run with its grid; a sharp mirror drew the steps as stripes. Walls are looked up a little behind their skin, blurred.
  if (h.g < .3) h.r = max(h.r, textureLod(uSurH, surUv(P.xz + R.xz * hit + R.xz / max(flatR, .05) * 2.2), 1.5).r);
  vec2 g = P.xz + R.xz * hit, hu = surUv(h.g < .3 ? g + R.xz / max(flatR, .05) * 1.2 : g); float y = P.y + R.y * hit, below = h.r - y, leaf = h.g;
  vec3 c = texture(uSurC, vec3(hu, 0.)).rgb * (uSeason.x + uSeason.y) + texture(uSurC, vec3(hu, 1.)).rgb * uSeason.z + texture(uSurC, vec3(hu, 2.)).rgb * uSeason.w;
  float top = 1. - smoothstep(.2, 1.2, below); vec3 n = normalize(mix(vec3(-R.x, 0., -R.z) / max(flatR, .01), vec3(0., 1., 0.), max(top, leaf * .45)));
  float sun = max(dot(n, uSunDir), 0.); if (uSunDir.y > .01 && sun > 0.) for (float k = 7.; k < 60.; k *= 2.4) sun *= smoothstep(1.5, -1.5, textureLod(uSurH, surUv(g + n.xz * 1.5 + uSunDir.xz * k), log2(k * .12 + 1.)).r - y - uSunDir.y * k - 1.);
  c = mix(c, vec3(.78, .8, .84), uSnow * top * (1. - leaf));
  if (leaf > .02) { vec2 v = vec2(mix(dot(g, surT), dot(g, vec2(surT.y, -surT.x)), step(.5, surK)), y); float fray = surNoise(g, y, 1.3, hit).r; c *= .3 + 1.4 * (surNoise(g, y, .11, hit).r * .4 + surNoise(g, y, .43, hit).b * .3 + fray * .3);
    // The rim is leaves with sky between them, but only where there is sky behind: in the middle of a wood it drew white specks.
    float back = 0.; for (float k = 5.; k < 90.; k *= 2.6) back = max(back, smoothstep(-1.5, .5, textureLod(uSurH, surUv(g + R.xz * k), log2(max(k * .15, 1.))).r - y - R.y * k));
    cov *= mix(1., max(smoothstep(.1, .32, fray + .35 * max(below, 0.)), back), leaf);
   
    if (uLeaf < .95) {                                                   // bare trees: trunks and branches against the sky
      float fine = 1. - smoothstep(.004, .02, wide * hit * .05), a1 = texture2D(uArchNoise, vec2(v.x * .055 + y * .02, y * .016)).r, a2 = texture2D(uArchNoise, vec2(v.x * .15 - y * .06, y * .05) + .3).r, up = clamp(below / 9., 0., 1.);
      float twig = max(1. - abs(a1 - .5) * mix(14., 7., up), (.8 - abs(a2 - .5) * 6.5) * mix(1., .55, up)); twig = mix(.3, smoothstep(.05, .75, twig) * .8, fine); cov *= mix(1., mix(max(twig, .08), 1., uLeaf), leaf);
    } }
  return vec4(c * RECIPROCAL_PI * (uSunE * sun + uSkyE * (.32 + .42 * n.y) + uSunE * .05 * max(uSunDir.y, 0.)), cov);
}
vec3 archWorld(vec3 P, vec3 N, vec3 R, float rough) {
  surT = length(N.xz) > .3 ? normalize(vec2(-N.z, N.x)) : normalize(vec2(-R.z, R.x) + 1e-5); { float c = dot(R.xz, surT) / max(length(R.xz), .01); surK = smoothstep(.3, .7, c * c); }
  vec3 sky = archSky(normalize(vec3(R.x, max(R.y, .012), R.z)), rough); float az = atan(R.z, R.x);
  // Far hills, and beyond the measured campus a band of trees
  float hz = .012 + .02 * texture2D(uArchNoise, vec2(az * .4, .31)).r; vec3 far = mix(sky * .62, uSkyE * vec3(.05, .055, .045) + uSunE * .02 * max(uSunDir.y, 0.), .45);
  sky = mix(sky, far, smoothstep(hz + .012, hz - .012, R.y));
  if (uSurOn.x < .5) return sky;
  vec4 s = archTrace(P + N * 3., R, .004 + rough * .35); return mix(sky, s.rgb, s.a);
}
`;function J(e){let n=e.globals,i=new r(new Uint16Array(2),1,1,g,o);i.needsUpdate=!0;let c=new a(new Uint8Array(12),1,1,3);c.needsUpdate=!0;let l={uSeason:n.uSeason,uLeaf:n.uLeaf,uSunDir:n.uSunDir,uSunE:n.uSunE,uSkyE:n.uSkyE,uSurH:{value:i},uSurC:{value:c},uSur:{value:new d},uSurOn:{value:new h}};return{uniforms:l,ready:(async()=>{let[n,i,...c]=await Promise.all([e.assets.json(`arch/surround.json`),e.assets.bin(`arch/surround.bin.z`),...[`summer`,`autumn`,`bare`].map(t=>e.assets.image(`arch/surround-${t}.jpg`,{mips:!1}))]),d=new Uint8Array(await new Response(new Blob([i]).stream().pipeThrough(new DecompressionStream(`deflate`))).arrayBuffer()),m=n.w*n.h,h=s.toHalfFloat,_=new Uint16Array(65536),v=new Uint16Array(256);for(let e=0;e<65536;e++)_[e]=h(n.base+n.range*e/65535-240);for(let e=0;e<256;e++)v[e]=h(e/255);let y=n.w,b=n.h,x=new Uint16Array(m),S=d.subarray(2*m);for(let e=0,t=0;e<b;e++){let e=0;for(let n=0;n<y;n++,t++)e=e+d[t]+(d[m+t]<<8)&65535,x[t]=e}let C=0;for(let e=0;e<m;e++)x[e]>C&&(C=x[e]);let w=[];for(;;){let e=new Uint16Array(y*b*2);for(let t=0;t<y*b;t++)e[t*2]=_[x[t]],e[t*2+1]=v[S[t]];if(w.push({data:e,width:y,height:b}),y<2&&b<2)break;let t=Math.max(1,y>>1),n=Math.max(1,b>>1),r=new Uint16Array(t*n),i=new Uint8Array(t*n);for(let e=0;e<n;e++)for(let a=0;a<t;a++){let o=0,s=0,c=0;for(let r=e*2;r<Math.min(b,e===n-1?b:e*2+2);r++)for(let e=a*2;e<Math.min(y,a===t-1?y:a*2+2);e++){let t=r*y+e;x[t]>o&&(o=x[t]),s+=S[t],c++}r[e*t+a]=o,i[e*t+a]=s/Math.max(c,1)}y=t,b=n,x=r,S=i}let T=new r(w[0].data,n.w,n.h,g,o);T.mipmaps=w,T.generateMipmaps=!1,T.minFilter=p,T.magFilter=f,T.name=`arch-surround`,T.needsUpdate=!0;let E=document.createElement(`canvas`),D=c[0].image;E.width=D.width,E.height=D.height;let O=E.getContext(`2d`,{willReadFrequently:!0}),k=new Uint8Array(D.width*D.height*4*3);c.forEach((e,t)=>{O.drawImage(e.image,0,0),k.set(O.getImageData(0,0,D.width,D.height).data,t*D.width*D.height*4),e.dispose()});let A=new a(k,D.width,D.height,3);A.format=u,A.colorSpace=t,A.minFilter=A.magFilter=f,A.name=`arch-surround-color`,A.needsUpdate=!0,l.uSurH.value=T,l.uSurC.value=A,l.uSur.value.set(n.x0,n.zN,1/(n.w*n.res),1/(n.h*n.res)),l.uSurOn.value.set(1,n.base+n.range*C/65535-240)})().catch(e=>{console.warn(`arch: no surroundings in reflections,`,e.message)})}}var Y={uBelfry:{value:new d},uBelfryX:{value:new h(1,0)}},ae=`
uniform vec4 uBelfry; uniform vec2 uBelfryX;
float archLampLine(vec3 P, vec3 N, vec3 a, vec3 b, float reach) {
  vec3 ab = b - a, d = a + ab * clamp(dot(P - a, ab) / max(dot(ab, ab), 1e-4), 0., 1.) - P; float q = dot(d, d), w = max(1. - q / (reach * reach), 0.);
  return max(dot(N, d), 0.) / sqrt(q + 1e-4) * w * w / (q + .35);
}
vec3 archBelfry(vec3 P, vec3 N) {
  float bell = 0.;
  vec3 q = P - uBelfry.xyz;
  if (uBelfry.w > 0. && q.y > 32.9 && q.y < 39.6 && dot(q.xz, q.xz) < 40.) {
    /* All four sides are alike: turn the point to one of them. x along the wall, y up, z out. */
    vec2 Z = vec2(-uBelfryX.y, uBelfryX.x), p = vec2(dot(q.xz, uBelfryX), dot(q.xz, Z)), n = vec2(dot(N.xz, uBelfryX), dot(N.xz, Z));
    if (abs(p.x) > abs(p.y)) { p = p.yx; n = n.yx; } if (p.y < 0.) { p.y = -p.y; n.y = -n.y; }
    vec3 a = vec3(p.x, q.y, p.y), m = vec3(n.x, N.y, n.y);
    bell = uBelfry.w * (.75 * (a.z < 3.37 ? 1. + 1.1 * (a.y - 33.2) : (1. - smoothstep(1.9, 3.1, abs(a.x)))) /* spots aimed up the columns: they stay bright to the top */ * archLampLine(a, m, vec3(-1.5, 33.22, 3.5), vec3(1.5, 33.22, 3.5), a.z < 3.37 ? 9. : 5.) + 1.7 * archLampLine(a, m, vec3(-1.9, 33.5, 2.05), vec3(1.9, 33.5, 2.05), 8.));
  }
  return vec3(1., .54, .06) * bell;
}
`,oe=`
attribute vec4 color; attribute float _matid;
#ifndef USE_UV1
attribute vec2 uv1;                       // place in the building's own weather map
#endif
varying vec2 vArchUv, vArchUv1; varying vec4 vArchTint; varying vec3 vArchP; flat varying int vArchId;
`,se=`
vArchUv = uv; vArchUv1 = uv1; vArchId = int(_matid + .5); vArchTint = color; if (color.r + color.g + color.b == 0.) vArchTint = vec4(1., 1., 1., .3);
{ vec4 p = vec4(transformed, 1.);
  #ifdef USE_BATCHING
    p = batchingMatrix * p;
  #endif
  #ifdef USE_INSTANCING
    p = instanceMatrix * p;
  #endif
  vArchP = (modelMatrix * p).xyz; }
`,ce=`
varying vec2 vArchUv, vArchUv1; varying vec4 vArchTint; varying vec3 vArchP; flat varying int vArchId;
uniform vec4 uMatC[96], uMatD[96];
uniform vec4 uArchQ;                      // relief: steps, reach in metres; shadow steps; 1 = height is in normal.b
vec3 aT, aB, aN; vec2 aM; float aLod, aH, aRelief, aAO, aTexel; int aId;

// Height lives in the clean normal map (blue) when the arrays say so. In the small-file orh map it comes in 4 x 4 blocks, so it is read a little blurred there.
float archHeight(vec2 m, float lod) { return uArchQ.w > .5 ? textureLod(uMatNormal, archTile(aId, m, lod), lod).z : textureLod(uMatOrh, archTile(aId, m, lod + .8), lod + .8).z; }

/** Walks the view ray into the stone. Moves aM, sets aH. */
void archParallax(vec3 V, float depth, float texel) {
  vec3 v = vec3(dot(V, aT), dot(V, aB), max(dot(V, aN), .14)); vec2 d = -v.xy / v.z * depth;
  float n = clamp(ceil(length(d) / (1.6 * texel * exp2(aLod))), 6., uArchQ.x), s = 1. / n, t = 0., h = archHeight(aM, aLod), ph = h, pt = 0.;
  for (int i = 0; i < 64; i++) { if (1. - t <= h || t >= 1.) break; pt = t; ph = h; t += s; h = archHeight(aM + d * t, aLod); }
  for (int i = 0; i < 2; i++) { float a = (1. - pt) - ph, b = h - (1. - t), k = a + b > 1e-5 ? clamp(a / (a + b), .05, .95) : .5, c = mix(pt, t, k), e = archHeight(aM + d * c, aLod); if (e >= 1. - c) { t = c; h = e; } else { pt = c; ph = e; } }
  aM += d * t; aH = 1. - t;
}
/** How much of the light gets past the neighbouring stones. L in world space. */
float archReliefShadow(vec3 L) {
  vec3 l = vec3(dot(L, aT), dot(L, aB), dot(L, aN)); if (l.z <= 0.) return 1.;
  float micro = clamp(l.z + 2. * aAO * aAO - 1. + .35, 0., 1.); if (aRelief <= 0.) return micro;
  vec2 d = l.xy / max(l.z, .08) * aRelief; float room = min(1. - aH, 1.), n = uArchQ.z, s = 0., lod = max(aLod, log2(max(length(d) * room / n / aTexel, 1.)) + .5);   // heights blurred to the step, so the edge has no teeth
  for (float i = 1.; i <= n; i++) { float t = (i - .4) / n * room; s = max(s, (archHeight(aM + d * t, lod) - (aH + t) - .03) / (.08 + .3 * t)); }
  return (1. - smoothstep(0., 1., s)) * mix(1., micro, .5);
}
`,le=`
void RE_Direct_Arch(const in IncidentLight directLight, const in vec3 gp, const in vec3 gn, const in vec3 gv, const in vec3 gc, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  IncidentLight l = directLight; l.color *= archReliefShadow(transformDirectionByInverseViewMatrix(l.direction, viewMatrix));
  RE_Direct_Physical(l, gp, gn, gv, gc, material, reflectedLight);
}
#undef RE_Direct
#define RE_Direct RE_Direct_Arch
`,ue=`
float aRough, aMetal; vec3 aNw;
{
  aId = clamp(vArchId, 0, 95); aM = vArchUv; vec4 A = uMatA[aId], C = uMatC[aId], D = uMatD[aId];
  aN = transformDirectionByInverseViewMatrix(normalize(vNormal), viewMatrix); vec3 V = cameraPosition - vArchP; float dist = length(V); V /= dist;
  if (dot(aN, V) < 0. && !gl_FrontFacing) aN = -aN;
  vec2 dx = dFdx(vArchUv), dy = dFdy(vArchUv); vec3 px = dFdx(vArchP), py = dFdy(vArchP);
  { vec3 c1 = cross(py, aN), c2 = cross(aN, px); aT = c1 * dx.x + c2 * dy.x; aB = c1 * dx.y + c2 * dy.y;
    float lt = length(aT), lb = length(aB);
    if (lt < 1e-12 || lb < 1e-12) { aT = abs(aN.y) > .98 ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), aN)); aB = cross(aN, aT); } else { aT /= lt; aB /= lb; } }
  vec2 fw = max(abs(dx), abs(dy)) / A.xy; aLod = max(0., log2(max(fw.x, fw.y) * float(textureSize(uMatOrh, 0).x))); aLod = max(aLod, archSoft(aId) - 1.);
  aH = 1.; float near = (1. - smoothstep(uArchQ.y * .5, uArchQ.y, dist)) * step(.5, uArchQ.x) * step(.004, A.z); aRelief = A.z * near;
  aTexel = A.x / float(textureSize(uMatOrh, 0).x); if (aRelief > 0.) archParallax(V, aRelief, aTexel);
  Mat s = matSampleGrad(aId, aM, dx, dy); aAO = s.ao; vec3 col = s.color * vArchTint.rgb; aRough = s.rough; aMetal = s.metal;

  // Where we are on the building: along the wall, and height. Continuous round flat walls, which the uv need not be.
  bool wall = abs(aN.y) < .7; vec2 w = wall ? vec2(abs(aN.x) > abs(aN.z) ? vArchP.z : vArchP.x, vArchP.y) : vArchP.xz;   /* not position times normal: 1 degree of tilt moved it by metres, a new stain on every facet */
  vec4 n1 = texture2D(uArchNoise, w * .021), n2 = texture2D(uArchNoise, w * .13 + .37), n3 = texture2D(uArchNoise, vArchUv * .61);

  // Large patches first: no wall is one colour.
  float big = (n1.r - .5) * .22 + (n2.r - .5) * .14; float amount = D.x + D.y > 0. ? 1. : .45;
  col *= 1. + big * amount; col *= mix(vec3(1.), vec3(1.045, 1., .94), (n1.b - .5) * 1.4 * amount);
  if (s.share > 0.) { float r = fract(s.share * 7.31 + n1.g * .0); col *= 1. + (r - .5) * .1; }

  // Ageing. Landmarks bring a baked map: core/arch/weather.ts. The rest is led by the painted value.
  if (uWeatherP.x > .5) { if (D.x > 0.) archWeather(texture2D(uWeather, vArchUv1), col, aRough, s.normal, s.height, s.ao, s.share, w, vArchUv, aN.y, .5 - .5 * aN.z, aLod, A, D, n1, n2, n3); }
  else {
  // W rises towards sills and gutters (water runs down from there) or towards the ground (splash).
  float W = clamp(vArchTint.a, 0., 1.), dW = dFdx(W) * px.y + dFdy(W) * py.y; dW /= max(px.y * px.y + py.y * py.y, 1e-10);
  if (D.x > 0.) {
    float run = smoothstep(.02, .16, dW), spl = smoothstep(.02, .16, -dW), hard = smoothstep(.34, .85, W), old = smoothstep(.1, .7, W);
    float r1 = texture2D(uArchNoise, vec2(w.x * .43, w.y * .05)).g, r2 = texture2D(uArchNoise, vec2(w.x * .13 + .3, w.y * .022)).g, r = r1 * .6 + r2 * .4;
    float streak = run * smoothstep(1. - hard, 1.28 - hard * .95, r) * D.x, patina = old * D.x * smoothstep(.45, 1., n2.b * .6 + n1.r * .5) * .3;
    float north = .5 - .5 * aN.z, damp = spl * smoothstep(1. - hard, 1.3 - hard * .9, n2.b * .5 + n3.r * .5);
    vec3 dirt = D.w == 1. ? vec3(.12, .048, .02) : D.w == 2. ? vec3(.07, .075, .055) : vec3(.05, .046, .04);
    if (D.w == 3.) { float bloom = run * smoothstep(1.02 - hard * .5, 1.3 - hard * .5, r2 * .7 + n3.b * .3); col = mix(col, vec3(.42, .39, .35), bloom * .35); }
    col = mix(col, dirt + col * .25, clamp(streak * .62 + patina, 0., .85));
    col = mix(col, mix(vec3(.055, .05, .038), vec3(.045, .062, .018), D.y * (.35 + .65 * north) * n3.b), damp * (.35 + .4 * D.y));
    float lich = D.z * old * smoothstep(.86, .93, n3.b * .75 + n2.r * .25) * smoothstep(.35, .7, n1.b); col = mix(col, vec3(.30, .31, .23), lich * .55);
    aRough = mix(aRough, .92, clamp(streak + damp + lich, 0., 1.) * .7);
    if (wall) { float cr = archCrust(col, s.normal, s.share, A.z, aLod, 1., old, n3, n2); col = mix(col, archFilm(col), cr * .8); }
  }
  }
  aNw = normalize(aT * s.normal.x + aB * s.normal.y + aN * s.normal.z);
  // Snow lies on what the builder made level, never on the roughness of a wall. It thins out on slopes, melts off ledges in patches, and fills the low places first.
  if (uSnow > .001 && aN.y > .3) {
    bool roof = C.w > 1.5; float slope = roof ? smoothstep(.34, .8, aN.y) : smoothstep(.72, .95, aN.y), patch_ = n2.r * .55 + n1.b * .3 + n3.b * .15, sunny = max(dot(aN, normalize(vec3(-.25, .6, .75))), 0.);
    float deep = uSnow * (roof ? C.w - 2. : C.w) * slope * 1.5 - patch_ * (.75 + .35 * sunny) - (s.height - .5) * .25 * step(.008, A.z), snow = smoothstep(0., .22, deep);
    col = mix(col, vec3(.80, .83, .88), snow); aRough = mix(aRough, .8, snow); aNw = normalize(mix(aNw, aN, snow * .85)); aAO = mix(aAO, 1., snow * .8); aMetal *= 1. - snow;
  }
  diffuseColor.rgb = clamp(col, vec3(0.), vec3(.95));
}
`,de=`
if (material.roughness < .3) {
  vec3 v = normalize(cameraPosition - vArchP), n = normalize(mix(aN, aNw, .35)); vec2 c = floor(vArchUv / vec2(1.5, 1.2)); vec3 k = archRnd(ivec3(c, aId)); n = normalize(n + (aT * (k.x - .5) + aB * (k.y - .5)) * .012);
  vec3 r = reflect(-v, n); if (dot(r, aN) > .01) reflectedLight.indirectSpecular = mix(archWorldLite(vArchP, r, material.roughness) * EnvironmentBRDF(geometryNormal, geometryViewDir, material.specularColorBlended, 1., material.roughness) * aAO, reflectedLight.indirectSpecular, smoothstep(.22, .3, material.roughness));
}
`;function et(e,t,n){let r=new i({color:0xffffff,roughness:.85,metalness:0});r.name=`arch-opaque`;let a=V();return r.onBeforeCompile=r=>{Object.assign(r.uniforms,t.uniforms,{uArchQ:n,uSeason:e.globals.uSeason,uLeaf:e.globals.uLeaf},Y,a),r.vertexShader=r.vertexShader.replace(`#include <common>`,`#include <common>
`+oe).replace(`#include <project_vertex>`,`#include <project_vertex>
`+se),r.fragmentShader=r.fragmentShader.replace(`#include <common>`,`#include <common>
`+I+ie+ae+ce).replace(`#include <lights_physical_pars_fragment>`,`#include <lights_physical_pars_fragment>
`+le+K).replace(`#include <map_fragment>`,ue).replace(`#include <roughnessmap_fragment>`,`#include <roughnessmap_fragment>
roughnessFactor = aRough;`).replace(`#include <metalnessmap_fragment>`,`#include <metalnessmap_fragment>
metalnessFactor = aMetal;`).replace(`#include <normal_fragment_maps>`,`normal = normalize((viewMatrix * vec4(aNw, 0.)).xyz);
#include <normal_fragment_maps>`).replace(`#include <aomap_fragment>`,`#include <aomap_fragment>
reflectedLight.indirectDiffuse *= aAO * archCave(diffuseColor.rgb); reflectedLight.indirectSpecular *= aAO * aCave;`+de+`
if (uBelfry.w > 0.) reflectedLight.directDiffuse += archBelfry(vArchP, aNw) * diffuseColor.rgb * RECIPROCAL_PI;`)},r.customProgramCacheKey=()=>`arch-opaque-7`,e.shade(r,{snow:0})}var tt=`
uniform highp sampler2DArray uRooms;      // 2i: daylight, a = nearness (1 at the glass, 0 at the back wall); 2i + 1: lamps, a = brightness of the material
uniform vec4 uRoom[16];                   // width, height, depth in metres, area of the window it was lit through
uniform float uRoomFrame;                 // number of the frame: the search begins a little further on in every one
uniform vec2 uRoomsOn;                    // 1 once loaded, picture size
struct Room { int id; vec3 hit, nor; vec2 uv; float lod, blind, slat, cloth, lamp, open, deep, jamb; vec3 blindAlb, clothAlb, lampCol; };

/** kind: 0 unknown, 1 home, 2 dormitory, 3 teaching and offices, 4 laboratory, 5 library, 6 shop or cafe, 7 lobby and stairs */
int archPick(float kind, vec2 s, vec3 r) {
  int k = int(kind + .5), i = int(r.x * 7.99); bool wide = s.x > 2.7, tall = s.y > 2.7;
  if (k == 1) return wide ? 0 : i < 3 ? 0 : i < 6 ? 1 : 2;
  if (k == 2) return wide ? 4 : i < 6 ? 3 : i < 7 ? 4 : 15;
  if (k == 4) return i < 5 ? 10 : i < 6 ? 6 : 7;
  if (k == 5) return tall ? 12 : i < 5 ? 11 : 5;
  if (k == 6) return i < 6 ? 13 : 14;
  if (k == 7) return i < 6 ? 14 : 15;
  if (wide) return k == 3 ? (i < 3 ? 7 : i < 5 ? 8 : i < 7 ? 9 : 10) : (i < 3 ? 7 : i < 4 ? 8 : i < 5 ? 9 : i < 6 ? 10 : i < 7 ? 14 : 4);
  if (tall) return i < 2 ? 12 : i < 4 ? 8 : i < 5 ? 14 : i < 7 ? 5 : 15;
  return i < 3 ? 5 : i < 5 ? 6 : i < 6 ? 8 : i < 7 ? 9 : k == 3 ? 6 : 3;
}

/** p: metres on the opening, d: view direction (x along, y up, z into the room), s: size of the opening, a: seed, lamp chance, blind, frosting. pix: metres per pixel. */
Room archRoom(vec2 p, vec3 d, vec2 s, vec4 a, float kind, vec2 cell, float bar, float pix, float dist) {
  Room o; int k = int(a.x * 65535.) + int(s.x * 100.); vec3 r = archRnd(ivec3(k, 3, 1)), u = archRnd(ivec3(k, 9, 4)); o.id = archPick(kind, s, archRnd(ivec3(k, 5, 2)));
  vec4 R = uRoom[o.id]; vec3 b = R.xyz; float sill = s.y > 2.2 ? .04 : clamp(b.y - s.y - .3, .1, .9);
  b.x = max(b.x, s.x + .3); b.y = max(b.y, sill + s.y + .1); b.z *= sqrt(b.x * b.y / (R.x * R.y)); o.open = clamp(s.x * s.y / R.w, .3, 2.);
  d.z = max(d.z, .04); vec2 slope = d.xy / d.z;
  // Old walls are thick: behind the glass comes a white plaster reveal, half a metre deep, before the room begins.
  o.deep = s.x > 2.7 ? .06 : max(cell.x, cell.y) < 1.3 ? .42 + .16 * u.y : .2; o.jamb = 0.; vec2 p0 = p; p += slope * o.deep;
  vec2 P = (p + vec2(mix(.15, b.x - s.x - .15, r.y), sill)) / b.xy, g = slope * b.z / b.xy;
  if (r.z < .5) { P.x = 1. - P.x; g.x = -g.x; }
  // Where the ray leaves the box, as w = 1 / (1 + depth): in the picture the ray is a straight line and w runs evenly along it.
  vec2 e = (mix(P, 1. - P, step(vec2(0.), g))) / max(abs(g), vec2(1e-5)); float z = min(1., min(e.x, e.y)), w1 = 1. / (1. + z), w = w1, hidden = 0.; bool thing = false;
  o.nor = z == 1. ? vec3(0., 0., -1.) : e.x < e.y ? vec3(-sign(slope.x), 0., 0.) : vec3(0., -sign(slope.y), 0.);
  o.lod = log2(max(pix * (1. + z * b.z / max(dist, .1)) * w1 * uRoomsOn.y / min(b.x, b.y * 1.4), 1.)); vec2 q0 = .5 + (P - .5) + 0. * g, dq = g - (P - .5);
  // q(w) = .5 + (P - .5) w + g (1 - w)
  if (pix < .05) {                                                      // furniture: walk along the ray until it dives below the painted depth
    float n = pix < .012 ? 40. : pix < .025 ? 24. : 12., last = 1., N = uRoomsOn.y; int lay = o.id * 2; bool was = false;
    #define ROOM_NEAR(w) (.5 + .5 * texelFetch(uRooms, ivec3((q0 + dq * (1. - (w))) * N, lay), 0).a)
    // At a flat angle even steps meet the edge of a table in one pixel and jump over it in the next: combs. Another start in every pixel and frame turns them into noise, and the gathered frames take that out.
    float skip = fract(52.9829189 * fract(dot(gl_FragCoord.xy + uRoomFrame * 5.588238, vec2(.06711056, .00583715))));
    for (float i = 1.; i <= n; i++) {
      float t = 1. - (1. - w1) * (i < n ? i - skip : n) / n; bool under = ROOM_NEAR(t) > t + .004;
      if (under && !was) {                                               // from in front of something to behind it: through its face, or past its edge?
        float lo = t, hi = last; for (int j = 0; j < 5; j++) { float c = .5 * (lo + hi); if (ROOM_NEAR(c) > c + .004) lo = c; else hi = c; }
        if (ROOM_NEAR(lo) - lo < .34 * lo * lo / b.z + .006) { w = lo; thing = lo > w1 + .01; break; }
      }
      was = under; last = t;
    }
    if (!thing) hidden = smoothstep(.015, .05, ROOM_NEAR(w1) - w1);
  }
  o.uv = q0 + dq * (1. - w); z = (1. / w - 1.) * b.z; o.hit = vec3(p + slope * z, z + o.deep); if (thing) o.nor = vec3(0., .7, -.7); o.lod = max(o.lod, hidden * 4.5);   // nothing was painted behind the furniture: blur what is there

  p = p0; { vec2 e = mix(p, s - p, step(vec2(0.), slope)) / max(abs(slope), vec2(1e-5)); float t = min(e.x, e.y); if (t < o.deep) { o.jamb = 1.; o.hit = vec3(p + slope * t, t); o.nor = e.x < e.y ? vec3(-sign(slope.x), 0., 0.) : vec3(0., -sign(slope.y), 0.); } }

  // Blinds hang 7 cm behind the glass, curtains a little further in.
  float soft = max(.006, pix); vec2 h = p + slope * .07; float bh = a.z;
  bool hall = s.y > 2.7 || (bar > 0. && bar < .016);                    // tall and leaded windows never had blinds
  if (bh < .004 && !hall) { vec3 y = archRnd(ivec3(k, 21, 6)); bh = y.x < (s.x > 2.7 ? .6 : .3) ? 0. : y.x < .75 ? mix(.38, .62, y.y) : mix(.15, .95, y.y); }   // 0 means nobody said: most real windows have a blind about half way down
  float low = s.y * (1. - bh); o.blind = 0.; o.slat = 1.; o.cloth = 0.; bool home = kind > .5 && kind < 2.5;
  o.blindAlb = mix(vec3(.62, .57, .47), vec3(.74, .74, .71), step(.35, u.x)); o.clothAlb = u.y < .3 ? vec3(.62, .58, .5) : u.y < .5 ? vec3(.32, .1, .08) : u.y < .7 ? vec3(.15, .2, .27) : vec3(.42, .36, .26);
  if (!hall && u.z > (home ? .45 : .93)) {                                        // curtains drawn to both sides
    vec2 c = p + slope * .12; float side = min(c.x, s.x - c.x), cw = s.x * (.1 + .4 * bh) * (1. + .12 * sin(c.y * 1.7 + u.x * 9.)), x = c.x + .03 * sin(c.y * 2.3 + u.y * 9.);
    float fold = .5 + .5 * sin(x * 57. + 1.4 * sin(x * 21. + u.z * 20.)); o.cloth = smoothstep(cw + soft, cw - soft, side); o.clothAlb *= mix(mix(.55, 1.12, fold), .86, smoothstep(.02, .06, pix));
  } else if (bh > .01) {
    o.blind = smoothstep(low - soft, low + soft, h.y);
    if (u.z > (home ? .25 : .5)) {                                       // slats: what shows between them depends on their tilt and on the eye
      float gap = u.x > .5 ? .05 : .028, tilt = mix(.25, 1.25, u.y), up = 1.12 * (sin(tilt) - slope.y * cos(tilt)), cover = clamp(abs(up), .12, 1.), f = fract(h.y / gap), fine = smoothstep(gap * .25, gap * .8, pix);
      o.slat = mix(smoothstep(cover + pix / gap, cover - pix / gap, f), cover, fine); float x = clamp(f / cover, 0., 1.); o.blindAlb *= mix(mix(up > 0. ? .62 : .5, 1.05, x), .84, fine);
    } else o.blindAlb *= 1. - .25 * smoothstep(low + .035, low + .03, h.y) * smoothstep(.02, .005, pix) * step(low, h.y);   // hem bar of a roller blind
  }
  vec3 l = archRnd(ivec3(k, 11, 8)); bool warm = home || o.id < 6 || o.id == 12 || o.id == 13;
  o.lamp = step(l.x, a.y) * (.65 + .7 * l.z);
  // Seen from a dark lawn every lit window is deep yellow (photographs of the quad at dusk: about 240 190 95), here and there one is paler. The film curve pales bright light, so the colour is stronger here than in the picture.
  o.lampCol = warm ? mix(vec3(1., .37, .02), vec3(1., .45, .06), l.y) : l.y < .6 ? vec3(1., .43, .04) : l.y < .9 ? vec3(1., .49, .09) : vec3(1., .64, .26);
  o.lampCol *= mix(.22, 1., smoothstep(0., .55, u.z * .5 + l.z * .5));   // some rooms have only one lamp on
  return o;
}

/** E: daylight on the outside of the pane. sun, L: direct light on the pane and where it comes from (x along, y up, z out). s, cell: opening and panes. */
vec3 archRoomLight(Room o, vec2 p, vec2 slope, vec3 E, vec3 sun, vec3 L, vec2 s, vec2 cell, float night, float nits) {
  vec3 day, lit; float alb = .4;
  if (uRoomsOn.x > .5) { day = textureLod(uRooms, vec3(o.uv, float(o.id * 2)), o.lod).rgb * .12; vec4 n = textureLod(uRooms, vec3(o.uv, float(o.id * 2 + 1)), o.lod); lit = n.rgb * 8.; alb = n.a; } else { day = vec3(.012); lit = vec3(1.); }
  float on = o.lamp * smoothstep(.02, .3, night + .18 * step(.75, o.lamp)); bool work = o.id == 6 || o.id == 7 || o.id == 10; float level = nits * (work ? 95. : o.id < 3 ? 48. : 68.);
  vec3 lamp = o.lampCol * on * level * .6 / (.6 + level);             // the night exposure would burn every room white; hold each one as a whole about a stop and a half over grey, the light meter adds the rest
  vec3 c = day * (E * 1.6 + sun * L.z * .9) * o.open + lamp * lit;
  if (o.jamb > .5) { float t = o.hit.z / o.deep; alb = .74; day = vec3(.74); c = alb * RECIPROCAL_PI * (E * mix(.46, .26, t) + sun * L.z * .12) + lamp * mix(.35, .8, t); }
  if (L.z > .02 && o.hit.z > .02) {                                      // sun patches: does the way back to the sun pass through a pane?
    vec2 w = o.hit.xy + L.xy / L.z * o.hit.z, e = min(w, s - w), q = abs(fract(w / cell) - .5) * cell; float soft = .006 + .0047 * o.hit.z / L.z, bar = smoothstep(cell.x * .5 - .014 - soft, cell.x * .5 - .014 + soft, q.x), bay = smoothstep(cell.y * .5 - .014 - soft, cell.y * .5 - .014 + soft, q.y);
    float in_ = smoothstep(-soft, soft, min(e.x, e.y)) * (1. - max(bar, bay) * min(1., .014 / soft)); vec3 hue = day / max(dot(day, vec3(.2126, .7152, .0722)), 1e-5);
    c += clamp(hue, .4, 1.8) * alb * RECIPROCAL_PI * sun * max(dot(o.nor * vec3(1., 1., -1.), L), .12) * .8 * in_ * (1. - o.blind);
  }
  vec3 front = RECIPROCAL_PI * .85 * (E + sun * L.z), back = lamp * (.55 + .25 * smoothstep(0., s.y, p.y)) * RECIPROCAL_PI * 3.;
  vec3 cloth = o.clothAlb * front + o.clothAlb * back * .35; c = mix(c, cloth, o.cloth);
  return mix(c, o.blindAlb * (front + back * .5), o.blind * o.slat);
}
`;function nt(e){let t=new a(new Uint8Array(128).fill(90),1,1,32);t.needsUpdate=!0;let n={uRooms:{value:t},uRoom:{value:Array.from({length:16},()=>new d(5,3,5,3))},uRoomsOn:{value:new h(0,512)},uRoomFrame:e.globals.uFrame??{value:0}};return{uniforms:n,ready:(async()=>{let[t,r]=await Promise.all([e.assets.json(`arch/rooms.json`),e.assets.ktx2(`arch/rooms.ktx2`)]);r.wrapS=r.wrapT=m,r.anisotropy=1,r.needsUpdate=!0,t.rooms.forEach((e,t)=>n.uRoom.value[t].set(...e.size,e.window)),n.uRooms.value=r,n.uRoomsOn.value.set(1,t.size)})().catch(e=>{console.warn(`arch: plain rooms only,`,e.message)})}}var rt=`
attribute vec4 color; attribute vec4 _lights; attribute vec3 _frame; attribute float _room;
#ifndef USE_UV1
attribute vec2 uv1;
#endif
varying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying vec4 vGa, vGl, vGf;
`,it=`
vGm = uv; vGs = max(uv1, vec2(.05)); vGa = color; vGl = _lights; vGf = vec4(_frame.r + _frame.g + _frame.b > 0. ? _frame : vec3(.78, .76, .7), _room);
if (vGl.x < .5) { vGl = vec4(max(1., round(vGs.x / (vGs.x * vGs.y < 2.5 ? .5 : 1.5))), max(1., round(vGs.y / (vGs.x * vGs.y < 2.5 ? .6 : 1.8))), 0., 0.); }
{ vec4 p = vec4(transformed, 1.);
  #ifdef USE_BATCHING
    p = batchingMatrix * p;
  #endif
  #ifdef USE_INSTANCING
    p = instanceMatrix * p;
  #endif
  vArchP = (modelMatrix * p).xyz; }
`,at=`
varying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying vec4 vGa, vGl, vGf;
uniform float uNight, uDusk;
vec3 gSun, gSunL;                         // sun and moon on the pane after shadows, and where it comes from (room frame)
vec3 gT, gB, gN;
`,ot=`
void RE_Direct_Glass(const in IncidentLight directLight, const in vec3 gp, const in vec3 gn, const in vec3 gv, const in vec3 gc, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  RE_Direct_Physical(directLight, gp, gn, gv, gc, material, reflectedLight);
  vec3 L = transformDirectionByInverseViewMatrix(directLight.direction, viewMatrix); float z = dot(L, gN);
  if (z > 0. && dot(directLight.color, vec3(1.)) > dot(gSun, vec3(1.))) { gSun = directLight.color; gSunL = vec3(dot(L, gT), dot(L, gB), z); }
}
#undef RE_Direct
#define RE_Direct RE_Direct_Glass
`,st=`
float gFrame, gRough, gF; vec2 gSlope, gCell; vec3 gNw, gV, gRefl; Room gRoom;
{
  gN = transformDirectionByInverseViewMatrix(normalize(vNormal), viewMatrix); gV = cameraPosition - vArchP; float dist = length(gV); gV /= dist; if (!gl_FrontFacing) gN = -gN;
  vec2 dx = dFdx(vGm), dy = dFdy(vGm); vec3 px = dFdx(vArchP), py = dFdy(vArchP);
  { vec3 c1 = cross(py, gN), c2 = cross(gN, px); gT = c1 * dx.x + c2 * dy.x; gB = c1 * dx.y + c2 * dy.y; float lt = length(gT), lb = length(gB);
    if (lt < 1e-12 || lb < 1e-12) { gT = abs(gN.y) > .98 ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), gN)); gB = cross(gN, gT); } else { gT /= lt; gB /= lb; } }
  float pix = max(length(dx), length(dy));                              // metres per pixel on the pane
  int seed = int(vGa.x * 65535.) + int(floor(vGs.x * 100.)) * 7;

  // Panes. Small ones are old: each sits a little askew in its putty and the glass itself is wavy. Large ones are flat but bulge like cushions.
  vec2 cell = vGs / vGl.xy, pq = vGm / cell, pid = floor(pq), pf = pq - pid; vec3 r = archRnd(ivec3(pid, seed));
  float old = 1. - smoothstep(.75, 1.25, max(cell.x, cell.y)), seen = 1. - smoothstep(.15, .6, pix / min(cell.x, cell.y));
  vec2 bend = (r.xy - .5) * mix(.012, .034, old);
  vec2 wq = vGm * vec2(1.1, .42) + r.xy * 9.; bend += (vec2(texture2D(uArchNoise, wq).r, texture2D(uArchNoise, wq * .8 + .43).b) - .5) * vec2(.034, .018) * old * (1. - smoothstep(.02, .12, pix));
  bend += (pf - .5) * (r.z - .25) * .009 * (1. - old);      // modern plate: a slight cushion, or the trees in it fold into swirls
  vec3 n = normalize(gN + (gT * bend.x + gB * bend.y) * seen);

  // Reflection
  float c = clamp(dot(n, gV), .02, 1.), f1 = .043 + .957 * pow(1. - c, 5.); gF = 2. * f1 / (1. + f1); gF = mix(2. * gF / (1. + gF), gF, old);
  vec3 R = reflect(-gV, n); if (dot(R, gN) < .01) R = normalize(R + gN * (.01 - dot(R, gN)));
  gRough = mix(.05, .5, vGa.w); gRefl = archWorld(vArchP, gN, R, gRough);

  // Bars and frame drawn by the shader where the mesh has none
  vec2 edge = min(vGm, vGs - vGm), bar = (.5 - abs(pf - .5)) * cell; float e = min(edge.x, edge.y), aa = max(pix * .7, 1e-4);
  gFrame = vGl.w > 0. ? clamp((vGl.w - e) / aa * .5 + .5, 0., 1.) : 0.;
  if (vGl.z > 0.) { vec2 b = clamp((vGl.z * .5 - bar) / aa * .5 + .5, 0., 1.) * min(vec2(1.), vGl.z / aa); b *= step(vec2(.5), min(pq, vGl.xy - pq) / max(vec2(.5), .0001)) ; gFrame = max(gFrame, max(b.x, b.y)); }

  // The room
  vec3 d = vec3(dot(-gV, gT), dot(-gV, gB), dot(gV, gN));
  gRoom = archRoom(vGm, d, vGs, vGa, vGf.w, cell, vGl.z, pix, dist); gSlope = d.xy / max(d.z, .04); gCell = cell;
  float dust = .012 + .05 * smoothstep(.06, .0, min(min(pf.x, 1. - pf.x) * cell.x, pf.y * cell.y)) * texture2D(uArchNoise, vGm * 1.7).r;
  diffuseColor.rgb = mix(vec3(dust * .35), vGf.rgb, gFrame); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.5), vGa.w * .6 * (1. - gFrame));
  gNw = normalize(mix(n, gN, gFrame)); gRough = mix(gRough, .45, gFrame);
}
`,ct=`
{
  vec3 E = faAmbient(vArchP, gN) * uShadeOpt.z + faSkyOpen(gN) * (1. - uShadeOpt.z);
  vec3 inside = archRoomLight(gRoom, vGm, gSlope, E, gSun, gSunL, vGs, gCell, max(uNight, .05 * uDusk), uNits * (1. + 32. * uDusk * (1. - uNight))) * (1. - gF) * .92;
  reflectedLight.indirectSpecular = reflectedLight.indirectSpecular * gFrame + (inside * (1. - .75 * vGa.w) + gRefl * gF) * (1. - gFrame);
}
`;function lt(e,t,n){let r=new i({color:0xffffff,roughness:.05,metalness:0});return r.name=`arch-glass`,r.onBeforeCompile=r=>{Object.assign(r.uniforms,t.uniforms,n,{uNight:e.globals.uNight,uDusk:e.globals.uDusk}),r.vertexShader=r.vertexShader.replace(`#include <common>`,`#include <common>
`+rt).replace(`#include <project_vertex>`,`#include <project_vertex>
`+it),r.fragmentShader=r.fragmentShader.replace(`#include <common>`,`#include <common>
`+I+at).replace(`#include <lights_physical_pars_fragment>`,`#include <lights_physical_pars_fragment>
`+ot+q+tt).replace(`#include <map_fragment>`,`gSun = vec3(0.); gSunL = vec3(0., 0., 1.);
`+st).replace(`#include <roughnessmap_fragment>`,`#include <roughnessmap_fragment>
roughnessFactor = gRough;`).replace(`#include <normal_fragment_maps>`,`normal = normalize((viewMatrix * vec4(gNw, 0.)).xyz);
#include <normal_fragment_maps>`).replace(`#include <aomap_fragment>`,`#include <aomap_fragment>
`+ct)},r.customProgramCacheKey=()=>`arch-glass-2`,e.shade(r,{snow:0})}var ut=`
{ vec4 p = vec4(transformed, 1.);
  #ifdef USE_BATCHING
    p = batchingMatrix * p;
  #endif
  #ifdef USE_INSTANCING
    p = instanceMatrix * p;
  #endif
  vArchP = (modelMatrix * p).xyz; }
`,dt=.8;function X(e,t,n){let r=new c({color:0,roughness:.05,metalness:0,transparent:!0,depthWrite:!1});return r.blending=5,r.blendEquation=100,r.blendSrc=201,r.blendDst=205,r.blendSrcAlpha=200,r.blendDstAlpha=201,r.name=`arch-pane`,r.onBeforeCompile=e=>{Object.assign(e.uniforms,t.uniforms,n),e.vertexShader=e.vertexShader.replace(`#include <common>`,`#include <common>
attribute vec4 color;
#ifndef USE_UV1
attribute vec2 uv1;
#endif
varying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying float vGa;`).replace(`#include <project_vertex>`,`#include <project_vertex>
vGm = uv; vGs = max(uv1, vec2(.05)); vGa = color.r;
`+ut),e.fragmentShader=e.fragmentShader.replace(`#include <common>`,`#include <common>
`+I+`varying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying float vGa;`).replace(`#include <lights_physical_pars_fragment>`,`#include <lights_physical_pars_fragment>
`+q).replace(`#include <map_fragment>`,`
vec3 pN = transformDirectionByInverseViewMatrix(normalize(vNormal), viewMatrix), pV = normalize(cameraPosition - vArchP), pNw, pRefl; float pF;
{
  vec2 dx = dFdx(vGm), dy = dFdy(vGm); vec3 px = dFdx(vArchP), py = dFdy(vArchP), c1 = cross(py, pN), c2 = cross(pN, px), T = c1 * dx.x + c2 * dy.x, B = c1 * dx.y + c2 * dy.y;
  T /= max(length(T), 1e-9); B /= max(length(B), 1e-9);
  // Float glass is flat: each sheet leans a hair its own way, so the picture jumps from pane to pane, and bulges a little like a cushion. A tree 50 m away moves by 100 m times the bend:
  // waves of a hundredth, as they were here, folded the trees over themselves into swirls.
  vec2 q = vGm / vGs - .5; vec3 r = archRnd(ivec3(int(vGa * 255. + .5), int(vGs.x * 100.), 5));
  vec2 bend = (r.xy - .5) * .008 + q * (r.z - .3) * .009 + (vec2(texture2D(uArchNoise, vGm * vec2(.21, .09) + r.xy * 7.).r, texture2D(uArchNoise, vGm * vec2(.13, .11) + r.yz * 5.).b) - .5) * .0014;
  pNw = normalize(pN + T * bend.x + B * bend.y);
  float c = clamp(dot(pNw, pV), .02, 1.), f = .043 + .957 * pow(1. - c, 5.); pF = 2. * f / (1. + f); pF = 2. * pF / (1. + pF);      // two sheets with air between
  vec3 R = reflect(-pV, pNw); if (dot(R, pN) < .01) R = normalize(R + pN * (.01 - dot(R, pN)));
  pRefl = archWorld(vArchP, pN, R, .015);
}`).replace(`#include <normal_fragment_maps>`,``).replace(`#include <lights_physical_fragment>`,``).replace(`#include <lights_fragment_begin>`,``).replace(`#include <lights_fragment_maps>`,``).replace(`#include <lights_fragment_end>`,``).replace(`#include <opaque_fragment>`,`
{
  vec3 h = normalize(pV + faKeyDir); float nh = max(dot(pNw, h), 0.), nl = dot(pN, faKeyDir), a2 = 6.25e-6, d = nh * nh * (a2 - 1.) + 1.;
  float glint = nl > 0. ? a2 / (PI * d * d) * .25 * pF * vFaCloud : 0.; if (glint > 1e-4) glint *= faSunShadowFast(vArchP);
  outgoingLight = pRefl * pF + min(faKeyE * glint, vec3(40.)); if (!(dot(outgoingLight, vec3(1.)) < 6e3)) outgoingLight = vec3(0.);
  diffuseColor.a = 1. - (1. - pF) * ${dt.toFixed(2)};
}
#include <opaque_fragment>`)},r.customProgramCacheKey=()=>`arch-pane-6`,e.shade(r,{snow:0,wet:0})}function en(e){let t=new n({color:0xffffff});return t.name=`arch-indoor`,t.onBeforeCompile=t=>{Object.assign(t.uniforms,{uNight:e.globals.uNight,uDusk:e.globals.uDusk,uSkyE:e.globals.uSkyE,uSunE:e.globals.uSunE}),t.vertexShader=t.vertexShader.replace(`#include <common>`,`#include <common>
attribute vec4 color; varying vec4 vIn; varying vec3 vInN;`).replace(`#include <begin_vertex>`,`#include <begin_vertex>
vIn = color; vInN = normal;`),t.fragmentShader=t.fragmentShader.replace(`#include <common>`,`#include <common>
varying vec4 vIn; varying vec3 vInN; uniform float uNight, uDusk; uniform vec3 uSkyE, uSunE;`).replace(`#include <opaque_fragment>`,`
{
  // Lamps hang overhead: table tops get most, walls and faces a good half, the ceiling what comes back from the floor. On all day, as in any library.
  float level = uNits * 68. * (1. + 20. * uDusk * (1. - uNight)), lamp = level * 2.2 / (2.2 + level) * mix(.75, 1., smoothstep(.02, .3, uNight)), up = normalize(vInN).y;
  vec3 warm = vec3(1., .46, .12), day = (uSkyE * .085 + uSunE * .006) * RECIPROCAL_PI;
  outgoingLight = vIn.rgb * (day * (.75 + .25 * up) + warm * lamp * (up > 0. ? .42 + .38 * up : .42 + .16 * up)) + vIn.a * lamp * mix(warm, vec3(1., .80, .50), vIn.a) * mix(1.5, 5., smoothstep(.6, 1., vIn.a));
}
#include <opaque_fragment>`)},t.customProgramCacheKey=()=>`arch-indoor-2`,e.shade(t,{snow:0,wet:0})}var tn=e({MATERIALS:()=>C,MATERIAL_GLSL:()=>I,createArchMaterials:()=>Q,matByName:()=>E,matId:()=>T,materialSet:()=>$}),nn={low:[0,0,0],medium:[14,12,5],high:[32,22,9],ultra:[56,40,16]},Z=new WeakMap;function Q(e){let t=Z.get(e.renderer);return t||Z.set(e.renderer,t=(async()=>{let t=R(e),r={value:new d},i=e=>{r.value.set(...nn[e],+t.tall)};i(e.quality),e.on(`quality`,i),t.ready.then(()=>i(e.quality));let a=J(e),o=nt(e),s=et(e,t,r);return{opaque:s,glass:lt(e,t,{...a.uniforms,...o.uniforms}),pane:X(e,t,a.uniforms),tint:function(){let e=new n({color:0xffffff,transparent:!0,depthWrite:!1});return e.name=`arch-tint`,e.blending=5,e.blendEquation=100,e.blendSrc=200,e.blendDst=202,e.blendSrcAlpha=200,e.blendDstAlpha=201,e.onBeforeCompile=e=>{e.vertexShader=e.vertexShader.replace(`#include <common>`,`#include <common>
attribute vec4 color; varying vec3 vTint;`).replace(`#include <begin_vertex>`,`#include <begin_vertex>
vTint = color.rgb;`),e.fragmentShader=e.fragmentShader.replace(`#include <common>`,`#include <common>
varying vec3 vTint;`).replace(`#include <opaque_fragment>`,`outgoingLight = vTint;
#include <opaque_fragment>`)},e.customProgramCacheKey=()=>`arch-tint-1`,e}(),indoor:en(e),set:t,dress:t=>W(e,s,t),undress:t=>void G(e,t)}})()),t}async function $(e){return R(e)}export{C as MATERIALS,I as MATERIAL_GLSL,Q as createArchMaterials,E as matByName,T as matId,$ as materialSet,Y as n,tn as t};