// Raw GLBs -> gen/trees/<file>.lod{0,1}.glb with meshopt compression. The order of the triangles is kept (twigs are sorted thick to thin).
// usage: node pack.mjs <file>...   for example sugar_maple_1
import { createRequire } from 'node:module'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'
const root = path.join(os.homedir(), 'opt/node/lib/node_modules/@gltf-transform/cli/package.json'), rq = createRequire(root)
const { NodeIO } = await import(rq.resolve('@gltf-transform/core')), { KHRMeshQuantization, EXTMeshoptCompression } = await import(rq.resolve('@gltf-transform/extensions')), { MeshoptEncoder } = await import(rq.resolve('meshoptimizer'))
await MeshoptEncoder.ready
const io = new NodeIO().registerExtensions([KHRMeshQuantization, EXTMeshoptCompression]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder }), RAW = os.homedir() + '/scratch/trees/raw/', OUT = os.homedir() + '/far-above/web/public/gen/trees/'
let total = 0
for (const f of process.argv.slice(2)) for (const l of [0, 1]) {
  const d = await io.read(`${RAW}${f}.lod${l}.glb`); d.createExtension(KHRMeshQuantization).setRequired(true); d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE })
  const b = await io.writeBinary(d); fs.writeFileSync(`${OUT}${f}.lod${l}.glb.tmp`, b); fs.renameSync(`${OUT}${f}.lod${l}.glb.tmp`, `${OUT}${f}.lod${l}.glb`); total += b.length
}
console.log((total / 1e6).toFixed(2), 'MB for', process.argv.length - 2, 'trees')
