import{E as e,G as t,K as n,Lt as r,Qt as i,Sr as a,St as o,Un as s,V as c,X as l,Y as u,Yn as d,_r as f,dt as p,ft as m,g as h,gr as g,hr as _,l as v,s as y,u as b,xr as x,xt as S,zt as C}from"./three.core-H9HhZSc1.js";import{n as w,t as T}from"./waves-CNvYCw2F.js";import{r as E}from"./uploads-9c041805.js";import{t as D}from"./meshopt_decoder.module-DJFPZKxS.js";var O=`
#ifndef FA_WATER_OPTICS
#define FA_WATER_OPTICS
float wPhi(float x) { return .39894228 * exp(-.5 * x * x); }
float wCdf(float x) { return .5 * (1. + sign(x) * sqrt(max(1. - exp(-.63662 * x * x), 0.))); }
float wFresnel(float c) { c = clamp(c, 0., 1.); float g = sqrt(.7771 + c * c), a = (g - c) / (g + c), b = (c * (g + c) - 1.) / (c * (g - c) + 1.); return clamp(.5 * a * a * (1. + b * b), 0., 1.); }
/** What the eye meets at one place on ruffled water. c: tangent of the grazing angle, s: standard deviation of the slope along the view. */
struct Facets { float tilt; float norm; float a; };
Facets wFacets(float c, float s) {
  Facets f; f.a = c / s; float p = wPhi(f.a), q = wCdf(f.a);
  f.norm = c * q + s * p;                     // projected area of what is visible, per unit of level water, over sin(view zenith)
  f.tilt = s * s * q / max(f.norm, 1e-6);     // mean slope towards the eye among the visible facets
  return f;
}
/** Share of the visible facets that lean towards the eye by less than t. */
float wBelow(Facets f, float c, float s, float t) { float b = t / s; return clamp((c * (wCdf(b) - wCdf(-f.a)) + s * (wPhi(f.a) - wPhi(b))) / max(f.norm, 1e-6), 0., 1.); }
/** Mean reflectance of water with slope deviation s. */
float wMeanFresnel(float cv, float s) { return .02 + .98 * pow(1. - clamp(cv, 0., 1.), 5. * exp(-2.69 * s)) / (1. + 22.7 * s * sqrt(s)); }
/** Sun (or moon) glint: radiance per unit of irradiance. dz: slope needed minus mean slope, sd: deviations, both in the wind frame. */
float wGlint(vec3 V, vec3 L, vec3 up, vec2 dz, vec2 sd, float hy, Facets f, float svz) {
  float p = exp(-.5 * (dz.x * dz.x / (sd.x * sd.x) + dz.y * dz.y / (sd.y * sd.y))) / (6.2831853 * sd.x * sd.y), hy2 = hy * hy;
  float cl = max(dot(L, up), 0.), sl = sqrt(max(1. - cl * cl, 1e-4)), b = cl / sl / max(sd.x, sd.y), ml = 1. / (1. + max(wPhi(b) / max(b, 1e-3) - (1. - wCdf(b)), 0.));
  return p * wFresnel(dot(V, normalize(V + L))) * ml / (4. * hy2 * hy2 * max(f.norm * svz, 1e-4));
}
#endif
`,k=`
uniform samplerCube uEnv; uniform vec2 uEnvK;   // intensity, highest mip
vec3 wSky(vec3 d, float rough) { float r = clamp(rough, 0., 1.); d.y = max(d.y, .012 + .3 * r * r); return textureLod(uEnv, normalize(d), uEnvK.y * r * (2. - r)).rgb * uEnvK.x; }
`,A=`
uniform sampler2D uMir; uniform mat4 uMirM; uniform vec2 uMirOn; uniform vec2 uMirPx;
vec3 mirAt(vec3 P, vec3 R, float lod) { vec4 q = uMirM * vec4(P + R * 45., 1.); vec2 uv = q.xy / q.w; uv = clamp(uv, vec2(.002), vec2(.998)); return textureLod(uMir, uv, lod).rgb; }
/** Slopes smear a mirror image up and down much more than sideways: taps along the lean of the waves. s: slope deviation the pixel cannot show. */
vec3 mirSmear(vec3 P, vec3 V, vec3 n, vec3 vh, float tilt, float s, float gz) {
  float px = uMirPx.y * s * 1.2 / max(gz + .12, .12), lod = clamp(log2(max(px * .22, 1.)), 0., 6.); vec3 acc = vec3(0.); float ws = 0.;
  for (int i = -3; i <= 3; i++) { float z = float(i) * .62, w = exp(-.5 * z * z); vec3 ni = normalize(n + vh * (tilt * .55 + z * s)), Ri = reflect(-V, ni); Ri.y = max(Ri.y, .002); acc += w * mirAt(P, Ri, lod); ws += w; }
  return acc / ws;
}
`,j=`
attribute float shore; varying vec3 vP; varying float vShore;
void main(){ vP = position; vShore = shore; gl_Position = projectionMatrix * (viewMatrix * vec4(position, 1.)); }`,M=`
#include <common>
${O}
${k}
varying vec3 vP; varying float vShore;
uniform vec3 uSunDir, uSunE, uSkyE, uMoonDir, uMoonE; uniform vec4 uSeason; uniform float uTime, uSnow, uNight, uLeaf, uWet;
uniform sampler2D uWaveA, uWaveB, uNoise; uniform vec2 uWindAx; uniform float uWindS;
uniform vec3 uDeep, uShelf;          // share of daylight that comes back out of the water: open lake, shallow end
uniform vec4 uCalm;                  // x: slope of the ripples in a gust, y: slope of the longer waves, z: share that stays when it is calm, w: metres of lee at the shore
uniform float uIce;
#ifdef LAKE
uniform highp sampler2DArray uHor; uniform vec4 uHorK; uniform vec3 uHill;
float hills(vec3 P, vec3 d) {        // tangent of the height of the hills in the direction d
  vec2 q = (vec2(P.x, -P.z) - uHorK.xy) * uHorK.zw; float a = atan(d.x, -d.z) / 6.2831853; a = (a - floor(a)) * 16.;
  float i = mod(floor(a), 16.), j = mod(i + 1., 16.); vec4 A = texture(uHor, vec3(q, floor(i / 4.))), B = texture(uHor, vec3(q, floor(j / 4.)));
  float u = mix(A[int(mod(i, 4.))], B[int(mod(j, 4.))], fract(a)); return u * u * .6;
}
#endif
#ifdef MIRROR
${A}
#endif

vec4 wave(sampler2D t, vec2 q, float size, float turn, vec2 off) {   // slope and squared slope, turned back into the wind frame
  float c = cos(turn), s = sin(turn); vec4 w = texture2D(t, vec2(c * q.x + s * q.y, -s * q.x + c * q.y) / size + off);
  return vec4(c * w.x - s * w.y, s * w.x + c * w.y, c * c * w.z + s * s * w.w, s * s * w.z + c * c * w.w);
}
void main(){
  vec3 P = vP, V = cameraPosition - P; float dist = length(V); V /= dist;
  #ifdef LAKE
    vec3 up = normalize(vec3(P.x * 2. / 14.9e6, 1., P.z * 2. / 14.9e6));
  #else
    vec3 up = vec3(0., 1., 0.);
  #endif
  vec2 q = vec2(dot(P.xz, uWindAx), dot(P.xz, vec2(-uWindAx.y, uWindAx.x)));   // along and across the wind, metres

  // --- wind: broad fields, cat's paws, and slicks where the water lies oily and calm
  float t = uTime * (1. + 3. * uWindS);
  #ifdef LAKE
    float broad = texture2D(uNoise, (q - vec2(t * .5, 0.)) / vec2(9100., 3900.)).r, mid = texture2D(uNoise, (q - vec2(t * .8, 0.)) / vec2(2300., 620.) + .37).g, paw = texture2D(uNoise, (q - vec2(t, 0.)) / vec2(610., 170.) + .71).g;
    float slick = texture2D(uNoise, (q - vec2(t * .15, 0.)) / vec2(7300., 1500.) + .13).b, streak = texture2D(uNoise, (q - vec2(t * .3, 0.)) / vec2(3700., 240.) + .57).r;
    float gust = smoothstep(.2, .8, broad * .52 + mid * .3 + paw * .18 + (streak - .5) * .16);
    float g = mix(uCalm.z, 1., gust) * (1. - .75 * smoothstep(.66, .86, slick) * (1. - gust * .6));
  #else
    float mid = texture2D(uNoise, (q - vec2(t * .5, 0.)) / vec2(410., 160.)).r, paw = texture2D(uNoise, (q - vec2(t, 0.)) / vec2(120., 46.) + .37).g;
    float gust = smoothstep(.42, .72, mid * .62 + paw * .38), g = mix(uCalm.z, 1., gust);
  #endif
  g *= mix(.35, 1., smoothstep(0., uCalm.w, vShore)); g *= mix(.35, 1.25, clamp(uWindS, 0., 1.));
  float ampA = uCalm.x * g, ampB = uCalm.y * mix(.55, 1., g) * smoothstep(0., uCalm.w * 1.5, vShore);

  // --- the shape of the water: what the pixel resolves goes into the slope, what it does not goes into the variance
  vec4 a1 = wave(uWaveA, q, ${T.SIZE_A.toFixed(2)}, .21, vec2(0.)), a2 = wave(uWaveA, q, ${(T.SIZE_A*3.37).toFixed(2)}, -.33, vec2(.37, .11)), b1 = wave(uWaveB, q, ${T.SIZE_B.toFixed(2)}, .1, vec2(0.));
  float k1 = ampA * .72, k2 = ampA * .55, k3 = ampB;
  vec2 m = a1.xy * k1 + a2.xy * k2 + b1.xy * k3;
  vec2 var = max(a1.zw - a1.xy * a1.xy, 0.) * k1 * k1 + max(a2.zw - a2.xy * a2.xy, 0.) * k2 * k2 + max(b1.zw - b1.xy * b1.xy, 0.) * k3 * k3;
  var += (vec2(.00016) + .22 * ampA * ampA * vec2(1., .8));                        // ripples shorter than the textures hold
  vec2 sd = sqrt(var);
  vec2 mw = m.x * uWindAx + m.y * vec2(-uWindAx.y, uWindAx.x);
  vec3 n = normalize(up - vec3(mw.x, 0., mw.y));

  // --- what that surface shows
  vec3 vh = V - up * dot(V, up); float hl = length(vh); vh /= max(hl, 1e-4);
  vec2 vw = vec2(dot(vh.xz, uWindAx), dot(vh.xz, vec2(-uWindAx.y, uWindAx.x)));
  float s = sqrt(dot(var, vw * vw)), cv = max(dot(V, n), 0.), c = max(dot(V, up) / max(hl, 1e-3) - dot(mw, vh.xz), -2. * s);
  Facets f = wFacets(c, s);
  vec3 nm = normalize(n + vh * f.tilt), R = reflect(-V, nm); R.y = abs(R.y);
  float F = mix(wFresnel(dot(V, nm)), wMeanFresnel(cv, s), smoothstep(.02, .06, s)), rough = clamp(1.25 * sqrt(sqrt(max(var.x * var.y, 1e-9))), .02, .6); rough = sqrt(rough);
  vec3 refl = wSky(R, rough * .8);
  #ifdef LAKE
    float hill = hills(P, R), gz = dot(V, up);
    float share = wBelow(f, c, s, tan(clamp((atan(hill) - asin(clamp(gz, -1., 1.))) * .5, -.7, .7)) - dot(mw, vh.xz) * .0);
    vec3 hn = normalize(vec3(-R.x * .35, 1., -R.z * .35)); float shSun = smoothstep(-.006, .012, uSunDir.y - hills(P, uSunDir));
    vec3 hc = uHill * RECIPROCAL_PI * (uSkyE * .62 + uSunE * max(dot(hn, uSunDir), 0.)); hc = mix(hc, wSky(vec3(R.x, .03, R.z), .4) * .8, .16);
    refl = mix(refl, hc, share);
  #else
    float shSun = smoothstep(.0, .05, uSunDir.y);
  #endif
  #ifdef MIRROR
    if (uMirOn.x > 0. && abs(uMirOn.y - P.y) < .3) refl = mix(refl, mirSmear(P, V, n, vh, f.tilt, s, dot(V, up)), uMirOn.x);
  #endif

  // --- light from inside the water
  vec3 Ed = uSkyE + uSunE * max(uSunDir.y, 0.) * shSun + uMoonE * max(uMoonDir.y, 0.);
  #ifdef LAKE
    float shelf = clamp(exp(-vShore / 260.) + .85 * smoothstep(-3300., -1500., P.z + 260. * texture2D(uNoise, P.xz / 2100.).g), 0., 1.);
  #else
    float shelf = exp(-vShore / 5.);
  #endif
  vec3 body = mix(uDeep, uShelf, shelf); body *= .85 + .3 * texture2D(uNoise, P.xz / 640.).r;
  vec3 col = refl * F + (1. - F) * body * RECIPROCAL_PI * Ed;

  // --- sun and moon
  vec3 H = normalize(V + uSunDir); float hy = max(dot(H, up), .05); vec2 z = -H.xz / hy; vec2 dz = vec2(dot(z, uWindAx), dot(z, vec2(-uWindAx.y, uWindAx.x))) - m;
  vec2 sg = sqrt(var + 2.2e-5);
  col += uSunE * shSun * min(wGlint(V, uSunDir, up, dz, sg, hy, f, max(hl, .05)), 4000.);
  if (uMoonE.g > 0.) { H = normalize(V + uMoonDir); hy = max(dot(H, up), .05); z = -H.xz / hy; dz = vec2(dot(z, uWindAx), dot(z, vec2(-uWindAx.y, uWindAx.x))) - m; col += uMoonE * smoothstep(0., .02, uMoonDir.y) * min(wGlint(V, uMoonDir, up, dz, sg, hy, f, max(hl, .05)), 4000.); }

  // --- ice
  if (uIce > 0.) {
    float n1 = texture2D(uNoise, P.xz / 210.).r, n2 = texture2D(uNoise, P.xz / 37.).g, n3 = texture2D(uNoise, P.xz / 6.3).a;
    #ifdef LAKE
      float cover = smoothstep(.0, .3, uIce * 1.25 - (vShore + (n1 - .5) * 260. + (n2 - .5) * 60.) / 120. - .15);
    #else
      float cover = smoothstep(.02, .12, uIce * 1.35 - .35 * n1 - .12 * n2 - .1);
    #endif
    float snow = smoothstep(.34, .56, n1 * .45 + n2 * .35 + n3 * .2 + uSnow * .22), crack = smoothstep(.93, .985, texture2D(uNoise, P.xz / 61. + .2).b) * .35;
    vec3 ice = mix(mix(vec3(.10, .125, .135), vec3(.32, .37, .4), n2 * .6 + crack), vec3(.78, .81, .86), snow);
    float Fi = wFresnel(dot(V, up)) * (1. - snow) * .8;
    col = mix(col, ice * RECIPROCAL_PI * Ed * (1. - Fi) + wSky(reflect(-V, up), .28) * Fi, cover);
  }
  gl_FragColor = vec4(min(col, vec3(3e4)), 1.);
}`;function N(e,t,n,r){let i=e.globals,a=t===`lake`?{LAKE:``}:t===`beebe`?{MIRROR:``}:{};return new s({name:`water-`+t,vertexShader:j,fragmentShader:M,defines:a,toneMapped:!1,uniforms:{uSunDir:i.uSunDir,uSunE:i.uSunE,uSkyE:i.uSkyE,uMoonDir:i.uMoonDir,uMoonE:i.uMoonE??{value:new h(0,0,0)},uSeason:i.uSeason,uTime:i.uTime,uSnow:i.uSnow,uNight:i.uNight,uLeaf:i.uLeaf,uWet:i.uWet,...n,...r}})}var P=class{ctx;scale;rt;matrix=new S;on=0;y=0;cam=new r;size=new _;constructor(e,t=.5){this.ctx=e,this.scale=t,this.rt=new a(4,4,{type:n,generateMipmaps:!0,minFilter:m,magFilter:p,depthBuffer:!0,samples:0}),this.rt.texture.name=`water-mirror`}render(e,t){let{renderer:n,camera:r,scene:i}=this.ctx,a=this.cam;n.getDrawingBufferSize(this.size);let o=Math.max(8,Math.round(this.size.x*this.scale)),s=Math.max(8,Math.round(this.size.y*this.scale));(this.rt.width!==o||this.rt.height!==s)&&this.rt.setSize(o,s),this.y=e,this.on=1;let c=new S().set(1,0,0,0,0,-1,0,2*e,0,0,1,0,0,0,0,1),l=new S().makeScale(-1,1,1);r.updateMatrixWorld(),a.matrixAutoUpdate=a.matrixWorldAutoUpdate=!1,a.matrixWorld.copy(c).multiply(r.matrixWorld).multiply(l),a.matrixWorldInverse.copy(a.matrixWorld).invert(),a.position.setFromMatrixPosition(a.matrixWorld),a.quaternion.setFromRotationMatrix(a.matrixWorld),a.fov=r.fov,a.aspect=r.aspect,a.near=r.near,a.far=r.far,a._reversedDepth=r.reversedDepth;let u=a.projectionMatrix;u.copy(r.projectionMatrix),u.elements[8]*=-1,u.elements[12]*=-1,this.matrix.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1).multiply(u).multiply(a.matrixWorldInverse);let d=new f(0,1,0,-(e-.03)).applyMatrix4(new S().copy(a.matrixWorld).transpose()),p=!!a._reversedDepth,m=u.elements,h=new f(Math.sign(d.x),Math.sign(d.y),+!p,1).applyMatrix4(new S().copy(u).invert()),g=(p?1:2)/d.dot(h);for(let e=0;e<4;e++){let t=d.getComponent(e)*g,n=m[3+e*4];m[2+e*4]=p?n-t:t-n}a.projectionMatrixInverse.copy(u).invert();let _=t.map(e=>e.visible);t.forEach(e=>{e.visible=!1});let v=n.getRenderTarget(),y=n.shadowMap.autoUpdate;n.shadowMap.autoUpdate=!1,n.setRenderTarget(this.rt),n.state.buffers.depth.setMask(!0),n.clear(),n.render(i,a),n.shadowMap.autoUpdate=y,n.setRenderTarget(v),t.forEach((e,t)=>{e.visible=_[t]})}},F=`
#include <common>
#include <fa_light>
#include <fa_shadow>
attribute vec4 at; attribute vec3 go;   // x, y, z, strength; velocity east and south, random
uniform float uTime, uKind; uniform vec3 uWind; varying vec2 vUv; varying vec4 vC; varying float vR;
float h(float n) { return fract(sin(n * 127.1) * 43758.5453); }
void main(){
  float r = go.z, life = uKind < .5 ? .45 + .5 * h(r + 1.7) : 5. + 5. * h(r + 2.3), a = uTime / life + r * 17., k = fract(a), n = floor(a) + r * 91., s = at.w; vec3 P = at.xyz; float t = k * life, size, al;
  if (uKind < .5) {
    float an = h(n) * 6.2832, up = (1.1 + 2.3 * h(n + 3.1)) * sqrt(s), out_ = (.35 + 1.0 * h(n + 5.7)) * sqrt(s);
    P += vec3(cos(an) * out_ + go.x * .35, up, sin(an) * out_ + go.y * .35) * t + vec3(0., -4.9 * t * t, 0.); size = (.10 + .24 * h(n + 7.)) * (.6 + 1.4 * k) * (.6 + .5 * s); al = smoothstep(0., .12, k) * (1. - k) * .85;
  } else {
    P += vec3(h(n) - .5, .2 * h(n + 1.), h(n + 2.) - .5) * 1.6 + vec3(go.x * .25, .28 + .35 * h(n + 4.), go.y * .25) * t * exp(-t * .12) + uWind * vec3(.55, 0., .55) * t * smoothstep(0., .5, k); size = (1.1 + 2.6 * k) * (.7 + .5 * s); al = smoothstep(0., .25, k) * (1. - k) * .16 * min(s, 1.2);
  }
  vec4 v = viewMatrix * vec4(P, 1.); float d = -v.z, sn = sin(n * 7.), cs = cos(n * 7.); al *= smoothstep(.6, 2.2, d) * (1. - smoothstep(uKind < .5 ? 90. : 260., uKind < .5 ? 160. : 420., d));
  vec2 q = position.xy; v.xy += (uKind < .5 ? q : vec2(cs * q.x - sn * q.y, sn * q.x + cs * q.y)) * size; vUv = position.xy * .5 + .5; vR = fract(n * .37);
  vec3 V = normalize(cameraPosition - P); float mu = dot(-V, faKeyDir), ph = uKind < .5 ? .9 + .8 * pow(max(mu, 0.), 6.) : .55 + 3.2 * pow(max(mu, 0.), 10.) + .5 * max(mu, 0.);
  vC = vec4(vec3(.86) * RECIPROCAL_PI * (faAmbientLeaf(P + vec3(0., .5, 0.)) * 1.15 + faKeyE * faSunShadowFast(P) * ph * .8), al); gl_Position = al < .002 ? vec4(2., 2., 2., 1.) : projectionMatrix * v;
}`,ee=`
uniform sampler2D uFoam, uNoise; uniform float uKind; varying vec2 vUv; varying vec4 vC; varying float vR;
void main(){ vec2 p = vUv * 2. - 1.; float r = dot(p, p); if (r > 1.) discard; float a;
  if (uKind < .5) { vec4 t = texture2D(uFoam, vUv * .16 + vec2(vR, fract(vR * 7.3))); a = smoothstep(.42, .8, t.g * .9 + t.a * .35) * (1. - r); a = max(a, (1. - r) * (1. - r) * .22); }
  else { float n = texture2D(uNoise, vUv * .33 + vec2(vR, fract(vR * 5.1))).r; a = (1. - r) * (1. - r) * smoothstep(.2, .75, n); }
  a *= vC.a; gl_FragColor = vec4(vC.rgb * a, a); }`,te=class{group=new t;parts=[];constructor(e,t,n,r){this.group.name=`spray`;let i=new C(2,2),a=t.length/6,c=new Map;for(let e=0;e<a;e++){let n=`${Math.floor(t[e*6]/40)}_${Math.floor(t[e*6+2]/40)}`;(c.get(n)??c.set(n,[]).get(n)).push(e)}let f=[0,1].map(t=>e.shade(new s({name:t?`water-mist`:`water-spray`,vertexShader:F,fragmentShader:ee,transparent:!0,depthWrite:!1,toneMapped:!1,blending:5,blendSrc:201,blendDst:205,uniforms:{uTime:e.globals.uTime,uWind:e.globals.uWind,uNoise:n.uNoise,uFoam:{value:r},uKind:{value:t}}})));for(let e of c.values())for(let n of[0,1]){let r=n?e.filter((e,t)=>t%7==0):e;if(!r.length)continue;let a=new Float32Array(r.length*4),s=new Float32Array(r.length*3),c=new y;r.forEach((e,n)=>{let r=e*6;a.set([t[r],t[r+1],t[r+2],t[r+3]],n*4),s.set([t[r+4],t[r+5],Math.abs(Math.sin(e*12.9898)*43758.5453)%1],n*3),c.expandByPoint(new g(t[r],t[r+1],t[r+2]))});let p=new l;p.index=i.index,p.setAttribute(`position`,i.getAttribute(`position`)),p.setAttribute(`at`,new u(a,4)),p.setAttribute(`go`,new u(s,3)),p.instanceCount=r.length,c.expandByScalar(n?9:2),p.boundingBox=c,p.boundingSphere=c.getBoundingSphere(new d);let m=new o(p,f[n]);m.name=n?`mist`:`spray`,m.renderOrder=70+n,this.group.add(m),this.parts.push({mesh:m,c:p.boundingSphere.center,r:p.boundingSphere.radius,far:n?420:160})}}update(e){let t=e.globals.uSeason.value.w;for(let n of this.parts)n.mesh.visible=n.c.distanceTo(e.camera.position)-n.r<n.far&&t<.97}},ne=`
attribute float depth; attribute vec4 flow; varying vec3 vP; varying float vDepth, vLift; varying vec4 vFlow; uniform sampler2D uNoise; uniform float uTime;
float lump(vec2 p) { return textureLod(uNoise, p / 5.3, 0.).g + .55 * textureLod(uNoise, p / 2.1 + .3, 0.).r - .78; }
void main(){ vec3 P = position; vDepth = depth; vFlow = vec4(sign(flow.xy) * flow.xy * flow.xy * 9., flow.zw * 2.);
  // rough water heaves: lumps that ride on the current, over standing waves that stay behind each rock
  float w = smoothstep(.08, .8, vFlow.z) * (1. - vFlow.w * .8), a = uTime / 1.3, f0 = fract(a), f1 = fract(a + .5), k = abs(2. * f0 - 1.); vec2 v = vFlow.xy;
  vLift = w * (mix(lump(P.xz - v * (f0 - .5) * .9), lump(P.xz - v * (f1 - .5) * .9 + 3.7), k) * .30 + (textureLod(uNoise, P.xz / 7.9, 0.).r - .5) * .22); P.y += vLift; vP = P; gl_Position = projectionMatrix * (viewMatrix * vec4(P, 1.)); }`,re=`
#include <common>
#include <fa_light>
#include <fa_shadow>
${O}
${k}
${A}
varying vec3 vP; varying float vDepth, vLift; varying vec4 vFlow;
uniform vec3 uSkyE; uniform vec4 uSeason; uniform float uTime, uLeaf;
uniform sampler2D uWaveA, uFoam, uNoise;
vec2 slope(vec2 p, float size, vec2 off) { return texture2D(uWaveA, p / size + off).xy; }
void main(){
  vec3 P = vP, V = cameraPosition - P; float dist = length(V); V /= dist;
  vec3 gN = normalize(cross(dFdx(P), dFdy(P))); if (gN.y < 0.) gN = -gN;
  vec2 v = vFlow.xy; float sp = length(v), foam = vFlow.z, fall = vFlow.w, steep = smoothstep(.75, .35, gN.y);
  // --- ripples ride on the current: two copies of the pattern, each carried for a while and then renewed out of sight
  float T = 1.5, a = uTime / T + .35 * texture2D(uNoise, P.xz / 37.).r, f0 = fract(a), f1 = fract(a + .5), w1 = abs(2. * f0 - 1.); vec2 o0 = v * (f0 - .5) * T, o1 = v * (f1 - .5) * T, j0 = vec2(floor(a) * .37, floor(a) * .61), j1 = vec2(floor(a + .5) * .37 + .5, floor(a + .5) * .61);
  float rough = smoothstep(.15, 1.6, sp) * (1. - .5 * smoothstep(.2, .9, vDepth));
  float amp = .022 + .06 * smoothstep(.02, .3, sp) + .20 * rough + .12 * foam;
  vec2 s = mix(slope(P.xz - o0, 1.7, j0) + .7 * slope(P.xz - o0, 5.3, j0.yx), slope(P.xz - o1, 1.7, j1) + .7 * slope(P.xz - o1, 5.3, j1.yx), w1) * amp;
  float px = dist * .0011, un = amp * .5 * smoothstep(.02, .5, px / max(V.y, .08)) + .02;                // slope the pixel cannot show
  vec3 n = normalize(vec3(gN.x / max(gN.y, .25) - s.x, 1., gN.z / max(gN.y, .25) - s.y)); n = normalize(mix(n, gN, steep));
  // --- mirrored light: sky where it can be seen, else the dark leafy walls
  float cv = max(dot(V, n), .02); vec3 R = reflect(-V, n); if (R.y < .02) R.y = .04 - R.y; R = normalize(R);
  float vis = faSkyVis(P + vec3(0., .3, 0.), R); vec3 amb = faAmbient(P + vec3(0., .2, 0.), vec3(0., 1., 0.));
  vec3 leaf = mix(mix(vec3(.05, .066, .024), vec3(.15, .085, .03), uSeason.z), vec3(.075, .068, .058), 1. - uLeaf);
  vec3 refl = wSky(R, sqrt(clamp(un * 2., .02, .5))) * vis + leaf * RECIPROCAL_PI * amb * (1. - vis) * 1.6;
  if (uMirOn.x > 0.) { float m = uMirOn.x * smoothstep(.32, .1, abs(uMirOn.y - P.y + vLift)) * (1. - steep); if (m > 0.) { vec3 vh = V - vec3(0., V.y, 0.); refl = mix(refl, mirSmear(P, V, n, vh / max(length(vh), 1e-3), un, un, V.y), m); } }
  float F = wMeanFresnel(cv, un + .02);
  float sh = faSunShadow(P + vec3(0., .05, 0.), vec3(0., 1., 0.)); vec3 sunE = faKeyE * sh;
  vec3 H = normalize(V + faKeyDir); float hy = max(H.y, .05); vec2 dz = -H.xz / hy + vec2(n.x, n.z) / max(n.y, .2); float sv = un * un + .0012 + .006 * rough;
  float gl = exp(-.5 * dot(dz, dz) / sv) / (6.2832 * sv) * wFresnel(dot(V, H)) / (4. * hy * hy * hy * hy * max(cv, .15));
  vec3 water = refl * F + sunE * min(gl, 60.);
  // --- foam on level water, carried by the current
  vec2 q0 = (P.xz - o0) / 1.9 + j0, q1 = (P.xz - o1) / 1.9 + j1; vec4 A = mix(texture2D(uFoam, q0), texture2D(uFoam, q1), w1), B = mix(texture2D(uFoam, q0 * .37 + .3), texture2D(uFoam, q1 * .37 + .3), w1);
  float lace = clamp(A.r * .62 + B.r * .5, 0., 1.), c = clamp(foam * 1.45, 0., 1.), cover = smoothstep(1. - c, 1.25 - c * .75, lace + .12) * smoothstep(.0, .06, c); cover = max(cover, smoothstep(.55, 1., foam) * (.75 + .25 * A.b));
  // --- falling water: threads where it is thin, torn white fingers where it is heavy
  float load = clamp(vDepth * sp * 9., 0., 1.), wx = abs(gN.x) / (abs(gN.x) + abs(gN.z) + 1e-4); float side = mix(P.x, P.z, step(.5, wx)), down = P.y, vf = 2.6 + 1.2 * fall;
  vec2 u0 = vec2(side / 1.5, (down + uTime * vf) / 3.), u1 = vec2(side / 2.3 + .4, (down + uTime * vf * 1.25) / 4.2);
  float th = max(texture2D(uFoam, u0).g, texture2D(uFoam, u1 * 1.7).g * .8), hv = texture2D(uFoam, u1).b * .62 + texture2D(uFoam, u0 * 1.6 + .2).b * .38, big = texture2D(uFoam, vec2(side / 6.1, (down + uTime * vf) / 9.)).b;
  float thick = clamp(load * 1.1 + foam * .25 - .25 + (big - .35) * .9, 0., 1.);                      // where the fall is heavy it tears into fingers, where it is thin it hangs in threads
  float sheet = clamp(mix(smoothstep(.30, .85, th) * (.45 + .5 * load), smoothstep(.95 - thick * 1.05, 1.35 - thick * .75, hv + th * .25), smoothstep(.08, .5, thick)), 0., 1.);
  float white = mix(cover, sheet, max(steep, fall * .8)), grain = mix(A.r * .6 + A.b * .4, hv * .6 + th * .4, max(steep, fall * .8));
  // white water is lumpy: light it as a rough surface, drops shade each other
  float hgt = (grain * .5 + white * .35) * .09; vec3 px_ = dFdx(P), py_ = dFdy(P), r1 = cross(py_, gN), r2 = cross(gN, px_); float det = dot(px_, r1); vec3 fn = normalize(abs(det) * gN - sign(det) * (dFdx(hgt) * r1 + dFdy(hgt) * r2) * (1. - smoothstep(.01, .06, px)));
  float lit = .42 + .62 * smoothstep(.1, .85, grain) + .9 * clamp(vLift, -.25, .3), nl = dot(fn, faKeyDir), sss = .22 + .10 * pow(max(dot(-V, faKeyDir), 0.), 3.);
  vec3 white3 = vec3(.80, .82, .815) * lit * RECIPROCAL_PI * (amb * (.72 + .33 * fn.y) + sunE * (max(nl, 0.) * .72 + sss));
  vec3 bodyC = vec3(.030, .027, .012) * RECIPROCAL_PI * (amb + sunE * max(faKeyDir.y, 0.)) * (1. - exp(-vDepth * 1.6));
  float edge = smoothstep(.0, .02, vDepth), veil = (1. - exp(-vDepth * .55)) * .5, alpha = clamp((F + (1. - F) * veil) * (1. - white) + white, 0., 1.) * mix(edge, 1., white);
  vec3 col = ((water + (1. - F) * bodyC) * (1. - white) + white3 * white) * mix(edge, 1., white);
  gl_FragColor = vec4(min(col, vec3(3e4)), alpha);
}`,ie=class{group=new t;blocks=[];pools=[];spray;constructor(){this.group.name=`creek`}async load(e,t){let[n,r,i]=await Promise.all([e.assets.json(`water/creek.json`),e.assets.bin(`water/creek.bin`),e.assets.image(`water/foam.png`,{repeat:!0})]);await D.ready;let a=e.shade(new s({name:`water-creek`,vertexShader:ne,fragmentShader:re,transparent:!0,depthWrite:!0,side:2,toneMapped:!1,blending:5,blendSrc:201,blendDst:205,uniforms:{...t,uFoam:{value:i}}}));this.pools=n.pools.map(e=>({level:e.level,area:e.area,box:new y(new g(e.box[0],e.level-.2,-e.box[3]),new g(e.box[2],e.level+.2,-e.box[1]))})),this.spray=new te(e,new Float32Array(r.slice(n.spray.at,n.spray.at+n.spray.count*24)),t,i),this.group.add(this.spray.group);let c=new Uint8Array(r),l=new Map;for(let e of n.tiles){let[t,n,r]=e.name.split(`_`),i=`${t}_${Math.floor(n/4)}_${Math.floor(r/4)}`;(l.get(i)??l.set(i,[]).get(i)).push(e)}let u=E();for(let[e,t]of l){await u();let n=[0,1].map(e=>I(c,t,e)),r=new y;for(let e of t)r.union(new y(new g(e.box[0],e.box[1],e.box[2]),new g(e.box[3],e.box[4],e.box[5])));for(let e of n)e.boundingBox=r,e.boundingSphere=r.getBoundingSphere(new d);let i=new o(n[1],a);i.name=`creek `+e,i.renderOrder=60,this.group.add(i),this.blocks.push({mesh:i,geo:n,box:r})}}update(e){this.spray?.update(e);for(let t of this.blocks){let n=t.geo[t.box.distanceToPoint(e.camera.position)<260?0:1];t.mesh.geometry!==n&&(t.mesh.geometry=n)}}};function I(e,t,n){let r=t.reduce((e,t)=>e+t.lod[n][0],0),i=t.reduce((e,t)=>e+t.lod[n][1],0),a=new Float32Array(r*3),o=new Float32Array(r),s=new Uint8Array(r*4),c=r<65536?new Uint16Array(i):new Uint32Array(i),l=0,u=0,d=new Int8Array(s.buffer);for(let r of t){let[t,i,s,f,p]=r.lod[n],m=new Uint8Array(t*16),h=t<65536,g=new Uint8Array(i*(h?2:4));D.decodeVertexBuffer(m,t,16,e.subarray(p,p+s));let _=p+s+(4-s%4)%4;D.decodeIndexBuffer(g,i,h?2:4,e.subarray(_,_+f));let v=new Uint16Array(m.buffer),y=new Int8Array(m.buffer),b=h?new Uint16Array(g.buffer):new Uint32Array(g.buffer),[x,S,C,w]=r.at;for(let e=0;e<t;e++){let t=l+e;a[t*3]=x+v[e*8]*w,a[t*3+1]=S+v[e*8+1]*w,a[t*3+2]=C+v[e*8+2]*w,o[t]=v[e*8+3]/1e3,d[t*4]=y[e*16+8],d[t*4+1]=y[e*16+9],d[t*4+2]=m[e*16+10]>>1,d[t*4+3]=m[e*16+11]>>1}for(let e=0;e<i;e++)c[u+e]=b[e]+l;l+=t,u+=i}let f=new b;return f.setAttribute(`position`,new v(a,3)),f.setAttribute(`depth`,new v(o,1)),f.setAttribute(`flow`,new v(d,4,!0)),f.setIndex(new v(c,1)),f}var L=null,R,z,B,V,H=[],U=null,W=0,G=[],ae=0,K=0;function q(e,t){let n=e.renderer.getContext(),r=n.ANY_SAMPLES_PASSED_CONSERVATIVE,i=t.map(t=>{let i={q:n.createQuery(),state:0,at:-99};return t.onBeforeRender=(t,a,o)=>{o===e.camera&&i.state===0&&(n.beginQuery(r,i.q),i.state=1)},t.onAfterRender=()=>{i.state===1&&(n.endQuery(r),i.state=2)},i});return()=>{let e=-99;for(let t of i)t.state===2&&n.getQueryParameter(t.q,n.QUERY_RESULT_AVAILABLE)&&(n.getQueryParameter(t.q,n.QUERY_RESULT)&&(t.at=K),t.state=0),e=Math.max(e,t.at);return K-e<8}}var J={},Y=[new h(.05,.07,.03),new h(.03,.052,.02),new h(.1,.068,.028),new h(.24,.24,.25)],X=new c,oe=new S;function se(e,t){let n=new b,r=t.reduce((e,t)=>e+t.count,0),i=new Uint32Array(r),a=0;for(let n of t)i.set(e.idx.subarray(n.start,n.start+n.count),a),a+=n.count;n.setAttribute(`position`,e.pos),n.setAttribute(`shore`,e.shore),n.setIndex(new v(i,1));let o=new y;for(let e of t)o.expandByPoint(new g(e.box[0],e.level-5,-e.box[1])),o.expandByPoint(new g(e.box[2],e.level+1,-e.box[3]));return n.boundingBox=o,n.boundingSphere=o.getBoundingSphere(new d),n}var Z=3,Q=-1,$=new WeakSet,ce={name:`water`,async load(n,r){V=new t,V.name=`water`;let[a,s,c]=await Promise.all([n.assets.json(`water/bodies.json`),n.assets.bin(`water/bodies.bin`),n.assets.bin(`water/horizon.bin`)]);r(.4),R=new T(n.renderer),z=new P(n);let l=n.globals.uWind.value,u=Math.hypot(l.x,l.z)||1;B={uWaveA:{value:R.a},uWaveB:{value:R.b},uNoise:{value:w(Math.min(16,n.renderer.capabilities.getMaxAnisotropy()))},uWindAx:{value:new _(l.x/u,l.z/u)},uWindS:{value:u},uEnv:{value:null},uEnvK:{value:new _(0,0)},uIce:{value:0},uMir:{value:z.rt.texture},uMirM:{value:z.matrix},uMirOn:{value:new _(0,0)},uMirPx:{value:new _}};let d=a.horizon,m=new e(new Uint8Array(c),d.w,d.h,4);m.format=i,m.minFilter=m.magFilter=p,m.needsUpdate=!0,m.name=`water-horizon`,Object.assign(J,{uHor:{value:m},uHorK:{value:new f(d.x0,d.y0,1/(d.w*d.step),1/(d.h*d.step))},uHill:{value:new h},uDeep:{value:new h(.0035,.0145,.0155)},uShelf:{value:new h(.013,.034,.024)},uCalm:{value:new f(.115,.075,.16,90)}});let b=new Float32Array(s,0,a.vertices*4),x=new Float32Array(a.vertices*3),S=new Float32Array(a.vertices);for(let e=0;e<a.vertices;e++)x[e*3]=b[e*4],x[e*3+1]=b[e*4+1],x[e*3+2]=b[e*4+2],S[e]=b[e*4+3];let C={pos:new v(x,3),shore:new v(S,1),idx:new Uint32Array(s,a.vertices*16,a.indices)},E=(e,t)=>{let r=a.bodies.filter(t=>t.kind===e);if(!r.length)return null;let i=new o(se(C,r),N(n,e,B,t));return i.name=`water-`+e,i.renderOrder=50,V.add(i),Object.assign(r,{mesh:i})};E(`lake`,J);let D={uDeep:{value:new h(.0065,.0105,.0055)},uShelf:{value:new h(.02,.021,.0095)}},O=E(`beebe`,{...D,uCalm:{value:new f(.06,.012,.13,6)}});E(`pond`,{...D,uCalm:{value:new f(.06,.012,.2,8)}}),H=[],O&&H.push({y:O[0].level,area:O[0].area,box:new y(new g(O[0].box[0],O[0].level-.2,-O[0].box[3]),new g(O[0].box[2],O[0].level+.2,-O[0].box[1])),seen:q(n,[O.mesh])}),n.scene.add(V),r(.7);try{let e=new ie;await e.load(n,B),V.add(e.group),L=e;let t=e.blocks.map(e=>({box:e.box,seen:q(n,[e.mesh])}));H.push(...e.pools.map(e=>{let n=t.filter(t=>t.box.intersectsBox(e.box));return{y:e.level,area:e.area,box:e.box,seen:()=>n.map(e=>e.seen()).includes(!0)}}))}catch(e){console.warn(`water: no creek yet,`,e)}r(1)},still:new URLSearchParams(location.search).has(`shot`),update(e,t){let n=e.globals,r=e.scene,i=r.environment,a=n.uSeason.value;(Z>0||this.still)&&(R.update(n.uTime.value),Z--),L?.update(e),Q!==V.children.length&&(Q=V.children.length,V.traverse(e=>{let t=e;if(!t.isMesh||$.has(t))return;$.add(t);let n=t.onBeforeRender;t.onBeforeRender=function(...e){Z=3,n.apply(this,e)}})),B.uWindS.value=Math.hypot(n.uWind.value.x,n.uWind.value.z),i&&(B.uEnv.value=i,B.uEnvK.value.set(r.environmentIntensity,Math.max(0,(i.mipmaps?.length??1)-1))),B.uIce.value=a.w;let o=J.uHill.value;o.setRGB(0,0,0),[a.x,a.y,a.z,a.w].forEach((e,t)=>{o.r+=Y[t].r*e,o.g+=Y[t].g*e,o.b+=Y[t].b*e});let s=e.camera,c=B.uMirOn.value;s.updateMatrixWorld(),X.setFromProjectionMatrix(oe.multiplyMatrices(s.projectionMatrix,s.matrixWorldInverse),x,s.reversedDepth);let l=null,u=0;K++;for(let e of H){let t=s.position.y-e.y;if(e.seen&&!e.seen()||t<.05)continue;let n=Math.max(2,e.box.distanceToPoint(s.position));if(n>1500||!X.intersectsBox(e.box))continue;let r=e.area*Math.min(1,(t+1)/n)/(n*n)*(e===U?1.5:1);r>u&&(u=r,l=e)}(u<2e-4||a.w>.98||e.quality===`low`)&&(l=null);let d=this.still?1:Math.min(1,t*4);l!==U&&W>0&&U?W=Math.max(0,W-d):(U=l,W=U?Math.min(1,W+d):0),U?(ae++%60==0&&(G=[V,...[`grass`,`life`,`people`].map(e=>r.getObjectByName(e)).filter(e=>!!e)]),z.render(U.y,G),B.uMirPx.value.set(z.rt.width,z.rt.height*.5*s.projectionMatrix.elements[5]),c.set(W,U.y)):c.set(0,0)}};export{ce as default};