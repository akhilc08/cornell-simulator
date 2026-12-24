import{a as e,r as t}from"./uploads-9c041805.js";import{D as n,G as r,I as i,Pn as a,Qt as o,St as s,Un as c,W as l,_r as u,dt as d,ft as f,g as p,gr as m,hr as h,l as g,sr as _,u as v}from"./three.core-H9HhZSc1.js";import{t as y}from"./hero-DfezwGLN.js";import{a as b}from"./three.module-Tq7XGFHq.js";async function x(e=256){let r=t(4),i=7,s=()=>(i=i*16807%0x7fffffff)/0x7fffffff,c=e=>{let t=new Float32Array(e*e*3);for(let n=0;n<e*e;n++)t[n*3]=s(),t[n*3+1]=s(),t[n*3+2]=.65+.35*s();return(n,r)=>{let i=n*e,a=r*e,o=Math.floor(i),s=Math.floor(a),c=0;for(let n=-1;n<=1;n++)for(let r=-1;r<=1;r++){let l=(s+n+e)%e*e+(o+r+e)%e,u=o+r+t[l*3]-i,d=s+n+t[l*3+1]-a,f=1-(u*u+d*d)*1.25;f>0&&(c=Math.max(c,Math.sqrt(f)*t[l*3+2]))}return c}},l=c(13),u=c(31),p=c(61),m=new Float32Array(e*e),h=new Float32Array(e*e),g=new Uint8Array(e*e*4),v=e=>Math.max(0,Math.min(255,Math.round(e*255)));for(let t=0,n=0;t<e;t++,await r())for(let r=0;r<e;r++,n++){let i=(r+.5)/e,a=(t+.5)/e;m[n]=l(i,a)*.68+u(i,a)*.32,h[n]=u(i,a)*.45+p(i,a)*.55}for(let t=0,n=0;t<e;t++,await r())for(let r=0;r<e;r++,n++){let i=(t,n)=>m[(n+e)%e*e+(t+e)%e],a=e/2/32;g[n*4]=v(m[n]),g[n*4+1]=v(h[n]),g[n*4+2]=v(.5+.5*(i(r+1,t)-i(r-1,t))*a*.7),g[n*4+3]=v(.5+.5*(i(r,t+1)-i(r,t-1))*a*.7)}let y=new n(g,e,e,o,_);return y.wrapS=y.wrapT=a,y.minFilter=f,y.magFilter=d,y.generateMipmaps=!0,y.anisotropy=4,y.needsUpdate=!0,y.name=`valley-clumps`,y}function S(e,t){let n=e*e+t*t,r=Math.min(1,Math.max(0,(Math.sqrt(n)-2400)/1800));return n/149e5*r*r*(3-2*r)}var C=class{z0;zs;levels=[];constructor(e,t){this.z0=e,this.zs=t}add(e,t,n,r,i){this.levels.push({x0:e,y1:t,r:n/r,n:r,a:i})}height(e,t){for(let n of this.levels){let r=(e-n.x0)/n.r-.5,i=(t+n.y1)/n.r-.5;if(r<0||i<0||r>=n.n-1.001||i>=n.n-1.001)continue;let a=r|0,o=i|0,s=r-a,c=i-o,l=o*n.n+a,u=n.a;return this.z0+this.zs*((u[l]*(1-s)+u[l+1]*s)*(1-c)+(u[l+n.n]*(1-s)+u[l+n.n+1]*s)*c)-S(e,t)}return null}},w=()=>{if(e.walking)return new Promise(e=>requestAnimationFrame(e))},T=class{r;w;h;layers;internal;levels;tex=new i;handle;gl;target;constructor(e,t,n,r,i,a,o={}){this.r=e,this.w=t,this.h=n,this.layers=r,this.internal=i,this.levels=a;let s=this.gl=e.getContext(),c=this.target=r?s.TEXTURE_2D_ARRAY:s.TEXTURE_2D;this.handle=s.createTexture(),this.bind(),r?s.texStorage3D(c,a,i,t,n,r):s.texStorage2D(c,a,i,t,n);let l=o.linear!==!1;s.texParameteri(c,s.TEXTURE_MAG_FILTER,l?s.LINEAR:s.NEAREST),s.texParameteri(c,s.TEXTURE_MIN_FILTER,a>1?s.LINEAR_MIPMAP_LINEAR:l?s.LINEAR:s.NEAREST),s.texParameteri(c,s.TEXTURE_WRAP_S,s.CLAMP_TO_EDGE),s.texParameteri(c,s.TEXTURE_WRAP_T,s.CLAMP_TO_EDGE),s.texParameteri(c,s.TEXTURE_MAX_LEVEL,a-1);let u=s.getExtension(`EXT_texture_filter_anisotropic`);u&&o.aniso&&s.texParameterf(c,u.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(o.aniso,s.getParameter(u.MAX_TEXTURE_MAX_ANISOTROPY_EXT))),this.unbind(),this.tex.sourceTexture=this.handle}bind(){let e=this.r.state,t=this.gl;e.activeTexture(t.TEXTURE0),e.bindTexture(this.target,this.handle);let n=(n,r)=>e.pixelStorei?e.pixelStorei(n,r):t.pixelStorei(n,r);n(t.UNPACK_FLIP_Y_WEBGL,!1),n(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),n(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,t.NONE),n(t.UNPACK_ALIGNMENT,1),n(t.UNPACK_ROW_LENGTH,0),n(t.UNPACK_IMAGE_HEIGHT,0),n(t.UNPACK_SKIP_PIXELS,0),n(t.UNPACK_SKIP_ROWS,0),n(t.UNPACK_SKIP_IMAGES,0)}unbind(){this.r.state.unbindTexture()}put(e,t,n,r,i,a,o,s=0){let c=this.gl;this.bind(),this.layers?c.texSubImage3D(this.target,0,e,t,s,n,r,1,i,a,o):c.texSubImage2D(this.target,0,e,t,n,r,i,a,o),this.unbind()}compressed(e,t=0,n=0){let r=this.gl;this.bind();let i=e.format===o;e.mipmaps.slice(0,this.levels).forEach((e,a)=>{this.layers?i?r.texSubImage3D(this.target,a,0,0,0,e.width,e.height,this.layers,r.RGBA,r.UNSIGNED_BYTE,e.data):r.compressedTexSubImage3D(this.target,a,0,0,0,e.width,e.height,this.layers,this.internal,e.data):i?r.texSubImage2D(this.target,a,t>>a,n>>a,e.width,e.height,r.RGBA,r.UNSIGNED_BYTE,e.data):r.compressedTexSubImage2D(this.target,a,t>>a,n>>a,e.width,e.height,this.internal,e.data)}),this.unbind()}async rows(t,n,r,i,a=0){let o=e.walking?Math.max(64,Math.floor(12e5/(t*i.BYTES_PER_ELEMENT))):t;for(let s=0;s<t;s+=o){let c=Math.min(o,t-s);this.put(0,s,t,c,n,r,i.subarray(s*t,(s+c)*t),a),e.walking&&await w()}}async compressedSlow(t){if(!e.walking||t.format===1023)return this.compressed(t);let n=this.gl,r=Math.max(1,this.layers),i=0;for(let[e,a]of t.mipmaps.slice(0,this.levels).entries()){let t=Math.ceil(a.height/4),o=a.data.byteLength/r/t,s=Math.max(1,Math.floor(12e5/o));for(let c=0;c<r;c++)for(let r=0;r<t;r+=s){let l=Math.min(s,t-r),u=Math.min(l*4,a.height-r*4),d=a.data.subarray((c*t+r)*o,(c*t+r+l)*o);this.bind(),this.layers?n.compressedTexSubImage3D(this.target,e,0,r*4,c,a.width,u,1,this.internal,d):n.compressedTexSubImage2D(this.target,e,0,r*4,a.width,u,this.internal,d),this.unbind(),(i+=d.byteLength)>1e6&&(i=0,await w())}}}mips(){this.bind(),this.gl.generateMipmap(this.target),this.unbind()}dispose(){this.gl.deleteTexture(this.handle)}},E=class{w=[];next=0;wait=new Map;id=0;constructor(e){for(let t=0;t<e;t++){let e=new Worker(new URL(`/assets/decode.worker-ivfIfAcC.js`,``+import.meta.url),{type:`module`});e.onmessage=e=>{let t=this.wait.get(e.data.id);this.wait.delete(e.data.id),e.data.error?t.no(Error(e.data.error)):t.ok(e.data)},e.onerror=e=>{for(let t of this.wait.values())t.no(Error(`valley worker: `+e.message));this.wait.clear()},this.w.push(e)}}run(e,t){let n=++this.id;return new Promise((r,i)=>{this.wait.set(n,{ok:r,no:i}),this.w[this.next++%this.w.length].postMessage({...e,id:n},t)})}end(){this.w.forEach(e=>e.terminate())}},D=()=>{let e=new n(new Uint8Array([90,90,90,255]),1,1);return e.needsUpdate=!0,e},O=e=>Math.floor(Math.log2(e))+1,k=class{r;assets;index;uniforms;ground;hull=[];waiting=0;tex={};rows=new Int32Array(12);dirty=!1;pool=new E(3);tiles;constructor(e,t,n){this.r=e,this.assets=t,this.index=n,this.tiles=12288/n.tile,this.ground=new C(n.z0,n.zs);let r=n.levels,i=(e,t)=>new u(e[0],e[3],1/(e[2]-e[0]),(e[2]-e[0])/t),a={value:null};this.uniforms={vG0:{...a},vG12:{...a},vC0:{...a},vC1:{...a},vC2:{...a},vA0:{...a},vA12:{...a},vK0:{...a},vK1:{...a},vS:{...a},vM:{...a},vL:{value:[i(r.L0,6144),i(r.L1,4096),i(r.L2,4096)]},vHave:{value:this.rows},vNew:{value:new Int32Array(12)},vCome:{value:1},vShow:{value:0},vTrees:{value:new u(n.trees[0],n.trees[1],n.trees[2],n.trees[3])}}}url(e){return`valley/${e}?v=${this.index.stamp}`}forget(e){this.assets.forget?.(e)}async height(e,t){let n=await this.assets.bin(this.url(e+`.bin.z`));return this.pool.run({kind:`height`,buf:n,n:t,z0:this.index.z0,zs:this.index.zs},[n])}async picture(e){let t=(await this.assets.image(this.url(e),{mips:!1})).image;for(let t of[`${this.url(e)}|000`])this.forget(t);return t}async grey(e){let t=await this.assets.bin(this.url(e));return(await this.pool.run({kind:`grow`,buf:t,n:4096},[t])).out}async base(e){let t=this.r.getContext(),n=this.index.levels,r=this.tex,i=0,a=t=>t.then(t=>(e(++i/11),t));t.getExtension(`EXT_color_buffer_float`),t.getExtension(`EXT_color_buffer_half_float`),r.g12=new T(this.r,2048,2048,2,t.R16F,O(2048)),r.g0=new T(this.r,3072,3072,0,t.R16F,O(3072)),r.c0=new T(this.r,6144,6144,0,t.R8,O(6144)),r.c1=new T(this.r,4096,4096,0,t.R8,O(4096)),r.c2=new T(this.r,4096,4096,0,t.R8,O(4096)),r.m=new T(this.r,3072,1024,0,t.R8,1,{linear:!1});let o=a(this.grey(`c1.webp`)),s=a(this.grey(`c2.webp`)),c=this.picture(`m.webp`),l=Promise.all([a(this.height(`g0`,3072)),a(this.height(`g1`,2048)),a(this.height(`g2`,2048))]),u=(e,n,i,o,s=0)=>a(this.assets.ktx2(this.url(e))).then(async a=>{let c=a.image.width;i>>=s;for(let e=c;e>i;e>>=1)a.mipmaps=a.mipmaps.slice(1);i=Math.min(i,c);let l=new b(t,this.r.extensions).convert(a.format,a.colorSpace),u=a.format===1023?a.colorSpace===`srgb`?t.SRGB8_ALPHA8:t.RGBA8:l,d=r[n]=new T(this.r,i,i,o,u,Math.min(a.mipmaps.length,O(i)),{aniso:8});return await d.compressedSlow(a),this.forget(this.url(e)),a.dispose(),d}),d=u(`a12.ktx2`,`a12`,4096,2),f=Promise.all([u(`k0.ktx2`,`k0`,3072,0),u(`k1.ktx2`,`k1`,2048,0)]),p=u(`s.ktx2`,`s`,2048,12,1),m=a(this.assets.bin(this.url(`mesh.bin.z`))).then(e=>this.pool.run({kind:`mesh`,buf:e,head:this.index.mesh},[e])),[h,g,_]=await l;await r.g0.rows(3072,t.RED,t.HALF_FLOAT,h.h),await r.g12.rows(2048,t.RED,t.HALF_FLOAT,g.h,0),await r.g12.rows(2048,t.RED,t.HALF_FLOAT,_.h,1),r.g0.mips(),await w(),r.g12.mips(),this.ground.add(n.L0[0],n.L0[3],n.L0[2]-n.L0[0],3072,h.q),this.ground.add(n.L1[0],n.L1[3],n.L1[2]-n.L1[0],2048,g.q),this.ground.add(n.L2[0],n.L2[3],n.L2[2]-n.L2[0],2048,_.q);let v=await o,y=await s,x=await c;r.m.put(0,0,3072,1024,t.RED,t.UNSIGNED_BYTE,x),x.close(),await r.c1.rows(4096,t.RED,t.UNSIGNED_BYTE,v),await r.c2.rows(4096,t.RED,t.UNSIGNED_BYTE,y),r.c1.mips(),await w(),r.c2.mips(),await w(),this.seed(),await w(),await d,await f,await p,this.hull=(await m).out;let S=this.uniforms;S.vG0.value=r.g0.tex,S.vG12.value=r.g12.tex,S.vC0.value=r.c0.tex,S.vC1.value=r.c1.tex,S.vC2.value=r.c2.tex,S.vA12.value=r.a12.tex,S.vK0.value=r.k0.tex,S.vK1.value=r.k1.tex,S.vS.value=r.s.tex,S.vM.value=r.m.tex,S.vA0.value=D()}seed(){let e=this.index.levels,t=this.r.getContext(),n=this.r.state,r=(e.L0[0]-e.L1[0])/8,i=(e.L1[3]-e.L0[3])/8,a=(e.L0[2]-e.L0[0])/8,o=t.createFramebuffer(),s=t.createFramebuffer();n.bindFramebuffer(t.READ_FRAMEBUFFER,o),t.framebufferTexture2D(t.READ_FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,this.tex.c1.handle,0),n.bindFramebuffer(t.DRAW_FRAMEBUFFER,s),t.framebufferTexture2D(t.DRAW_FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,this.tex.c0.handle,0),t.blitFramebuffer(r,i,r+a,i+a,0,0,6144,6144,t.COLOR_BUFFER_BIT,t.LINEAR),n.bindFramebuffer(t.READ_FRAMEBUFFER,null),n.bindFramebuffer(t.DRAW_FRAMEBUFFER,null),n.bindFramebuffer(t.FRAMEBUFFER,null),t.deleteFramebuffer(o),t.deleteFramebuffer(s),this.r.setRenderTarget(this.r.getRenderTarget()),this.tex.c0.mips()}async fine(e){let t=this.r.getContext(),n=this.index.tile,[r,,,i]=this.index.levels.L0,a=this.tex,o=this.uniforms,s=new Set(this.index.canopy),c=new Set(this.index.colour),l=[...new Set([...s,...c])].map(e=>{let[t,a]=e.split(`_`).map(Number);return{n:e,c:t,r:a,x:r+(t+.5)*n,z:-(i-(a+.5)*n)}});this.waiting=s.size+c.size;let u=async(e,r)=>{try{if(r===`c`){let r=n/2,i=await this.picture(`c/${e.n}.webp`);a.c0.put(e.c*r,e.r*r,r,r,t.RED,t.UNSIGNED_BYTE,i),i.close(),this.dirty=!0}else{let r=this.url(`a/${e.n}.ktx2`),i=await this.assets.ktx2(r);if(!a.a0){let e=new b(t,this.r.extensions).convert(i.format,i.colorSpace);a.a0=new T(this.r,6144,6144,0,i.format===1023?t.SRGB8_ALPHA8:e,8,{aniso:8}),this.uniforms.vA0.value=a.a0.tex}i.mipmaps=i.mipmaps.slice(1),a.a0.compressed(i,e.c*n/2,e.r*n/2),this.forget(r),i.dispose(),this.rows[e.r]|=1<<e.c}}catch(t){console.warn(`[valley]`,r,e.n,t?.message??t)}this.waiting--};for(;l.length;){let t=e(),n=e=>Math.hypot(e.x-t.x,e.z-t.z)+(e.x<-1e3?0:5e3);l.sort((e,t)=>n(e)-n(t));let r=l.splice(0,18),i=o.vNew.value;o.vCome.value=0;for(let e of r)i[e.r]|=1<<e.c;let a=r.flatMap(e=>[...s.has(e.n)?[()=>u(e,`c`)]:[],...c.has(e.n)?[()=>u(e,`a`)]:[]]),d=async()=>{for(let e=a.shift();e;e=a.shift())await e()};await Promise.all([d(),d(),d(),d(),d(),d()]),this.flush();let f=performance.now();for(;;){let e=Math.min(1,(performance.now()-f)/2e3);if(o.vCome.value=e*e*(3-2*e),e>=1)break;await new Promise(e=>requestAnimationFrame(e))}i.fill(0)}this.pool.end()}last=0;flush(e=1/0){this.dirty&&e-this.last>.4&&(this.tex.c0.mips(),this.dirty=!1,this.last=e)}dispose(){Object.values(this.tex).forEach(e=>e.dispose()),this.pool.end()}},A=`
varying vec3 vP;
void main() { vP = position; gl_Position = projectionMatrix * (viewMatrix * vec4(position, 1.)); }`,j=`
#include <common>
varying vec3 vP;
uniform highp sampler2D vG0, vC0, vC1, vC2, vM; uniform sampler2D vN; uniform highp sampler2DArray vG12;
uniform sampler2D vA0, vK0, vK1, vFar; uniform sampler2DArray vA12, vS;
uniform vec4 vL[3], vTrees, vFarK; uniform int vHave[12], vNew[12]; uniform float vCome, vShow, uFrame;     // tiles on their way in, and how far they are: 1 when none is
uniform vec3 uSunDir, uSunE, uSkyE, uMoonDir, uMoonE; uniform vec4 uSeason; uniform float uLeaf, uSnow, uWet, uTime;
uniform float uPix; uniform int uDbg; uniform mat4 projectionMatrix; uniform vec3 vKeyDir, vKeyE;

float valleyDrop(vec2 p) { float d2 = dot(p, p), t = clamp((sqrt(d2) - 2400.) / 1800., 0., 1.); return d2 / 14.9e6 * t * t * (3. - 2. * t); }


// ------------------------------------------------------------------------------------------------ maps. p = east, north
int LV; float LODG, LODC, LODN;                 // level and mips used by this pixel
bool FINE;                                      // close enough for clumps of leaves
vec2 uvL(vec2 p) { vec4 l = vL[LV]; return vec2(p.x - l.x, l.y - p.y) * l.z; }
float ground(vec2 p) { vec2 u = uvL(p); return 240. + (LV == 0 ? textureLod(vG0, u, LODG).r : textureLod(vG12, vec3(u, float(LV - 1)), LODG).r); }
float groundL(vec2 p, float lod) { vec2 u = uvL(p); return 240. + (LV == 0 ? textureLod(vG0, u, lod).r : textureLod(vG12, vec3(u, float(LV - 1)), lod).r); }
const float CLUMP = 40.;
bool coming(vec2 u) { ivec2 t = ivec2(floor(u * 12.)); return t.x >= 0 && t.y >= 0 && t.x < 12 && t.y < 12 && (vNew[t.y] >> t.x & 1) == 1; }
/** The 2 m canopy; while a group of tiles comes in, it grows out of the 8 m one. */
float nearCanopy(vec2 p, vec2 u, float lod) { float f = textureLod(vC0, u, lod).r; if (vCome < 1. && coming(u)) f = mix(textureLod(vC1, vec2(p.x - vL[1].x, vL[1].y - p.y) * vL[1].z, max(lod - 2., 0.)).r, f, vCome); return f; }
float rawCanopy(vec2 p, float lod) { vec2 u = uvL(p); return 51. * (LV == 0 ? nearCanopy(p, u, lod) : LV == 1 ? textureLod(vC1, u, lod).r : textureLod(vC2, u, lod).r); }
/** Measured height of trees and houses, with clumps of leaves on the crowns when the eye is near enough. */
float canopyL(vec2 p, float lod) { float c = rawCanopy(p, lod); if (FINE && lod < 1.01) c += (textureLod(vN, p / CLUMP, LODN).r - .52) * 2.2 * smoothstep(2., 6., c); return c; }
/** Nothing within one cell of p stands higher than this above the ground at p. */
float reach(vec2 p) { vec2 u = uvL(p); if (min(u.x, u.y) < 0. || max(u.x, u.y) >= 1.) return 51.; return 51. * texelFetch(vM, ivec2(u * 1024.) + ivec2(LV * 1024, 0), 0).r; }
bool planted(vec2 p) { return p.x > vTrees.x && p.y > vTrees.y && p.x < vTrees.z && p.y < vTrees.w; }     // here the trees are real ones, drawn elsewhere
float canopy(vec2 p) { float c = canopyL(p, LODC); return planted(p) ? 0. : c; }
bool have(vec2 p) { ivec2 t = ivec2(floor(uvL(p) * 12.)); return LV == 0 && t.x >= 0 && t.y >= 0 && t.x < 12 && t.y < 12 && (vHave[t.y] >> t.x & 1) == 1; }

vec3 autumnAt(vec2 p, vec2 gx, vec2 gy, float lod) {
  vec2 u = uvL(p); float k = vL[LV].z; gx = vec2(gx.x, -gx.y) * k; gy = vec2(gy.x, -gy.y) * k;
  bool part = LV == 0 && vCome < 1. && coming(u); vec3 fine; if (have(p)) { fine = textureGrad(vA0, u, gx, gy).rgb; if (!part) return fine; } else part = false;
  vec2 q = LV == 0 ? vec2(p.x - vL[1].x, vL[1].y - p.y) * vL[1].z : u; float s = LV == 0 ? vL[1].z / k : 1.;
  vec3 far = textureGrad(vA12, vec3(q, LV == 2 ? 1. : 0.), gx * s, gy * s).rgb; return part ? mix(far, fine, vCome) : far;
}
vec3 kindAt(vec2 p) { return LV == 0 ? textureLod(vK0, uvL(p), max(LODC - 1., 0.)).rgb : textureLod(vK1, vec2(p.x - vL[1].x, vL[1].y - p.y) * vL[1].z, max(LODC - 1., 0.)).rgb; }
vec3 seasonAt(vec2 p, float layer) { bool far = LV == 2; vec4 l = far ? vL[2] : vL[1]; return textureLod(vS, vec3(vec2(p.x - l.x, l.y - p.y) * l.z, layer + (far ? 6. : 0.)), 0.).rgb; }

// ------------------------------------------------------------------------------------------------ light
float topAt(vec2 p) { return ground(p) + canopyL(p, LODC); }
vec3 normalAt(vec2 p, float e) { return normalize(vec3(topAt(p - vec2(e, 0.)) - topAt(p + vec2(e, 0.)), topAt(p - vec2(0., e)) - topAt(p + vec2(0., e)), 2. * e)); }
vec3 groundNormal(vec2 p, float e) { float l = max(LODG, log2(e / (vL[LV].w * 2.))); return normalize(vec3(groundL(p - vec2(e, 0.), l) - groundL(p + vec2(e, 0.), l), groundL(p - vec2(0., e), l) - groundL(p + vec2(0., e), l), 2. * e)); }
float openness(vec2 p, float h) { return clamp(1. - .045 * max(canopyL(p, LODC + 2.) - h, 0.) - .022 * max(canopyL(p, LODC + 4.) - h, 0.), .22, 1.); }
/** Crowns, hedges and buildings between here and the sun. */
float shadow(vec3 q, float tx) {
  vec3 s = vec3(vKeyDir.x, -vKeyDir.z, vKeyDir.y); float hz = max(length(s.xy), .08); s /= hz;
  float d = max(tx, 2.), t = d * .75, v = 1., keep = LODC;
  for (int i = 0; i < 12; i++) {
    vec3 r = q + s * t; float c = r.z - ground(r.xy); if (c > 42.) break;
    v = min(v, (c - canopyL(r.xy, LODC)) / (.9 + t * .035) + 1.); if (v <= 0.) { v = 0.; break; }
    t += d; d *= 1.22; LODC += .16;
  }
  LODC = keep; return clamp(v, 0., 1.);
}

struct Spot { vec3 q; float h; float tree; };
float grey(vec3 c) { return dot(c, vec3(.3, .55, .15)); }
vec3 around(vec2 p) { vec4 l = LV == 2 ? vL[2] : vL[1]; return textureLod(vA12, vec3(vec2(p.x - l.x, l.y - p.y) * l.z, LV == 2 ? 1. : 0.), 3.).rgb; }      // mean colour of the neighbourhood
vec3 lit(Spot s, vec3 rd, float fp, float tx) {
  vec2 p = s.q.xy; vec4 S = uSeason; vec3 sun = vec3(vKeyDir.x, -vKeyDir.z, vKeyDir.y), col, n; float w = 0., ao = openness(p, s.h), up = 1., deep = 1.;
  if (s.tree > .5) {
    // The flank of a crown has the colour of the crown, not of the thin ring where the map drops to the ground.
    n = normalAt(p, FINE ? 1.4 : tx); vec2 g = -n.xy / max(n.z, .04); float steep = smoothstep(.9, 3.5, length(g)); vec2 pc = p + normalize(g + 1e-5) * steep * 2.4;
    float r = fp * exp2(steep * (FINE ? 1.8 : .6)); vec3 A = autumnAt(pc, vec2(r, 0.), vec2(0., r), 0.), K = kindAt(pc); float ev = K.r;
    vec3 other = seasonAt(p, 0.) * S.x + seasonAt(p, 2.) * S.y + seasonAt(p, 4.) * S.w; other *= mix(1., clamp(grey(A) / max(grey(around(p)), .004), .5, 1.8), .5);
    col = A * S.z + other; col = mix(col, min(A, vec3(.07, .075, .04)) * vec3(.9, 1.05, 1.), ev * (1. - S.z));
    if (FINE) {     // clumps of leaves: lumps that catch the light on top and are dark underneath
      float k = 1. - smoothstep(2.4, 4., fp); vec3 an = pow(abs(n), vec3(2.)); an /= an.x + an.y + an.z; vec3 u = s.q / CLUMP * 1.35;
      vec4 t = textureLod(vN, u.xy, LODN), a = textureLod(vN, u.yz + .37, LODN), b = textureLod(vN, u.xz + .71, LODN), N = t * an.z + a * an.x + b * an.y;
      vec3 bump = vec3((t.b - .5) * an.z + (b.b - .5) * an.y, (t.a - .5) * an.z + (a.b - .5) * an.x, (a.a - .5) * an.x + (b.a - .5) * an.y); n = normalize(n - bump * 1.9 * k);
      col *= mix(1., .62 + .76 * N.g, k); ao *= mix(1., .45 + .95 * N.r, k);
    }
    float rel = clamp(s.h / max(max(canopyL(pc, LODC + 1.), canopyL(p, LODC)), 2.), 0., 1.); ao *= mix(.32, 1., smoothstep(.05, .85, rel)); deep = mix(.45, 1., smoothstep(.1, .8, rel));      // low branches stand in the shade of the crown
    w = .35; up = mix(.16, .3, ev);
  } else {
    n = groundNormal(p, max(8., fp)); float nv = max(-dot(rd, n), .06); vec2 along = normalize(rd.xy + 1e-5), across = vec2(-along.y, along.x);
    vec3 A = autumnAt(p, across * fp, along * min(fp / nv, fp * 16.), 0.), K = kindAt(p), other = seasonAt(p, 1.) * S.x + seasonAt(p, 3.) * S.y + seasonAt(p, 5.) * S.w;
    other *= mix(1., clamp(grey(A) / max(grey(around(p)), .004), .5, 1.8), .6); col = A * S.z + mix(other, A * (1. - S.z), K.g);
  }
  float nl = clamp((dot(n, sun) + w) / (1. + w), 0., 1.), v = nl > 0. ? shadow(s.q + vec3(0., 0., .15 + .5 * s.tree), tx) : 0.;
  col = mix(col, vec3(.8, .83, .88), uSnow * up);
  vec3 E = vKeyE * nl * v * deep + uSkyE * ao * (.55 + .45 * n.z) + (vKeyE * max(vKeyDir.y, 0.) + uSkyE) * .05 * ao;
  return col * E * RECIPROCAL_PI;
}

layout(location = 0) out highp vec4 outColor;
#ifdef VALLEY_EARLY   // the spot found always lies behind the hull
  #ifdef USE_REVERSED_DEPTH_BUFFER
    layout(depth_less) out highp float gl_FragDepth;
  #else
    layout(depth_greater) out highp float gl_FragDepth;
  #endif
#endif
void main() {
  // The land comes in after the first picture, out of the haze: dot by dot, evened out over the frames.
  if (vShow < 1. && fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * float(uFrame), vec2(.06711056, .00583715)))) >= vShow) {
    outColor = vec4(0., 0., 0., 1.);
    #ifdef USE_REVERSED_DEPTH_BUFFER
      gl_FragDepth = 0.;
    #else
      gl_FragDepth = 1.;
    #endif
    return; }
  vec3 r = vP - cameraPosition; float dist = length(r); vec3 rd = vec3(r.x, -r.z, r.y) / dist; vec2 p0 = vec2(vP.x, -vP.z); float z0 = vP.y + valleyDrop(p0);
  // level of the maps: the 12 km square, the 33 km square, the rest. Near each edge the finer one has faded to the resolution of the next.
  vec2 a = p0 - vec2(vL[0].x, vL[0].y - 1. / vL[0].z), b = vec2(vL[0].x + 1. / vL[0].z, vL[0].y) - p0; float e0 = min(min(a.x, a.y), min(b.x, b.y));
  a = p0 - vec2(vL[1].x, vL[1].y - 1. / vL[1].z); b = vec2(vL[1].x + 1. / vL[1].z, vL[1].y) - p0; float e1 = min(min(a.x, a.y), min(b.x, b.y));
  LV = e0 > 60. ? 0 : e1 > 200. ? 1 : 2; float edge = LV == 0 ? 2. * (1. - smoothstep(80., 1100., e0)) : LV == 1 ? 2. * (1. - smoothstep(250., 3500., e1)) : 0.;
  float tx0 = LV == 0 ? 2. : LV == 1 ? 8. : 32., fp = dist * uPix; LODC = max(log2(fp / tx0), edge); LODC = max(LODC, 0.); LODG = max(LODC - 1., 0.); float tx = tx0 * exp2(LODC);
  FINE = LV == 0 && fp < 4.; LODN = max(log2(fp * 256. / CLUMP), 0.);
  // along the ray: long steps where nothing can be in the way, short ones close to crowns, then halving until the spot is found
  float base = max(tx, 2.6) * .9, cell = (LV == 0 ? 12. : LV == 1 ? 32. : 128.) * .95 / max(length(rd.xy), .05), t = 0., was = 0.; vec3 q; Spot s; bool hit = false; int used = 0;
  for (int i = 0; i < STEPS; i++) {
    used = i;
    q = vec3(p0, z0) + rd * t; float g = ground(q.xy), c = canopy(q.xy), h = q.z - g;
    if (h < c) { hit = true; break; }
    if (h > 60.) break;
    float free = (h - reach(q.xy)) / max(-rd.z, .004); was = t; t += free > base ? min(free, cell) : max(base, (h - c) * .4);
  }
  if (!hit) { if (rd.z > -.002 || q.z - ground(q.xy) > 60.) {   // nothing here: leave the pixel to the sky. No discard, it would switch the early depth test off.
    outColor = vec4(0., 0., 0., 1.);
    #ifdef USE_REVERSED_DEPTH_BUFFER
      gl_FragDepth = 0.;
    #else
      gl_FragDepth = 1.;
    #endif
    return; } }
  else if (t > 0.) for (int i = 0; i < 6; i++) { float m = .5 * (was + t); q = vec3(p0, z0) + rd * m; if (q.z - ground(q.xy) < canopy(q.xy)) t = m; else was = m; }
  q = vec3(p0, z0) + rd * t; s.q = q; s.h = max(q.z - ground(q.xy), 0.); float c = canopy(q.xy); s.tree = c > 1.2 && s.h > .15 ? 1. : 0.;
  vec3 col = lit(s, rd, fp, tx);
  vec3 sc = vec3(q.x, q.z - valleyDrop(q.xy), -q.y); vec4 cp = projectionMatrix * (viewMatrix * vec4(sc, 1.));
  #ifdef USE_REVERSED_DEPTH_BUFFER
    gl_FragDepth = cp.z / cp.w;
  #else
    gl_FragDepth = cp.z / cp.w * .5 + .5;
  #endif
  if (uDbg == 1) col = uSkyE * vec3(float(used) / float(STEPS), hit ? .2 : 0., hit ? 0. : 1.); if (uDbg == 2) col = uSkyE * (LV == 0 ? vec3(.5, 0., 0.) : LV == 1 ? vec3(0., .5, 0.) : vec3(0., 0., .5)) * (s.tree + .3); if (uDbg == 3) col = autumnAt(q.xy, vec2(fp, 0.), vec2(0., fp), 0.) * (uSkyE + uSunE) * .3; if (uDbg == 4) col = uSkyE * (normalAt(q.xy, tx) * .5 + .5) * .5;
  outColor = vec4(col, 1.);
}`;function M(e,t,r,i=!1){let a=new n(new Uint8Array([255,255,255,255]),1,1);a.needsUpdate=!0;let o=new c({name:`valley`,glslVersion:l,vertexShader:A,fragmentShader:j,defines:{STEPS:96,...i?{VALLEY_EARLY:``}:{}},uniforms:{...e,...t,uPix:{value:.001},uDbg:{value:0},vKeyDir:{value:new m(0,1,0)},vKeyE:{value:new p},vN:{value:r},vFar:{value:a},vFarK:{value:new u}}});return o.toneMapped=!1,o}var N=[-8,330,66,357];function P(t){return t.flags.get(`valley`)===`all`?Promise.resolve():new Promise(n=>{let r=NaN,i=0,a=0,o=setInterval(()=>{let s=t.camera.position,c=s.x,l=-s.z,u=performance.now()/1e3,d=Math.max(.05,u-a),f=(c-r)/d,p=(l-i)/d;if(r=c,i=l,a=u,!e.walking)return;let m=(e,t)=>e<0||t>.3&&e/t<40;(s.y>258||y.ride||m(c-N[0],-f)||m(N[1]-c,f)||m(l-N[2],-p)||m(N[3]-l,p))&&(clearInterval(o),n())},500)})}var F,I,L,R=new h,z={name:`valley`,async load(e,n){let i=await e.assets.json(`valley/index.json`),a=F=new k(e.renderer,e.assets,i),o=e.renderer.getContext(),c=!!o.getExtension(`EXT_conservative_depth`);if(c){let e=o.shaderSource;o.shaderSource=(t,n)=>e.call(o,t,n.includes(`VALLEY_EARLY`)?n.replace(`#version 300 es`,`#version 300 es
#extension GL_EXT_conservative_depth : require`):n)}await a.base(n);let l=t(4);I=M(e.globals,a.uniforms,await x(),c),L=new r,L.name=`valley`,I.uniforms.uDbg.value=+(e.flags.get(`vdbg`)??0);for(let[e,t]of a.hull.entries()){await l();let n=new v;n.setAttribute(`position`,new g(t.pos,3)),n.setIndex(new g(t.idx,1)),n.computeBoundingSphere();let r=new s(n,I);r.name=`valley-`+e,r.matrixAutoUpdate=!1,r.renderOrder=40,L.add(r)}e.scene.add(L);let u=i.core;e.addGround((e,t)=>{if(e>u[0]&&e<u[2]&&-t>u[1]&&-t<u[3])return null;let n=a.ground.height(e,t);return n===null?null:{y:n,surface:`grass`}},{base:!0}),P(e).then(()=>a.fine(()=>e.camera.position)).catch(e=>console.warn(`[valley]`,e)),globalThis.__valley={store:F,material:I,group:L}},update(t,n){if(F&&L?.parent===t.scene){let t=F.uniforms.vShow;t.value=e.walking?Math.min(1,t.value+n/1.6):1}let r=t.globals,i=I.uniforms,a=t.camera;F.flush(performance.now()/1e3),t.renderer.getDrawingBufferSize(R),i.uPix.value=2*Math.tan(a.fov*Math.PI/360)/R.y;let o=r.uSunE.value.g*Math.max(r.uSunDir.value.y,0)>=(r.uMoonE?.value.g??0)*Math.max(r.uMoonDir.value.y,0);i.vKeyDir.value.copy(o?r.uSunDir.value:r.uMoonDir.value),i.vKeyE.value.copy(o?r.uSunE.value:r.uMoonE.value)},pending(){return F?.waiting??0},dispose(){F?.dispose()}};export{z as default};