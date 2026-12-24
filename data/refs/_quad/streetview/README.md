# Arts Quad Street View references

Rendered Google Maps Street View screenshots captured on the existing AWS forge
with an isolated headless Chrome browser at 1600 × 1000. Google Maps controls,
image dates, photographer credits and copyright notices are retained.

`manifest.json` records the requested viewpoint, heading, pitch and field of view,
the source URL, the URL Google Maps resolved to, the capture timestamp and page
text (including available attribution). Google may snap requested coordinates to
nearby panoramas, including user-contributed Photo Spheres. Capture timestamps
are download dates; imagery dates are shown within the screenshots and page text.
Names describe intended camera directions, not surveyed camera positions.

These files are local visual references. No imagery licence or permission to
redistribute is supplied by this capture. They are not added to the app or used
as textures.

To repeat from the project root, using the existing forge:

```sh
tools/forge push data/refs/_quad/streetview/capture.mjs
tools/forge run 'node data/refs/_quad/streetview/capture.mjs'
tools/forge pull far-above/data/refs/_quad/streetview/ data/refs/_quad/streetview/
```

The script launches and closes its own browser, and does not build the app or
touch the shared capture daemon.

## Expanded detail collection

The folder now contains **42 retained screenshots: five original 1600 × 1000
views and 37 added 1920 × 1200 views**. `details-manifest.json` records the added
shots and five rejected duplicate or uninformative frames. `contact-01.jpg`
through `contact-04.jpg` provide labeled browsing sheets; each full image remains
available separately.

The additions include 20 narrower views around the central quad, three selected
22° vertical frames (McGraw entrance and roofline, and the north quad ground/
facade relationship), eight summer views from the south end, and six close
Johnson Museum exterior views. Useful features include window bay spacing,
entrance arches and steps, stone surrounds, dormers and cornices, Olin's glazing
and repetitive facade, path intersections and lawn edges, trees, benches, and
Johnson's board-marked concrete, tie holes, recessed windows, sill returns,
handrails and garden stones.

**Viewpoint limits:** 31 additions use narrower fields of view from the two
original panorama positions. These are zoomed rendered views, not physically
closer camera positions. The six Johnson views use a newly found close exterior
panorama at approximately 42.45111, -76.4862021. Source imagery can be soft;
these references support proportions and visible architectural features, not
precise material scans or surveyed dimensions. The original imagery is March
2019 and August 2021; the Johnson panorama is September 2017.

A sweep of 52 near-building coordinates resolved only nine candidate shots;
visual review showed most were indoor panoramas, night scenes or blurred frames.
Those candidate JPGs were removed. `discovery-manifest.json` preserves the search
results, including unavailable requests; its successful URL resolution does NOT
mean the intended exterior building was captured. Close exterior coverage for
Lincoln, Stimson, Milstein and Rand remains absent; Morrill, White, Sibley and
Tjaden are chiefly contextual views, not comprehensive close facade surveys.

To repeat the curated additions, push `details.mjs` and `detail-jobs.json`, then
run `node data/refs/_quad/streetview/details.mjs` on the forge and pull the folder.
The detail script uses its own GL-EGL Chrome process and runs serially; parallel
Vulkan screenshots hung on the shared forge during collection. `contact.py`
creates contact sheets using the forge's `$GEO` Python environment. `curate.py`
records this session's curation decisions and removes only generated rejected
outputs; it is not needed for repeating the already curated job list.
