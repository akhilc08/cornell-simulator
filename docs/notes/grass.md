# Grass and everything low (part of the forest track)

Owner files: `web/src/world/{grass,undergrowth}.ts`, `web/src/world/plants/{grass,undergrowth,shrubs}*.ts`, `geo/plants/*`, `gen/grass/*`, `gen/plants/*`.

## For the ground track: three lines in your terrain material, please
They make the blades match your ground exactly, whatever you do with colour, seasons and edges. `web/src/world/plants/grass-ground.ts` exists and compiles; I fill in the functions behind the same names.
1. `mesh.layers.enable(GROUND_LAYER)` on every terrain mesh. I photograph that layer from straight above, about once every few metres walked, and read **colour, cover and height of the ground as drawn** from the picture.
2. In the fragment shader, once your albedo is final (season included, before snow and wetness, **without fallen leaves if you can**):
   `if (uGroundOut > .5) { gl_FragColor = vec4(albedo, cover); return; }` where `cover` (0..1) is how much of this spot is living grass, with your own ragged edge at paths. Blades stand where cover is.
3. Right after it: `albedo = grassGround(albedo, cover, worldPos, normalize(cameraPosition - worldPos), uSunDir);` It darkens the ground between real blades close to the eye and gives far lawns the sheen of standing blades. Neutral today.
Uniforms: `Object.assign(shader.uniforms, grassGroundUniforms)`, GLSL: `GRASS_GROUND_GLSL`. No texture is used.
Until that is in, I use the class grid and average colours, so a ring will show.

## How blades and leaves are drawn (23 December, `grass-field.ts`)
- Nothing is stored per blade. A tile is drawn as several instances of 64 blades (leaves: 8), and only as many as can still be alive at the tile's nearest corner. For that, things die by number (`rank` in the shader), and `cellOf` puts the numbers into the cells in a random-looking order. A regular order makes the lawn look too even in close-ups.
- Draw calls are `parts`, not layers: near tiles in full shape (4 triangles a blade, 32 a leaf), farther ones in a simpler one (3 and 8), far layers with one triangle. Full shapes melt into the simple one between `MELT` and `FINE` (size of a pixel at the thing), so the exchange does not pop. Whoever changes a shape has to change both ends.
- The shadow map gets kites of 2 triangles and leaves of 8. Two triangles a blade in the PICTURE were tried: blades look short and fat.
- Counts at step 4, start view: blades 761k -> 315k, leaves 131k -> 49k, shadow 286k -> 39k.
