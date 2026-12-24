# Cornell Simulator

Cornell's campus in the browser: fly, walk, and explore different times and seasons.
The project's original working name is Far Above.

## Get started

Install Git LFS before cloning, then run `git lfs pull` to download the media and
binary assets. The repository includes reference data, generated snapshots,
deployment bundles, screenshots, and videos alongside the source.

The browser application lives in `web/`. Install its dependencies with
`npm install`, then run `npm run dev` from that directory.

## Project layout

- `web/`: browser application and public assets.
- `server/`: live server and service installation files.
- `geo/`, `art/`, `bake/`, `gen/`, `photo/`: geometry, art, baking, and imagery pipelines.
- `tools/`: development and capture utilities.
- `data/`: map data and building references.
- `artifact/`, `deploy/`: generated snapshots and deployment bundles.
- `docs/`: design, project notes, handover information, and credits.
- `screenshots/`, `videos/`: captured results.

Asset credits and license information are retained in `docs/credits/`,
`web/credits.html`, `web/licences.txt`, and asset-specific license files.
Local environment files and deployment account state are excluded from Git.
