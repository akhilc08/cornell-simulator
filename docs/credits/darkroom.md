# Credits: darkroom (the Arts Quad from photographs)

## The photographs
- **Cornell Arts Quad dataset** (6,514 photographs of the quad, 2010, with survey GPS for about 350 of them). D. Crandall, A. Owens, N. Snavely,
  D. Huttenlocher, *Discrete-Continuous Optimization for Large-Scale Structure from Motion*, CVPR 2011.
  http://vision.soic.indiana.edu/projects/disco/ (read through the Internet Archive).
- **No licence is stated.** The dataset page and its README only ask for the citation above. Treat permission to publish as open:
  `data/refs/_quad/` is for looking and measuring, and everything that would ship (`web/public/gen/memory/`, `web/src/world/memory.ts`)
  can be deleted without touching anything else. Before going public, ask the authors.
- 963 of the photographs (`<number>_<secret>_o.jpg`) are Flickr originals from other people, each with its own licence; their ids are in the file names.
  None of those are used in the splat. A few may appear among the reference photographs.

## Tools (none of their code ships)
- COLMAP / pycolmap (BSD-3-Clause), Ceres Solver (BSD-3-Clause): matching database, geometric verification.
- ALIKED (BSD-3-Clause), LightGlue (Apache-2.0): image features and matches.
- Mask2Former with Mapillary Vistas weights (code MIT, weights for research use): only to leave people, cars and sky out. Nothing of it is in the output.
- gsplat (Apache-2.0): training of the splat.
- New York State lidar 2020 and the campus frame: see docs/credits of the ground track.
