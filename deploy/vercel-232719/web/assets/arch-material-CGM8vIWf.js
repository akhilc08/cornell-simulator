import{t as e}from"./rolldown-runtime-P3Pd_6ND.js";import{Bn as t,Ct as n,D as r,Dt as i,E as a,K as o,O as s,Ot as c,Pn as l,Qt as u,_r as d,dt as f,ft as p,h as m,hr as h,kn as g,sr as _,v}from"./three.core-H9HhZSc1.js";import{c as y,l as b,o as x,s as S,u as C}from"./near-BQzXT89S.js";import{c as w,i as T,l as E,n as D,o as O,r as k,u as A}from"./uploads-9c041805.js";import{t as j}from"./unpack-YOezxdBN.js";function M(e){let t=e>>>0;return()=>{t=t+0x6d2b79f5|0;let e=Math.imul(t^t>>>15,1|t);return(((e=e+Math.imul(e^e>>>7,61|e)^e)^e>>>14)>>>0)/4294967296}}function N(e,t,n,r,i,a){let o=new Float32Array(e*e),s=M(a),c=1;for(let a=0;a<r&&!(t>e/2&&n>e/2);a++,t*=2,n*=2,c*=i){let r=new Float32Array(t*n);for(let e=0;e<r.length;e++)r[e]=s();let i=new Int32Array(e),a=new Float32Array(e);for(let n=0;n<e;n++){let r=n/e*t,o=Math.floor(r),s=r-o;i[n]=o,a[n]=s*s*(3-2*s)}for(let s=0;s<e;s++){let l=s/e*n,u=Math.floor(l),d=l-u,f=d*d*(3-2*d),p=u%n*t,m=(u+1)%n*t;for(let n=0;n<e;n++){let l=i[n]%t,u=(l+1)%t,d=a[n];o[s*e+n]+=c*((r[p+l]*(1-d)+r[p+u]*d)*(1-f)+(r[m+l]*(1-d)+r[m+u]*d)*f)}}}let l=Float32Array.from(o).sort(),u=l.length-1;for(let e=0;e<o.length;e++){let t=0,n=u,r=o[e];for(;t<n;){let e=t+n>>1;l[e]<r?t=e+1:n=e}o[e]=t/u}return o}var P=null;function F(){if(P)return P;let e=new Uint8Array(262144);return[N(256,4,4,6,.5,11),N(256,24,2,4,.62,12),N(256,9,9,3,.35,13),N(256,48,48,2,.7,14)].forEach((t,n)=>{for(let r=0;r<t.length;r++)e[r*4+n]=Math.round(t[r]*255)}),P=new r(e,256,256,u),P.name=`arch-noise`,P.wrapS=P.wrapT=l,P.minFilter=p,P.magFilter=f,P.generateMipmaps=!0,P.anisotropy=4,P.needsUpdate=!0,P}var I=e=>Math.round(255*(e<=.0031308?e*12.92:1.055*Math.min(e,1)**(1/2.4)-.055));function L(e,t){let[n,r]=e.tile,i=[],a=0,o=0;for(;a<r-1e-4;){let s=e.course??[.1,.15,.2,.2,.3][Math.floor(t()*5)]*(/rockface/.test(e.name)?1.5:1);r-a-s<.08&&(s=r-a);let c=[];if(e.module){let t=e.kind===`metal`||/panel|concrete|block/.test(e.name)?0:o%2*.5;for(let r=t*e.module;r<n-1e-4;r+=e.module)c.push(r)}else if(/clapboard|wood_cladding|board/.test(e.name))c.push(t()*n);else{let e=t()*.3,r=e;for(;e<n+r-.1;)c.push(e%n),e+=s*(1.1+t()*2.2);c.sort((e,t)=>e-t)}i.push([a,Math.min(r,a+s),c]),a+=s,o++}return i}function R(){let e=new Uint8Array(384),n=new Uint8Array(384),r=new Uint8Array(384);for(let t of S){let i=t.id*4;for(let n=0;n<3;n++)e[i+n]=I(t.albedo[n]);e[i+3]=128,n.set([128,128,128,255],i),r.set([255,Math.round(255*Math.min(1,Math.max(.04,t.rough))),128,255],i)}let i=(e,n,r=!1)=>{let i=new a(e,1,1,96);return i.format=u,i.type=_,i.colorSpace=r?t:``,i.name=n,i.wrapS=i.wrapT=l,i.needsUpdate=!0,i};return{color:i(e,`plain colour`,!0),normal:i(n,`plain normal`),orh:i(r,`plain orh`)}}function z(){let e=new Uint8Array(25165824),n=new Uint8Array(25165824),r=new Uint8Array(25165824),i=N(256,6,6,5,.6,21),o=N(256,40,40,2,.8,22),s=new Float32Array(65536),c=new Float32Array(65536),d=new Float32Array(65536);for(let t of S){let a=M(t.id*977+5),l=t.tile[0]/256,u=t.relief>=14,f=t.joints?/^brick/.test(t.name)?.01:/llenroc|rockface|cobble|shale/.test(t.name)?.014:.006:0;if(t.joints)for(let[e,n,r]of L(t,a)){let o=r.map(()=>a()),p=r.map(()=>a());for(let a=Math.round(e/t.tile[1]*256);a<Math.round(n/t.tile[1]*256);a++){let m=(a+.5)/256*t.tile[1],h=Math.min(m-e,n-m);for(let e=0;e<256;e++){let n=(e+.5)*l,m=r.length-1,g=9;for(let e=0;e<r.length;e++){r[e]<=n&&(m=e);let i=Math.abs(n-r[e]);g=Math.min(g,i,t.tile[0]-i)}let _=Math.min(g,h),v=a*256+e,y=Math.min(1,Math.max(0,(_-f/2)/l+.5)),b=Math.min(1,_/(u?.05:.012));d[v]=1-y,c[v]=o[m],s[v]=y*(.45+.35*p[m]*u+(u?.2*b*i[v]:.4*b))}}}else for(let e=0;e<s.length;e++)d[e]=0,c[e]=.5,s[e]=.5+.35*(i[e]-.5)+.15*(o[e]-.5);let p=t.id*256*256*4,m=t.albedo[1]<.3?1.5:.72,h=t.joints?.36:.12,g=0,_=new Float32Array(65536);for(let e=0;e<_.length;e++)_[e]=(1+h*(c[e]-.5)+.1*(i[e]-.5)+.08*(o[e]-.5))*(1-d[e])+m*d[e],g+=_[e];g/=_.length;let v=t.relief/1e3/(2*l);for(let i=0;i<256;i++)for(let a=0;a<256;a++){let l=i*256+a,u=p+l*4,f=_[l]/g,m=(s[i*256+(a+1)%256]-s[i*256+(a+256-1)%256])*v,h=(s[(i+1)%256*256+a]-s[(i+256-1)%256*256+a])*v,y=1/Math.hypot(m,h,1);for(let n=0;n<3;n++)e[u+n]=I(t.albedo[n]*f*(1+(c[l]-.5)*.08*(1-n)));e[u+3]=Math.round(c[l]*255),n[u]=Math.round((-m*y*.5+.5)*255),n[u+1]=Math.round((-h*y*.5+.5)*255),n[u+2]=n[u+3]=255,r[u]=Math.round(255*(1-.45*d[l])),r[u+1]=Math.round(255*Math.min(1,Math.max(.04,t.rough+.08*(o[l]-.5)))),r[u+2]=Math.round(255*s[l]),r[u+3]=255}}let m=(e,n,r=!1)=>{let i=new a(e,256,256,96);return i.format=u,i.type=_,i.colorSpace=r?t:``,i.name=n,i.wrapS=i.wrapT=l,i.minFilter=p,i.magFilter=f,i.generateMipmaps=!0,i.anisotropy=8,i.needsUpdate=!0,i};return{color:m(e,`arch-standin-color`,!0),normal:m(n,`arch-standin-normal`),orh:m(r,`arch-standin-orh`)}}var B=`
#ifndef ARCH_MATERIAL_GLSL
#define ARCH_MATERIAL_GLSL
uniform highp sampler2DArray uMatColor, uMatNormal, uMatOrh;
uniform sampler2D uArchNoise;             // R clouds, G tall streaks, B blotches, A grain; evenly spread 0..1, 256 px, repeats
uniform vec4 uMatA[96];            // tile u, tile v, relief in metres, first layer
uniform float uSharp;                     // the scene is drawn smaller than the picture: read textures as finely as the picture shows them
uniform vec4 uMatB[96];            // roughness, metalness, variants (0 jointless, 1 one tile, 4 edge-matched), module
uniform vec4 uMatSoft[24];     // four materials each: finest mip level that is on the card yet, 0 when all of it is
uniform float uMatWait;                   // 0 once every material is complete
/** The finest level material id may show. It slides to 0 when its file has come in. */
float archSoft(int id) { return uMatWait > 0. ? uMatSoft[id / 4][id % 4] : 0.; }
/** Widens screen derivatives (in tiles) so that nothing finer than that level is read. */
void archWait(int id, inout vec2 dx, inout vec2 dy) { float l = archSoft(id); if (l > 0.) { float k = exp2(l) / 1024. / max(min(length(dx), length(dy)), 1e-7); if (k > 1.) { dx *= min(k, 1e4); dy *= min(k, 1e4); } } }
struct Mat { vec3 color; vec3 normal; float ao, rough, height, metal, share; };

vec3 archRnd(ivec3 k) {                   // three even random numbers for a cell
  uvec3 v = uvec3(k + 32768) * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
  return vec3(v) / 4294967295.;
}
/** Metres on the surface to array coordinates. Rows of tiles are shifted sideways, and tiles with variants are laid like dominoes, so a long wall never repeats. */
vec3 archTile(int id, vec2 m, float lod) {
  vec4 a = uMatA[id], b = uMatB[id]; vec2 q = m / a.xy; float row = floor(q.y), s = archRnd(ivec3(int(row), id, 7)).x;
  if (b.w > 0.) s = floor(s * a.x / b.w) * b.w / a.x;
  q.x += s; float layer = a.w;
  if (b.z > 3.5) {
    int c = int(floor(q.x)), r = int(row), l = int(archRnd(ivec3(c, r, id)).y > .5), e = int(archRnd(ivec3(c + 1, r, id)).y > .5);
    layer += l == 0 ? float(e) : float(3 - e);   // left and right edges 0-0, 0-1, 1-1, 1-0
    float edge = min(.5, .5 * exp2(lod) / float(textureSize(uMatOrh, 0).x)); q.x = float(c) + clamp(q.x - float(c), edge, 1. - edge);   // the neighbour is another layer: never filter round to the far side of this one
  }
  return vec3(q, layer);
}
vec3 archUnpackNormal(vec2 n) { n = n * 2. - 1.; return vec3(n, sqrt(max(1. - dot(n, n), .0025))); }

/** m: metres on the surface, dx and dy: its screen derivatives. */
Mat matSampleGrad(int id, vec2 m, vec2 dx, vec2 dy) {
  vec4 a = uMatA[id], b = uMatB[id]; dx *= uSharp / a.xy; dy *= uSharp / a.xy; archWait(id, dx, dy); Mat o; vec4 c; vec3 n, p;
  if (b.z > .5) {
    vec2 px = max(abs(dx), abs(dy)); vec3 t = archTile(id, m, max(0., log2(max(px.x, px.y) * float(textureSize(uMatOrh, 0).x))));
    c = textureGrad(uMatColor, t, dx, dy); n = textureGrad(uMatNormal, t, dx, dy).xyz; p = textureGrad(uMatOrh, t, dx, dy).xyz;
  } else {                                // no joints: slide between shifted copies, led by a slow noise
    vec2 q = m / a.xy; float k = texture2D(uArchNoise, q * .11).r * 7., i = floor(k), f = smoothstep(.25, .75, k - i);
    vec3 t0 = vec3(q + fract(vec2(.754877, .569840) * i), a.w), t1 = vec3(q + fract(vec2(.754877, .569840) * (i + 1.)), a.w);
    c = mix(textureGrad(uMatColor, t0, dx, dy), textureGrad(uMatColor, t1, dx, dy), f); n = mix(textureGrad(uMatNormal, t0, dx, dy).xyz, textureGrad(uMatNormal, t1, dx, dy).xyz, f); p = mix(textureGrad(uMatOrh, t0, dx, dy).xyz, textureGrad(uMatOrh, t1, dx, dy).xyz, f);
  }
  o.color = c.rgb; o.share = c.a; o.normal = archUnpackNormal(n.xy); o.ao = p.x; o.rough = p.y; o.height = p.z; o.metal = b.y;
  return o;
}
/** The simple way in: fragment stage only. Colour is linear, normal in the frame of (u, v, outwards). */
Mat matSample(int id, vec2 m) { return matSampleGrad(id, m, dFdx(m), dFdy(m)); }
#endif
`,V=new WeakMap;function H(e){let t=V.get(e.renderer);if(t)return t;let n=C(),r=R(),i={source:`stand-in`,tall:!1,ready:Promise.resolve(),uniforms:{uMatColor:{value:r.color},uMatNormal:{value:r.normal},uMatOrh:{value:r.orh},uArchNoise:{value:F()},uSharp:e.globals.uSharp,uMatA:{value:n.A},uMatB:{value:n.B},uMatC:{value:n.C},uMatD:{value:n.D},uMatSoft:{value:Array.from({length:24},()=>new d(0,0,0,0))},uMatWait:{value:0}}};return V.set(e.renderer,i),A(i.uniforms),i.ready=ee(e,i).catch(e=>{if(console.warn(`arch: stand-in textures only,`,e.message),i.uniforms.uMatColor.value!==r.color)return;let t=z();for(let e of[r.color,r.normal,r.orh])e.dispose();i.uniforms.uMatColor.value=t.color,i.uniforms.uMatNormal.value=t.normal,i.uniforms.uMatOrh.value=t.orh}),i}async function ee(e,n){let[r,i]=await Promise.all([e.assets.json(`tex/arrays.json`),e.assets.json(`tex/packs.json`).catch(()=>null)]);if(i&&i.version===r.version)return te(e,n,r,i);let a=n.uniforms,o=Math.max(...Object.values(r.files).map(e=>e.length)),s=e.quality===`low`||e.quality===`medium`;for(let i=0;i<o;i++){let o=[`color`,`normal`,`orh`].map(e=>r.files[e][Math.min(i,r.files[e].length-1)]),[c,u,d]=await Promise.all(o.map(t=>e.assets.ktx2(`${t}${t.includes(`?`)?``:`?v=${r.version}`}`)));if(s){for(let e of[u,d])if(e.mipmaps.length>9){e.mipmaps=e.mipmaps.slice(1);let t=e.image;t.width>>=1,t.height>>=1}}for(let e of[c,u,d])e.wrapS=e.wrapT=l,e.minFilter=p,e.magFilter=f,e.needsUpdate=!0;c.colorSpace=t,u.colorSpace=d.colorSpace=``,c.anisotropy=8,u.anisotropy=4,d.anisotropy=2;{let t=e.assets;t.pending!==void 0&&t.pending++;try{for(let t of[c,u,d])await w(e.renderer,t,2)}finally{t.pending!==void 0&&t.pending--}}let m=[a.uMatColor.value,a.uMatNormal.value,a.uMatOrh.value];a.uMatColor.value=c,a.uMatNormal.value=u,a.uMatOrh.value=d;for(let e of m)e.dispose();for(let e of S){let t=r.materials[e.name];t?(a.uMatA.value[e.id].w=t.layer,a.uMatB.value[e.id].z=e.joints?t.variants<4?1:4:0):console.warn(`arch: no texture for ${e.name}`)}n.source=o[0],n.tall=r.height===`normal`}}var U=14;async function te(e,n,r,i){let a=n.uniforms,o=e.renderer,s=e.assets,c=[`color`,`normal`,`orh`],u=`?v=${r.version}`,d=e.flags.get(`first`)===`0`?null:await Promise.all(c.map(e=>s.ktx2(`first/`+r.files[e][0]+u))).catch(()=>null),m=d??await Promise.all(c.map(e=>s.ktx2(r.files[e][0]+u))),h=m.map((e,t)=>Math.round(Math.log2((t?512:1024)/e.image.width))),g=h[0],_=m.map((e,n)=>{let r=e.image.width<<h[n],i=[];for(let e=r;e>=1;e>>=1)i.push({data:new Uint8Array,width:e,height:e});let a=new v(i,r,r,e.image.depth,e.format,e.type);return a.name=`walls `+c[n],a.wrapS=a.wrapT=l,a.minFilter=p,a.magFilter=f,a.colorSpace=n?``:t,a.anisotropy=[8,4,2][n],a.source.dataReady=!1,a.needsUpdate=!0,o.initTexture(a),a}),y=(e,t,n,r)=>O(o,e,t,n,r);for(let e=0;e<3;e++)await y(_[e],m[e],0,h[e]);for(let e of c)s.forget?.((d?`first/`:``)+r.files[e][0]+u);let b=a.uMatSoft.value,C=e=>S.find(t=>t.name===e)?.id??-1;for(let e of S)r.materials[e.name]&&b[e.id>>2].setComponent(e.id&3,g);a.uMatWait.value=1;let w=[a.uMatColor.value,a.uMatNormal.value,a.uMatOrh.value];a.uMatColor.value=_[0],a.uMatNormal.value=_[1],a.uMatOrh.value=_[2];for(let e of w)e.dispose();for(let e of S){let t=r.materials[e.name];t?(a.uMatA.value[e.id].w=t.layer,a.uMatB.value[e.id].z=e.joints?t.variants<4?1:4:0):console.warn(`arch: no texture for ${e.name}`)}n.source=r.files.color[0],n.tall=!1;let T=new URLSearchParams(location.search).get(`walls`)===`all`,E=i.order.filter(e=>r.materials[e]),D=T?E.slice():E.slice(0,U),k=new Set(D),A=async(e,t=0)=>{let n=performance.now(),r=b[e>>2].getComponent(e&3);for(;;){let i=Math.min(1,(performance.now()-n)/1200),a=1-i*i*(3-2*i);if(t&&M.has(e)||(b[e>>2].setComponent(e&3,t+(r-t)*a),i>=1))return;await new Promise(e=>requestAnimationFrame(e))}},j=0,M=new Set,N=async()=>{for(let e=0;e<3;e++){let t=r.files[c[e]][0]+u,n=await s.ktx2(t);await y(_[e],n,0,e?1:2),s.forget?.(t),n.dispose()}await Promise.all(S.filter(e=>r.materials[e.name]&&!M.has(e.id)&&b[e.id>>2].getComponent(e.id&3)>2).map(e=>A(e.id,2)))},P=async e=>{let t=await s.bin(`tex/w/${e}.bin${u}`),n=new Uint32Array(t.slice(0,12)),i=16,a=await Promise.all(c.map((e,r)=>{let a=t.slice(i,i+n[r]);return i+=n[r],s.parseKtx2(a)})),o=C(e);if(a.some((e,t)=>e.format!==_[t].format))throw Error(e+`: another format than the coarse array`);for(let t=0;t<3;t++)await y(_[t],a[t],r.materials[e].layer,0);o>=0&&(M.add(o),await A(o)),performance.mark(`walls sharp: `+e),++j===U&&(performance.mark(`walls in view`),s.wallsDone?.())},F=[],I=0,L=!1,R=async e=>{await P(e).catch(e=>console.warn(`arch: `+e.message)),B?.done(C(e)),b.every(e=>e.x+e.y+e.z+e.w===0)&&(a.uMatWait.value=0)},z=()=>{for(;L&&I<4&&F.length;)F.sort((e,t)=>e.d-t.d),I++,R(F.shift().n).finally(()=>{!--I&&!F.length&&B?.calm(),z()})},B=T?null:x(e,(e,t)=>{let n=S[e].name;k.has(n)||(E.includes(n)?(F.push({n,d:t}),z()):queueMicrotask(()=>B?.done(e)))}),V=async()=>{for(;;){let e=D.shift();if(!e)return;await R(e)}};await Promise.all([V(),V(),V(),V()]),s.wallsDone?.(),d&&await N().catch(e=>console.warn(`arch: `+e.message)),L=!0,z(),n.source=r.files.color.at(-1)}var ne=[255,0,89,128],re=`
uniform sampler2D uWeather;               // R fine occlusion, G dark, B metal stain < .35 < moss and damp, A sheltered < .5 < washed and worn
uniform vec4 uWeatherP;                   // 1 with a map, age 0..1, tone of metal stain (0 rust, 1 copper), spare
float aCave = 1.;                         // fine occlusion from the map

/** Turns a soft amount into patches with an edge, without changing how much there is of it. A little stays an even tone, much breaks up. n: noise around .5, k: how crisp. */
float archPatch(float d, float n, float k) { return clamp(d + (n - .5) * k * 5.5 * d * d * (1. - d), 0., 1.); }

/** Broken stone faces: soot and lichen settle on what looks up and turn it dark, the undercut stays clean and pale. Some stones take more than others.
    n: normal in the frame of the wall, y up. open: how much weather gets here. lod: mip level the material is read at (far away only the mean is left). */
float archCrust(inout vec3 col, vec3 n, float share, float relief, float lod, float open, float age, vec4 fine, vec4 n2) {
  float rock = smoothstep(.012, .045, relief), far = smoothstep(2.5, 5.5, lod), s = share > 0. ? share : .5, own = fract(s * 13.7), tilt = n.y + (fine.b - .5) * .35;
  col *= 1. + rock * (1. - far) * smoothstep(.1, .5, -n.y) * .16 * open;
  return clamp(mix(smoothstep(.08, .5, tilt), .34, far) * rock * open * (.35 + .75 * age) * (.45 + .75 * own + .7 * step(.86, fract(s * 5.31))) * (.6 + .8 * n2.b), 0., .8);
}
vec3 archFilm(vec3 col) { return vec3(.036, .034, .033) + col * .17; }
/** col, rough: the clean surface. n: its normal in the frame of the wall (y up the wall). hgt, ao, share: from the material. w: metres along the wall and height, uv: metres on the surface.
    up: how far the surface itself faces up (-1..1), north: 1 on the north side. A: tile and relief, D: how this material ages. n1..n3: noises the caller has read already. */
void archWeather(vec4 M, inout vec3 col, inout float rough, vec3 n, float hgt, float ao, float share, vec2 w, vec2 uv, float up, float north, float lod, vec4 A, vec4 D, vec4 n1, vec4 n2, vec4 n3) {
  float age = uWeatherP.y, dark = M.g, green = max(M.b - .36, 0.) / .64, metal = clamp((.34 - M.b) / .34, 0., 1.), wash = max(M.a - .51, 0.) / .49, dry = max(.49 - M.a, 0.) / .49;
  vec4 f = texture2D(uArchNoise, uv * 1.13 + n2.rg * .6), t = texture2D(uArchNoise, vec2(w.x * .37, w.y * .045));     // fine grain, pushed about so that it never repeats; tall streaks
  float grey = dot(col, vec3(.3, .55, .15)), own = fract((share > 0. ? share : .5) * 13.7), pit = clamp(1. - ao, 0., 1.) + .5 * clamp(.5 - hgt, 0., .5);
  vec3 film = archFilm(col);

  // Under shelter stone keeps the warm colour it came with; rain takes it out and leaves it paler and greyer.
  col *= mix(vec3(1.), vec3(1.05, .965, .83), dry * (.7 + .6 * n1.b));
  col = mix(col, (mix(vec3(grey), col, .5) * 1.16 + .012) , wash * (.7 + .3 * n2.r) * (.8 + .4 * own));

  float crust = archCrust(col, n, share, A.z, lod, 1. - .75 * dry, age, f, n2);

  // Run-off, soot and dark film. Joints and hollows first; threads inside a streak.
  float d = dark * mix(1., .62 + .76 * own, step(.001, share)); d = clamp(d + .35 * d * pit, 0., 1.);
  float thread = mix(f.r * .45 + n3.b * .25 + n2.b * .3, t.g * .6 + f.r * .4, smoothstep(.75, .3, abs(up))); d = archPatch(d, thread, 1.25);
  d = 1. - (1. - d) * (1. - crust * .8);
  col = mix(col, film, d * .92); rough = mix(rough, .93, d * .6);

  // Metal stain, then damp and what grows in it: a film on walls, cushions on ledges.
  float m = archPatch(metal, t.g * .55 + f.r * .45, 1.); vec3 mc = uWeatherP.z < .5 ? vec3(.19, .072, .024) : vec3(.13, .27, .20); col = mix(col, mix(col * mc * 3.1, mc, .45), m * .8);
  float g = archPatch(green, n3.b * .5 + f.b * .3 + n2.b * .2 + (pit - .15) * .5 + .3 * n.y, 1.5), lawn = smoothstep(.35, .8, g) * smoothstep(-.2, .5, up + .5 * n.y + pit); vec3 algae = vec3(.052, .060, .034) + col * vec3(.34, .37, .27), moss = mix(vec3(.030, .043, .010), vec3(.085, .105, .026), f.r * .7 + f.a * .3);
  col = mix(col, algae, g * .75); col = mix(col, moss, lawn * .9); rough = mix(rough, 1., g * .6);

  // Lichen: small round spots on old stone in sun and rain.
  float li = D.z * age * wash * (.35 + .65 * smoothstep(-.1, .6, up)) * smoothstep(.80, .90, n3.b * .62 + f.b * .38) * smoothstep(.3, .75, n1.b + n2.r * .3); col = mix(col, mix(vec3(.33, .34, .27), vec3(.36, .27, .09), step(.72, n2.g)), clamp(li * 1.6, 0., .75));
  aCave = M.r;
}
/** Occlusion as light sees it: pale stone fills its own corners. */
vec3 archCave(vec3 albedo) { float a = aCave; vec3 x = 2.0404 * albedo - .3324, y = -4.7951 * albedo + .6417, z = 2.7552 * albedo + .6903; return max(vec3(a), ((a * x + y) * a + z) * a); }
`,W=null,ie=()=>({uWeather:{value:(W||(W=new r(new Uint8Array(ne),1,1,u),W.name=`weather-none`,W.needsUpdate=!0),W)},uWeatherP:{value:new d(0,.5,0,0)}});function ae(e,t,n){let r=e.clone(),i={uWeather:{value:t},uWeatherP:{value:new d(1,n.age??.5,n.tone??0,0)}};return r.name=`arch-opaque `+n.map,Object.defineProperty(r,"onBeforeCompile",{configurable:!0,get:()=>(t,n)=>{e.onBeforeCompile(t,n),Object.assign(t.uniforms,i)},set:()=>{}}),Object.defineProperty(r,"customProgramCacheKey",{configurable:!0,get:()=>()=>e.customProgramCacheKey(),set:()=>{}}),r.userData={...r.userData,weather:n},r}var G=new Map;async function oe(e,t,n){if(!n?.map||e.flags.get(`weathering`)===`0`)return t;let r=G.get(n.map);return r||G.set(n.map,r={n:0,m:e.assets.ktx2(n.map).then(async r=>(r.wrapS=r.wrapT=m,r.minFilter=p,r.magFilter=f,r.colorSpace=``,r.anisotropy=4,r.needsUpdate=!0,await E(e.renderer,r),ae(t,r,n))).catch(e=>(console.warn(`weathering:`,e.message),t))}),r.n++,r.m}async function K(e,t){let n=t.userData.weather,r=n&&G.get(n.map);if(!n||!r||--r.n>0)return;G.delete(n.map);let i=await e.assets.ktx2(n.map);e.assets.forget?.(n.map),i.dispose(),t.dispose()}var q=`
uniform vec4 uSeason; uniform float uLeaf; uniform vec3 uSunDir, uSunE, uSkyE;
vec3 archSky(vec3 d, float rough) {
  #if defined(USE_ENVMAP) && defined(ENVMAP_TYPE_PMREM)
    return textureLod(envMap, envMapRotation * d, roughnessToMip(rough)).rgb * envMapIntensity;
  #else
    return uSkyE * RECIPROCAL_PI * mix(vec3(2.1, 1.9, 1.7), vec3(.75, .85, 1.), pow(max(d.y, 0.), .4));
  #endif
}
vec3 archWorldLite(vec3 P, vec3 R, float rough) {
  vec3 low = mix(vec3(.10, .095, .07), vec3(.45, .47, .5), uSnow * .7) * RECIPROCAL_PI * (uSkyE * .6 + uSunE * (.4 * max(dot(-R, uSunDir), 0.) + .3 * max(uSunDir.y, 0.)));
  return mix(low, archSky(normalize(vec3(R.x, max(R.y, .012), R.z)), rough), smoothstep(-.04, .06, R.y) * smoothstep(.15, .75, faSkyVis(P, R)));
}
`,J=q+`
uniform sampler2D uSurH;                  // r = top of whatever stands there, minus 240 m, g = share of leaves that fall; smaller mips keep the highest top
uniform highp sampler2DArray uSurC;       // colour seen from the side: summer, autumn, bare
uniform vec4 uSur;                        // west edge, north edge (scene z), 1 / width, 1 / depth in metres
uniform vec2 uSurOn;                      // 1 once loaded, highest top minus 240
vec2 surUv(vec2 p) { return (p - uSur.xy) * uSur.zw; }
/** Patterns on far things are laid out over the height and a sideways measure. Taken from the ray (g x R is the same as P x R) that measure would not change with distance, and leaves smear into bands.
    So there are two fixed ones, along the mirroring wall (surT) and away from it, and the ray's direction decides which counts (surK, 0..1): one of them always runs across the line of sight. */
vec2 surT; float surK;
/** Noise n times per metre on something at that distance. The blur is stated: inside the march, neighbouring pixels are at different places and the card would guess. */
vec4 surNoise(vec2 g, float y, float n, float dist) {
  float lod = max(log2(dist * n * .35), 0.); vec4 a = vec4(0.), b = a;
  if (surK < .99) a = textureLod(uArchNoise, vec2(dot(g, surT), y) * n, lod); if (surK > .01) b = textureLod(uArchNoise, vec2(dot(g, vec2(surT.y, -surT.x)) + 17., y) * n, lod); return mix(a, b, surK); }
/** Crowns are not columns: clumps of leaves, large to small, push the measured top in and out. q in metres. */
float surLump(vec2 q, float y, float dist) { return (surNoise(q, y, .055, dist).r + surNoise(q + 3.1, y, .16, dist).b * .5 - .75) * 5. + (surNoise(q, y, .55, dist).r - .5) * 2.2; }
/** The nearest thing along the ray: rgb its radiance, a how much of the sky it hides. */
vec4 archTrace(vec3 P, vec3 R, float wide) {
  P.y -= 240.; float flatR = length(R.xz), t = .5, end = R.y > .001 ? min(900., (uSurOn.y - P.y) / R.y) : 900., cov = 0., hit = -1., last = 0.; vec2 h = vec2(0.);
  for (int i = 0; i < 26; i++) {
    if (t > end || hit > 0.) break;
    float s = max(1.6, t * .24), lo = P.y + min(R.y * t, R.y * (t + s)); vec2 m = surUv(P.xz + R.xz * (t + s * .5));
    if (m.x < 0. || m.y < 0. || m.x > 1. || m.y > 1.) break;
    if (lo < textureLod(uSurH, m, log2(max(s * flatR * .5, 1.)) + .6).r + 1.) for (int j = 0; j < 4; j++) {
      float q = t + s * (float(j) + 1.) * .25, y = P.y + R.y * q; vec2 g = P.xz + R.xz * q; h = textureLod(uSurH, surUv(g), 0.).rg; float gap = y - h.r; if (h.g > .02 && gap < 4.) gap -= surLump(g, y, q) * min(h.g * 2., 1.);
      if (gap < 0.) {                                                    // inside: step back to the skin
        float a = q - s * .25, b = q; for (int k = 0; k < 5; k++) { float c = .5 * (a + b), v = P.y + R.y * c; vec2 f = P.xz + R.xz * c, z = textureLod(uSurH, surUv(f), 0.).rg; float e = v - z.r; if (z.g > .02) e -= surLump(f, v, c) * min(z.g * 2., 1.); if (e < 0.) { b = c; h = z; } else a = c; }
        hit = b; cov = 1.; break;
      }
      float w = .15 + q * wide; if (gap < w) { cov = max(cov, 1. - gap / w); last = q; }                          // a near miss softens the edge
    }
    t += s;
  }
  if (cov <= 0.) return vec4(0.);
  if (hit < 0.) { hit = last; h = textureLod(uSurH, surUv(P.xz + R.xz * hit), 0.).rg; }
  // The height map steps along a wall that does not run with its grid; a sharp mirror drew the steps as stripes. Walls are looked up a little behind their skin, blurred.
  if (h.g < .3) h.r = max(h.r, textureLod(uSurH, surUv(P.xz + R.xz * hit + R.xz / max(flatR, .05) * 2.2), 1.5).r);
  vec2 g = P.xz + R.xz * hit, hu = surUv(h.g < .3 ? g + R.xz / max(flatR, .05) * 1.2 : g); float y = P.y + R.y * hit, below = h.r - y, leaf = h.g;
  vec3 c = texture(uSurC, vec3(hu, 0.)).rgb * (uSeason.x + uSeason.y) + texture(uSurC, vec3(hu, 1.)).rgb * uSeason.z + texture(uSurC, vec3(hu, 2.)).rgb * uSeason.w;
  float top = 1. - smoothstep(.2, 1.2, below); vec3 n = normalize(mix(vec3(-R.x, 0., -R.z) / max(flatR, .01), vec3(0., 1., 0.), max(top, leaf * .45)));
  float sun = max(dot(n, uSunDir), 0.); if (uSunDir.y > .01 && sun > 0.) for (float k = 7.; k < 60.; k *= 2.4) sun *= smoothstep(1.5, -1.5, textureLod(uSurH, surUv(g + n.xz * 1.5 + uSunDir.xz * k), log2(k * .12 + 1.)).r - y - uSunDir.y * k - 1.);
  c = mix(c, vec3(.78, .8, .84), uSnow * top * (1. - leaf));
  if (leaf > .02) { vec2 v = vec2(mix(dot(g, surT), dot(g, vec2(surT.y, -surT.x)), step(.5, surK)), y); float fray = surNoise(g, y, 1.3, hit).r; c *= .3 + 1.4 * (surNoise(g, y, .11, hit).r * .4 + surNoise(g, y, .43, hit).b * .3 + fray * .3);
    // The rim is leaves with sky between them, but only where there is sky behind: in the middle of a wood it drew white specks.
    float back = 0.; for (float k = 5.; k < 90.; k *= 2.6) back = max(back, smoothstep(-1.5, .5, textureLod(uSurH, surUv(g + R.xz * k), log2(max(k * .15, 1.))).r - y - R.y * k));
    cov *= mix(1., max(smoothstep(.1, .32, fray + .35 * max(below, 0.)), back), leaf);
   
    if (uLeaf < .95) {                                                   // bare trees: trunks and branches against the sky
      float fine = 1. - smoothstep(.004, .02, wide * hit * .05), a1 = texture2D(uArchNoise, vec2(v.x * .055 + y * .02, y * .016)).r, a2 = texture2D(uArchNoise, vec2(v.x * .15 - y * .06, y * .05) + .3).r, up = clamp(below / 9., 0., 1.);
      float twig = max(1. - abs(a1 - .5) * mix(14., 7., up), (.8 - abs(a2 - .5) * 6.5) * mix(1., .55, up)); twig = mix(.3, smoothstep(.05, .75, twig) * .8, fine); cov *= mix(1., mix(max(twig, .08), 1., uLeaf), leaf);
    } }
  return vec4(c * RECIPROCAL_PI * (uSunE * sun + uSkyE * (.32 + .42 * n.y) + uSunE * .05 * max(uSunDir.y, 0.)), cov);
}
vec3 archWorld(vec3 P, vec3 N, vec3 R, float rough) {
  surT = length(N.xz) > .3 ? normalize(vec2(-N.z, N.x)) : normalize(vec2(-R.z, R.x) + 1e-5); { float c = dot(R.xz, surT) / max(length(R.xz), .01); surK = smoothstep(.3, .7, c * c); }
  vec3 sky = archSky(normalize(vec3(R.x, max(R.y, .012), R.z)), rough); float az = atan(R.z, R.x);
  // Far hills, and beyond the measured campus a band of trees
  float hz = .012 + .02 * texture2D(uArchNoise, vec2(az * .4, .31)).r; vec3 far = mix(sky * .62, uSkyE * vec3(.05, .055, .045) + uSunE * .02 * max(uSunDir.y, 0.), .45);
  sky = mix(sky, far, smoothstep(hz + .012, hz - .012, R.y));
  if (uSurOn.x <= 0.) return sky;
  vec4 s = archTrace(P + N * 3., R, .004 + rough * .35); return mix(sky, s.rgb, s.a * uSurOn.x);
}
`;function se(e){let n=e.globals,i=new r(new Uint16Array(2),1,1,g,o);i.needsUpdate=!0;let c=new a(new Uint8Array(12),1,1,3);c.needsUpdate=!0;let l={uSeason:n.uSeason,uLeaf:n.uLeaf,uSunDir:n.uSunDir,uSunE:n.uSunE,uSkyE:n.uSkyE,uSurH:{value:i},uSurC:{value:c},uSur:{value:new d},uSurOn:{value:new h}};return{uniforms:l,ready:(async()=>{e.flags.get(`first`)!==`0`&&await D(e,4600);let n=k(5),[i,c,...d]=await Promise.all([e.assets.json(`arch/surround.json`),e.assets.bin(`arch/surround.bin.z`),...[`summer`,`autumn`,`bare`].map(t=>e.assets.image(`arch/surround-${t}.jpg`,{mips:!1}))]),m=await j(c),h=i.w*i.h,_=s.toHalfFloat,v=new Uint16Array(65536),y=new Uint16Array(256);for(let e=0;e<65536;e++)e&8191||await n(),v[e]=_(i.base+i.range*e/65535-240);for(let e=0;e<256;e++)y[e]=_(e/255);let b=i.w,x=i.h,S=new Uint16Array(h),C=m.subarray(2*h);for(let e=0,t=0;e<x;e++){await n();let e=0;for(let n=0;n<b;n++,t++)e=e+m[t]+(m[h+t]<<8)&65535,S[t]=e}let w=0;for(let e=0;e<h;e++)e&131071||await n(),S[e]>w&&(w=S[e]);let E=[];for(;;){await n();let e=new Uint16Array(b*x*2);for(let t=0;t<b*x;t++)t&65535||await n(),e[t*2]=v[S[t]],e[t*2+1]=y[C[t]];if(E.push({data:e,width:b,height:x}),b<2&&x<2)break;let t=Math.max(1,b>>1),r=Math.max(1,x>>1),i=new Uint16Array(t*r),a=new Uint8Array(t*r);for(let e=0;e<r;e++){await n();for(let n=0;n<t;n++){let o=0,s=0,c=0;for(let i=e*2;i<Math.min(x,e===r-1?x:e*2+2);i++)for(let e=n*2;e<Math.min(b,n===t-1?b:n*2+2);e++){let t=i*b+e;S[t]>o&&(o=S[t]),s+=C[t],c++}i[e*t+n]=o,a[e*t+n]=s/Math.max(c,1)}}b=t,x=r,S=i,C=a}let O=new r(E[0].data,i.w,i.h,g,o);O.mipmaps=E,O.generateMipmaps=!1,O.minFilter=p,O.magFilter=f,O.name=`arch-surround`,O.needsUpdate=!0;let A=document.createElement(`canvas`),M=d[0].image;A.width=M.width,A.height=M.height;let N=A.getContext(`2d`,{willReadFrequently:!0}),P=new Uint8Array(M.width*M.height*4*3);for(let[e,t]of d.entries()){N.drawImage(t.image,0,0);for(let t=0;t<M.height;t+=128){await n();let r=Math.min(128,M.height-t);P.set(N.getImageData(0,t,M.width,r).data,(e*M.height+t)*M.width*4)}t.dispose()}let F=new a(P,M.width,M.height,3);F.format=u,F.colorSpace=t,F.minFilter=F.magFilter=f,F.name=`arch-surround-color`,F.needsUpdate=!0,l.uSurH.value=O,l.uSurC.value=F,l.uSur.value.set(i.x0,i.zN,1/(i.w*i.res),1/(i.h*i.res)),e.renderer.initTexture(O),await n(),e.renderer.initTexture(F),l.uSurOn.value.set(0,i.base+i.range*w/65535-240),await T(e=>{l.uSurOn.value.x=e},2)})().catch(e=>{console.warn(`arch: no surroundings in reflections,`,e.message)})}}var Y={uBelfry:{value:new d},uBelfryX:{value:new h(1,0)}},ce=`
uniform vec4 uBelfry; uniform vec2 uBelfryX;
float archLampLine(vec3 P, vec3 N, vec3 a, vec3 b, float reach) {
  vec3 ab = b - a, d = a + ab * clamp(dot(P - a, ab) / max(dot(ab, ab), 1e-4), 0., 1.) - P; float q = dot(d, d), w = max(1. - q / (reach * reach), 0.);
  return max(dot(N, d), 0.) / sqrt(q + 1e-4) * w * w / (q + .35);
}
vec3 archBelfry(vec3 P, vec3 N) {
  float bell = 0.;
  vec3 q = P - uBelfry.xyz;
  if (uBelfry.w > 0. && q.y > 32.9 && q.y < 39.6 && dot(q.xz, q.xz) < 40.) {
    /* All four sides are alike: turn the point to one of them. x along the wall, y up, z out. */
    vec2 Z = vec2(-uBelfryX.y, uBelfryX.x), p = vec2(dot(q.xz, uBelfryX), dot(q.xz, Z)), n = vec2(dot(N.xz, uBelfryX), dot(N.xz, Z));
    if (abs(p.x) > abs(p.y)) { p = p.yx; n = n.yx; } if (p.y < 0.) { p.y = -p.y; n.y = -n.y; }
    vec3 a = vec3(p.x, q.y, p.y), m = vec3(n.x, N.y, n.y);
    bell = uBelfry.w * (.75 * (a.z < 3.37 ? 1. + 1.1 * (a.y - 33.2) : (1. - smoothstep(1.9, 3.1, abs(a.x)))) /* spots aimed up the columns: they stay bright to the top */ * archLampLine(a, m, vec3(-1.5, 33.22, 3.5), vec3(1.5, 33.22, 3.5), a.z < 3.37 ? 9. : 5.) + 1.7 * archLampLine(a, m, vec3(-1.9, 33.5, 2.05), vec3(1.9, 33.5, 2.05), 8.));
  }
  return vec3(1., .54, .06) * bell;
}
`,le=`
attribute vec4 color; attribute float _matid;
#ifndef USE_UV1
attribute vec2 uv1;                       // place in the building's own weather map
#endif
varying vec2 vArchUv, vArchUv1; varying vec4 vArchTint; varying vec3 vArchP; flat varying int vArchId;
`,ue=`
vArchUv = uv; vArchUv1 = uv1; vArchId = int(_matid + .5); vArchTint = color; if (color.r + color.g + color.b == 0.) vArchTint = vec4(1., 1., 1., .3);
{ vec4 p = vec4(transformed, 1.);
  #ifdef USE_BATCHING
    p = batchingMatrix * p;
  #endif
  #ifdef USE_INSTANCING
    p = instanceMatrix * p;
  #endif
  vArchP = (modelMatrix * p).xyz; }
`,de=`
varying vec2 vArchUv, vArchUv1; varying vec4 vArchTint; varying vec3 vArchP; flat varying int vArchId;
uniform vec4 uMatC[96], uMatD[96];
uniform vec4 uArchQ;                      // relief: steps, reach in metres; shadow steps; 1 = height is in normal.b
vec3 aT, aB, aN; vec2 aM; float aLod, aH, aRelief, aAO, aTexel; int aId;

// Height lives in the clean normal map (blue) when the arrays say so. In the small-file orh map it comes in 4 x 4 blocks, so it is read a little blurred there.
float archHeight(vec2 m, float lod) { return uArchQ.w > .5 ? textureLod(uMatNormal, archTile(aId, m, lod), lod).z : textureLod(uMatOrh, archTile(aId, m, lod + .8), lod + .8).z; }

/** Walks the view ray into the stone. Moves aM, sets aH. */
void archParallax(vec3 V, float depth, float texel) {
  vec3 v = vec3(dot(V, aT), dot(V, aB), max(dot(V, aN), .14)); vec2 d = -v.xy / v.z * depth;
  float n = clamp(ceil(length(d) / (1.6 * texel * exp2(aLod))), 6., uArchQ.x), s = 1. / n, t = 0., h = archHeight(aM, aLod), ph = h, pt = 0.;
  for (int i = 0; i < 64; i++) { if (1. - t <= h || t >= 1.) break; pt = t; ph = h; t += s; h = archHeight(aM + d * t, aLod); }
  for (int i = 0; i < 2; i++) { float a = (1. - pt) - ph, b = h - (1. - t), k = a + b > 1e-5 ? clamp(a / (a + b), .05, .95) : .5, c = mix(pt, t, k), e = archHeight(aM + d * c, aLod); if (e >= 1. - c) { t = c; h = e; } else { pt = c; ph = e; } }
  aM += d * t; aH = 1. - t;
}
/** How much of the light gets past the neighbouring stones. L in world space. */
float archReliefShadow(vec3 L) {
  vec3 l = vec3(dot(L, aT), dot(L, aB), dot(L, aN)); if (l.z <= 0.) return 1.;
  float micro = clamp(l.z + 2. * aAO * aAO - 1. + .35, 0., 1.); if (aRelief <= 0.) return micro;
  vec2 d = l.xy / max(l.z, .08) * aRelief; float room = min(1. - aH, 1.), n = uArchQ.z, s = 0., lod = max(aLod, log2(max(length(d) * room / n / aTexel, 1.)) + .5);   // heights blurred to the step, so the edge has no teeth
  for (float i = 1.; i <= n; i++) { float t = (i - .4) / n * room; s = max(s, (archHeight(aM + d * t, lod) - (aH + t) - .03) / (.08 + .3 * t)); }
  return (1. - smoothstep(0., 1., s)) * mix(1., micro, .5);
}
`,et=`
void RE_Direct_Arch(const in IncidentLight directLight, const in vec3 gp, const in vec3 gn, const in vec3 gv, const in vec3 gc, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  IncidentLight l = directLight; l.color *= archReliefShadow(transformDirectionByInverseViewMatrix(l.direction, viewMatrix));
  RE_Direct_Physical(l, gp, gn, gv, gc, material, reflectedLight);
}
#undef RE_Direct
#define RE_Direct RE_Direct_Arch
`,X=`
float aRough, aMetal; vec3 aNw;
{
  aId = clamp(vArchId, 0, 95); aM = vArchUv; vec4 A = uMatA[aId], C = uMatC[aId], D = uMatD[aId];
  aN = transformDirectionByInverseViewMatrix(normalize(vNormal), viewMatrix); vec3 V = cameraPosition - vArchP; float dist = length(V); V /= dist;
  if (dot(aN, V) < 0. && !gl_FrontFacing) aN = -aN;
  vec2 dx = dFdx(vArchUv), dy = dFdy(vArchUv); vec3 px = dFdx(vArchP), py = dFdy(vArchP);
  { vec3 c1 = cross(py, aN), c2 = cross(aN, px); aT = c1 * dx.x + c2 * dy.x; aB = c1 * dx.y + c2 * dy.y;
    float lt = length(aT), lb = length(aB);
    if (lt < 1e-12 || lb < 1e-12) { aT = abs(aN.y) > .98 ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), aN)); aB = cross(aN, aT); } else { aT /= lt; aB /= lb; } }
  vec2 fw = max(abs(dx), abs(dy)) / A.xy; aLod = max(0., log2(max(fw.x, fw.y) * float(textureSize(uMatOrh, 0).x))); aLod = max(aLod, archSoft(aId) - 1.);
  aH = 1.; float near = (1. - smoothstep(uArchQ.y * .5, uArchQ.y, dist)) * step(.5, uArchQ.x) * step(.004, A.z); aRelief = A.z * near;
  aTexel = A.x / float(textureSize(uMatOrh, 0).x); if (aRelief > 0.) archParallax(V, aRelief, aTexel);
  Mat s = matSampleGrad(aId, aM, dx, dy); aAO = s.ao; vec3 col = s.color * vArchTint.rgb; aRough = s.rough; aMetal = s.metal;

  // Where we are on the building: along the wall, and height. Continuous round flat walls, which the uv need not be.
  bool wall = abs(aN.y) < .7; vec2 w = wall ? vec2(abs(aN.x) > abs(aN.z) ? vArchP.z : vArchP.x, vArchP.y) : vArchP.xz;   /* not position times normal: 1 degree of tilt moved it by metres, a new stain on every facet */
  vec4 n1 = texture2D(uArchNoise, w * .021), n2 = texture2D(uArchNoise, w * .13 + .37), n3 = texture2D(uArchNoise, vArchUv * .61);

  // Large patches first: no wall is one colour.
  float big = (n1.r - .5) * .22 + (n2.r - .5) * .14; float amount = D.x + D.y > 0. ? 1. : .45;
  col *= 1. + big * amount; col *= mix(vec3(1.), vec3(1.045, 1., .94), (n1.b - .5) * 1.4 * amount);
  if (s.share > 0.) { float r = fract(s.share * 7.31 + n1.g * .0); col *= 1. + (r - .5) * .1; }

  // Ageing. Landmarks bring a baked map: core/arch/weather.ts. The rest is led by the painted value.
  if (uWeatherP.x > .5) { if (D.x > 0.) archWeather(texture2D(uWeather, vArchUv1), col, aRough, s.normal, s.height, s.ao, s.share, w, vArchUv, aN.y, .5 - .5 * aN.z, aLod, A, D, n1, n2, n3); }
  else {
  // W rises towards sills and gutters (water runs down from there) or towards the ground (splash).
  float W = clamp(vArchTint.a, 0., 1.), dW = dFdx(W) * px.y + dFdy(W) * py.y; dW /= max(px.y * px.y + py.y * py.y, 1e-10);
  if (D.x > 0.) {
    float run = smoothstep(.02, .16, dW), spl = smoothstep(.02, .16, -dW), hard = smoothstep(.34, .85, W), old = smoothstep(.1, .7, W);
    float r1 = texture2D(uArchNoise, vec2(w.x * .43, w.y * .05)).g, r2 = texture2D(uArchNoise, vec2(w.x * .13 + .3, w.y * .022)).g, r = r1 * .6 + r2 * .4;
    float streak = run * smoothstep(1. - hard, 1.28 - hard * .95, r) * D.x, patina = old * D.x * smoothstep(.45, 1., n2.b * .6 + n1.r * .5) * .3;
    float north = .5 - .5 * aN.z, damp = spl * smoothstep(1. - hard, 1.3 - hard * .9, n2.b * .5 + n3.r * .5);
    vec3 dirt = D.w == 1. ? vec3(.12, .048, .02) : D.w == 2. ? vec3(.07, .075, .055) : vec3(.05, .046, .04);
    if (D.w == 3.) { float bloom = run * smoothstep(1.02 - hard * .5, 1.3 - hard * .5, r2 * .7 + n3.b * .3); col = mix(col, vec3(.42, .39, .35), bloom * .35); }
    col = mix(col, dirt + col * .25, clamp(streak * .62 + patina, 0., .85));
    col = mix(col, mix(vec3(.055, .05, .038), vec3(.045, .062, .018), D.y * (.35 + .65 * north) * n3.b), damp * (.35 + .4 * D.y));
    float lich = D.z * old * smoothstep(.86, .93, n3.b * .75 + n2.r * .25) * smoothstep(.35, .7, n1.b); col = mix(col, vec3(.30, .31, .23), lich * .55);
    aRough = mix(aRough, .92, clamp(streak + damp + lich, 0., 1.) * .7);
    if (wall) { float cr = archCrust(col, s.normal, s.share, A.z, aLod, 1., old, n3, n2); col = mix(col, archFilm(col), cr * .8); }
  }
  }
  aNw = normalize(aT * s.normal.x + aB * s.normal.y + aN * s.normal.z);
  // Snow lies on what the builder made level, never on the roughness of a wall. It thins out on slopes, melts off ledges in patches, and fills the low places first.
  if (uSnow > .001 && aN.y > .3) {
    bool roof = C.w > 1.5; float slope = roof ? smoothstep(.34, .8, aN.y) : smoothstep(.72, .95, aN.y), patch_ = n2.r * .55 + n1.b * .3 + n3.b * .15, sunny = max(dot(aN, normalize(vec3(-.25, .6, .75))), 0.);
    float deep = uSnow * (roof ? C.w - 2. : C.w) * slope * 1.5 - patch_ * (.75 + .35 * sunny) - (s.height - .5) * .25 * step(.008, A.z), snow = smoothstep(0., .22, deep);
    col = mix(col, vec3(.80, .83, .88), snow); aRough = mix(aRough, .8, snow); aNw = normalize(mix(aNw, aN, snow * .85)); aAO = mix(aAO, 1., snow * .8); aMetal *= 1. - snow;
  }
  diffuseColor.rgb = clamp(col, vec3(0.), vec3(.95));
}
`,tt=`
if (material.roughness < .3) {
  vec3 v = normalize(cameraPosition - vArchP), n = normalize(mix(aN, aNw, .35)); vec2 c = floor(vArchUv / vec2(1.5, 1.2)); vec3 k = archRnd(ivec3(c, aId)); n = normalize(n + (aT * (k.x - .5) + aB * (k.y - .5)) * .012);
  vec3 r = reflect(-v, n); if (dot(r, aN) > .01) reflectedLight.indirectSpecular = mix(archWorldLite(vArchP, r, material.roughness) * EnvironmentBRDF(geometryNormal, geometryViewDir, material.specularColorBlended, 1., material.roughness) * aAO, reflectedLight.indirectSpecular, smoothstep(.22, .3, material.roughness));
}
`;function nt(e,t,n){let r=new i({color:0xffffff,roughness:.85,metalness:0});r.name=`arch-opaque`;let a=ie();return r.onBeforeCompile=r=>{Object.assign(r.uniforms,t.uniforms,{uArchQ:n,uSeason:e.globals.uSeason,uLeaf:e.globals.uLeaf},Y,a),r.vertexShader=r.vertexShader.replace(`#include <common>`,`#include <common>
`+le).replace(`#include <project_vertex>`,`#include <project_vertex>
`+ue),r.fragmentShader=r.fragmentShader.replace(`#include <common>`,`#include <common>
`+B+re+ce+de).replace(`#include <lights_physical_pars_fragment>`,`#include <lights_physical_pars_fragment>
`+et+q).replace(`#include <map_fragment>`,X).replace(`#include <roughnessmap_fragment>`,`#include <roughnessmap_fragment>
roughnessFactor = aRough;`).replace(`#include <metalnessmap_fragment>`,`#include <metalnessmap_fragment>
metalnessFactor = aMetal;`).replace(`#include <normal_fragment_maps>`,`normal = normalize((viewMatrix * vec4(aNw, 0.)).xyz);
#include <normal_fragment_maps>`).replace(`#include <aomap_fragment>`,`#include <aomap_fragment>
reflectedLight.indirectDiffuse *= aAO * archCave(diffuseColor.rgb); reflectedLight.indirectSpecular *= aAO * aCave;`+tt+`
if (uBelfry.w > 0.) reflectedLight.directDiffuse += archBelfry(vArchP, aNw) * diffuseColor.rgb * RECIPROCAL_PI;`)},r.customProgramCacheKey=()=>`arch-opaque-7`,e.shade(r,{snow:0})}var rt=`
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
`;function it(e){let t=new a(new Uint8Array(128).fill(90),1,1,32);t.needsUpdate=!0;let n={uRooms:{value:t},uRoom:{value:Array.from({length:16},()=>new d(5,3,5,3))},uRoomsOn:{value:new h(0,512)},uRoomFrame:e.globals.uFrame??{value:0}};return{uniforms:n,ready:(async()=>{let[t,r]=await Promise.all([e.assets.json(`arch/rooms.json`),e.assets.ktx2(`arch/rooms.ktx2`)]);r.wrapS=r.wrapT=m,r.anisotropy=1,r.needsUpdate=!0,t.rooms.forEach((e,t)=>n.uRoom.value[t].set(...e.size,e.window)),n.uRooms.value=r,n.uRoomsOn.value.set(1,t.size)})().catch(e=>{console.warn(`arch: plain rooms only,`,e.message)})}}var at=`
attribute vec4 color; attribute vec4 _lights; attribute vec3 _frame; attribute float _room;
#ifndef USE_UV1
attribute vec2 uv1;
#endif
varying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying vec4 vGa, vGl, vGf;
`,ot=`
vGm = uv; vGs = max(uv1, vec2(.05)); vGa = color; vGl = _lights; vGf = vec4(_frame.r + _frame.g + _frame.b > 0. ? _frame : vec3(.78, .76, .7), _room);
if (vGl.x < .5) { vGl = vec4(max(1., round(vGs.x / (vGs.x * vGs.y < 2.5 ? .5 : 1.5))), max(1., round(vGs.y / (vGs.x * vGs.y < 2.5 ? .6 : 1.8))), 0., 0.); }
{ vec4 p = vec4(transformed, 1.);
  #ifdef USE_BATCHING
    p = batchingMatrix * p;
  #endif
  #ifdef USE_INSTANCING
    p = instanceMatrix * p;
  #endif
  vArchP = (modelMatrix * p).xyz; }
`,st=`
varying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying vec4 vGa, vGl, vGf;
uniform float uNight, uDusk;
vec3 gSun, gSunL;                         // sun and moon on the pane after shadows, and where it comes from (room frame)
vec3 gT, gB, gN;
`,ct=`
void RE_Direct_Glass(const in IncidentLight directLight, const in vec3 gp, const in vec3 gn, const in vec3 gv, const in vec3 gc, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  RE_Direct_Physical(directLight, gp, gn, gv, gc, material, reflectedLight);
  vec3 L = transformDirectionByInverseViewMatrix(directLight.direction, viewMatrix); float z = dot(L, gN);
  if (z > 0. && dot(directLight.color, vec3(1.)) > dot(gSun, vec3(1.))) { gSun = directLight.color; gSunL = vec3(dot(L, gT), dot(L, gB), z); }
}
#undef RE_Direct
#define RE_Direct RE_Direct_Glass
`,lt=`
float gFrame, gRough, gF; vec2 gSlope, gCell; vec3 gNw, gV, gRefl; Room gRoom;
{
  gN = transformDirectionByInverseViewMatrix(normalize(vNormal), viewMatrix); gV = cameraPosition - vArchP; float dist = length(gV); gV /= dist; if (!gl_FrontFacing) gN = -gN;
  vec2 dx = dFdx(vGm), dy = dFdy(vGm); vec3 px = dFdx(vArchP), py = dFdy(vArchP);
  { vec3 c1 = cross(py, gN), c2 = cross(gN, px); gT = c1 * dx.x + c2 * dy.x; gB = c1 * dx.y + c2 * dy.y; float lt = length(gT), lb = length(gB);
    if (lt < 1e-12 || lb < 1e-12) { gT = abs(gN.y) > .98 ? vec3(1., 0., 0.) : normalize(cross(vec3(0., 1., 0.), gN)); gB = cross(gN, gT); } else { gT /= lt; gB /= lb; } }
  float pix = max(length(dx), length(dy));                              // metres per pixel on the pane
  int seed = int(vGa.x * 65535.) + int(floor(vGs.x * 100.)) * 7;

  // Panes. Small ones are old: each sits a little askew in its putty and the glass itself is wavy. Large ones are flat but bulge like cushions.
  vec2 cell = vGs / vGl.xy, pq = vGm / cell, pid = floor(pq), pf = pq - pid; vec3 r = archRnd(ivec3(pid, seed));
  float old = 1. - smoothstep(.75, 1.25, max(cell.x, cell.y)), seen = 1. - smoothstep(.15, .6, pix / min(cell.x, cell.y));
  vec2 bend = (r.xy - .5) * mix(.012, .034, old);
  vec2 wq = vGm * vec2(1.1, .42) + r.xy * 9.; bend += (vec2(texture2D(uArchNoise, wq).r, texture2D(uArchNoise, wq * .8 + .43).b) - .5) * vec2(.034, .018) * old * (1. - smoothstep(.02, .12, pix));
  bend += (pf - .5) * (r.z - .25) * .009 * (1. - old);      // modern plate: a slight cushion, or the trees in it fold into swirls
  vec3 n = normalize(gN + (gT * bend.x + gB * bend.y) * seen);

  // Reflection
  float c = clamp(dot(n, gV), .02, 1.), f1 = .043 + .957 * pow(1. - c, 5.); gF = 2. * f1 / (1. + f1); gF = mix(2. * gF / (1. + gF), gF, old);
  vec3 R = reflect(-gV, n); if (dot(R, gN) < .01) R = normalize(R + gN * (.01 - dot(R, gN)));
  gRough = mix(.05, .5, vGa.w); gRefl = archWorld(vArchP, gN, R, gRough);

  // Bars and frame drawn by the shader where the mesh has none
  vec2 edge = min(vGm, vGs - vGm), bar = (.5 - abs(pf - .5)) * cell; float e = min(edge.x, edge.y), aa = max(pix * .7, 1e-4);
  gFrame = vGl.w > 0. ? clamp((vGl.w - e) / aa * .5 + .5, 0., 1.) : 0.;
  if (vGl.z > 0.) { vec2 b = clamp((vGl.z * .5 - bar) / aa * .5 + .5, 0., 1.) * min(vec2(1.), vGl.z / aa); b *= step(vec2(.5), min(pq, vGl.xy - pq) / max(vec2(.5), .0001)) ; gFrame = max(gFrame, max(b.x, b.y)); }

  // The room
  vec3 d = vec3(dot(-gV, gT), dot(-gV, gB), dot(gV, gN));
  gRoom = archRoom(vGm, d, vGs, vGa, vGf.w, cell, vGl.z, pix, dist); gSlope = d.xy / max(d.z, .04); gCell = cell;
  float dust = .012 + .05 * smoothstep(.06, .0, min(min(pf.x, 1. - pf.x) * cell.x, pf.y * cell.y)) * texture2D(uArchNoise, vGm * 1.7).r;
  diffuseColor.rgb = mix(vec3(dust * .35), vGf.rgb, gFrame); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.5), vGa.w * .6 * (1. - gFrame));
  gNw = normalize(mix(n, gN, gFrame)); gRough = mix(gRough, .45, gFrame);
}
`,ut=`
{
  vec3 E = faAmbient(vArchP, gN) * uShadeOpt.z + faSkyOpen(gN) * (1. - uShadeOpt.z);
  vec3 inside = archRoomLight(gRoom, vGm, gSlope, E, gSun, gSunL, vGs, gCell, max(uNight, .05 * uDusk), uNits * (1. + 32. * uDusk * (1. - uNight))) * (1. - gF) * .92;
  reflectedLight.indirectSpecular = reflectedLight.indirectSpecular * gFrame + (inside * (1. - .75 * vGa.w) + gRefl * gF) * (1. - gFrame);
}
`;function dt(e,t,n){let r=new i({color:0xffffff,roughness:.05,metalness:0});return r.name=`arch-glass`,r.onBeforeCompile=r=>{Object.assign(r.uniforms,t.uniforms,n,{uNight:e.globals.uNight,uDusk:e.globals.uDusk}),r.vertexShader=r.vertexShader.replace(`#include <common>`,`#include <common>
`+at).replace(`#include <project_vertex>`,`#include <project_vertex>
`+ot),r.fragmentShader=r.fragmentShader.replace(`#include <common>`,`#include <common>
`+B+st).replace(`#include <lights_physical_pars_fragment>`,`#include <lights_physical_pars_fragment>
`+ct+J+rt).replace(`#include <map_fragment>`,`gSun = vec3(0.); gSunL = vec3(0., 0., 1.);
`+lt).replace(`#include <roughnessmap_fragment>`,`#include <roughnessmap_fragment>
roughnessFactor = gRough;`).replace(`#include <normal_fragment_maps>`,`normal = normalize((viewMatrix * vec4(gNw, 0.)).xyz);
#include <normal_fragment_maps>`).replace(`#include <aomap_fragment>`,`#include <aomap_fragment>
`+ut)},r.customProgramCacheKey=()=>`arch-glass-2`,e.shade(r,{snow:0})}var en=`
{ vec4 p = vec4(transformed, 1.);
  #ifdef USE_BATCHING
    p = batchingMatrix * p;
  #endif
  #ifdef USE_INSTANCING
    p = instanceMatrix * p;
  #endif
  vArchP = (modelMatrix * p).xyz; }
`,tn=.8;function nn(e,t,n){let r=new c({color:0,roughness:.05,metalness:0,transparent:!0,depthWrite:!1});return r.blending=5,r.blendEquation=100,r.blendSrc=201,r.blendDst=205,r.blendSrcAlpha=200,r.blendDstAlpha=201,r.name=`arch-pane`,r.onBeforeCompile=e=>{Object.assign(e.uniforms,t.uniforms,n),e.vertexShader=e.vertexShader.replace(`#include <common>`,`#include <common>
attribute vec4 color;
#ifndef USE_UV1
attribute vec2 uv1;
#endif
varying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying float vGa;`).replace(`#include <project_vertex>`,`#include <project_vertex>
vGm = uv; vGs = max(uv1, vec2(.05)); vGa = color.r;
`+en),e.fragmentShader=e.fragmentShader.replace(`#include <common>`,`#include <common>
`+B+`varying vec2 vGm; varying vec3 vArchP; flat varying vec2 vGs; flat varying float vGa;`).replace(`#include <lights_physical_pars_fragment>`,`#include <lights_physical_pars_fragment>
`+J).replace(`#include <map_fragment>`,`
vec3 pN = transformDirectionByInverseViewMatrix(normalize(vNormal), viewMatrix), pV = normalize(cameraPosition - vArchP), pNw, pRefl; float pF;
{
  vec2 dx = dFdx(vGm), dy = dFdy(vGm); vec3 px = dFdx(vArchP), py = dFdy(vArchP), c1 = cross(py, pN), c2 = cross(pN, px), T = c1 * dx.x + c2 * dy.x, B = c1 * dx.y + c2 * dy.y;
  T /= max(length(T), 1e-9); B /= max(length(B), 1e-9);
  // Float glass is flat: each sheet leans a hair its own way, so the picture jumps from pane to pane, and bulges a little like a cushion. A tree 50 m away moves by 100 m times the bend:
  // waves of a hundredth, as they were here, folded the trees over themselves into swirls.
  vec2 q = vGm / vGs - .5; vec3 r = archRnd(ivec3(int(vGa * 255. + .5), int(vGs.x * 100.), 5));
  vec2 bend = (r.xy - .5) * .008 + q * (r.z - .3) * .009 + (vec2(texture2D(uArchNoise, vGm * vec2(.21, .09) + r.xy * 7.).r, texture2D(uArchNoise, vGm * vec2(.13, .11) + r.yz * 5.).b) - .5) * .0014;
  pNw = normalize(pN + T * bend.x + B * bend.y);
  float c = clamp(dot(pNw, pV), .02, 1.), f = .043 + .957 * pow(1. - c, 5.); pF = 2. * f / (1. + f); pF = 2. * pF / (1. + pF);      // two sheets with air between
  vec3 R = reflect(-pV, pNw); if (dot(R, pN) < .01) R = normalize(R + pN * (.01 - dot(R, pN)));
  pRefl = archWorld(vArchP, pN, R, .015);
}`).replace(`#include <normal_fragment_maps>`,``).replace(`#include <lights_physical_fragment>`,``).replace(`#include <lights_fragment_begin>`,``).replace(`#include <lights_fragment_maps>`,``).replace(`#include <lights_fragment_end>`,``).replace(`#include <opaque_fragment>`,`
{
  vec3 h = normalize(pV + faKeyDir); float nh = max(dot(pNw, h), 0.), nl = dot(pN, faKeyDir), a2 = 6.25e-6, d = nh * nh * (a2 - 1.) + 1.;
  float glint = nl > 0. ? a2 / (PI * d * d) * .25 * pF * vFaCloud : 0.; if (glint > 1e-4) glint *= faSunShadowFast(vArchP);
  outgoingLight = pRefl * pF + min(faKeyE * glint, vec3(40.)); if (!(dot(outgoingLight, vec3(1.)) < 6e3)) outgoingLight = vec3(0.);
  diffuseColor.a = 1. - (1. - pF) * ${tn.toFixed(2)};
}
#include <opaque_fragment>`)},r.customProgramCacheKey=()=>`arch-pane-6`,e.shade(r,{snow:0,wet:0})}function rn(e){let t=new n({color:0xffffff});return t.name=`arch-indoor`,t.onBeforeCompile=t=>{Object.assign(t.uniforms,{uNight:e.globals.uNight,uDusk:e.globals.uDusk,uSkyE:e.globals.uSkyE,uSunE:e.globals.uSunE}),t.vertexShader=t.vertexShader.replace(`#include <common>`,`#include <common>
attribute vec4 color; varying vec4 vIn; varying vec3 vInN;`).replace(`#include <begin_vertex>`,`#include <begin_vertex>
vIn = color; vInN = normal;`),t.fragmentShader=t.fragmentShader.replace(`#include <common>`,`#include <common>
varying vec4 vIn; varying vec3 vInN; uniform float uNight, uDusk; uniform vec3 uSkyE, uSunE;`).replace(`#include <opaque_fragment>`,`
{
  // Lamps hang overhead: table tops get most, walls and faces a good half, the ceiling what comes back from the floor. On all day, as in any library.
  float level = uNits * 68. * (1. + 20. * uDusk * (1. - uNight)), lamp = level * 2.2 / (2.2 + level) * mix(.75, 1., smoothstep(.02, .3, uNight)), up = normalize(vInN).y;
  vec3 warm = vec3(1., .46, .12), day = (uSkyE * .085 + uSunE * .006) * RECIPROCAL_PI;
  outgoingLight = vIn.rgb * (day * (.75 + .25 * up) + warm * lamp * (up > 0. ? .42 + .38 * up : .42 + .16 * up)) + vIn.a * lamp * mix(warm, vec3(1., .80, .50), vIn.a) * mix(1.5, 5., smoothstep(.6, 1., vIn.a));
}
#include <opaque_fragment>`)},t.customProgramCacheKey=()=>`arch-indoor-2`,e.shade(t,{snow:0,wet:0})}var an=e({MATERIALS:()=>S,MATERIAL_GLSL:()=>B,createArchMaterials:()=>Q,matByName:()=>y,matId:()=>b,materialSet:()=>$}),on={low:[0,0,0],medium:[14,12,5],high:[32,22,9],ultra:[56,40,16]},Z=new WeakMap;function Q(e){let t=Z.get(e.renderer);return t||Z.set(e.renderer,t=(async()=>{let t=H(e),r={value:new d},i=e=>{r.value.set(...on[e],+t.tall)};i(e.quality),e.on(`quality`,i),t.ready.then(()=>i(e.quality));let a=se(e),o=it(e),s=nt(e,t,r);return{opaque:s,glass:dt(e,t,{...a.uniforms,...o.uniforms}),pane:nn(e,t,a.uniforms),tint:function(){let e=new n({color:0xffffff,transparent:!0,depthWrite:!1});return e.name=`arch-tint`,e.blending=5,e.blendEquation=100,e.blendSrc=200,e.blendDst=202,e.blendSrcAlpha=200,e.blendDstAlpha=201,e.onBeforeCompile=e=>{e.vertexShader=e.vertexShader.replace(`#include <common>`,`#include <common>
attribute vec4 color; varying vec3 vTint;`).replace(`#include <begin_vertex>`,`#include <begin_vertex>
vTint = color.rgb;`),e.fragmentShader=e.fragmentShader.replace(`#include <common>`,`#include <common>
varying vec3 vTint;`).replace(`#include <opaque_fragment>`,`outgoingLight = vTint;
#include <opaque_fragment>`)},e.customProgramCacheKey=()=>`arch-tint-1`,e}(),indoor:rn(e),set:t,dress:t=>oe(e,s,t),undress:t=>void K(e,t)}})()),t}async function $(e){return H(e)}export{S as MATERIALS,B as MATERIAL_GLSL,Q as createArchMaterials,y as matByName,b as matId,$ as materialSet,Y as n,an as t};