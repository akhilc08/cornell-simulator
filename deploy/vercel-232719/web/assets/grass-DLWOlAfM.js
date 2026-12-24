import{Ot as e,St as t,yt as n,zt as r}from"./three.core-H9HhZSc1.js";import{i,n as a}from"./uploads-9c041805.js";import{r as o}from"./ground-data-C6E5SYiy.js";import{a as s,c,i as l,n as u,o as d,r as f,s as p,t as m}from"./grass-litter-DCkK-20D.js";import{i as h,n as g,r as _,t as v}from"./grass-ground-B2yDjn3X.js";var y=`${_}
varying vec3 vLeaf, vThru, vNap; varying vec4 vBl; varying float vFlat; uniform float uWet; uniform sampler2D tWinLitter;`,b=`
varying vec3 vLeaf, vThru, vNap; varying vec4 vBl; varying float vFlat; uniform float uMat; uniform vec3 uSunDir;
${g}
#undef RE_Direct
#undef RE_IndirectDiffuse
void RE_Direct_Grass(const in IncidentLight L, const in vec3 P, const in vec3 N, const in vec3 V, const in vec3 cN, const in LambertMaterial m, inout ReflectedLight r) {
  float se = max(dot(L.direction, (viewMatrix * vec4(0., 1., 0., 0.)).xyz), .05), mu = dot(N, L.direction), deep = exp(-1. * (1. - min(vBl.x, 1.)) / (se + .22));
  r.directDiffuse += L.color * RECIPROCAL_PI * vFlat * grassDirect(vNap, vec3(0., 1., 0.), normalize(cameraPosition - vFaPos), uSunDir); float own = 1. - vFlat;
  r.directDiffuse += own * L.color * RECIPROCAL_PI * deep * (1. - .22 * uMat) * (m.diffuseColor * max(mu, 0.) + vThru * max(-mu, 0.));
  vec3 H = normalize(L.direction + V); float nh = max(dot(N, H), 0.), f = .04 + .96 * pow(1. - max(dot(V, H), 0.), 5.), a = .16, d = nh * nh * (a - 1.) + 1.;
  r.directDiffuse += own * L.color * deep * max(mu, 0.) * f * a / (PI * d * d) * .3 * (1. - vBl.w * .7) * (1. - .8 * uMat);
}
void RE_Indirect_Grass(const in vec3 E, const in vec3 P, const in vec3 N, const in vec3 V, const in vec3 cN, const in LambertMaterial m, inout ReflectedLight r) {
  float open = mix(.3, 1., vBl.x * vBl.x * .6 + vBl.x * .4), nv = max(dot(N, V), 0.);
  r.indirectDiffuse += E * RECIPROCAL_PI * vFlat * grassAmbient(vNap, vec3(0., 1., 0.), normalize(cameraPosition - vFaPos));
  r.indirectDiffuse += (1. - vFlat) * E * RECIPROCAL_PI * open * (1. + .3 * uMat) * (m.diffuseColor + vThru * .5 + (.03 + .3 * pow(1. - nv, 4.)) * (1. - vBl.w * .6) * (1. - .85 * uMat));   // the last part: the sky mirrored in the waxy blade
}
#define RE_Direct(a, b, c, d, e, f, g) { RE_Direct_Grass(a, b, c, d, e, f, g); a.color = vec3(0.); }
#define RE_IndirectDiffuse RE_Indirect_Grass
`,x={name:`blade`,shadowShare:.45,thin:!0,dying:.75,uniforms:h,mask:s.lawn|s.rough|s.meadow,shapes:p,chunk:64,shadowShape:2,layers:[{tile:.5,side:19,per:4,r0:2.6,r1:3.8},{tile:.5,side:17,per:2,r0:3.9,r1:5.7},{tile:1,side:23,per:2,r0:5.7,r1:8},{tile:2,side:33,per:2,r0:8,r1:11.4},{tile:4,side:46,per:2,r0:11.4,r1:16},{tile:4,side:33,per:2,r0:16,r1:23},{tile:8,side:46,per:2,r0:23,r1:32},{tile:8,side:33,per:2,r0:32,r1:46,mask:s.rough|s.meadow},{tile:16,side:46,per:2,r0:42,r1:62,mask:s.rough|s.meadow}],parts:[{layers:[0,1,2],shape:0,near:!0,shadow:1},{layers:[0,1,2],shape:1,near:!1,shadow:1},{layers:[3],shape:3},{layers:[4,5,6,7,8],shape:3}],vertPars:y,vert:`
  int bid = int(position.x + iTile.z + .5), per = int(uLayer.z), side = int(uLayer.y), sid = bid / per, lay = int(uLayer.w); ivec2 tc = ivec2(iTile.xy), cell = cellOf(tc, sid, lay);
  vec3 a1 = h3(tc, sid, lay), b1 = h3(tc, bid + 20000, lay), b2 = h3(tc, bid + 40000, lay);
  vec2 root = (iTile.xy + (vec2(cell) + a1.xy) / float(side)) * uLayer.x;
  vec4 gc = winCol(root), kd = winKind(root); float gy = winY(root), wild = kd.y;
  vec3 toEye = uEye - vec3(root.x, gy, root.y); float dist = length(toEye), far = dist * uPx, dl = reachOf(dist * uLens), dw = min(dl, dist * uLens * 1.5);   // far: size of a pixel here, in metres
  float alive = 1. - smoothstep(uFade.x, uFade.y, dl), rank = (float(sid) + h3(tc, 3, lay).y) / (float(side * side) * (lay < 2 ? uReach.y : 1.)), keep = step(rank, 1.) * clamp((alive - rank * .75) * 4., 0., 1.) * smoothstep(.3, .7, gc.a + (a1.x - .5) * .35) * step(.012, kd.x);
  // Tufts: neighbours lean the same way and stand equally tall. At the edge of a path they lean out over it and stand a little longer.
  vec2 lean = (wNoise4(root * 4.3 + 11.).yz - .5) * mix(.75, .9, wild); float tall = wNoise(root * 7.3), broad = wNoise(root * .8 + 5.), edge = 0.;
  lean += grassMow(root) * .2 * (1. - wild);
  float mat_ = uSeason.w * (1. - wild); lean *= 1. - .65 * mat_;   // late winter: a lawn is a mat pressed flat by snow
  if (lay < 4) { vec2 e = winEdge(root); edge = min(length(e) * 1.6, 1.); lean += e / max(length(e), .05) * edge * .95; }
  float H = kd.x * (1. - .1 * mat_) * mix(.68 + .5 * tall + .22 * broad, .7 + .6 * broad, wild) * (1. + .25 * edge);
  // On slower levels the blades beyond the first metres sink into the lawn instead of standing there one by one.
  float sink = clamp((uReach.x - 1.) * .6, 0., 1.) * smoothstep(NEAR_M - 1., NEAR_M + 4., dist * uLens) * (1. - .6 * wild); H *= 1. - .8 * sink;
  // Fallen leaves press the grass down: between them only the tips look out.
  vec4 lm = textureLod(tWinLitter, (root - uWin.xy) * uWin.z, 0.); float carpet = uSeason.z * smoothstep(.12, .5, dot(lm, vec4(1.))) * (1. - .7 * wild); H *= 1. - .62 * carpet;
  bool dead = b2.y > 1. - mix(.05, .22, wild) - uSeason.w * .4 * wild - uSeason.z * .03, clip = !dead && wild < .3 && b2.z > 1. - .024 * (uSeason.y + uSeason.z * .6 + uSeason.x * .5) * step(2.6, 3.6 + b1.x - float(lay));
  // Half of a mown lawn still shows the flat cut of the blades, the other half are new pointed leaves. Wild grass ends in points at all heights.
  bool mown = wild < .4 && mat_ < .5 && b1.x > .5 && !clip;
  float len = H * mix(.72 + .75 * b2.x, .5 + .62 * b2.x, wild), th0 = mix(.03, .5, b1.z * b1.z), bend = mix(.12, 1.05, b2.y * b2.y) * mix(1., .85, wild);
  // Winter lays long grass down. Dead blades lie low in every season.
  float lie = wild * (uSeason.w * .55 + uSeason.z * .12 + uSnow * .35) + (dead ? .75 * (1. - wild) * (1. - mat_) : 0.); th0 += lie * (.35 + .6 * b2.z) ; bend += lie * .6; th0 = mix(th0, 1.12 + .36 * b1.z - .75 * step(.93, b1.y), mat_); bend = mix(bend, .06 + .26 * b2.y, mat_); len *= 1. - .3 * mat_;
  if (clip) { th0 = 1.3; bend = .3; len = .03 + .03 * b2.x; }   // cut ends the mower left lying on top
  float te = 1.; if (mown) { float s = sin(th0) + H * (.8 + .12 * a1.y) * bend / len; if (s < sin(min(th0 + bend, 1.5707))) te = clamp((asin(s) - th0) / bend, .2, 1.); }
  float yaw = a1.z * 6.2832 + float(bid % per) * 2.2 + b1.x * 1.3; vec2 dir = vec2(cos(yaw), sin(yaw)); root += dir * .003 * float(per);
  float wide = mix(.0035, .0054, wild) * (clip ? .55 : mix(.6, 1.3, b2.z)) * (1. - .4 * mat_), W = max(wide * max(1., dw / 3.4) * (lay < 2 ? inversesqrt(uReach.y) : 1.) * (lay > 2 && lay < 6 ? 1.6 : 1.), far * .9);   // 1.6: those are single triangles
  #ifdef FA_SHADOW_PASS
    float simple = 1.;
  #else
    float simple = lay > 2 ? 0. : SIMPLER(far);
  #endif
  bool belly = position.y > .25 && position.y < .75;
  float t = belly && mown && lay == 0 ? mix(.5, .64, simple) : position.y, tt = t * te, th = th0 + bend * tt;
  vec2 pl = len / bend * vec2(cos(th0) - cos(th), sin(th) - sin(th0)); vec2 off = lean * len * tt * tt * .7;
  float gust = wNoise(root * .11 - uWind.xz * uTime * .9) * wNoise(root * .5 - uWind.xz * uTime * 1.7 + 9.); off += uWind.xz * (gust * 1.6 + .12 * sin(uTime * (5. + 3. * b2.x) + b1.x * 30.)) * tt * tt * len * mix(.12, .55, wild) * (1. - .85 * mat_);
  // Snow lies about a hand deep: short grass drowns in it, only long tips look out.
  float deep = uSnow > 0. ? uSnow * (.05 + .05 * wNoise(root * .6)) : 0.;
  vec3 bp = vec3(root.x + dir.x * pl.x + off.x, gy - .004 + (clip ? H * (.62 + .3 * b1.z) : 0.) + mat_ * (.002 + .012 * b2.y) + pl.y * keep - dot(off, off) * .5 / max(len, .01) - deep, root.y + dir.y * pl.x + off.y);
  vec3 tang = normalize(vec3(dir.x * sin(th) + lean.x * tt * 1.4, cos(th), dir.y * sin(th) + lean.y * tt * 1.4)), across = vec3(-dir.y, 0., dir.x);
  float tw = (b2.x - .5) * 1.8 * tt; vec3 nrm = cross(across, tang); across = across * cos(tw) + nrm * sin(tw); nrm = normalize(cross(across, tang));
  // Turn blades seen edge-on a little towards the eye, distant ones fully, so that none thins out below a pixel.
  vec3 ve = toEye / dist, facing = normalize(cross(tang, ve) + 1e-4); facing *= sign(dot(facing, across) + 1e-5);
  #ifndef FA_SHADOW_PASS
    across = normalize(mix(across, facing, clamp(.25 + far * 260., 0., 1.)));
  #endif
  bool cut = mown && te < .99 && lay == 0; float prof = (.6 + .4 * smoothstep(0., .3, t)) * (cut ? 1. - .25 * t : 1. - .88 * t * t * t), side_ = position.z;
  if (lay > 0 && t > .9) side_ = 0.;   // those end in a point
  // The simple shape ends in a point and is as big as the full one: a cut blade gets its width higher up.
  if (lay == 0) prof = mix(prof, belly ? (cut ? 1.17 : .95) : t > .9 ? 0. : prof, simple);
  #ifdef FA_SHADOW_PASS
    prof = belly ? (cut ? 1.5 : 1.25) : 0.;   /* the light sees a kite: two triangles, the same area */
  #endif
  bp += across * side_ * .5 * W * prof * keep;
  float calm = clamp((far - .006) * 50., 0., .6);
  // From a few steps away a mown lawn is a surface, not a crowd: its blades take the light the ground takes, or they stand on it as dark specks.
  float flat_ = smoothstep(3.4, 9., dist * uLens) * (1. - .9 * wild); calm = max(calm, .6 * flat_);
  vec3 objectNormal = normalize(mix(nrm, vec3(0., 1., 0.), max(calm * .5, max(.93 * flat_, .55 * mat_))));
  // Colour: the ground's own colour here, varied by tuft, shoot and blade, paler at the foot, yellower at the tip.
  vec3 g = gc.rgb; float lum = dot(g, vec3(.3, .6, .1)), v = exp2((b2.x - .5) * 1.5 * (1. - calm) + (a1.z - .5) * .7 + (tall - .5) * .5);
  vec3 hue = mix(vec3(.82, 1., 1.12), vec3(1.22, 1.03, .7), b2.z * .7 + broad * .3);
  vLeaf = g * mix(vec3(1.), hue, 1. - calm) * v; vLeaf *= mix(vec3(1.12, 1.02, .85), vec3(1.), smoothstep(0., .4, tt)) * mix(vec3(1.), vec3(1.34, 1.27, 1.02), tt * tt * (1. - .6 * calm));
  if (dead) vLeaf = mix(vLeaf, lum * vec3(1.9, 1.42, .82) * (.6 + .8 * b2.x), .85 - calm);
  if (mat_ > .01) { // straw, olive and moss green side by side
    float k = wNoise(root * 2.3 + 3.) * .40 + wNoise(root * 11.) * .30 + b2.x * .3; vec3 straw = lum * vec3(1.32, 1.16, .80) * (.85 + .4 * b2.z), olive = lum * vec3(1.02, 1., .56), green = lum * vec3(.80, .92, .42);
    vLeaf = mix(vLeaf, mix(mix(green, olive, smoothstep(.26, .48, k)), straw, smoothstep(.40, .64, k)), mat_ * (1. - calm * .5)); }
  // From a few steps away a blade is a piece of the lawn's nap: the lawn's own colour, a little lighter or darker, in the lawn's own light (see LEAF_LIGHT).
  vNap = g * (1. + (b2.x - .5) * .22 + (tall - .5) * .16) * mix(vec3(1.), hue, .25) * (1. - .28 * uWet) * (.94 + .16 * t); vFlat = clip ? .6 * flat_ : flat_;
  if (clip) vLeaf = lum * vec3(1.35, 1.4, .66) * (.7 + .5 * b1.y);
  vLeaf = mix(vLeaf, g, .8 * sink);
  vLeaf *= mix(mix(2.05, 1.5, flat_), mix(2.0, 1.45, flat_), mat_); vThru = vLeaf * mix(vec3(1.08, 1.02, .42), vec3(.7, .67, .55), mat_) * (dead ? .3 : 1.);
  // Where blades are few, their dark feet would show more than in a full lawn: lift them.
  float hc = clip ? 1. : clamp(pl.y / H, 0., 1.2); hc = mix(hc, .72 + .28 * b2.y, mat_); hc = mix(hc, 1., .85 * flat_); vBl = vec4(mix(hc, .5 + .5 * hc, smoothstep(3., 9., dl)), t > .9 ? side_ * (1. - simple) : side_, t, calm);
`,fragPars:b,fragColor:`diffuseColor.rgb = vLeaf;`,fragNormal:`{ vec3 ax = normalize(cross(normal, vViewPosition)); normal = normalize(normal + ax * vBl.y * .4 * (1. - vBl.w)); }`};function S(n,i){let a=new r(320,320,320,320).rotateX(-Math.PI/2),o=new e({roughness:.95});o.onBeforeCompile=e=>{Object.assign(e.uniforms,h,n.globals,{tCls:{value:i.classTexture()}}),e.vertexShader=e.vertexShader.replace(`#include <common>`,`#include <common>
varying vec3 vTg;`).replace(`#include <project_vertex>`,`#include <project_vertex>
vTg = (modelMatrix * vec4(transformed, 1.)).xyz;`),e.fragmentShader=e.fragmentShader.replace(`#include <common>`,`#include <common>
      varying vec3 vTg; uniform sampler2D tCls; uniform vec3 uSunDir; uniform vec4 uSeason;
      ${v}
      float tgH(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      float tgN(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(tgH(i), tgH(i+vec2(1,0)), f.x), mix(tgH(i+vec2(0,1)), tgH(i+vec2(1,1)), f.x), f.y); }
      float tgG(ivec2 c){ int k = int(texelFetch(tCls, c, 0).r * 255. + .5); return (k == 1 || k == 2 || k == 3 || k == 21) ? 1. : 0.; }`).replace(`#include <color_fragment>`,`
        vec2 q = (vTg.xz - vec2(${i.x0.toFixed(1)}, ${i.z0.toFixed(1)})) / ${i.surfaceInfo.step.toFixed(2)} - .5; ivec2 i = ivec2(floor(q)); vec2 f = fract(q);
        float cover = mix(mix(tgG(i), tgG(i + ivec2(1, 0)), f.x), mix(tgG(i + ivec2(0, 1)), tgG(i + 1), f.x), f.y);
        cover = smoothstep(.42, .58, cover + (tgN(vTg.xz * 9.) - .5) * .25);
        int k = int(texelFetch(tCls, i + ivec2(greaterThan(f, vec2(.5))), 0).r * 255. + .5);
        vec3 gr = vec3(.066,.098,.026) * uSeason.x + vec3(.06,.092,.029) * uSeason.y + vec3(.074,.092,.032) * uSeason.z + vec3(.112,.1,.056) * uSeason.w;
        gr *= (.75 + .5 * tgN(vTg.xz * .13)) * (.85 + .3 * tgN(vTg.xz * .9)) * mix(vec3(1.), vec3(1.25, 1.02, .85), tgN(vTg.xz * .31 + 40.) * .5);
        vec3 paving = k == 9 ? vec3(.34,.32,.29) : k >= 10 && k <= 12 ? vec3(.11) : k == 23 ? vec3(.2) : k == 4 ? vec3(.09,.07,.045) : vec3(.2,.18,.15);
        vec3 alb = mix(paving, gr, cover);
        if (uGroundOut > .5) { gl_FragColor = vec4(alb, cover); return; }
        diffuseColor.rgb = grassGround(alb, cover, vTg, normalize(cameraPosition - vTg), uSunDir);`)},o.customProgramCacheKey=()=>`grass-testground`,n.shade(o,{snow:1});let s=new t(a,o);s.receiveShadow=!0,s.frustumCulled=!1,s.layers.enable(10),s.name=`grass-testground`;let c=NaN,l=NaN;return Object.assign(s,{follow(e){let t=Math.round(e.x/16)*16,n=Math.round(e.z/16)*16;if(t===c&&n===l)return;c=t,l=n,s.position.set(t,0,n),s.updateMatrixWorld();let r=a.getAttribute(`position`),o=a.getAttribute(`normal`);for(let e=0;e<r.count;e++){let a=r.getX(e)+t,s=r.getZ(e)+n;r.setY(e,i.height(a,s));let c=i.height(a-1,s)-i.height(a+1,s),l=i.height(a,s-1)-i.height(a,s+1),u=Math.hypot(c,2,l);o.setXYZ(e,c/u,2/u,l/u)}r.needsUpdate=o.needsUpdate=!0}})}var C={name:`grass`,fields:{},async load(e,t){let n=await o(e.assets);t(.5);let r=this.win=new c(e,n,128,8),s=new l(n),p=t=>{this.fields[t.group.name]=t,e.scene.add(t.group)};p(new d(e,n,s,r,x)),e.flags.has(`grassground`)&&(this.test=S(e,n),e.scene.add(this.test)),t(.8),a(e,1500).then(()=>Promise.all([f(e.assets),e.assets.image(`plants/litter-leaves.webp`,{srgb:!0})])).then(async([t,a])=>{if(r.litter=t,!t)return;m.value=0;let o=new d(e,n,s,r,u(a,4));await e.prepare(o.group),p(o),r.again(),await i(e=>{m.value=e},3)}).catch(e=>console.warn(`[grass] litter: `+e.message)),t(1)},update(e){let t=e.camera.position,r=e.globals.uSeason.value;this.test?.follow(t),this.win?.update(t);let i=this.fields[`grass-litter`];i&&!this.hold&&(i.on=r.z+r.w>.02&&e.globals.uSnow.value<.6);for(let e of Object.values(this.fields))e.update();let a=t.y-e.heightAt(t.x,t.z,t.y),o=this.fields[`grass-blade`];h.uMow.value=r.x*.8+r.y+r.z*.45,h.uMat.value=r.w,h.uGrassEye.value.set(t.x,t.z,9,o?.on?n.smoothstep(a,9,3)*(1-e.globals.uSnow.value):0)},dispose(){for(let e of Object.values(this.fields))e.dispose();this.win?.dispose()}};export{C as default};