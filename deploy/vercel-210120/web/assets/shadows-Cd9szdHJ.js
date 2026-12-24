import{At as e,B as t,Ft as n,Hn as r,I as i,N as a,Q as o,Sr as s,St as c,Un as l,W as u,Y as d,Yn as f,_r as p,br as m,g as h,gr as g,hr as _,kn as v,l as y,u as b,xt as x}from"./three.core-H9HhZSc1.js";var S=6,C=`
#ifndef FA_SHADOW_GLSL
#define FA_SHADOW_GLSL
precision highp sampler2DArray; precision highp sampler2DArrayShadow;
uniform sampler2DArrayShadow faShMap; uniform sampler2DArray faShBlk;
uniform vec4 faShX[${S}], faShY[${S}], faShZ[${S}]; // world to map x, map y (0..1) and metres away from the light
uniform vec4 faShP[${S}];  // metres per texel, depth scale, depth offset, usable half width of the map
uniform vec4 faShC;          // levels in use, map size, block map size, taps
uniform vec4 faShS;          // width of the light as seen from here (tangent), number of the picture 0..63, block size in texels, -
uniform vec3 faKeyDir, faKeyE; // the light that casts shadows now: sun by day, moon by night
float faIGN(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
vec3 faShUv(int i, vec3 P) { vec4 p = vec4(P, 1.); return vec3(dot(faShX[i], p), dot(faShY[i], p), dot(faShZ[i], p)); }
// Below 0 inside the level, above 0 outside it, sideways or past its far end.
float faShIn(int i, vec3 q) { vec2 e = abs(q.xy - .5); return q.z * abs(faShP[i].y) > 1. ? 1. : max(e.x, e.y) - faShP[i].w; }
float faShRef(int i, float z) { return z * faShP[i].y + faShP[i].z; }

// Smooth 4 x 4 texel filter from four lookups (cubic B-spline): hides the staircase of the depth map without any noise. slope: see below, per map unit.
float faShCubic(int i, vec3 q, vec2 slope) {
  float S = faShC.y; vec2 p = q.xy * S - .5, f = fract(p), g = 1. - f; p -= f;
  vec2 w0 = g * g * g / 6., w1 = (4. - 6. * f * f + 3. * f * f * f) / 6., w3 = f * f * f / 6., w2 = 1. - w0 - w1 - w3, a = w0 + w1, b = w2 + w3;
  vec2 lo = (p - .5 + w1 / a) / S, hi = (p + 1.5 + w3 / b) / S; vec4 x = vec4(lo.x, hi.x, lo.x, hi.x), y = vec4(lo.y, lo.y, hi.y, hi.y);
  vec4 z = (q.z + (x - q.x) * slope.x + (y - q.y) * slope.y) * faShP[i].y + faShP[i].z; float l = float(i);
  return a.y * (a.x * texture(faShMap, vec4(x.x, y.x, l, z.x)) + b.x * texture(faShMap, vec4(x.y, y.y, l, z.y))) + b.y * (a.x * texture(faShMap, vec4(x.z, y.z, l, z.z)) + b.x * texture(faShMap, vec4(x.w, y.w, l, z.w)));
}
// The point to test from. Lifted off the surface by about a texel: that hides the grain of the depth map, and unlike a shift towards the light
// it does not let light in where two surfaces meet.
vec3 faShLift(int i, vec3 P, vec3 N, float NL) { return P + N * faShP[i].x * (.12 + 1.05 * sqrt(max(1. - NL * NL, 0.))); }

float faShFrom(int a, int n, vec3 P, vec3 N, float NL) {
  // The surface as a plane in map space: how much further from the light it is per metre to the right and up.
  vec3 R = normalize(faShX[a].xyz), U = normalize(faShY[a].xyz), q;
  vec2 slope = vec2(dot(N, R), dot(N, U)) / max(NL, .1); float steep = length(slope); slope *= min(1., 6. / max(steep, 1e-3)); steep = min(steep, 6.);
  vec2 acc = vec2(0.); float full[3]; full[0] = 1.; full[1] = 1.; full[2] = 1.;
  float reach = 0., any = 0.;
  for (int k = 0; k < 3; k++) {
    int i = a + k; if (i >= n) break;
    float t = faShP[i].x, bm = t * faShS.z, own = t * (.3 + 1.4 * steep);
    q = faShUv(i, faShLift(i, P, N, NL));
    vec2 p = q.xy * faShC.z, c = floor(p), f = p - c - .5; ivec2 ic = ivec2(c), top = ivec2(int(faShC.z) - 1);
    vec3 wx = vec3(.5 * (.5 - f.x) * (.5 - f.x), .75 - f.x * f.x, .5 * (.5 + f.x) * (.5 + f.x)), wy = vec3(.5 * (.5 - f.y) * (.5 - f.y), .75 - f.y * f.y, .5 * (.5 + f.y) * (.5 + f.y));
    float covered = 1.;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
      vec2 b = texelFetch(faShBlk, ivec3(clamp(ic + ivec2(x, y), ivec2(0), top), i), 0).rg;
      vec2 o = (vec2(x, y) - f) * bm; float zr = q.z + dot(o, slope), d = zr - b.x, r = length(o);
      // A blocker counts if the light, seen from here, is wide enough to reach round to it.
      float cone = .5 * faShS.x * d + 1.2 * t, h = 1. - smoothstep(cone, cone + bm, r);
      if (k > 0) h *= smoothstep(.35 * reach, .7 * reach, d); else any = max(any, step(.05 * t, d) * step(r, 2.2 * bm));
      h *= smoothstep(own * .5, own * 1.3, d) * wx[x + 1] * wy[y + 1]; if (b.x < .01 / abs(faShP[i].y)) h *= .02; acc += vec2(h * d, h);
      covered = min(covered, step(own * 1.3, zr - b.y));
    }
    full[k] = covered; reach = 10. * t / faShS.x;
  }
  #ifndef XT1
  if (acc.y < 1e-6 && any < .5) return 1.;
  #endif
  // No threshold worth mentioning: where the weights ran out below one, the softness fell to nothing in a single step and drew a thin bright line round every patch of light.
  float w = acc.y < 1e-6 ? 0. : faShS.x * acc.x / acc.y; int l = 0;
  for (int k = 0; k < 2; k++) { int j = a + l + 1; if (j < n && w > 10. * faShP[a + l].x) { if (faShIn(j, faShUv(j, P)) < 0.) l++; } }
  #ifdef FA_SHOW
    faDbgL = l; faDbgW = w;
  #endif
  #ifndef XT2
  if (full[l] > .5) return 0.;
  #endif
  int i = a + l; float t = faShP[i].x, rad = .5 * w, m = t * faShC.y; q = faShUv(i, faShLift(i, P, N, NL)); q.z -= .25 * t; slope *= m;
  #ifdef XT3
  return faShCubic(i, q, slope);
  #endif
  // A tree high above softens the light and so asks for a coarser map; that one is some pictures old and does not know the visitor. What stands close above the ground therefore always counts
  // from the finest map: covered as seen from here, but not from a little further up. (Before, his shadow had bright holes next to the shadows of trees.)
  float near = 1.;
  if (l > 0 && a == 0) { float t0 = faShP[0].x; vec3 q0 = faShUv(0, faShLift(0, P, N, NL)), up0 = q0; q0.z -= .25 * t0; up0.z -= min(10. * t0 / faShS.x, 2.2 / max(faKeyDir.y, .15)) /* what reaches up to 2.2 m above this point: a person, not the leaves of a tree */; vec2 s0 = slope / m * (t0 * faShC.y); near = 1. - clamp(faShCubic(0, up0, s0) - faShCubic(0, q0, s0), 0., 1.); }
  if (rad < 1.25 * t) return min(faShCubic(i, q, slope), near);
  int taps = int(faShC.w);
  float s = 0.; vec2 v = vec2(.7986, .6018);
  // A few lookups on a wide disc copy every gap between leaves as often as there are lookups: a grid of dots under each tree. Turned a little for every pixel and picture, the gathering of pictures fills the disc. By chance, not by a pattern: with interleaved noise a fine weave showed while walking.
  // Only in fragment shaders (core/shade.ts defines FA_PIXEL); spray and creek use this file in the vertex stage.
  #ifdef FA_PIXEL
  { uvec2 h = uvec2(ivec2(FA_PIXEL)) * uvec2(1597334677u, 3812015801u); uint n = (h.x ^ h.y) * 1597334677u; float c = fract(float(n >> 8) / 16777216. + .618034 * faShS.y), g = 6.2832 * c; v = vec2(cos(g), sin(g));
    // Half as many further away, where the edges are small. From 11 to 17 m by chance, pixel by pixel, so that no line shows.
    if (fract(c * 7.31) < smoothstep(11., 17., distance(P, cameraPosition))) taps = max(8, taps / 2); }
  #endif
  mat2 G = mat2(-.7373688, .6754903, -.6754903, -.7373688);
  for (int j = 0; j < taps; j++) { vec2 o = v * rad / m * sqrt((float(j) + .5) / float(taps)); v = G * v; s += texture(faShMap, vec4(q.xy + o, float(i), faShRef(i, q.z + dot(o, slope)))); }
  return min(s / float(taps), near);
}

/** 0 in shadow .. 1 in full light. P world position, N the normal of the surface itself (not of a normal map). */
float faSunShadow(vec3 P, vec3 N) {
  int n = int(faShC.x), a = n; float e = 1.;
  for (int i = 0; i < n; i++) { e = faShIn(i, faShUv(i, P)); if (e < 0.) { a = i; break; } }
  #ifdef FA_SHOW
    faDbgA = a; faDbgL = 0; faDbgW = 0.;
  #endif
  if (a == n) return 1.;
  float NL = dot(N, faKeyDir); if (NL <= 0.) return 0.;
  float s = faShFrom(a, n, P, N, NL), fade = smoothstep(-.03, 0., e);
  // The outer rim of a level melts into the next one.
  if (fade > 0.) s = mix(s, a + 1 < n ? faShFrom(a + 1, n, P, N, NL) : 1., fade);
  return s;
}

/** For leaves and grass, which have no surface to speak of: four lookups, tested from a little nearer to the light. */
float faSunShadowLeaf(vec3 P) {
  int n = int(faShC.x);
  for (int i = 0; i < n; i++) {
    vec3 q = faShUv(i, P); float e = faShIn(i, q); if (e >= 0.) continue;
    q.z -= 1.2 * faShP[i].x + .015; float s = faShCubic(i, q, vec2(0.)), fade = smoothstep(-.03, 0., e);
    if (fade > 0. && i + 1 < n) { q = faShUv(i + 1, P); q.z -= 1.2 * faShP[i + 1].x + .015; s = mix(s, faShCubic(i + 1, q, vec2(0.)), fade); }
    return s;
  }
  return 1.;
}

/** One lookup: for vertex shaders, particles, far things. */
float faSunShadowFast(vec3 P) {
  int n = int(faShC.x);
  for (int i = 0; i < n; i++) { vec3 q = faShUv(i, P); if (faShIn(i, q) < 0.) return texture(faShMap, vec4(q.xy, float(i), faShRef(i, q.z - 2. * faShP[i].x - .03))); }
  return 1.;
}
#endif
`,w=20,T=new g(0,1,0),E=new _(1,1),D=new p(0,0,1,1),O=e=>e.r*.2126+e.g*.7152+e.b*.0722,k={intersectsObject:()=>!0,intersectsSphere:()=>!0,intersectsSprite:()=>!1,intersectsBox:()=>!0,containsPoint:()=>!0},A=[],j=e=>{e.index=null,e.attributes={},e.dispose()},M=class{r;g;settings={levels:6,size:4096,taps:16};uniforms;key=`sun`;campus={centre:new g(250,235,0),r:2450};pace=1;stats={drawn:[],casters:0,objects:0};levels=[];depth=null;depthTex=new i(null);blk;reduce;quad;quadScene=new r;quadCam=new n(-1,1,1,-1,0,1);dummy=new r;tiny=new s(1,1,{depthBuffer:!1});queue=[];lists=[];packs=new WeakMap;proxies=new WeakMap;sphere=new f;v=new g;identity=new x;reversed;clampExt;frame=0;keys=[];near=-99;force=!0;gl;keyDir=new g(0,1,0);constructor(e,t){this.r=e,this.g=t,this.gl=e.getContext(),this.reversed=e.capabilities.reversedDepthBuffer===!0,this.clampExt=this.gl.getExtension(`EXT_depth_clamp`);let n=()=>Array.from({length:S},()=>new p);this.uniforms={faShMap:{value:this.depthTex},faShBlk:{value:null},faShX:{value:n()},faShY:{value:n()},faShZ:{value:n()},faShP:{value:n()},faShC:{value:new p(0,2048,512,16)},faShS:{value:new p(.0093,0,4,1)},faKeyDir:{value:new g(0,1,0)},faKeyE:{value:new h(0,0,0)}},this.reduce=new l({name:`shadow-blockers`,glslVersion:u,depthTest:!1,depthWrite:!1,uniforms:{tDepth:{value:this.depthTex},uLayer:{value:0},uK:{value:4},uZ:{value:new _}},vertexShader:`void main(){ gl_Position = vec4(position.xy, 0., 1.); }`,fragmentShader:`precision highp sampler2DArray; uniform sampler2DArray tDepth; uniform int uLayer, uK; uniform vec2 uZ; out vec4 o;
        void main(){ ivec2 b = ivec2(gl_FragCoord.xy) * uK; float lo = 1e9, hi = -1e9;
          for (int y = 0; y < uK; y++) for (int x = 0; x < uK; x++) { float d = texelFetch(tDepth, ivec3(b + ivec2(x, y), uLayer), 0).r * uZ.x + uZ.y; lo = min(lo, d); hi = max(hi, d); }
          o = vec4(lo, hi, 0., 1.); }`});let r=new b;r.setAttribute(`position`,new y(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3)),this.quad=new c(r,this.reduce),this.quad.frustumCulled=!1,this.quadScene.add(this.quad);let i=e.shadowMap,a=i.render;i.enabled=!0,i.autoUpdate=!0,i.render=(e,t,n)=>{t===this.dummy&&this.queue.forEach((e,t)=>a.call(i,[e.light],{visible:!0,layers:{test:()=>!1},children:this.lists[t]},n))}}due=!0;made(){this.due&&(this.due=!1,this.build())}configure(e){let t=this.settings,n={...t,...e};this.uniforms.faShC.value.w=n.taps,this.settings=n,(n.levels!==t.levels||n.size!==t.size)&&(this.due=!0)}get sample(){return this.made(),this.levels[0].target}invalidate(){this.force=!0}build(){let r=this.gl,i=this.r.state,{size:a,levels:o}=this.settings;for(let e of this.levels)e.fb&&r.deleteFramebuffer(e.fb),e.target.dispose();this.depth&&r.deleteTexture(this.depth),this.blk?.dispose();let c=this.depth=r.createTexture();i.activeTexture(r.TEXTURE0),i.bindTexture(r.TEXTURE_2D_ARRAY,c),r.texStorage3D(r.TEXTURE_2D_ARRAY,1,this.clampExt?r.DEPTH_COMPONENT16:r.DEPTH_COMPONENT32F,a,a,o),r.texParameteri(r.TEXTURE_2D_ARRAY,r.TEXTURE_WRAP_S,r.CLAMP_TO_EDGE),r.texParameteri(r.TEXTURE_2D_ARRAY,r.TEXTURE_WRAP_T,r.CLAMP_TO_EDGE),r.texParameteri(r.TEXTURE_2D_ARRAY,r.TEXTURE_COMPARE_FUNC,this.reversed?r.GEQUAL:r.LEQUAL),this.compare(!0),this.depthTex.sourceTexture=c,this.depthTex.name=`sun-shadows`;let l=Math.max(4,a/512),u=a/l;this.blk=new m(u,u,o,{format:v,type:t,minFilter:e,magFilter:e,depthBuffer:!1,generateMipmaps:!1}),this.uniforms.faShBlk.value=this.blk.texture,this.uniforms.faShC.value.set(o,a,u,this.settings.taps),this.uniforms.faShS.value.z=l,this.reduce.uniforms.uK.value=l,this.levels=Array.from({length:o},(e,t)=>{let o=new s(a,a),l=r.createFramebuffer();i.bindFramebuffer(r.FRAMEBUFFER,l),r.framebufferTextureLayer(r.FRAMEBUFFER,r.DEPTH_ATTACHMENT,c,0,t),r.drawBuffers([r.NONE]),r.readBuffer(r.NONE);let u=r.checkFramebufferStatus(r.FRAMEBUFFER);u!==r.FRAMEBUFFER_COMPLETE&&console.error(`[shadows] framebuffer`,u.toString(16)),i.bindFramebuffer(r.FRAMEBUFFER,null),this.r.setRenderTargetFramebuffer(o,l);let d=new n;d.layers.enable(29),d.matrixAutoUpdate=!1,d.matrixWorldAutoUpdate=!1,d._reversedDepth=this.reversed;let f={i:t,r:0,texel:1,anchor:new g,dir:new g,right:new g,up:new g,toward:0,range:1,drawn:-1,age:1e9,content:-1,camera:d,target:o,fb:l,light:null};return f.light={name:`level`+t,isPointLight:!1,shadow:{autoUpdate:!0,needsUpdate:!0,mapSize:new _(a,a),map:o,camera:d,getFrameExtents:()=>E,getViewportCount:()=>1,getViewport:()=>D,getCamera:()=>d,getFrustum:()=>k,updateMatrices(){}}},f}),this.r.setRenderTarget(null),this.force=!0,this.near=-99}compare(e){let t=this.gl,n=t.TEXTURE_2D_ARRAY,r=this.r.state;r.activeTexture(t.TEXTURE0),r.bindTexture(n,this.depth),t.texParameteri(n,t.TEXTURE_COMPARE_MODE,e?t.COMPARE_REF_TO_TEXTURE:t.NONE),t.texParameteri(n,t.TEXTURE_MIN_FILTER,e?t.LINEAR:t.NEAREST),t.texParameteri(n,t.TEXTURE_MAG_FILTER,e?t.LINEAR:t.NEAREST)}pickKey(){let e=this.g,t=O(e.uSunE.value),n=e.uMoonE?O(e.uMoonE.value):0,r=this.key;this.key=e.uSunDir.value.y>-.02&&t>n*(r===`sun`?.5:2)?`sun`:n>0?`moon`:`sun`,this.key!==r&&(this.force=!0);let i=this.key===`sun`?e.uSunDir.value:e.uMoonDir.value;return this.uniforms.faKeyDir.value.copy(i),this.uniforms.faKeyE.value.copy(this.key===`sun`?e.uSunE.value:e.uMoonE.value),this.keyDir.copy(i),this.keyDir.y<.02&&(this.keyDir.y=.02,this.keyDir.normalize()),this.keyDir}update(e,t,n,r){let i=this.pickKey(),a=this.levels.length;if(++this.frame,this.uniforms.faShS.value.y=this.frame%64,this.made(),this.stats.drawn=[],O(this.uniforms.faKeyE.value)<=0&&!this.force)return;let o=Math.max(0,Math.log2(Math.max(n,1)/8)*2);Math.abs(o-this.near)>.75&&(this.near=Math.round(o));let s=Math.min(8*2**(this.near/2),this.campus.r*.4),c=(this.campus.r/s)**(1/(a-1)),l=t.getWorldDirection(new g),u=new g,d=new g,f=[],p=[];for(let e of this.levels){e.age+=r;let n=e.i===a-1,o=n?this.campus.r:s*c**+e.i;n?u.copy(this.campus.centre):u.copy(t.position).addScaledVector(l,o*.35);let m=e.r!==o||e.drawn<0,h=o<w&&(this.pace<=1||e.i===0);if(this.force||h||m){this.place(e,i,o,u,m||n),p.push(e);continue}let g=Math.acos(Math.min(1,e.dir.dot(i))),_=3e-4*Math.min(4,1+e.i*.5),v=n?0:Math.max(Math.abs(d.copy(u).sub(e.anchor).dot(e.right)),Math.abs(d.dot(e.up)))/o,y=[.03,.03,.064,.5,4,15][Math.min(5,e.i+(6-a))]*(e.i===1?Math.max(1,this.pace)*1.5:e.i?this.pace:1),b=Math.max(g/_,v/.12,e.content===(this.keys[e.i]??0)?0:Math.min(2,e.age/.4),e.age/Math.max(y,.03)*.99);b>=.98&&f.push({l:e,p:b})}f.sort((e,t)=>t.p-e.p);for(let{l:e}of f.slice(0,2)){let n=e.i===a-1;n?u.copy(this.campus.centre):u.copy(t.position).addScaledVector(l,e.r*.35),this.place(e,i,e.r,u,n),p.push(e)}p.length&&this.draw(e,p),this.force=!1}place(e,t,n,r,i){let a=this.settings.size;if(e.r=n,e.texel=2*n/a,e.dir.copy(t),e.right.crossVectors(T,t).normalize(),e.up.crossVectors(t,e.right),i)e.anchor.copy(r);else{let n=r.clone().sub(e.anchor),i=e.texel;e.anchor.addScaledVector(e.right,Math.round(n.dot(e.right)/i)*i).addScaledVector(e.up,Math.round(n.dot(e.up)/i)*i).addScaledVector(t,n.dot(t))}let o=Math.min(3200,110/Math.max(t.y,.03));e.toward=n*1.1+(this.clampExt?Math.min(o,60*n/8):o),e.range=e.toward+n*1.25;let s=e.camera,c=e.anchor.clone().addScaledVector(t,e.toward);s.left=s.bottom=-n,s.right=s.top=n,s.near=0,s.far=e.range,s.updateProjectionMatrix(),s.matrixWorld.makeBasis(e.right,e.up,t).setPosition(c),s.matrixWorldInverse.copy(s.matrixWorld).invert();let l=this.uniforms,u=1/(2*n);l.faShX.value[e.i].set(e.right.x*u,e.right.y*u,e.right.z*u,.5-e.anchor.dot(e.right)*u),l.faShY.value[e.i].set(e.up.x*u,e.up.y*u,e.up.z*u,.5-e.anchor.dot(e.up)*u),l.faShZ.value[e.i].set(-t.x,-t.y,-t.z,c.dot(t)),l.faShP.value[e.i].set(e.texel,this.reversed?-1/e.range:1/e.range,+!!this.reversed,.5-7/a)}touches(e,t,n){let r=this.v.copy(t).sub(e.anchor),i=e.r+n;if(Math.abs(r.dot(e.right))>i||Math.abs(r.dot(e.up))>i)return!1;let a=r.dot(e.dir);return a<e.toward+400+n&&a>e.toward-e.range-n}draw(e,t){let n=this.r,r=this.gl,i=[],a=[],o=e=>{if(!e.visible)return;e.castShadow&&(e.isMesh||e.isLine||e.isPoints)&&i.push(e);let t=e.children;for(let e=0;e<t.length;e++)o(t[e])};o(e);for(let e of this.levels){let t=0;for(let n of i){let r=n.userData?.shadow;r&&(r.min!==void 0&&e.texel<r.min||r.max!==void 0&&e.texel>=r.max)||(t=t*31+n.id+(n.isInstancedMesh&&e.texel>.03?0:(n.count??0)*7)|0)}this.keys[e.i]=t}this.lists=t.map(()=>[]),this.queue=t;for(let e of i){let n=e.userData?.shadow,r=e.geometry;if(e.isInstancedMesh&&e.instanceMatrix&&(e.count<3e3||e.frustumCulled===!1)){this.instances(e,t);continue}let i=-1;if(e.frustumCulled!==!1){let t=this.sphere;e.boundingSphere===null&&e.computeBoundingSphere(),e.boundingSphere?t.copy(e.boundingSphere):(r.boundingSphere||r.computeBoundingSphere(),t.copy(r.boundingSphere)),t.applyMatrix4(e.matrixWorld),i=t.radius>=0?t.radius:-1}t.forEach((t,r)=>{n?.own&&t.r>w||n&&(n.min!==void 0&&t.texel<n.min||n.max!==void 0&&t.texel>=n.max)||i>=0&&(i*2<t.texel||!this.touches(t,this.sphere.center,i))||this.lists[r].push(e)}),e.children.length&&(a.push([e,e.children]),e.children=A)}let s=n.getRenderTarget(),c=n.autoClear;this.clampExt&&r.enable(this.clampExt.DEPTH_CLAMP_EXT),n.setRenderTarget(this.tiny),n.render(this.dummy,this.quadCam),this.clampExt&&r.disable(this.clampExt.DEPTH_CLAMP_EXT);for(let[e,t]of a)e.children=t;this.stats.casters=i.length,this.stats.objects=this.lists.reduce((e,t)=>e+t.length,0),this.lists=[],this.queue=[],this.compare(!1),n.autoClear=!1;for(let e of t){let t=this.reduce.uniforms;t.uLayer.value=e.i,t.uZ.value.set(this.reversed?-e.range:e.range,this.reversed?e.range:0),n.setRenderTarget(this.blk,e.i),n.render(this.quadScene,this.quadCam),e.drawn=this.frame,e.age=0,e.content=this.keys[e.i],this.stats.drawn.push(e.i)}this.compare(!0),n.autoClear=c,n.setRenderTarget(s)}instances(e,t){let n=e.geometry,r=e.userData?.shadow,i=e,s=e.customDepthMaterial??e.material,c=t[0].camera;i.onBeforeShadow(this.r,e,this.quadCam,c,n,s,null);let l=e.count;if(i.onAfterShadow(this.r,e,this.quadCam,c,n,s,null),!l)return;n.boundingSphere||n.computeBoundingSphere();let u=e.instanceMatrix.array,f=e.matrixWorld,p=f.equals(this.identity),m=n.boundingSphere.center,h=n.boundingSphere.radius,g=this.packs.get(e.instanceMatrix);g||this.packs.set(e.instanceMatrix,g=[]);let _=this.proxies.get(e);_||this.proxies.set(e,_=[]),t.forEach((t,i)=>{if(r&&(r.min!==void 0&&t.texel<r.min||r.max!==void 0&&t.texel>=r.max)||h*2.6<t.texel)return;let s=[];for(let e in n.attributes)n.attributes[e].isInstancedBufferAttribute&&s.push([e,n.attributes[e]]);let c=g[t.i];if(!c||c.cap<l){let e=Math.max(8,Math.ceil(l*1.3)),n=t=>{let n=new d(new Float32Array(e*t),t);return n.setUsage(a),n};c=g[t.i]={n:0,frame:-1,cap:e,matrix:n(16),attrs:new Map(s.map(([e,t])=>[e,n(t.itemSize)]))}}if(c.frame!==this.frame){c.frame=this.frame;let e=0,n=c.matrix.array,r=this.sphere.center;for(let i=0;i<l;i++){let a=i*16,o=u[a],l=u[a+1],d=u[a+2],g=u[a+4],_=u[a+5],v=u[a+6];r.set(o*m.x+g*m.y+u[a+8]*m.z+u[a+12],l*m.x+_*m.y+u[a+9]*m.z+u[a+13],d*m.x+v*m.y+u[a+10]*m.z+u[a+14]),p||r.applyMatrix4(f);let y=Math.sqrt(Math.max(o*o+l*l+d*d,g*g+_*_+v*v));if(this.touches(t,r,h*y*1.5+.6)){for(let t=0;t<16;t++)n[e*16+t]=u[a+t];for(let[t,n]of s){let r=c.attrs.get(t);if(!r)continue;let a=n.itemSize,o=r.array,s=n.array;for(let t=0;t<a;t++)o[e*a+t]=s[i*a+t]}e++}}if(c.n=e,e)for(let t of[c.matrix,...c.attrs.values()])t.clearUpdateRanges(),t.addUpdateRange(0,e*t.itemSize),t.needsUpdate=!0}if(!c.n)return;let v=`${n.id}|${n.index?.id??0}`,y=_[t.i];if(!y||y.pack!==c||y.range!==v){y&&j(y.geometry);let r=new b;r.setIndex(n.index);for(let e in n.attributes)r.setAttribute(e,c.attrs.get(e)??n.attributes[e]);r.groups=n.groups,r.boundingSphere=n.boundingSphere;let i=new o(r,e.material,1);i.instanceMatrix=c.matrix,i.matrixWorld=e.matrixWorld,i.matrixAutoUpdate=!1,i.castShadow=!0,i.frustumCulled=!1,i.name=e.name+` level`+t.i,y=_[t.i]={mesh:i,geometry:r,pack:c,range:v}}y.geometry.drawRange=n.drawRange,y.mesh.material=e.material,y.mesh.customDepthMaterial=e.customDepthMaterial,y.mesh.count=c.n,y.mesh.layers=e.layers,this.lists[i].push(y.mesh)})}dispose(){for(let e of this.levels)this.gl.deleteFramebuffer(e.fb),e.target.dispose();this.gl.deleteTexture(this.depth),this.blk.dispose(),this.tiny.dispose()}};export{M as n,C as t};