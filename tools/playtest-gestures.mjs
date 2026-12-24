// Runs in the page (tools/playtest gestures): each gesture alone, from the same place, and what it did to the camera.
export default function gestures() {
  const eng = __fa.engine, C = eng.controls, sp = eng.space, rows = [], D = 57.29578; eng.surface = (x, y) => sp.ray(C.rig, C.fly.dir(x, y))
  const W = eng.renderer.domElement.clientWidth, H = eng.renderer.domElement.clientHeight, at = (x, y) => { const d = C.fly.dir(x * W, y * H), h = sp.ray(C.rig, d); return h }
  const where = p => { const r = C.rig, cy = Math.cos(r.yaw), sy = Math.sin(r.yaw), cp = Math.cos(r.pitch), s = Math.sin(r.pitch), dx = p.x - r.x, dy = p.y - r.y, dz = p.z - r.z, f = dx * sy * cp + dy * s - dz * cy * cp, a = dx * cy + dz * sy, b = -dx * sy * s + dy * cp + dz * cy * s, t = Math.tan(r.fov / 2 / D); return [(a / f / t / (W / H) + 1) / 2, (1 - b / f / t) / 2] }
  const run = (name, script, mode, pose, watch) => {
    C.place(pose); C.setMode(mode, 0); if (mode === 'fly') Object.assign(C.rig, pose); C.fly.rest(); const a = { ...C.rig }, hold = watch ? at(...watch.from) : null; __play.load(script); let n = 0; while (__play.step(false) && n++ < 1200); const b = C.rig, f = (b.x - a.x) * Math.sin(a.yaw) - (b.z - a.z) * Math.cos(a.yaw), r = (b.x - a.x) * Math.cos(a.yaw) + (b.z - a.z) * Math.sin(a.yaw)
    let y = (b.yaw - a.yaw) * D; y = ((y + 540) % 360) - 180; const s = hold ? where(hold) : null
    rows.push(`${name.padEnd(44)} right ${r.toFixed(1).padStart(7)}  ahead ${f.toFixed(1).padStart(7)}  up ${(b.y - a.y).toFixed(1).padStart(6)}  turn ${y.toFixed(1).padStart(6)}  tilt ${((b.pitch - a.pitch) * D).toFixed(1).padStart(6)}  fov ${b.fov.toFixed(0)}  ${C.mode}${s ? `  held point ends at ${s.map(v => v.toFixed(2))}, hand at ${watch.to}` : ''}`)
  }
  const air = { x: 60, y: 330, z: 40, yaw: -0.2, pitch: -0.62, fov: 50 }, foot = { x: 40, y: 245.7, z: -140, yaw: 0.1, pitch: 0, fov: 62 }
  run('mouse drag right and up', 'at:.4:.6,mouse:200:-100', 'fly', air, { from: [0.4, 0.6], to: [(0.4 + 200 / W).toFixed(2), (0.6 - 100 / H).toFixed(2)] })
  run('mouse flick left', 'at:.6:.6,mouse:-200:0:flick', 'fly', air)
  run('drag the sky right', 'at:.5:.03,mouse:200:0', 'fly', { ...air, pitch: 0.1 })
  run('right button drag right', 'right:200:0', 'fly', air, { from: [0.5, 0.5], to: '0.50,0.50' }); run('right button drag up', 'right:0:-100', 'fly', air, { from: [0.5, 0.5], to: '0.50,0.50' })
  run('scroll up (in) at a point', 'at:.7:.6,scroll:-400', 'fly', air, { from: [0.7, 0.6], to: '0.70,0.60' }); run('scroll down (out)', 'at:.7:.6,scroll:400', 'fly', air, { from: [0.7, 0.6], to: '0.70,0.60' })
  run('one wheel notch in', 'at:.5:.6,wheel:-120', 'fly', air); run('trackpad pinch open (in)', 'at:.5:.6,pinch:-60', 'fly', air); run('two fingers sideways', 'swipe:300', 'fly', air, { from: [0.5, 0.5], to: '0.50,0.50' })
  run('scroll all the way down', 'at:.5:.62,scroll:-900,scroll:-900,scroll:-900,scroll:-900,wait:3', 'fly', air); run('double click', 'at:.6:.6,double,wait:1.5', 'fly', air); const lawn = { x: 45, y: 330, z: -120, yaw: -0.1, pitch: -0.8, fov: 50 }; run('scroll down to the lawn', 'at:.5:.55,scroll:-900,scroll:-900,scroll:-900,wait:3', 'fly', lawn)
  run('W one second', 'W1', 'fly', air); run('Shift W one second', 'Shift+W1', 'fly', air); run('E one second', 'E1', 'fly', air); run('arrow right one second', 'ArrowRight1', 'fly', air)
  run('touch: one finger right and up', 'touch:.4:.6:.6:.5:.6', 'fly', air, { from: [0.4, 0.6], to: '0.60,0.50' }); run('touch: pinch open', 'two:.45:.5:.3:.5:.8/.55:.5:.7:.5:.8', 'fly', air, { from: [0.5, 0.5], to: '0.50,0.50' }); run('touch: pinch close', 'two:.3:.5:.45:.5:.8/.7:.5:.55:.5:.8', 'fly', air)
  run('touch: twist clockwise 45', `two:.4:.5:${0.5 - 0.1 * Math.cos(0.785)}:${0.5 - 0.1 * Math.sin(0.785) * W / H}:.8/.6:.5:${0.5 + 0.1 * Math.cos(0.785)}:${0.5 + 0.1 * Math.sin(0.785) * W / H}:.8`, 'fly', air, { from: [0.5, 0.5], to: '0.50,0.50' }); run('touch: two fingers up (towards the horizon)', 'two:.42:.6:.42:.4:.8/.58:.6:.58:.4:.8', 'fly', air)
  run('walk: drag right', 'mouse:200:0', 'walk', foot); run('walk: drag down', 'mouse:0:120', 'walk', foot); run('walk: flick right', 'mouse:200:0:flick', 'walk', foot); run('walk: locked mouse right and up', 'look:300:-100', 'walk', foot); run('walk: W two seconds', 'W2', 'walk', foot); run('walk: Shift W two seconds', 'Shift+W2', 'walk', foot); run('walk: S one second', 'S1', 'walk', foot); run('walk: D one second', 'D1', 'walk', foot)
  run('walk: arrow right one second', 'ArrowRight1', 'walk', foot); run('walk: scroll in (binoculars)', 'scroll:-300', 'walk', foot); run('walk: scroll far back (lift off)', 'scroll:700,wait:4', 'walk', foot); run('walk: thumb stick up two seconds', 'touch:.15:.8:.15:.68:2', 'walk', foot); run('walk: stick far up (run)', 'touch:.15:.85:.15:.6:2', 'walk', foot); run('walk: finger drags right half to the right', 'touch:.6:.5:.8:.5:.6', 'walk', foot)
  return rows
}
