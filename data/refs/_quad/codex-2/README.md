# Arts Quad second reference set — best first

Collected on 22 December 2026 using **only the existing SECOND forge**, through
`tools/on2 tools/forge`. No instance state, application, existing references,
shared tools or notes were changed. One isolated browser at a time was used and
closed. Public anonymous sources only; no logins or access-limit bypasses.

There are **39 retained image assets: 38 distinct photographs/screenshots and one
Olin source-page companion**. Four assets are licensed Commons photographs, six
are Google Maps screenshots from a newly found Uris west-slope panorama, and 29
are Cornell public-reference assets, including the source-page companion.
`manifest.json` records each filename, building, side where known, source URL,
image date or unknown, credit and stated licence. `contact-01.jpg` through
`contact-04.jpg` are browsing aids, not additional references.

## Five best images

1. [Uris glass stair/bay and concrete base](uris-library/google/west-bay-glazing-base.jpg): close framing of polygonal glazing, mullion joints, visible stair/rails, concrete base and adjacent red stone course. October 2018 panorama.
2. [Olin west entrance](olin-library/public-reference/olin-west-entrance-photo.png): doors, granite paver seams, drainage/threshold, stone piers, planters and shelving behind right-hand glass. Companion source page retains the building caption. Photo date unknown; PDF available by December 2019.
3. [McGraw Hall steps in autumn](mcgraw-hall/public-reference/2019_1593_067.jpeg): actual close stair nosings, railing/balustrade and carved stone newel. Person partly obscures steps; use visible geometry, not an invented tread count.
4. [Lincoln old/new junction](lincoln-hall/licensed/Cornell-University---Lincoln-Hall-03.jpg): original high-resolution June 2025 photograph; masonry, brick addition, windows, eaves and ground interfaces. See individual licence in manifest.
5. [Sibley dusk entrance](sibley-hall/public-reference/spillerman-photos-IMG_1623-A.jpg): doorway, steps, facade windows and warm interior light against a blue evening sky.

## Coverage and explicit gaps

| Building / request | Delivered | Still missing or limited |
|---|---|---|
| McGraw Tower | Night belfry/clock, snow and dusk relationships with Uris and Olin | No close tower doorway/threshold survey |
| McGraw Hall | Close autumn steps/newel; October 2010 south-end landscape; snow facade/context | Complete entry frontage, uninterrupted tread count and named oak identity unconfirmed |
| Morrill | Historical winter facade/entry; night/weather context | New close doorway, side entrances and sunny close stone |
| White | Only wider incidental quad context | North side, close doorway/steps and wall survey unavailable |
| Sibley | Dusk entrance with lit windows; autumn dome/path/crowns; historical snow facade | Comprehensive close doorway dimensions and all side entries |
| Goldwin Smith | Portico/column-foot and forecourt context in flowering-tree photo; snow facade; dusk forecourt/path | Clear close portico tread/paver survey, uninterrupted brick forecourt detail |
| Olin | West entrance photograph and source page; historical snowy exterior steps/rail and path; current interior/window seating; night facade | South facade; matching outside-to-inside sightline survey; old photos predate 2025 interior work |
| Lincoln | Two full-resolution June 2025 exterior originals; autumn doorway/lawn/leaf-carpet context | All sides, close door threshold/steps, individual sunny wall scan |
| Uris | Six new west-slope Google views: polygonal glass stair, base, wall/window stack, roofline, masonry projecting bay/turrets partly visible, benches/garden/path | Exact southwest masonry half-octagon bay is not fully documented; north/east entry details missing |
| Stimson | No retained direct reference in this set | All requested close exterior/entry coverage remains open |
| Tjaden | No retained direct reference in this set | NORTH side and close entrance remain open |
| Autumn | October 2010 McGraw landscape; Sibley path with orange/yellow crowns and fallen leaves; Lincoln leaf carpet; Uris ivy; McGraw stair | Exact large oak north of McGraw Hall is NOT identified or verified |
| Stone | See `stone/README.md` crosslinks to Olin pier, Uris wall/base and Lincoln originals | No complete one-sunny-close-wall-per-building set; backlit Uris is not a calibrated colour sample |
| Night / weather | Winter night quad, dusk Sibley windows, tower clock/belfry, heavy snow, historical snow path/steps | No verified rain-specific set; historical scenes are not current geometry evidence |

The Google panorama's compass/yaw is not a surveyed bearing. Its west-wall
identity was checked visually. These are views from a genuinely new west-slope
camera; focused bay/wall frames share that position. Wide slope and garden views
are kept because they reveal different paving, planting, rail and bench geometry.
No black frames, indoor mis-snaps, recreational filler, portraits, renderings or
soft distant central-quad doorway zooms were retained.

## Sources, rights and unavailable leads

- `licensed/`: downloaded Commons originals with stated credits/licences in the manifest. The two Lincoln originals are source-resolution upgrades of pictures represented at lower resolution in existing refs, not newly photographed sides.
- `google/`: rendered Google Maps screenshots with visible attribution retained. Not open licensed; local looking/reference use only.
- `public-reference/`: publicly accessible Cornell University / Cornellians photographs or the Olin PDF photograph. No open licence was stated. These are NOT reusable texture assets or permission to republish; exact dates and individual photographer credits remain unknown where not stated.
- Cornell source articles and captions are linked per image. Image filenames suggesting dates are explicitly marked as suggestions rather than verified dates. Historical slide dates are approximate source labels and must not be used to infer current furnishings or geometry.

Commons returned **HTTP 429** during downloads; collection from that service was
stopped, with no alternate-host/cache bypass. Two Lincoln upgrade downloads had
already begun in a second queued run before the first response was observed;
that run also stopped at its first 429. Public LOC and tile.loc.gov endpoints
returned **HTTP 403** from the second forge; no further LOC downloads attempted.

A promising **not downloaded** lead is HABS NY-6402, Uris Library, photographer
Stephen D. Schafer, October 2019. The caption index is
https://tile.loc.gov/storage-services/master/pnp/habshaer/ny/ny2400/ny2459/data/ny2459cap.pdf .
Shots 5/6/7 cover south/SW/west; 14–17 entrances; 22 the octagonal glass stair.
Those files are not delivered here and their rights were not independently
verified on the task host.

Support scripts are scoped to this folder. `collect.py` is the stopped Commons
collector; **do not rerun it while rate limited**. `cornell*.py` record public
photo selection, `google.mjs` the browser workflow, `pdf_extract.py` the Olin
extraction, and `contact.py` contact-sheet generation. The temporary task-local
PDF runtime was removed after extraction. No build was run.
