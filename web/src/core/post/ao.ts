// Contact shading: how much of the sky the things within half a metre hide from each other. Everything larger is in the baked light.
// Horizon search after Jimenez and others (GTAO, 2016), at half size, turned a little every frame so that the noise averages away.
import * as THREE from 'three'
import { CamUniforms, DEPTH_GLSL, Pass, rt } from './fullscreen'

export class ContactShade {
  /** r: open share 0..1, g: distance along the view axis in metres. Half size. */
  get texture(): THREE.Texture { return this.out.texture }
  strength = 1
  private z: THREE.WebGLRenderTarget
  private raw: THREE.WebGLRenderTarget
  private out: THREE.WebGLRenderTarget
  private down: Pass
  private find: Pass
  private blur: Pass
  private frame = 0

  constructor(private r: THREE.WebGLRenderer, cam: CamUniforms, depth: THREE.Texture) {
    const near = { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter } as const
    this.z = rt(4, 4, { ...near, format: THREE.RedFormat, type: THREE.FloatType }); this.raw = rt(4, 4, { ...near, format: THREE.RGFormat }); this.out = rt(4, 4, { ...near, format: THREE.RGFormat })
    this.down = new Pass('ao-depth', `${DEPTH_GLSL} uniform highp sampler2D tDepth; void main(){ ivec2 c = ivec2(gl_FragCoord.xy), p = c * 2 + ivec2((c.y & 1), (c.x & 1)); gl_FragColor = vec4(viewDist(texelFetch(tDepth, min(p, textureSize(tDepth, 0) - 1), 0).r)); }`, { tDepth: { value: depth }, ...cam.u })
    this.find = new Pass('ao', `${DEPTH_GLSL} varying vec2 vUv; uniform highp sampler2D tZ; uniform float uFrame; uniform vec2 uCount;
      const float PI = 3.14159265; ivec2 S; vec2 N;
      float Z(ivec2 c) { return texelFetch(tZ, clamp(c, ivec2(0), S), 0).r; }
      vec3 P(vec2 px, float z) { return viewRay(px / N) * z; }
      void main(){ ivec2 c = ivec2(gl_FragCoord.xy); S = textureSize(tZ, 0) - 1; N = vec2(S + 1); float z = Z(c); if (z > 900.) { gl_FragColor = vec4(1., z, 0., 1.); return; }
        vec2 f = gl_FragCoord.xy; vec3 p = P(f, z);
        // Normal from the nearer neighbour on each axis, so that edges do not bend it.
        float l = Z(c - ivec2(1, 0)), r = Z(c + ivec2(1, 0)), d = Z(c - ivec2(0, 1)), u = Z(c + ivec2(0, 1)), l2 = Z(c - ivec2(2, 0)), r2 = Z(c + ivec2(2, 0)), d2 = Z(c - ivec2(0, 2)), u2 = Z(c + ivec2(0, 2));
        vec3 dx = abs(2. * l - l2 - z) < abs(2. * r - r2 - z) ? p - P(f - vec2(1, 0), l) : P(f + vec2(1, 0), r) - p, dy = abs(2. * d - d2 - z) < abs(2. * u - u2 - z) ? p - P(f - vec2(0, 1), d) : P(f + vec2(0, 1), u) - p;
        vec3 n = normalize(cross(dx, dy)), v = normalize(-p);
        float R = mix(.5, 1.3, smoothstep(12., 160., z)), px = R * uProj.y * N.y * .5 / z; if (px < 1.3) { gl_FragColor = vec4(1., z, 0., 1.); return; } px = min(px, N.y * .16);
        float e1 = fract(52.9829189 * fract(dot(f + uFrame * 5.588238, vec2(.06711056, .00583715)))), e2 = fract(.7548777 * f.x + .5698403 * f.y + uFrame * .6180340), open = 0.; int slices = int(uCount.x), steps = int(uCount.y);
        for (int s = 0; s < slices; s++) {
          float a = (float(s) + e1) * PI / float(slices); vec2 w = vec2(cos(a), sin(a)); vec3 D = vec3(w, 0.), ax = normalize(cross(D, v)), o = D - v * dot(D, v), pn = n - ax * dot(n, ax);
          float ln = length(pn), cn = clamp(dot(pn, v) / max(ln, 1e-4), -1., 1.), g = sign(dot(o, pn)) * acos(cn); vec2 h = vec2(cos(g + PI * .5), cos(g - PI * .5)), low = h;
          for (int k = 0; k < steps; k++) { float t = (float(k) + e2) / float(steps); t = t * t * px + 1.1; vec2 q = round(w * t);
            for (int m = 0; m < 2; m++) { vec2 b = f + (m == 0 ? q : -q); vec3 x = P(b, Z(ivec2(b))) - p; float len = length(x), fall = clamp(1. - (len - R * .35) / (R * .65), 0., 1.); h[m] = max(h[m], mix(low[m], dot(x, v) / max(len, 1e-4), fall)); } }
          float h0 = -acos(clamp(h.y, -1., 1.)), h1 = acos(clamp(h.x, -1., 1.)); open += ln * (cn + 2. * h0 * sin(g) - cos(2. * h0 - g) + cn + 2. * h1 * sin(g) - cos(2. * h1 - g)) * .25; }
        gl_FragColor = vec4(mix(1., clamp(open / float(slices), 0., 1.), smoothstep(1.3, 3.5, px)), z, 0., 1.); }`,
      { tZ: { value: this.z.texture }, uFrame: { value: 0 }, uCount: { value: new THREE.Vector2(2, 5) }, ...cam.u })
    this.blur = new Pass('ao-blur', `uniform highp sampler2D tIn; void main(){ ivec2 c = ivec2(gl_FragCoord.xy), S = textureSize(tIn, 0) - 1; vec2 m = texelFetch(tIn, c, 0).rg; float s = m.x * 1.2, w = 1.2;
      for (int y = -2; y < 3; y++) for (int x = -2; x < 3; x++) { if ((x == 0 && y == 0) || (abs(x) == 2 && abs(y) == 2)) continue; vec2 q = texelFetch(tIn, clamp(c + ivec2(x, y), ivec2(0), S), 0).rg; float k = exp(-abs(q.y - m.y) / (m.y * .012 + .01)) * (abs(x) + abs(y) > 2 ? .5 : 1.); s += q.x * k; w += k; } gl_FragColor = vec4(s / w, m.y, 0., 1.); }`, { tIn: { value: this.raw.texture } })
  }
  setSize(w: number, h: number): void { for (const t of [this.z, this.raw, this.out]) t.setSize(Math.ceil(w / 2), Math.ceil(h / 2)) }
  setCount(slices: number, steps: number): void { this.find.u.uCount.value.set(slices, steps) }
  render(): void { this.find.u.uFrame.value = this.frame = (this.frame + 1) % 32; this.down.render(this.r, this.z); this.find.render(this.r, this.raw); this.blur.render(this.r, this.out) }
}

/** Contact shading at full size. */
export const AO_GLSL = /* glsl */`
uniform highp sampler2D tAO; uniform float uAO;
float contact(vec2 uv, float z) {
  if (uAO <= 0. || z > 900.) return 1.; vec2 n = vec2(textureSize(tAO, 0)), p = uv * n - .5, f = fract(p); ivec2 i = ivec2(floor(p)), S = ivec2(n) - 1; float s = 0., w = 0.;
  for (int k = 0; k < 4; k++) { ivec2 o = ivec2(k & 1, k >> 1); vec2 q = texelFetch(tAO, clamp(i + o, ivec2(0), S), 0).rg; float b = (o.x == 0 ? 1. - f.x : f.x) * (o.y == 0 ? 1. - f.y : f.y); b = (b + .01) / (.004 + abs(q.y - z) / z); s += q.x * b; w += b; }
  return mix(1., s / w, uAO);
}
`
