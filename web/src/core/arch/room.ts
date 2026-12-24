// The rooms behind the glass. Sixteen real, path-traced rooms (gen/arch/rooms.py), each as two pictures: by daylight through its window, and by its own lamps.
// The pictures carry their depth, so furniture stands in front of walls and moves as you walk past.
import * as THREE from 'three'
import type { Ctx } from '../types'

export const ROOM_GLSL = /* glsl */`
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
`

/** Uniforms for ROOM_GLSL. Until the pictures are in, rooms are plain and dim. */
export function createRooms(ctx: Ctx): { uniforms: Record<string, THREE.IUniform>; ready: Promise<void> } {
  const one = new THREE.DataArrayTexture(new Uint8Array(4 * 32).fill(90), 1, 1, 32); one.needsUpdate = true
  const uniforms = { uRooms: { value: one as THREE.Texture }, uRoom: { value: Array.from({ length: 16 }, () => new THREE.Vector4(5, 3, 5, 3)) }, uRoomsOn: { value: new THREE.Vector2(0, 512) }, uRoomFrame: (ctx.globals as any).uFrame ?? { value: 0 } }
  const ready = (async () => {
    const [m, t] = await Promise.all([ctx.assets.json<{ size: number; rooms: { size: [number, number, number]; window: number }[] }>('arch/rooms.json'), ctx.assets.ktx2('arch/rooms.ktx2')])
    t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = 1; t.needsUpdate = true
    m.rooms.forEach((r, i) => uniforms.uRoom.value[i].set(...r.size, r.window)); uniforms.uRooms.value = t; uniforms.uRoomsOn.value.set(1, m.size)
  })().catch(e => { console.warn('arch: plain rooms only,', e.message) })
  return { uniforms, ready }
}
