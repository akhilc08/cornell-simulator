# Night lights

No three.js lights, no shadow maps. By day everything here costs one comparison.
- **`web/src/core/lamps.ts`: the one place for all lamps that light something** (walk lanterns from props.ts, doors and portico from heroes/lights.ts). `lamps.add({ a, b?, power, reach, soft?, post?, lead? })` once per lamp, power 1 = a walk lantern. No shadows, so light passes through things.
  - **Ground**: the light of all 1,149 lamps is baked into the blue of `gen/light/ground.ktx2`, which the ground reads anyway. **After moving, adding or changing a lamp**: read the list out of the running app (`bake/lamps_dump.txt`), save it as `bake/lamps.json`, run `bake/lamps_ground.py`. Else ground and walls disagree.
  - **Walls, steps, grass, leaves, people**: a table of at most 4, the nearest whose light falls into the picture, fading before the next takes over. The shader is written out without loop or branch on purpose: that is what makes it cheap.
  - For measuring: `globalThis.__lampsOff = true`; lamps in use: `__fa.engine.light.uniforms.faLampOn.value.w`. The named views stone-row and arts-quad-south have none.
- **`web/src/world/heroes/lights.ts`: what glows on the landmarks**: lanterns and globes, dials, belfry from afar. A lantern's place and size is in `bodyOf()`, per building, from the `b.lamp()` point in the manifest. Move one in a model and check it there. The glass must stand about 6 mm outside the model's own panes, or it vanishes behind them. A building without an entry gets a 7 cm bulb.
- **`web/src/core/arch/lamps.ts`**: only the belfry of McGraw Tower, lit from below.
- **`web/src/core/fog-glow.ts`**: the tower's soft glow in fog, added in pipeline.ts after the air. Dial and belfry are made as much brighter as the fog takes away (up to 12 and 5 times).
- **Colours** are the film curve run backwards from photographs; the light meter adds up to 1.9 times at night. If sky.ts, film.ts or exposure.ts change at night, look at dial and windows again. Lit rooms: `core/arch/room.ts`, near `createIndoor` in pane.ts.

## Dark pockets in the sky map
Where the lidar scan missed a strip of a wall, the traced world has a slot there and its darkness lay on the wall (McGraw Hall's left wing). `bake/notches.py` closes such slots at the quad's buildings in the raw bake, `bake/patch_sky.py OLD NEW` puts them into the files and leaves all other blocks bit for bit. Run both after every new `bake.py sky`. Files before: main forge, `~/scratch/light/gen-before-notches`.

Weak: White's west door should have a black flood lamp (model); the tower's stair slits stay dark; street lights do not light the ground through this table.
