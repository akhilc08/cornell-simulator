import{a as e,i as t,n,r,u as i}from"./uploads-9c041805.js";import{Ct as a,G as o,I as s,Ot as c,Qt as l,St as u,_r as d,gr as f,l as p,s as m,u as h,xt as g,yt as _}from"./three.core-H9HhZSc1.js";import{MATERIAL_GLSL as v,materialSet as y}from"./arch-material-CGM8vIWf.js";import{r as ee}from"./ground-data-C6E5SYiy.js";import{r as b,t as x}from"./ahead-Bqy40ePe.js";import{i as S,t as C}from"./grass-ground-B2yDjn3X.js";import{n as w,t as te}from"./cut-CldUtYiB.js";import{a as ne,l as T}from"./near-BQzXT89S.js";import{t as E}from"./hero-DfezwGLN.js";var D={low:{r:[90,130,300,420],cap:[12,20]},medium:{r:[140,190,420,560],cap:[20,30]},high:{r:[210,290,640,820],cap:[36,54]},ultra:{r:[280,380,820,1050],cap:[36,54]}},re=36,ie={36492:36493,37808:37840,37492:37493,37496:37497,36196:37493,33776:35916,33777:35917,33778:35918,33779:35919},O=class{r;layers;internal;levels;size;tex=new s;handle;gl;constructor(e,t,n,r,i=512,a={linear:!0}){this.r=e,this.layers=t,this.internal=n,this.levels=r,this.size=i;let o=this.gl=e.getContext(),s=o.TEXTURE_2D_ARRAY;this.handle=o.createTexture(),this.bind(),o.texStorage3D(s,r,n,i,i,t),o.texParameteri(s,o.TEXTURE_MAG_FILTER,a.linear?o.LINEAR:o.NEAREST),o.texParameteri(s,o.TEXTURE_MIN_FILTER,r>1?o.LINEAR_MIPMAP_LINEAR:a.linear?o.LINEAR:o.NEAREST);let c=a.repeat?o.REPEAT:o.CLAMP_TO_EDGE;o.texParameteri(s,o.TEXTURE_WRAP_S,c),o.texParameteri(s,o.TEXTURE_WRAP_T,c),o.texParameteri(s,o.TEXTURE_MAX_LEVEL,r-1);let l=o.getExtension(`EXT_texture_filter_anisotropic`);l&&a.aniso&&o.texParameterf(s,l.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(a.aniso,o.getParameter(l.MAX_TEXTURE_MAX_ANISOTROPY_EXT))),this.unbind(),this.tex.sourceTexture=this.handle}bind(){let e=this.r.state,t=this.gl;e.activeTexture(t.TEXTURE0),e.bindTexture(t.TEXTURE_2D_ARRAY,this.handle);let n=(n,r)=>e.pixelStorei?e.pixelStorei(n,r):t.pixelStorei(n,r);n(t.UNPACK_FLIP_Y_WEBGL,!1),n(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),n(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,t.NONE),n(t.UNPACK_ALIGNMENT,4),n(t.UNPACK_ROW_LENGTH,0),n(t.UNPACK_IMAGE_HEIGHT,0),n(t.UNPACK_SKIP_PIXELS,0),n(t.UNPACK_SKIP_ROWS,0),n(t.UNPACK_SKIP_IMAGES,0)}unbind(){this.r.state.unbindTexture()}image(e,t){let n=this.gl;this.bind(),n.texSubImage3D(n.TEXTURE_2D_ARRAY,0,0,0,e,this.size,this.size,1,n.RGBA,n.UNSIGNED_BYTE,t),this.unbind()}data(e,t,n=0){let r=this.gl,i=Math.max(1,this.size>>n);this.bind(),r.texSubImage3D(r.TEXTURE_2D_ARRAY,n,0,0,e,i,i,1,r.RGBA,r.UNSIGNED_BYTE,t),this.unbind()}finest(e){this.bind(),this.gl.texParameterf(this.gl.TEXTURE_2D_ARRAY,this.gl.TEXTURE_MIN_LOD,e),this.unbind()}compressed(e,t,n=0){let r=this.gl;this.bind(),t.mipmaps.slice(0,this.levels-n).forEach((i,a)=>{let o=a+n;t.format===1023?r.texSubImage3D(r.TEXTURE_2D_ARRAY,o,0,0,e,i.width,i.height,1,r.RGBA,r.UNSIGNED_BYTE,i.data):r.compressedTexSubImage3D(r.TEXTURE_2D_ARRAY,o,0,0,e,i.width,i.height,1,this.internal,i.data)}),this.unbind()}mips(){let e=this.gl;this.bind(),e.generateMipmap(e.TEXTURE_2D_ARRAY),this.unbind()}dispose(){this.gl.deleteTexture(this.handle)}},ae=class{r;assets;index;dir;heightAt;uniforms;surf;alb=null;pages=new Map;free=[[],[]];flight=0;table;base=[0,672,840];frame=0;want=0;reach=D.high;broken=new Set;extra;constructor(e,t,n,r,a,o){this.r=e,this.assets=t,this.index=n,this.dir=r,this.heightAt=a;let s=e.getContext();this.extra=132,this.surf=new O(e,132+o,s.RGBA8,1);for(let e=35;e>=0;e--)this.free[0].push(e);for(let e=53;e>=0;e--)this.free[1].push(re+e);let c=this.base[2]+42;this.table=new Uint32Array(Math.ceil(c/8)*4).fill(0xff00ff),this.uniforms={uGSurf:{value:this.surf.tex},uGAlb:{value:null},uGPage:{value:this.table},uGEye:{value:new f},uGRange:{value:new d(...this.reach.r)},uGMask:{value:0}},i(this.uniforms)}get store(){return this.surf}setQuality(e){this.reach=D[e],this.uniforms.uGRange.value.set(...this.reach.r)}async mask(e,t,n=!1){let r=n?0:this.assets.small?.(t)??0,i=512>>r;r&&(this.blurred.push([e,t]),t=`first/`+t);let a=await this.assets.image(t,{mips:!1}),o=a.image;for(let t=0;t<3;t++)for(let a=0;a<4;a++){let s=await createImageBitmap(o,a*i,t*i,i,i,{colorSpaceConversion:`none`,premultiplyAlpha:`none`,...r?{resizeWidth:512,resizeHeight:512,resizeQuality:`medium`}:{}});this.surf.image(this.extra+e*12+t*4+a,s),s.close(),n&&await new Promise(e=>requestAnimationFrame(e))}o.close?.(),a.dispose(),this.assets.forget?.(t+`|00false`),this.uniforms.uGMask.value|=1<<e}blurred=[];async masks(){for(let[e,t]of this.blurred.splice(0))await this.mask(e,t,!0)}async loadBase(e){let t=this.index.levels[2],n=[],r=0;for(let i=0;i<t.ny;i++)for(let a=0;a<t.nx;a++){let o={key:`2/${a}_${i}`,L:2,ix:a,jz:i,layer:90+i*t.nx+a,fade:1,ready:!1,dist:0,used:0};this.pages.set(o.key,o),n.push(this.fetch(o).then(()=>{o.fade=1,this.write(o),e(++r/42)}))}await Promise.all(n)}low=new Set;down=0;async sharpen(e){if(!this.down)return;let n=[...this.low].sort((e,t)=>e.L-t.L||e.dist-t.dist),r=async()=>{for(let t=n.shift();t;t=n.shift())this.pages.get(t.key)===t&&await this.fetch(t,!0),await e()};await Promise.all([r(),r(),r(),r()]),this.low.clear();let i=this.down;this.down=0,await t(e=>this.alb?.finest(i*(1-e)),1.6)}async small(e){if(e.width>=512)return e;let t=await createImageBitmap(e,{resizeWidth:512,resizeHeight:512,resizeQuality:`pixelated`,colorSpaceConversion:`none`,premultiplyAlpha:`none`});return e.close(),t}async fetch(e,t=!1){let n=this.index.levels[e.L],r=`${e.L}/${e.ix}_${n.ny-1-e.jz}`;this.flight++;try{let n=this.assets,i=`${this.dir.surf}/${r}.webp`,a=`${this.dir.albedo}/${r}.ktx2`,o=t?0:n.small?.(i)??0,s=t?0:n.small?.(a)??0,[c,l]=await Promise.all([this.assets.image((o?`first/`:``)+i,{mips:!1}),this.assets.ktx2((s?`first/`:``)+a)]);o&&(c.image=await this.small(c.image)),this.alb??=this.makeAlbedo(l,s),s&&(this.low.add(e),this.down<s&&(this.down=s,this.alb.finest(s))),this.pages.get(e.key)===e&&(this.surf.image(e.layer,c.image),this.alb.compressed(e.layer,l,s),e.ready=!0),c.image?.close?.(),c.dispose(),l.dispose();for(let e of[``,`first/`])n.forget?.(e+a),n.forget?.(e+i+`|000`),n.forget?.(e+i+`|00false`)}catch(t){this.broken.add(e.key),console.warn(`[terrain]`,t.message)}finally{this.flight--}}makeAlbedo(e,t=0){let n=this.r.getContext(),r=e.format===l,i=new O(this.r,132,r?n.SRGB8_ALPHA8:ie[e.format]??e.format,Math.min(10,e.mipmaps.length+t),512,{linear:!0,aniso:8});return this.uniforms.uGAlb.value=i.tex,i}write(e){let t=this.index.levels[e.L],n=this.base[e.L]+e.jz*t.nx+e.ix,r=e.ready?e.layer|Math.round(e.fade*255)<<8:255,i=(n&1)*16;this.table[n>>1]=this.table[n>>1]&~(65535<<i)|r<<i}dist(e,t,n,r){let i=-1500+t*e.size,a=-1500+n*e.size,o=Math.max(i-r.x,0,r.x-i-e.size),s=Math.max(a-r.z,0,r.z-a-e.size),c=this.index.tiles[`${e.id}/${t}_${e.ny-1-n}`],l=c?[c[0],c[1]]:(e=>[e,e])(this.heightAt(i+e.size/2,a+e.size/2)),u=Math.max(l[0]-r.y,0,r.y-l[1]);return Math.hypot(o,u,s)}update(t,n){this.frame++,this.uniforms.uGEye.value.copy(t),this.want=0;for(let r of[0,1]){let i=this.index.levels[r],a=this.reach.r[r?3:1],o=this.reach.cap[r],s=[],c=Math.max(0,Math.floor((t.x+1500-a)/i.size)),l=Math.min(i.nx-1,Math.floor((t.x+1500+a)/i.size)),u=Math.max(0,Math.floor((t.z+1500-a)/i.size)),d=Math.min(i.ny-1,Math.floor((t.z+1500+a)/i.size));for(let e=u;e<=d;e++)for(let n=c;n<=l;n++){let r=this.dist(i,n,e,t);b.speed>3&&(r=Math.min(r,this.dist(i,n,e,x)+8)),r<a&&s.push([r,n,e])}s.sort((e,t)=>e[0]-t[0]),s.length=Math.min(s.length,o);for(let[t,i,a]of s){let o=`${r}/${i}_${a}`,s=this.pages.get(o);if(!this.broken.has(o)){if(s)s.ready||this.want++;else{if(this.want++,this.flight>=(e.walking?8:90))continue;let n=this.free[r].pop();if(n===void 0){let e=null;for(let t of this.pages.values())t.L===r&&t.used<this.frame-2&&(!e||t.used<e.used||t.used===e.used&&t.dist>e.dist)&&(e=t);if(!e)continue;this.pages.delete(e.key),n=e.layer,e.ready=!1,this.write(e)}s={key:o,L:r,ix:i,jz:a,layer:n,fade:0,ready:!1,dist:t,used:this.frame},this.pages.set(o,s),this.fetch(s)}s.used=this.frame,s.dist=t,s.ready&&s.fade<1&&(s.fade=e.walking?Math.min(1,s.fade+Math.max(n,1/60)*3):1,this.write(s),s.fade<1&&this.want++)}}}}pending(){return this.want}dispose(){this.surf.dispose(),this.alb?.dispose()}},oe=`
#ifndef GROUND_PAGES_GLSL
#define GROUND_PAGES_GLSL
uniform highp sampler2DArray uGSurf, uGAlb;
uniform uvec4 uGPage[111];
uniform vec3 uGEye; uniform vec4 uGRange; uniform int uGMask;
/** Layer and fade of a tile (x = layer or -1, y = fade), and the texel position in it (zw). */
vec4 gPage(int L, vec2 xz) {
  float size = L == 0 ? 125. : L == 1 ? 250. : 500.; int nx = L == 0 ? 28 : L == 1 ? 14 : 7, ny = L == 0 ? 24 : L == 1 ? 12 : 6, base = L == 0 ? 0 : L == 1 ? 672 : 840;
  vec2 q = (xz + 1500.) / size; ivec2 c = clamp(ivec2(floor(q)), ivec2(0), ivec2(nx - 1, ny - 1)); int i = base + c.y * nx + c.x;
  uint e = (uGPage[i >> 3][(i >> 1) & 3] >> uint((i & 1) * 16)) & 0xffffu; uint l = e & 255u;
  return vec4(l == 255u ? -1. : float(l), l == 255u ? 0. : float(e >> 8) / 255., clamp(q - vec2(c), 0., 1.) * 500. + 6.);
}
vec3 gAlbAt(vec4 p, float px, vec2 dx, vec2 dy) { float k = 1. / (px * 512.); return textureGrad(uGAlb, vec3(p.zw / 512., p.x), dx * k, dy * k).rgb; }
/** Albedo of the ground from the aerial survey, linear. D: metres to the eye. dx, dy: screen derivatives of xz. */
vec3 gAlbedo(vec2 xz, float D, vec2 dx, vec2 dy) {
  vec4 p; vec3 c = vec3(0.); float left = 1., w = 1. - smoothstep(uGRange.x, uGRange.y, D);
  if (w > 0.) { p = gPage(0, xz); w *= p.y; if (w > 0.) { c += w * gAlbAt(p, .25, dx, dy); left -= w; } }
  if (left > .003) { w = 1. - smoothstep(uGRange.z, uGRange.w, D); if (w > 0.) { p = gPage(1, xz); w *= p.y * left; if (w > 0.) { c += w * gAlbAt(p, .5, dx, dy); left -= w; } } }
  if (left > .003) { p = gPage(2, xz); c += left * gAlbAt(p, 1., dx, dy); }
  return c;
}
/** Whole-campus masks, see geo/ground-look/masks.py. set 0: colour of fallen leaves (square root) and how many; set 1: canopy, evergreen share, hollows, oak share. */
vec4 gMask(int set, vec2 xz) {
  if ((uGMask & (1 << set)) == 0) return vec4(0.);
  vec2 q = (xz + 1500.) / 1000., c = clamp(floor(q), vec2(0.), vec2(3., 2.)); return textureLod(uGSurf, vec3(((q - c) * 500. + 6.) / 512., float(132 + set * 12) + c.y * 4. + c.x), 0.);
}
struct GSurf { int a, b; float d; vec2 n; };   // class here, class across the nearest edge, metres to that edge (2.55 at most), direction from the edge into this class
/** What the ground is made of at xz. */
GSurf gSurf(vec2 xz, float D) {
  int L = 2; vec4 p = vec4(-1.);
  if (D < mix(uGRange.x, uGRange.y, .5)) { p = gPage(0, xz); if (p.y > .5) L = 0; }
  if (L == 2 && D < mix(uGRange.z, uGRange.w, .5)) { p = gPage(1, xz); if (p.y > .5) L = 1; }
  if (L == 2) p = gPage(2, xz);
  float px = L == 0 ? .25 : L == 1 ? .5 : 1.;
  vec2 t = p.zw - .5; ivec2 i = ivec2(floor(t)); vec2 f = t - vec2(i); int l = int(p.x + .5);
  vec3 s0 = texelFetch(uGSurf, ivec3(i, l), 0).rgb * 255., s1 = texelFetch(uGSurf, ivec3(i + ivec2(1, 0), l), 0).rgb * 255., s2 = texelFetch(uGSurf, ivec3(i + ivec2(0, 1), l), 0).rgb * 255., s3 = texelFetch(uGSurf, ivec3(i + ivec2(1, 1), l), 0).rgb * 255.;
  vec4 c = floor(vec4(s0.x, s1.x, s2.x, s3.x) + .5), o = floor(vec4(s0.y, s1.y, s2.y, s3.y) + .5), d = vec4(s0.z, s1.z, s2.z, s3.z) * .01, w = vec4((1. - f.x) * (1. - f.y), f.x * (1. - f.y), (1. - f.x) * f.y, f.x * f.y);
  vec4 m = vec4(dot(w, vec4(equal(c, vec4(c.x)))), dot(w, vec4(equal(c, vec4(c.y)))), dot(w, vec4(equal(c, vec4(c.z)))), dot(w, vec4(equal(c, vec4(c.w)))));
  float best = max(max(m.x, m.y), max(m.z, m.w)), A = best == m.x ? c.x : best == m.y ? c.y : best == m.z ? c.z : c.w;
  vec4 is = vec4(equal(c, vec4(A))), v = mix(-d, d, is);
  GSurf r; r.d = dot(w, v); r.n = vec2(mix(v.y - v.x, v.w - v.z, f.y), mix(v.z - v.x, v.w - v.y, f.x)) / px;
  // The other class: from a neighbour that is not A, else what the nearest texel of A names.
  vec4 no = w * (1. - is), ow = w * is; float B, k = max(max(no.x, no.y), max(no.z, no.w));
  if (k > 0.) B = k == no.x ? c.x : k == no.y ? c.y : k == no.z ? c.z : c.w;
  else { k = max(max(ow.x, ow.y), max(ow.z, ow.w)); B = k == ow.x ? o.x : k == ow.y ? o.y : k == ow.z ? o.z : o.w; }
  if (r.d < 0.) { float q = A; A = B; B = q; r.d = -r.d; r.n = -r.n; }
  r.a = int(A); r.b = int(B); return r;
}
#endif
`,se=[{box:[-42.6,185,-34.5,238.2],soft:[1.2,1.5,0,1.5],z:(e,t)=>243.3-.35*Math.max(0,Math.min(1,(200-t)/14))},{box:[-46.6,201.8,-41.4,212.6],soft:[1.2,1.2,0,1.2],z:()=>243.35},{box:[121.4,226.4,133,231.8],soft:[3.6,0,2,2.8],z:()=>248.76},{box:[-20,185,-15,238.5],soft:[0,1,.8,1],z:(e,t)=>243.27+.1*Math.max(0,Math.min(1,(t-205)/20))},{box:[107.6,171.4,116,247],soft:[.8,0,0,1],z:()=>247.17},{box:[-8.95,30.9,-7.35,34.7],soft:[0,0,0,0],z:()=>245.03},{box:[153,47.4,161.8,56],soft:[1,1.2,1.4,1.6],z:e=>252.32+.045*(e-153),lower:!0},{box:[-6.7,29,-4.9,36.9],soft:[0,.6,.5,.6],z:()=>244.46}],k=(e,t)=>t?(e=Math.max(0,Math.min(1,e/t)))*e*(3-2*e):1;async function ce(e,t,n,r){let i=null;for(let a of se){let[o,s,c,l]=a.box,[u,d,f,p]=a.soft;if(c<n.min.x||o>n.max.x||-s<n.min.z||-l>n.max.z)continue;let m=[],h=Math.ceil((c-o)/.6),g=Math.ceil((l-s)/.6),_=e=>o+(c-o)*e/h,v=e=>s+(l-s)*e/g;for(let e=0;e<g;e++)for(let t=0;t<h;t++)m.push([[_(t),v(e)],[_(t+1),v(e)],[_(t+1),v(e+1)],[_(t),v(e+1)]]);let y=await w(r,i??e,t,te(m),(e,t,n)=>{let r=-n,i=Math.min(k(e-o,u),k(c-e,f),k(r-s,d),k(l-r,p));return a.lower?Math.max(0,(t-a.z(e,r))*i):Math.min(0,(t-a.z(e,r))*i)});y&&(i?.dispose(),i=y)}return i}var A={low:[90,300],medium:[130,400],high:[170,520],ultra:[240,700]},j=new f,M=class{assets;index;g;material;real;group=new o;roots=[];frame=0;want=0;flight=0;split=A.high;fine=new Map;warned=!1;constructor(e,t,n,r,i){this.assets=e,this.index=t,this.g=n,this.material=r,this.real=i,this.group.name=`terrain`;let a=t.levels[2];for(let e=0;e<a.ny;e++)for(let t=0;t<a.nx;t++)this.roots.push(this.make(2,t,e))}make(e,t,n){let r=this.index.levels[e],i=-1500+t*r.size,a=-1500+n*r.size,o=this.index.tiles[`${e}/${t}_${r.ny-1-n}`],s=o?.[0]??1/0,c=o?.[1]??-1/0;if(!o)for(let e=0;e<=8;e++)for(let t=0;t<=8;t++){let n=this.g.height(i+t/8*r.size,a+e/8*r.size);s=Math.min(s,n-2),c=Math.max(c,n+2)}let l={L:e,ix:t,jz:n,mesh:null,state:0,kids:[],used:0,box:new m(new f(i,s,a),new f(i+r.size,c,a+r.size))};return e===0&&this.fine.set(`${t}_${n}`,l),l}setQuality(e){this.split=A[e]}use(e){this.material=e;for(let t of this.group.children)t.material=e}async loadBase(e){let t=0;await Promise.all(this.roots.map(n=>this.load(n).then(()=>e(++t/this.roots.length))))}async load(e){e.state=1,this.flight++;try{let t,n=this.index.levels[e.L],i=new g;if(this.real){let a=`terrain/${e.L}/${e.ix}_${n.ny-1-e.jz}.glb`,o=await this.assets.gltf(a),s=null;if(o.scene.updateMatrixWorld(!0),o.scene.traverse(e=>{e.isMesh&&!s&&(s=e)}),!s)throw Error(a+` has no mesh`);if(t=s.geometry,i.copy(s.matrixWorld),this.assets.forget?.(a),e.L===0){let n=await ce(t,i,e.box,r(4));n&&(t.dispose(),t=n)}}else await new Promise(e=>setTimeout(e)),t=P(this.g,e.box.min.x,e.box.min.z,n.size,[1,2.5,5][e.L]);let a=new u(t,this.material);a.matrixAutoUpdate=!1,a.matrix.copy(i),a.updateMatrixWorld(!0),a.castShadow=a.receiveShadow=!0,a.name=`ground ${e.L}/${e.ix}_${e.jz}`,a.layers.enable(10),a.visible=!1,a.renderOrder=30,t.boundingSphere||t.computeBoundingSphere(),this.group.add(a),e.mesh=a,e.state=2}catch(t){e.state=3,this.warned||(this.warned=!0,console.warn(`[terrain] tile`,t.message))}finally{this.flight--}}update(t,n){this.frame++,this.want=0;let r=[],i=(e,t)=>{e.mesh&&(e.mesh.visible=t)},a=e=>{i(e,!1),e.kids.forEach(a)},o=e=>{e.used=this.frame;let s=e.box.distanceToPoint(t)/n;if(e.L>0&&s<this.split[e.L-1]){if(!e.kids.length)for(let t=0;t<2;t++)for(let n=0;n<2;n++)e.kids.push(this.make(e.L-1,e.ix*2+n,e.jz*2+t));let n=!0;for(let i of e.kids)i.used=this.frame,i.state===0&&r.push([i.box.distanceToPoint(t),i]),i.state<2?(n=!1,this.want++):i.state===3&&(n=!1);if(n){i(e,!1);for(let t of e.kids)o(t);return!0}}return e.kids.forEach(a),i(e,!0),!!e.mesh};this.roots.forEach(o),r.sort((e,t)=>e[0]-t[0]);for(let[,t]of r){if(this.flight>=(e.walking?6:90))break;this.load(t)}this.frame%120==0&&this.sweep()}sweep(){let e=t=>{t.kids.forEach(e),t.L<2&&t.mesh&&this.frame-t.used>900&&(this.group.remove(t.mesh),t.mesh.geometry.dispose(),t.mesh=null,t.state=0,t.grid=void 0)};this.roots.forEach(e)}pending(){return this.want}triangles(e,t){let n=this.fine.get(`${e}_${t}`)?.mesh;if(!n)return null;let r=n.geometry.getAttribute(`position`),i=new Float32Array(r.count*3),a=j;for(let e=0;e<r.count;e++)a.fromBufferAttribute(r,e).applyMatrix4(n.matrixWorld),i[e*3]=a.x,i[e*3+1]=a.y,i[e*3+2]=a.z;return{pos:i,idx:n.geometry.index?Uint32Array.from(n.geometry.index.array):Uint32Array.from({length:r.count},(e,t)=>t)}}height(e,t){let n=this.fine.get(`${Math.floor((e+1500)/125)}_${Math.floor((t+1500)/125)}`);return n?.mesh?(n.grid?.of!==n.mesh.geometry&&(n.grid=new N(n.mesh.geometry,n.mesh.matrixWorld,n.box)),n.grid.height(e,t)):null}},N=class{of;box;n=50;start;list;p;ix;constructor(e,t,n){this.of=e,this.box=n;let r=e,i=r.getAttribute(`position`),a=j,o=this.p=new Float32Array(i.count*3),s=this.n,c=s/(n.max.x-n.min.x);for(let e=0;e<i.count;e++)a.fromBufferAttribute(i,e).applyMatrix4(t),o[e*3]=a.x,o[e*3+1]=a.y,o[e*3+2]=a.z;let l=this.ix=r.index?r.index.array:Uint32Array.from({length:i.count},(e,t)=>t),u=l.length/3,d=new Uint32Array(s*s+1),f=(e,t)=>{let r=l[e*3]*3,i=l[e*3+1]*3,a=l[e*3+2]*3,u=(o[i]-o[r])*(o[a+2]-o[r+2])-(o[a]-o[r])*(o[i+2]-o[r+2]);if(Math.abs(u)<1e-7)return;let d=(e,t)=>Math.min(s-1,Math.max(0,Math.floor((e-t)*c))),f=d(Math.min(o[r],o[i],o[a]),n.min.x),p=d(Math.max(o[r],o[i],o[a]),n.min.x),m=d(Math.min(o[r+2],o[i+2],o[a+2]),n.min.z),h=d(Math.max(o[r+2],o[i+2],o[a+2]),n.min.z);for(let e=m;e<=h;e++)for(let n=f;n<=p;n++)t(e*s+n)};for(let e=0;e<u;e++)f(e,e=>{d[e+1]++});for(let e=0;e<s*s;e++)d[e+1]+=d[e];this.start=d;let p=d.slice();this.list=new Uint32Array(d[s*s]);for(let e=0;e<u;e++)f(e,t=>{this.list[p[t]++]=e})}height(e,t){let n=this.n,r=n/(this.box.max.x-this.box.min.x),i=Math.min(n-1,Math.max(0,Math.floor((e-this.box.min.x)*r))),a=Math.min(n-1,Math.max(0,Math.floor((t-this.box.min.z)*r))),o=this.p,s=this.ix,c=null;for(let r=this.start[a*n+i];r<this.start[a*n+i+1];r++){let n=this.list[r]*3,i=s[n]*3,a=s[n+1]*3,l=s[n+2]*3,u=o[i],d=o[i+2],f=o[a]-u,p=o[a+2]-d,m=o[l]-u,h=o[l+2]-d,g=f*h-m*p,_=((e-u)*h-m*(t-d))/g,v=(f*(t-d)-(e-u)*p)/g;if(_<-1e-4||v<-1e-4||_+v>1.0002)continue;let y=o[i+1]+_*(o[a+1]-o[i+1])+v*(o[l+1]-o[i+1]);(c===null||y>c)&&(c=y)}return c}};function P(e,t,n,r,i){let a=Math.round(r/i)+1,o=a+2,s=new Float32Array(o*o*3),c=new Float32Array(o*o*3),l=new Uint32Array((o-1)*(o-1)*6);for(let r=0,l=0;r<o;r++)for(let u=0;u<o;u++,l+=3){let o=Math.min(a-1,Math.max(0,u-1)),d=Math.min(a-1,Math.max(0,r-1)),f=t+o*i,p=n+d*i,m=o!==u-1||d!==r-1;s[l]=f,s[l+1]=e.height(f,p)-(m?1.5:0),s[l+2]=p;let h=(e.height(f+1,p)-e.height(f-1,p))/2,g=(e.height(f,p+1)-e.height(f,p-1))/2,_=1/Math.hypot(h,g,1);c[l]=-h*_,c[l+1]=_,c[l+2]=-g*_}for(let e=0,t=0;e<o-1;e++)for(let n=0;n<o-1;n++){let r=e*o+n,i=r+1,a=r+o,s=a+1;l[t++]=r,l[t++]=a,l[t++]=i,l[t++]=i,l[t++]=a,l[t++]=s}let u=new h;return u.setAttribute(`position`,new p(s,3)),u.setAttribute(`normal`,new p(c,3)),u.setIndex(new p(l,1)),u.computeBoundingSphere(),u}var F=class{ctx;tiles;noise;surfUrl;group=new o;banks=new Map;worker=null;material;grow={value:0};frame=0;busy=0;constructor(e,t,n,r){this.ctx=e,this.tiles=t,this.noise=n,this.surfUrl=r,this.group.name=`snow banks`;let i=e.globals,a=this.material=new c({color:0xffffff,roughness:.8,metalness:0});a.name=`snow-bank`;{let e=new u(new h,a);e.visible=!1,e.castShadow=e.receiveShadow=!0,e.name=`snow bank shader`,this.group.add(e)}a.onBeforeCompile=e=>{Object.assign(e.uniforms,{uGrow:this.grow,uNoiseB:{value:n},uBSun:i.uSunDir}),e.vertexShader=e.vertexShader.replace(`void main() {`,`attribute float aUp; uniform float uGrow; varying vec3 vB; varying float vUp;
void main() {`).replace(`#include <beginnormal_vertex>`,`#include <beginnormal_vertex>
objectNormal = normalize(mix(vec3(0., 1., 0.), objectNormal, uGrow));`).replace(`#include <begin_vertex>`,`#include <begin_vertex>
transformed.y += aUp * uGrow - (1. - uGrow) * .03; vB = position; vUp = aUp;`),e.fragmentShader=e.fragmentShader.replace(`void main() {`,`varying vec3 vB; varying float vUp; uniform sampler2D uNoiseB; uniform vec3 uBSun;
void main() {`).replace(`#include <normal_fragment_maps>`,`
          { vec3 nW = normalize(inverseTransformDirection(normal, viewMatrix)); float D = length(vViewPosition), f = 1. - smoothstep(6., 28., D);
            vec2 p = vB.xz * 1.9 + nW.xz * .23 + vec2(vUp * 1.7, -vUp * 1.3); vec4 a = texture2D(uNoiseB, p), b = texture2D(uNoiseB, vB.xz * .31 + vUp);
            vec2 e = vec2(texture2D(uNoiseB, p + vec2(.012, 0.)).b - a.b, texture2D(uNoiseB, p + vec2(0., .012)).b - a.b) * 5.5 + (vec2(texture2D(uNoiseB, p * 3.1 + vec2(.02, 0.)).r, texture2D(uNoiseB, p * 3.1 + vec2(0., .02)).r) - texture2D(uNoiseB, p * 3.1).r) * 2.2;
            float rise = smoothstep(.004, .10, vUp); nW = normalize(mix(vec3(0., 1., 0.), nW, .25 + .75 * rise) - vec3(e.x, 0., e.y) * .42 * f * rise);      /* its foot melts into the snow that lies there */
            normal = normalize((viewMatrix * vec4(nW, 0.)).xyz);
            // Clean on top; grit, salt and a little soil towards the foot.
            float foot = 1. - smoothstep(.015, .11, vUp); vec3 c = mix(vec3(.82, .85, .895), vec3(.83, .86, .905) * (.97 + .06 * b.r), rise); c = mix(c, vec3(.42, .40, .37), foot * (.03 + .26 * smoothstep(.45, .85, a.r)) * rise); c = mix(c, vec3(.30, .27, .23), smoothstep(.80, .97, b.b * .6 + a.a * .4) * .08 * rise);
            diffuseColor.rgb = c; roughnessFactor = .78; }
          #include <normal_fragment_maps>`)},a.customProgramCacheKey=()=>`snow-bank`,e.shade(a,{snow:0,wet:0})}start(){let e=new Worker(new URL(`/assets/snow-worker-CewlvopQ.js`,``+import.meta.url),{type:`module`});return e.onmessage=e=>{this.busy--;let t=this.banks.get(e.data.id);if(!t)return;if(e.data.error||!e.data.idx.length){e.data.error&&console.warn(`[terrain] snow`,e.data.error),t.state=`none`;return}let n=new h;n.setAttribute(`position`,new p(e.data.pos,3)),n.setAttribute(`normal`,new p(e.data.nor,3)),n.setAttribute(`aUp`,new p(e.data.up,1)),n.setIndex(new p(e.data.idx,1)),n.computeBoundingSphere();let r=new u(n,this.material);r.name=`snow bank `+e.data.id,r.castShadow=r.receiveShadow=!0,r.matrixAutoUpdate=!1,t.mesh=r,t.state=`ready`,this.group.add(r)},e.onerror=e=>{this.busy=0,console.warn(`[terrain] snow worker`,e.message)},e}update(e){this.frame++;let t=this.ctx.globals.uSnow.value,n=t>.12&&this.ctx.quality!==`low`;if(this.group.visible=n,!n)return;this.grow.value=_.smoothstep(t,.12,.85);let r=Math.floor((e.x-85+1500)/125),i=Math.floor((e.x+85+1500)/125),a=Math.floor((e.z-85+1500)/125),o=Math.floor((e.z+85+1500)/125);for(let t=Math.max(0,a);t<=Math.min(23,o);t++)for(let n=Math.max(0,r);n<=Math.min(27,i);n++){let r=Math.max(-1500+n*125-e.x,0,e.x+1500-(n+1)*125),i=Math.max(-1500+t*125-e.z,0,e.z+1500-(t+1)*125);if(Math.hypot(r,i)>85)continue;let a=`${n}_${t}`,o=this.banks.get(a);if(!o){if(this.busy>1)continue;let e=this.tiles.triangles(n,t);if(!e)continue;o={mesh:null,state:`wait`,used:this.frame},this.banks.set(a,o),this.busy++;let r=new Uint8Array(this.noise.image.data);this.worker??=this.start(),this.worker.postMessage({id:a,url:this.surfUrl(n,t),x0:-1500+n*125,z0:-1500+t*125,pos:e.pos,idx:e.idx,noise:r,step:.12},[e.pos.buffer,e.idx.buffer,r.buffer])}o.used=this.frame}if(this.frame%97==0)for(let[e,t]of this.banks)this.frame-t.used>600&&t.state!==`wait`&&(t.mesh&&(this.group.remove(t.mesh),t.mesh.geometry.dispose()),this.banks.delete(e))}pending(){return this.group.visible?this.busy:0}dispose(){this.worker?.terminate()}},I=20,L={uPrints:{value:Array.from({length:I},()=>new d(0,0,0,0))},uPrintBox:{value:new d(1,1,-1,-1)}},R=`
uniform vec4 uPrints[${I}], uPrintBox;   /* the box round all of them: x0, z0, x1, z1 */
float gSq2(float x) { return x * x; }
/** How deep (0..1) the snow is trodden here; slope: which way its wall leans, times how steep. */
float gPrints(vec2 xz, float rough, out vec2 slope) {
  slope = vec2(0.); if (xz.x < uPrintBox.x || xz.y < uPrintBox.y || xz.x > uPrintBox.z || xz.y > uPrintBox.w) return 0.; float deep = 0.;
  for (int i = 0; i < ${I}; i++) {
    vec4 q = uPrints[i]; float w = length(q.zw); if (w < .01) continue; vec2 f = q.zw / w, r = xz - q.xy; if (dot(r, r) > .09) continue;
    vec2 l = vec2(dot(r, vec2(f.y, -f.x)), dot(r, f)); float half_ = .054 + .013 * smoothstep(-.02, .09, l.y) - .010 * smoothstep(.03, -.05, abs(l.y + .035));      /* broad ball, narrow waist */
    vec2 e = vec2(l.x / half_, l.y / .168); float d = length(e) + (rough - .5) * .28, in_ = smoothstep(1.35, .62, d) * w, wall = exp(-gSq2((d - .92) / .34)) - .30 * exp(-gSq2((d - 1.45) / .30));      /* the rim crumbles */
    vec2 g = e / max(d, .01); slope += (vec2(f.y, -f.x) * g.x + f * g.y) * wall * w; deep = max(deep, in_);
  }
  return deep;
}
`,z=[!1,!1],B=0,V=0,H=!1;function U(e,t,n){let r=Math.sin(n),i=Math.cos(n),a=.055;L.uPrints.value[B].set(e+r*a,t+i*a,r,i),B=(B+1)%I}function le(e,t){let n=L.uPrints.value,r=L.uPrintBox.value;if(t<.15){if(r.z>r.x){for(let e of n)e.set(0,0,0,0);r.set(1,1,-1,-1)}return}let i=globalThis.__life?.hero?.a;if(i&&E.on&&!E.ride&&!E.air){let t=Math.hypot(E.vx,E.vz)>.08;for(let e=0;e<2;e++){let n=i.feet[e];t&&n.a&&!z[e]&&U(n.x,n.z,i.yaw),z[e]=n.a}if(V=t?0:V+e,t&&(H=!1),!H&&V>.45){H=!0;let e=Math.sin(i.yaw),t=Math.cos(i.yaw);for(let n of[-1,1])U(i.x+t*.095*n,i.z-e*.095*n,i.yaw-n*.12)}}let a=Math.exp(-e/90),o=1e9,s=1e9,c=-1e9,l=-1e9;for(let e of n)(e.z||e.w)&&(e.z*=a,e.w*=a,o=Math.min(o,e.x),s=Math.min(s,e.y),c=Math.max(c,e.x),l=Math.max(l,e.y));c<o?r.set(1,1,-1,-1):r.set(o-.25,s-.25,c+.25,l+.25)}var W=(e,t,n,r,i,a,o,s,c,l,u,d=[0,0,0,0])=>({n:e,mat:t,hard:n,hp:r,nor:i,grow:a,grass:o,uv:s,keep:c,wet:l,mean:u,age:d}),G=[W(`none`,`grass_lawn`,0,1,1,.05,1,0,1,.7,[.066,.104,.04]),W(`lawn`,`grass_lawn`,0,1,1,.05,1,0,1,.72,[.066,.104,.04]),W(`rough`,`grass_rough`,0,1,1,.09,1,0,1,.72,[.082,.107,.04]),W(`meadow`,`grass_rough`,0,1,1,.12,1,0,.9,.72,[.115,.118,.055]),W(`woodland`,`forest_floor`,0,.8,1,.15,0,0,.8,.55,[.085,.066,.043]),W(`bed`,`mulch`,0,1,1,.03,0,0,.95,.55,[.072,.052,.036]),W(`dirt`,`dirt`,0,.8,1,.08,0,0,.7,.5,[.165,.141,.11]),W(`rock`,`creek_bed`,0,.4,1,.12,0,0,.6,.6,[.15,.145,.135]),W(`gravel`,`gravel`,1,1,1,.14,0,0,.7,.6,[.26,.25,.23]),W(`concrete`,`concrete_walk`,1,0,1,.035,0,1,.17,.58,[.36,.34,.305],[.3,0,.35,1]),W(`asphaltpath`,`asphalt_path`,1,.6,1,.025,0,0,.2,.52,[.2,.193,.182],[.62,.05,0,.6]),W(`road`,`asphalt_path`,1,.7,1,.02,0,0,.1,.52,[.1,.1,.1],[.5,.8,0,.6]),W(`parking`,`asphalt_path`,1,.7,1,.03,0,0,.17,.52,[.11,.11,.109],[.66,.6,0,.8]),W(`brick`,`brick_paver`,1,0,1,.025,0,1,.18,.6,[.2,.105,.075],[.12,0,.55,.8]),W(`bluestone`,`bluestone_paver`,1,0,1,.035,0,1,.18,.55,[.21,.215,.22],[.16,0,.7,.7]),W(`slab`,`concrete_walk`,1,0,1,.03,0,1,.15,.58,[.33,.315,.29],[.5,.1,.2,1]),W(`turf`,`turf_artificial`,0,1,.6,0,0,0,1,.75,[.045,.085,.035]),W(`track`,`running_track`,1,.7,1,0,0,0,1,.7,[.23,.075,.055],[.1,0,0,.3]),W(`court`,`asphalt_path`,1,.8,.5,0,0,0,1,.65,[.08,.13,.12],[.3,0,0,.3]),W(`infield`,`sand`,0,1,.7,.05,0,0,1,.55,[.26,.165,.11]),W(`sand`,`sand`,0,1,1,.05,0,0,1,.6,[.48,.42,.33]),W(`green`,`grass_lawn`,0,1,.6,.04,1,0,1,.72,[.055,.108,.03]),W(`water`,`creek_bed`,0,.4,1,.1,0,0,.3,.6,[.09,.085,.07]),W(`building`,`gravel`,1,1,1,.02,0,0,.6,.6,[.2,.2,.2]),W(`steps`,`concrete_walk`,1,0,1,.02,0,1,.12,.58,[.3,.29,.27],[.3,0,.3,.8]),W(`deck`,`wood_weathered`,1,0,1,.02,0,1,.3,.55,[.2,.16,.12]),W(`crop`,`dirt`,0,1,1,.1,0,0,1,.55,[.13,.105,.07]),W(`paver`,`precast_paver`,1,0,1,.025,0,1,.18,.58,[.27,.255,.235],[.05,0,.45,.8]),W(`ring`,`mulch`,0,1,1,.03,0,0,.95,.55,[.058,.04,.027])];ne(G.map(e=>T(e.mat)));var K=G.length,q=e=>Number.isInteger(e)?e+`.`:String(e),J=(e,t,n)=>`const ${t} ${e}[${K}] = ${t}[${K}](${G.map(n).join(`, `)});
`,ue=`
varying vec3 vGP; varying vec2 vGUv; varying vec3 vGN;
uniform vec4 uGSeason; uniform float uGSnow, uGWet, uGLeaf, uGTime; uniform vec3 uGSun; uniform int uGDebug;
uniform vec3 uGMean[${K}], uGSurvey[${K}]; // true mean albedo of each class in high summer; mean of the survey's colour for it
uniform sampler2DArray uGTex;             // fallen leaves: 0 maple colour + rank, 1 maple normal + height, 2 and 3 the same for oak; 4 cracks, tar and stains
${J(`G_MAT`,`int`,e=>String(T(e.mat)))}
${J(`G_LOOK`,`vec4`,e=>`vec4(${q(e.hard)}, ${q(e.hp)}, ${q(e.nor)}, ${q(e.grow)})`)}
${J(`G_LOOK2`,`vec4`,e=>`vec4(${q(e.grass)}, ${q(e.uv)}, ${q(e.keep)}, ${q(e.wet)})`)}
${J(`G_AGE`,`vec4`,e=>`vec4(${e.age.map(q).join(`, `)})`)}
#define G_HARD(c) (G_LOOK[c].x > .5)
#define G_ROAD(c) ((c) == 11 || (c) == 12)
struct GM { vec3 c; vec3 n; float ao, r, h; };   // detail around a mean of one, slope of the relief, occlusion, roughness, height 0..1

float gLum(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
float gSq(float x) { return x * x; }

/** Metres to array coordinates for paving: rows of tiles are shifted by whole bricks, so a plaza does not repeat. */
vec3 gTile(int id, vec2 m) {
  vec4 a = uMatA[id], b = uMatB[id]; vec2 q = m / a.xy; float s = archRnd(ivec3(int(floor(q.y)), id, 7)).x; if (b.w > 0.) s = floor(s * a.x / b.w) * b.w / a.x;
  return vec3(q.x + s, q.y, a.w);
}
/** A shared material as detail around a mean of one. hp = 1: only what is finer than half a metre, so no tile can be seen repeating. */
GM gDetail(int id, vec2 m, vec2 dx, vec2 dy, float hp) {
  vec4 a = uMatA[id]; vec2 s = 1. / a.xy; vec2 gx = dx * s, gy = dy * s; archWait(id, gx, gy); GM o; vec3 c, n, p, low;
  float lod = log2(float(textureSize(uMatColor, 0).x) * s.x * .45);
  if (uMatB[id].z > .5) {
    vec3 t = gTile(id, m); vec4 q = textureGrad(uMatColor, t, gx, gy); c = q.rgb * (1. + (q.a - .5) * .16); n = textureGrad(uMatNormal, t, gx, gy).xyz; p = textureGrad(uMatOrh, t, gx, gy).xyz;
    low = textureLod(uMatColor, t, 20.).rgb;
  } else {
    vec2 q = m * s; float k = texture2D(uArchNoise, q * .13).r * 8., i = floor(k);
    vec3 t0 = vec3(q + fract(vec2(.754877, .569840) * i), a.w), t1 = vec3(q + fract(vec2(.754877, .569840) * (i + 1.)), a.w);
    vec3 p0 = textureGrad(uMatOrh, t0, gx, gy).xyz, p1 = textureGrad(uMatOrh, t1, gx, gy).xyz; float w = smoothstep(.3, .7, k - i + (p1.z - p0.z) * .5);
    c = mix(textureGrad(uMatColor, t0, gx, gy).rgb, textureGrad(uMatColor, t1, gx, gy).rgb, w); n = mix(textureGrad(uMatNormal, t0, gx, gy).xyz, textureGrad(uMatNormal, t1, gx, gy).xyz, w); p = mix(p0, p1, w);
    low = mix(textureLod(uMatColor, t0, 20.).rgb, mix(textureLod(uMatColor, t0, lod).rgb, textureLod(uMatColor, t1, lod).rgb, w), hp);
  }
  o.c = min(c / max(low, 1e-3), 4.); n = archUnpackNormal(n.xy); o.n = vec3(n.xy / max(n.z, .2), 1.); o.ao = p.x; o.r = p.y; o.h = p.z; return o;
}

/** Grain finer than the shared pictures hold, for what lies right underfoot: the same picture again, four times smaller. Returns a factor, bends the slope. */
float gGrain(int id, vec2 m, vec2 dx, vec2 dy, float k, inout vec3 n, inout float ao) {
  vec4 a = uMatA[id]; vec2 s = 3.83 / a.xy; vec3 t = vec3(m * s + .37, a.w); vec2 gx = dx * s, gy = dy * s; archWait(id, gx, gy); float lod = log2(float(textureSize(uMatColor, 0).x) * s.x * .06);
  float c = gLum(textureGrad(uMatColor, t, gx, gy).rgb) / max(gLum(textureLod(uMatColor, t, lod).rgb), 1e-3); vec2 q = textureGrad(uMatNormal, t, gx, gy).xy * 2. - 1.; n.xy += q * .7 * k; ao *= mix(1., textureGrad(uMatOrh, t, gx, gy).x, .5 * k);
  return mix(1., clamp(c, .35, 2.2), .8 * k);
}

/** The colour of the ground through the year. a: high summer albedo. n: 0..1, how dry this spot is. */
vec3 gSeasonal(int c, vec3 a, float n) {
  vec4 s = uGSeason;
  if (c <= 1 || c == 21) {   // mown lawn: green into November but for a few dry patches, then straw with olive and moss green in it
    vec3 may = a * vec3(1.02, 1.10, .86), fall = mix(a * vec3(1.12, .985, 1.03), a * vec3(2.1, 1.24, 1.9), .62 * smoothstep(.45, 1., n));
    vec3 bare = mix(mix(a * vec3(3.0, 1.98, 2.2), a * vec3(3.55, 2.14, 2.9), smoothstep(.0, .4, n)), a * vec3(4.3, 2.42, 3.7), smoothstep(.25, .9, n)); return may * s.x + a * vec3(1.12, 1.26, .96) * s.y + fall * s.z + bare * s.w;
  }
  if (c <= 3) {              // rough and meadow
    float wild = c == 2 ? .5 : 1., l = gLum(a), dry = clamp(s.z * (mix(.45, .75, wild) + (n - .5) * .35) + s.w * mix(.80, .95, wild) + s.x * mix(.12, .3, wild) + (n - .5) * (s.w * .4 + s.x * .15), 0., 1.);
    a = mix(a, a * vec3(.98, 1.1, .8), s.x); return mix(a, l * mix(vec3(1.66, 1.26, .74), vec3(1.72, 1.24, .74), wild) * mix(1.2, 1.35, wild), dry);
  }
  if (c == 4) return mix(a, a * vec3(1.1, .98, .85), s.z) * (1. + .12 * s.w);
  if (c >= 10 && c <= 12) return a * (vec3(1.02, 1.01, .99) * s.x + vec3(1.10, 1.03, .95) * s.y + vec3(1., .99, .97) * s.z + vec3(1.2, 1.2, 1.15) * s.w);   // asphalt: pale with dust in summer, blue-grey in winter
  return a;
}

/** Colour of class c here: its true mean, with the pattern of the survey. Close to the eye its contrast is held back: what is left there of cars, shadows and people is no wider than a step. */
vec3 gBig(int c, vec2 xz, float D, vec2 dx, vec2 dy, float n) {
  if (uGDebug == 9) return gSeasonal(c, uGMean[c], n);
  vec3 a = gAlbedo(xz, D, dx, dy); float k = mix(G_HARD(c) ? .5 : .8, 1., smoothstep(6., 90., D));
  vec3 q = clamp(log(max(a, 1e-4) / uGSurvey[c]), -1.6, 1.6) * k;
  if (c == 28) q = vec3(0.);
  if (G_LOOK2[c].x > .5) { float l = dot(q, vec3(.3, .5, .2)); q = mix(vec3(l), q, .6); }
  return gSeasonal(c, uGMean[c] * exp(q), n);
}

/** Leaves lying on the ground. amount 0..1 of a full carpet. Returns colour and cover, n = slope of the leaf, sh = shadow they throw on what is below. */
vec4 gLeaves(vec2 xz, vec2 dx, vec2 dy, float amount, float oak, vec3 local, float foot, vec4 v1, vec4 v2, out vec2 n, out float sh) {
  const float T = 1. / 2.048; vec3 col = vec3(0.); float cov = 0.; n = vec2(0.); sh = 0.; float far = smoothstep(.012, .05, foot), hard = mix(110., 7., smoothstep(.004, .035, foot)), clump = 0.; if (far > .001) clump = ((texture2D(uArchNoise, mat2(.80, .60, -.60, .80) * xz * .127 + .37).b - .5) * 1.3 + (texture2D(uArchNoise, mat2(.35, -.94, .94, .35) * xz * .071 + .11).g - .5) * 1.2 + (texture2D(uArchNoise, mat2(.94, .34, -.34, .94) * xz * .093).a - .5) * 1.1) * (1. - smoothstep(.25, .8, foot));
  for (int k = 0; k < 2; k++) {
    float set = (k == 0 ? oak : 1. - oak) > .5 ? 1. : 0.; float share = k == 0 ? max(oak, 1. - oak) : min(oak, 1. - oak) * .9 + .1;
    float a = amount * share * (k == 0 ? .25 + 1.5 * v1.r * v1.r + .5 * v2.b : .3 + 1.4 * v1.b); if (a < .004) continue;
    mat2 R = k == 0 ? mat2(.9063, .4226, -.4226, .9063) : mat2(.4540, -.8910, .8910, .4540) * 1.13; vec2 p = R * xz * T, gx = R * dx * T, gy = R * dy * T;
    vec4 c = textureGrad(uGTex, vec3(p, set * 2.), gx, gy); float near = clamp((a - c.a) * hard + .5, 0., 1.) * step(c.a, .9985), vis = mix(near, 1. - exp(-1.72 * max(a * (1. + 1.8 * clump), 0.)), far);
    vec3 mean = set > .5 ? vec3(.332, .162, .067) : vec3(.385, .236, .046), leaf = c.rgb * c.rgb; leaf = mix(leaf, mean * max(.66 + .75 * clump, .25), far) * mix(vec3(1.), clamp(local / mean, .3, 1.6), .72);
    if (far < .99) {
      vec4 q = textureGrad(uGTex, vec3(p, set * 2. + 1.), gx, gy); vec2 m = (q.rg * 2. - 1.) * R; n = mix(n, m * (1. - far), vis);
      vec2 l = -uGSun.xz / max(uGSun.y, .16) * .012; float r = textureGrad(uGTex, vec3(p - R * l * T, set * 2.), gx * 1.5, gy * 1.5).a; sh = max(sh, clamp((a - r) * 110. + .5, 0., 1.) * step(r, .9985) * (1. - far));
    }
    col = mix(col, leaf, cov > 0. ? vis : 1.); cov = 1. - (1. - cov) * (1. - vis);
  }
  return vec4(col, cov);
}

/** ?ground=bench: every class as a 6 m square on the Ag Quad, for judging materials side by side. */
void gBench(vec2 xz, inout GSurf s) {
  vec2 q = (xz - vec2(599., -140.)) / 6., c = floor(q), m = q - c; if (c.x < 0. || c.y < 0. || c.x > 6. || c.y > 3.) return;
  float l = m.x, r = 1. - m.x, u = m.y, w = 1. - m.y, e = min(min(l, r), min(u, w)); vec2 n = e == l ? vec2(1., 0.) : e == r ? vec2(-1., 0.) : e == u ? vec2(0., 1.) : vec2(0., -1.);
  s.a = int(c.y * 7. + c.x); vec2 o = c - n; s.b = o.x < 0. || o.y < 0. || o.x > 6. || o.y > 3. ? 1 : int(o.y * 7. + o.x); s.d = e * 6.; s.n = n;
}

float gRough, gAO, gSpec, gSunny, gGrass = 0., gFallen = 0.;             // gFallen: share of leaves lying here; gSunny: share of the direct light that gets past blades, leaves and banks of snow
/** Everything. Returns false when the grass camera only wants colour and cover (they are in col and nw.x then). */
bool gSurface(vec3 P, vec3 N, out vec3 c, out vec3 nw) {
  if (uGDebug == 7) { c = vec3(.07, .09, .035); nw = N; gRough = .9; gAO = gSpec = gSunny = 1.; return true; }   // ?ground=flat: what everything else costs
  vec2 xz = P.xz, dx = dFdx(xz) * uSharp, dy = dFdy(xz) * uSharp, uvx = dFdx(vGUv) * uSharp, uvy = dFdy(vGUv) * uSharp; vec3 px = dFdx(P), py = dFdy(P); float D = distance(P, uGEye);
  vec3 V = isOrthographic ? vec3(0., 1., 0.) : normalize(cameraPosition - P);
  float foot = sqrt(max(length(dx) * length(dy), 1e-12)), near = 1. - smoothstep(.12, .3, foot);     // metres per pixel; 1 where fine material is worth drawing
  // Noise at 1.6, 12 and 88 m. Each goes flat before its period could be seen as a pattern from the air.
  vec4 n1 = mix(texture2D(uArchNoise, xz * .61), vec4(.5), smoothstep(.02, .05, foot)), n2 = mix(texture2D(uArchNoise, xz * .083 + .31), vec4(.5), smoothstep(.12, .35, foot)), n3 = mix(texture2D(uArchNoise, xz * .0113 + .57), vec4(.5), smoothstep(.9, 2.5, foot));

  // Which surface, and how close its edge.
  // Clover, moss, thin and lush spots: broad patches lean yellow or blue, small ones lighter or darker.
  vec3 variety = (1. + .22 * (n2.r - .5) + .16 * (n3.b - .5) + .10 * (n1.b - .5)) * mix(vec3(1.), vec3(1.16, 1.02, .82), (n3.g - .5) * .9 + (n2.b - .5) * .8);
  GSurf s = gSurf(xz, D); float dryness = clamp(n2.b * .55 + n3.r * .75 - .18 + (n1.r - .5) * .16, 0., 1.);   // dry patches come in groups, with frayed edges
  if (uGDebug == 9) gBench(xz, s);
  int a = s.a, b = s.b; float d = s.d, calm = s.d; vec2 en = s.n; bool ha = G_HARD(a), hb = G_HARD(b);
  float ragged = n1.r * .7 + n2.g * .3;
  // Close up, crumbs: the rim of an old path is no line, grit lies over it and earth between.
  vec4 crumb = vec4(.5); if ((a == 10 || b == 10) && ha != hb && d < .5 && foot < .03) crumb = mix(mix(texture2D(uArchNoise, xz * 2.9 + .23), texture2D(uArchNoise, xz * 9.7 + .61), .5), vec4(.5), smoothstep(.012, .03, foot));
  if (ha != hb) { float g = (G_LOOK[a].w + G_LOOK[b].w) * .5 * max(ragged * 1.7 - .35, 0.) + (n2.r - .5) * .03 + (crumb.r - .5) * .11; d += ha ? -g : g; }
  else if (!ha) d += (ragged - .5) * 1.1;
  if (d < 0.) { int q = a; a = b; b = q; d = -d; calm = -calm; en = -en; ha = G_HARD(a); hb = G_HARD(b); }
  float el = length(en); en = el > .01 ? en / el : vec2(0.);
  float across = el > .01 ? abs(dot(en, dx)) + abs(dot(en, dy)) : foot, thin = clamp(.03 / max(across, .001), 0., 1.);   // thin: how well a 3 cm line can be seen
  float cov = clamp(.5 + .5 * d / max(across * .5, !ha && !hb ? .12 : a == 10 || b == 10 ? .028 : .004), .5, 1.);

  // The first surface.
  vec3 big = gBig(a, xz + en * max(0., .3 - d), D, dx, dy, dryness); if (G_LOOK2[a].x > .5) big *= variety; c = big;
  vec2 uv = vec2(xz.x, -xz.y), ux = vec2(dx.x, -dx.y), uy = vec2(dy.x, -dy.y); vec3 T = vec3(1., 0., 0.), B = vec3(0., 0., -1.);
  #ifdef GROUND_UV
    if (G_LOOK2[a].y > .5) { uv = vGUv; ux = uvx; uy = uvy; float q = ux.x * uy.y - uy.x * ux.y; if (abs(q) > 1e-14) { T = (px * uy.y - py * ux.y) / q; B = (py * ux.x - px * uy.x) / q; } }
  #endif
  T = normalize(T - N * dot(N, T)); B = normalize(B - N * dot(N, B));
  float r = .92, ao = 1., h = .5, grass0 = G_LOOK2[a].x; nw = N;
  if (near > 0.) {
    GM g = gDetail(G_MAT[a], uv, ux, uy, G_LOOK[a].y); float fine = 1. - smoothstep(.0018, .0045, foot); if (fine > 0. && uMatB[G_MAT[a]].z < .5 && grass0 < .5) c *= gGrain(G_MAT[a], uv, ux, uy, fine, g.n, g.ao); c *= mix(vec3(1.), g.c, near); nw = normalize(N + (T * g.n.x + B * g.n.y) * G_LOOK[a].z * near); r = mix(r, g.r, near); ao = mix(1., g.ao, near); h = g.h;
  }
  float grass = G_LOOK2[a].x;
  if (cov < .995) {
    vec3 c2 = gBig(b, xz - en * (d + .3), D, dx, dy, dryness) * (G_LOOK2[b].x > .5 ? variety : vec3(1.)), nq = N; float r2 = .92, ao2 = 1.;
    if (near > 0.) {
      GM g = gDetail(G_MAT[b], vec2(xz.x, -xz.y), vec2(dx.x, -dx.y), vec2(dy.x, -dy.y), G_LOOK[b].y); vec3 T2 = normalize(vec3(1., 0., 0.) - N * N.x), B2 = normalize(vec3(0., 0., -1.) + N * N.z);
      c2 *= mix(vec3(1.), g.c, near); nq = normalize(N + (T2 * g.n.x + B2 * g.n.y) * G_LOOK[b].z * near); r2 = mix(r2, g.r, near); ao2 = mix(1., g.ao, near);
    }
    c = mix(c2, c, cov); nw = normalize(mix(nq, nw, cov)); r = mix(r2, r, cov); ao = mix(ao2, ao, cov); grass = mix(G_LOOK2[b].x, grass, cov);
  }
  vec4 can = gMask(1, xz);
  float over = -dot(uGSun.xz, en) / max(uGSun.y, .09); gSunny = 1.;   // metres of shadow for each metre of height at the edge, above 0 on the side away from the sun
  // Beside a path: a strip of bare soil and grit where the turf ends, wider where people cut the corner. Under dense crowns the turf is thin too.
  if (!ha && grass > .5 && D < 90.) {
    // The turf does not end, it gets thin: over 10 to 30 cm blades stand fewer and fewer in straw and sand, here wider, there hardly at all.
    float fray = .07 + (G_ROAD(b) ? .10 : a == 21 ? .03 : .26) * smoothstep(.2, .85, n2.b * .7 + n3.b * .3) + .05 * n1.a, strip = hb ? smoothstep(1.1, .1, d / fray + (n1.g - .5) * .5) * clamp(.16 / max(across, .001), .35, 1.) * .92 : 0.;
    float wear = max(strip, hb ? exp(-d / .26) * smoothstep(.40, .74, n2.r * .55 + n3.g * .45) * .95 : 0.) + can.r * (.3 + .7 * can.g) * smoothstep(.5, .85, n2.g * .5 + n1.r * .5) * .42;   // thin turf is a thing of evergreens: under oaks the lawn runs up to the trunk
    if (wear > .04) {
      GM g = gDetail(${T(`dirt`)}, vec2(xz.x, -xz.y), vec2(dx.x, -dx.y), vec2(dy.x, -dy.y), .7); float m = smoothstep(.12, .95, wear + (g.h - h) * .10 + (n1.a - .5) * .30);
      vec3 soil = uGMean[6] * (hb ? .80 + .35 * n1.b : .8) * mix(vec3(1.), vec3(.80, .74, .66), uGSeason.w) * mix(vec3(1.), mix(vec3(.70, .58, .47), vec3(1.2, 1.06, .88), clamp(.5 + (n2.r - .5) * .9 + (crumb.b - .5) * 1.6 + .5 * smoothstep(.16, .0, d) - .15, 0., 1.)), uGSeason.y) * mix(vec3(1.), g.c, near * .55);
      if (hb) {   /* straw where it thins, sand at the rim */
        float dryEdge = smoothstep(.95, .35, m), pale = clamp(strip * 1.2, 0., 1.); soil = mix(soil, uGMean[6] * vec3(1.42, 1.30, 1.12) * (.82 + .36 * n1.b) * mix(vec3(1.), g.c, near * .4), pale * .75); c = mix(c, gLum(c) * vec3(1.75, 1.36, .80), dryEdge * m * .75 * (1. - uGSeason.y * .4));
      }
      c = mix(c, soil, m * m * (3. - 2. * m)); nw = normalize(mix(nw, normalize(N + (T * g.n.x + B * g.n.y) * near * .22), m)); r = mix(r, g.r, m); grass *= 1. - smoothstep(.1, 1., m);
    }
  }
  // Paving ages: polished in the middle, soil washed over its rim, cracks with green in them, tar, gum, moss in the joints.
  if (ha) {
    vec4 ag = G_AGE[a]; float rim = exp(-d / .13), soft = hb ? 0. : 1.;
    // Dust worn pale where feet go, in blots; grit and soil washed over the rim; the ragged shadow of the turf when the sun stands behind it.
    if (a == 10) {   // the quad's old asphalt: a film of road salt in winter, bleached and sandy in summer, darker and cleaner along the rim
      float film = smoothstep(.04, .6, d + (n1.r - .5) * .45) * (.62 + .5 * smoothstep(.3, .75, n2.r * .35 + n1.b * .65)); c = mix(c, c * .86, uGSeason.w * (1. - film)); c = mix(c, vec3(.47, .47, .455) * (.8 + .4 * n1.a), uGSeason.w * (1. - uGSnow) * .62 * film); }
    float dust = smoothstep(.30, .78, n2.r * .5 + n1.r * .22 + n3.b * .18 + .16 * smoothstep(.15, .8, d)); c *= mix(1., mix(.85, 1.17, dust), ag.w > .4 && uMatB[G_MAT[a]].z < .5 ? 1. : .35);
    c *= 1. - (.06 + (.06 + .16 * uGSeason.w) * soft) * rim * (.35 + n1.r); c = mix(c, uGMean[6] * mix(1., .6, uGSeason.w) * (.75 + .5 * n1.a), soft * .7 * clamp(.08 / max(across, .001), 0., 1.) * smoothstep(.30, .70, n1.r * .4 + n2.b * .6) * exp(-d / .055));
    if (soft > .5 && a == 10 && d < .5) { float spill = exp(-d / (.05 + .09 * n2.b)) * smoothstep(.30, .62, crumb.g * .8 + .3 * exp(-d / .06)) * clamp(.1 / max(across, .001), 0., 1.); c = mix(c, uGMean[6] * mix(vec3(1.2, 1.06, .88), vec3(.62, .55, .47), uGSeason.w) * (.75 + .5 * crumb.a), .8 * spill * (1. - uGSnow)); }
    if (soft > .5 && over > 0.) { float len = min((.003 + .010 * n1.a) * over, .03) * smoothstep(.2, .8, G_LOOK2[b].x + .3), e = max(across, .012); gSunny = 1. - .28 * clamp((len - d) / e + .5, 0., 1.) * min(1., len / e); }
    if (foot < .15) {
      float q = floor(textureLod(uArchNoise, xz * .0113 + .21, 4.5).r * 9.); bool turn = fract(q * .5) > .25; vec2 sh = fract(vec2(.7549, .5698) * q);
      vec2 w = (turn ? vec2(xz.y, -xz.x) : xz) / 8.192 + sh, wx = (turn ? vec2(dx.y, -dx.x) : dx) / 8.192, wy = (turn ? vec2(dy.y, -dy.x) : dy) / 8.192; vec4 we = textureGrad(uGTex, vec3(w, 4.), wx, wy);
      float place = ag.x * (.55 + .95 * n3.r + .25 * (n2.g - .5)), late = max(place - we.g, 0.), cm = we.r * .06, wd = .0014 + (a == 10 ? .0032 : .0055) * late, aa = foot * .5 + .002, line = clamp((wd + aa - cm) / (2. * aa), 0., 1.) * min(1., wd / aa) * smoothstep(0., .03, late);
      c *= 1. + (we.a - .5) * 1.7 * ag.w; float tar = we.b * ag.y * smoothstep(.42, .55, n3.b * .6 + n2.r * .4); c = mix(c, vec3(.021), tar * .9); r = mix(r, .5, tar);
      float tuft = clamp((wd * 2.5 + .005 - cm) / .006, 0., 1.) * smoothstep(.0, .03, late) * smoothstep(.5, .66, n1.b * .7 + .3 * exp(-d / .5)) * smoothstep(.42, .62, texture2D(uArchNoise, xz * 2.3).b) * (hb ? .35 : 1.) * min(1., .005 / aa);
      c *= 1. - .72 * line * (1. - tar); ao *= 1. - .5 * line; c = mix(c, vec3(.043, .05, .02) * (.6 + .9 * n1.a), tuft * .6);
      if (uMatB[G_MAT[a]].z > .5) { float moss = smoothstep(.45, .2, h) * ag.z * smoothstep(.42, .7, n2.b * .8 + rim * .6 + can.r * .2); c = mix(c, vec3(.042, .056, .019) * (.6 + .9 * n1.a), moss * near); }
    }
  }
  // The turf stands a little proud of the paving, with a dark line where they meet.
  if (ha != hb) { ao *= 1. - (a == 10 || b == 10 ? .04 : .10) * exp(-d * d / .0016) * thin; if (!ha) nw = normalize(nw - vec3(en.x, 0., en.y) * (b == 10 ? .03 : .16) * exp(-d / .035) * thin); }
  gSpec = ha ? .7 : .3;

  if (uGroundOut > .5) { nw = vec3(grass); return false; }
  gGrass = grass; if (grass > 0.) c = grassGround(c, grass, P, V, uGSun);

  vec4 lit = gMask(0, xz);
  // Fallen leaves: thick under their tree, gathered in the gutter, along walls and at the edge of the turf.
  float fall = uGSeason.z + uGSeason.w * (a == 1 || a == 21 ? .06 : .3) + uGSeason.x * .03;
  if (fall > .001 && a != 23) {
    // A lawn under big crowns is a near-closed carpet in autumn; walks are blown clean, however many lie beside them.
    float full = smoothstep(.35, .95, lit.a) * uGSeason.z, am = lit.a * (ha ? (G_ROAD(a) ? .22 : .42) * min(1., .22 / max(lit.a, .22)) : a == 4 || a == 5 || a == 6 ? 1.1 : mix(.5, 1.5, full));
    float pile = G_ROAD(a) && !G_ROAD(b) ? exp(-d * d / .05) * smoothstep(.35, .8, n2.r) * 1.3 : b == 23 ? exp(-d / .3) * (.3 + n2.r) : ha != hb ? exp(-d * d / .02) * .4 * n2.r : 0.;
    am = clamp((am + pile * min(1., lit.a * 4. + .12)) * fall, 0., 1.); if (a == 4) am = max(am, .5 * fall);
    if (am > .003) {
      vec3 old = vec3(.13, .08, .045); float age = uGSeason.w * .85 + uGSeason.x + uGSeason.z * (a == 4 ? .75 : .2);
      vec2 ln; float ls; vec4 q = gLeaves(xz, dx, dy, am, can.a, mix(lit.rgb * lit.rgb, old, age), foot, mix(texture2D(uArchNoise, xz * .19 + .13), vec4(.42), smoothstep(.03, .12, foot)), mix(texture2D(uArchNoise, xz * .047 + .71), vec4(.5), smoothstep(.2, .6, foot)), ln, ls);
      gSunny *= 1. - .8 * ls * (1. - q.a); c = mix(c, q.rgb * mix(1., clamp(gLum(c) / max(gLum(big), .01), .5, 1.6), smoothstep(.006, .022, foot) * near), q.a); nw = normalize(mix(nw, normalize(N + vec3(ln.x, 0., ln.y) * 1.1), q.a)); r = mix(r, ha ? .6 : .82, q.a); ao = mix(ao, ha ? 1. : .86, q.a); gSpec = mix(gSpec, ha ? .7 : .22, q.a); h = mix(h, .8, q.a); gGrass *= 1. - q.a; gFallen = q.a;
    }
  }

  // Rain: porous ground goes dark, paving shines, water stands in the hollows and along the kerb.
  if (uGWet > .002) {
    float w = uGWet, flatness = smoothstep(.985, .998, N.y); c *= mix(1., G_LOOK2[a].w, w); r = mix(r, ha ? .34 : .62, w * .85); gSpec = mix(gSpec, 1., w);
    float low = can.b * .55 + (n2.r - .5) * .55 + (n3.b - .5) * .3 + (.5 - h) * .12 + (G_ROAD(a) && !G_ROAD(b) ? .4 * exp(-d / .35) : 0.) - (ha ? .16 : a == 6 ? .2 : .42);
    // Water stands on paving and trodden earth only: a lawn drinks it and just goes dark. Round every puddle lies a damp border that shines a little.
    float level = low * flatness + (w - 1.) * .35 - (ha ? .10 : 0.) + (n1.g - .5) * .07 + (n1.a - .5) * .05, holds = ha || a == 6 ? 1. : 0.;
    float damp = smoothstep(-.16, .02, level) * holds, pool = smoothstep(.0, .06, level) * flatness * holds; c *= mix(1., .80, damp) * mix(1., .55, pool); r = mix(mix(r, .22, damp * .7), .05, pool); ao = mix(ao, 1., pool); gSpec = mix(gSpec, .85, pool);
    nw = normalize(mix(nw, vec3((n1.a - .5) * .004, 1., (n1.b - .5) * .004), pool));
  }

  // Snow: deep on open ground, thin under evergreens, shovelled off the walks and ploughed off the roads, thrown up in a bank beside them.
  if (uGSnow > .002) {
    float keep = G_LOOK2[a].z, kb = G_LOOK2[b].z; vec4 q0 = texture2D(uArchNoise, xz * .21 + .4);
    // Slope of the drifts (metres apart) and of the crust (centimetres apart), from smooth copies of the noise.
    float fd = 1. - smoothstep(.05, .2, foot), fc = 1. - smoothstep(.008, .03, foot); vec2 g1 = vec2(0.), g2 = vec2(0.);
    if (fd > 0.) { vec2 p = xz * .11 + .4; float l = max(2.6, log2(foot * .11 * 256.)); float o = textureLod(uArchNoise, p, l).r; g1 = (vec2(textureLod(uArchNoise, p + vec2(.033, 0.), l).r, textureLod(uArchNoise, p + vec2(0., .033), l).r) - o) / .3 * fd; }
    if (fc > 0.) { vec2 p = xz * .9; float o = textureLod(uArchNoise, p, 1.2).b; g2 = (vec2(textureLod(uArchNoise, p + vec2(.018, 0.), 1.2).b, textureLod(uArchNoise, p + vec2(0., .018), 1.2).b) - o) / .02 * fc; }
    // Near the eye the banks are real shapes (snow-banks.ts), farther out they are drawn here. Between walk and bank a strip of turf is scraped bare: gap, the same in both.
    float bank = 0., open = 1. - .5 * can.r * can.g, drawn = smoothstep(60., 80., D), gap = .11 * smoothstep(.52, .75, textureLod(uArchNoise, xz * .061 + .17, 3.5).r);      /* mostly none: the snow lies up to the walk and a little over it */
    if (keep > .5 && kb < .35) bank = exp(-gSq((d - .3) / .26)) * (.45 + .8 * q0.r); else if (keep < .35 && kb > .5) bank = 0.;
    bank *= drawn;
    float depth = uGSnow * open * (keep * (.75 + .5 * n2.r) + bank * .8);
    float cv = keep < .35 ? smoothstep(.02, .055, depth - .05 - .17 * q0.r - h * .05 - n1.r * .06) : smoothstep(.03, .15, depth - h * .09 - n1.r * .04);
    // Where a cleared walk meets the lawn both sides follow one calm line, not the crumbs of the turf: here the snow reaches a little over the rim, there it stops short of it.
    bool lawnSide = keep > .5 && kb < .35 && b != 23, walkSide = keep < .35 && kb > .5 && a != 23;
    if (lawnSide || walkSide) {
      float side = lawnSide ? calm : -calm;
      float wave = textureLod(uArchNoise, xz * .21 + .4, max(4.2, log2(foot * .21 * 256.))).g, lap = ((.02 + .16 * smoothstep(.36, .64, wave)) * (1. - smoothstep(.0, .03, gap)) - gap) * smoothstep(.2, .7, uGSnow), cover = smoothstep(-.05, .05, side + lap + (n1.r - .5) * .05 + (n1.b - .5) * .03);
      cv = lawnSide ? cv * cover : max(cv, cover);
      ao *= 1. - .22 * (1. - cover) * exp(min(side + lap, 0.) / .05);      /* the snow is a hand thick: what lies at its foot is in its shade */
    }
    float dirt = (keep < .35 ? .25 : 0.) + (G_ROAD(b) || G_ROAD(a) ? .3 * exp(-d / .6) : 0.);
    vec3 sn = vec3(.82, .85, .895) * mix(vec3(1.), vec3(.62, .6, .57), dirt * (.4 + .9 * n1.b)); vec2 sl = -(g1 * .085 * (keep > .5 ? 1. : .3) + g2 * .006); if (bank > 0.) sl += en * (keep > .5 ? (d - .3) * 3. : 1.) * bank;
    gSunny = mix(gSunny, 1., cv); if (keep < .35 && kb > .5 && over > 0. && drawn > 0.) gSunny *= 1. - drawn + drawn * smoothstep(.7, 1.1, d / max((.13 + .1 * q0.r) * uGSnow * over, .01));   // the bank's shadow on the shovelled path
    vec2 ps = vec2(0.); float tread = D < 16. ? gPrints(xz, texture2D(uArchNoise, xz * 5.3).r, ps) * smoothstep(.5, .95, cv) : 0.; if (tread > 0. || dot(ps, ps) > 0.) { sl += ps * .42 * cv; sn *= mix(vec3(1.), vec3(.68, .73, .83), tread) * (1. - .12 * tread * n1.b); }
    c = mix(c, sn, cv); nw = normalize(mix(nw, normalize(N + vec3(sl.x, 0., sl.y)), cv)); r = mix(r, .72, cv); ao = mix(ao, 1. - .42 * tread, cv); gSpec = mix(gSpec, .8 - .5 * tread, cv); gGrass *= 1. - cv; gFallen *= 1. - cv;
    if (keep < .35) { float damp = uGSnow * (1. - cv); c *= mix(1., .62, damp); r = mix(r, .5, damp); }                 // salt and meltwater on what was cleared
  }

  if (uGDebug == 1) c = vec3(float((a * 37) % 11) / 11., float((a * 53) % 13) / 13., float((a * 71) % 17) / 17.) * (d < .1 ? 1.8 : 1.) * .5;
  else if (uGDebug == 2) c = big; else if (uGDebug == 3) c = vec3(.18); else if (uGDebug == 4) c = vec3(fract(d * 4.), d / 2.55, 0.);
  gRough = clamp(r, .03, 1.); gAO = ao; return true;
}
`,de=`
vec3 gNw;
{ vec3 gC; vec3 gGeo = normalize(vGN); if (!gSurface(vGP, gGeo, gC, gNw)) { gl_FragColor = vec4(gC, gNw.x); return; } diffuseColor.rgb = gC; roughnessFactor = gRough; }
normal = normalize((viewMatrix * vec4(gNw, 0.)).xyz);
`,et=`
void RE_Direct_Ground(const in IncidentLight directLight, const in vec3 gp, const in vec3 gn, const in vec3 gv, const in vec3 gc, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
  IncidentLight l = directLight; l.color *= gSunny * clamp(dot(gn, l.direction) + 2. * gAO * gAO - .6, 0., 1.);
  if (gGrass > .001) {   // a stand of blades, not a flat sheet: see plants/grass-ground.ts
    reflectedLight.directDiffuse += directLight.color * gSunny * gGrass * RECIPROCAL_PI * grassDirect(material.diffuseColor, normalize(vGN), normalize(cameraPosition - vGP), uGSun); l.color *= 1. - gGrass;
  }
  RE_Direct_Physical(l, gp, gn, gv, gc, material, reflectedLight);
}
#undef RE_Direct
#define RE_Direct RE_Direct_Ground
#define faAmbient(P, N) faAmbientGround(P, N)
`;function tt(e,t,n,r,i,a){let o=new c({color:0xffffff,roughness:1,metalness:0}),s=e.globals;o.name=`ground`;let l=[``,`class`,`albedo`,`grey`,`edge`,``,``,`flat`,``,`bench`].indexOf(e.flags.get(`ground`)??``),u={uGSeason:s.uSeason,uGSnow:s.uSnow,uGWet:s.uWet,uGLeaf:s.uLeaf,uGTime:s.uTime,uGSun:s.uSunDir,uGDebug:{value:Math.max(0,l)},uGTex:{value:r},uGMean:{value:G.map(e=>new f(...e.mean))},uGSurvey:{value:G.map((e,t)=>new f(...a?.[t]??e.mean))}};return o.onBeforeCompile=e=>{Object.assign(e.uniforms,t.uniforms,n.uniforms,S,L,u),e.vertexShader=e.vertexShader.replace(`void main() {`,`varying vec3 vGP; varying vec2 vGUv; varying vec3 vGN;
void main() {`).replace(`#include <begin_vertex>`,`#include <begin_vertex>
vGP = (modelMatrix * vec4(position, 1.)).xyz; vGN = normalize(mat3(modelMatrix) * normal); vGUv = ${i?`uv`:`vec2(vGP.x, -vGP.z)`};`),e.fragmentShader=e.fragmentShader.replace(`void main() {`,`${i?`#define GROUND_UV`:``}
${v}
${oe}
${C}
${R}
${ue}
${et}
void main() {`).replace(`#include <normal_fragment_maps>`,`${de}
#include <normal_fragment_maps>`).replace(`#include <lights_physical_fragment>`,`#include <lights_physical_fragment>
faPale = gFallen;
material.specularColor *= gSpec; material.specularColorBlended *= gSpec; material.specularF90 *= gSpec;`).replace(`#include <aomap_fragment>`,`#include <aomap_fragment>
reflectedLight.indirectDiffuse *= gAO * (1. + gGrass * (grassAmbient(vec3(1.), normalize(vGN), normalize(cameraPosition - vGP)).x - 1.)); reflectedLight.indirectSpecular *= gAO;`)},o.customProgramCacheKey=()=>`ground`+ +i,o.userData.debug=u.uGDebug,e.shade(o,{snow:0,wet:0,pale:!0})}var Y={index:`terrain-standin/index.json`,surf:`terrain-standin/surf`,albedo:`terrain-standin/albedo`},X={index:`terrain/index.json`,surf:`ground/surf`,albedo:`ground/albedo`},Z,Q,$;async function nt(e){let t=e.renderer.getContext(),n=new O(e.renderer,5,t.RGBA8,11,1024,{linear:!0,aniso:8,repeat:!0}),r=e.assets,i=async(t,i,a=!1)=>{let o=`terrain-look/${t}.webp`,s=await e.assets.image((r.small?.(o)?`first/`:a?`half/`:``)+o,{mips:!1}),c=s.image;if(c.width<1024){let e=await createImageBitmap(c,{resizeWidth:1024,resizeHeight:1024,resizeQuality:`high`,colorSpaceConversion:`none`,premultiplyAlpha:`none`});c.close(),c=e}n.image(i,c),c.close?.(),s.dispose()},a=[`leaves_0c`,`leaves_0n`,`leaves_1c`,`leaves_1n`],o=r.small?.(`terrain-look/wear.webp`)>0;return await Promise.all([i(`wear`,4),...a.map((e,t)=>i(e,t,!0).catch(()=>i(e,t)))]),e.on(`near`,()=>{(r.rest?.()??Promise.resolve()).then(async()=>{for(let[e,t]of[...a,...o?[`wear`]:[]].entries())await i(t,e).catch(e=>console.warn(e.message)),n.mips(),await new Promise(e=>setTimeout(e,300))})}),n.mips(),n}var rt={name:`terrain`,async load(e,t){let i=await ee(e.assets);t(.2);let o=async t=>e.assets.exists(t),s=await o(X.index),c=await o(X.surf+`/2/0_0.png`)&&await o(X.albedo+`/2/0_0.ktx2`)?X:Y,l=await e.assets.json(s?X.index:Y.index);Z=new ae(e.renderer,e.assets,l,c,i.height,24),Q=new M(e.assets,l,i,new a,s);let u=0,d=0,f=()=>t(.2+.4*u+.4*d),p=Z,m=Q,h=Promise.all([p.loadBase(e=>{u=e,f()}),m.loadBase(e=>{d=e,f()})]);h.catch(()=>{});let g=()=>{let t=e.camera;p.update(t.position,0),m.update(t.position,Math.max(.35,.4663/Math.tan(t.fov*Math.PI/360)))},_=setInterval(g,40);g();let[v,b,x]=await Promise.all([y(e),nt(e),e.assets.json(`terrain-look/means.json`).catch(()=>null),Z.mask(0,`terrain-look/masks_a-quad.webp`),Z.mask(1,`terrain-look/masks_b.webp`)]),S=tt(e,v,Z,b.tex,s,x);Q.use(S),await h,clearInterval(_),e.scene.add(Q.group),n(e,600).then(()=>p.sharpen(r(4))).then(()=>p.masks()).catch(e=>console.warn(`[terrain] `+e.message));let C=e=>new URL(`https://d11mq07t9wnvoh.cloudfront.net/gen/1223-181938/`+e,location.href).href;$=new F(e,Q,v.uniforms.uArchNoise.value,(e,t)=>C(`${c.surf}/0/${e}_${23-t}.png`)),e.scene.add($.group),e.addGround((e,t)=>e<-1500||e>2e3||t<-1500||t>1500?null:{y:Q.height(e,t)??i.height(e,t),surface:i.surface(e,t)},{base:!0})},update(e,t){let n=e.camera,r=Math.max(.35,.4663/Math.tan(n.fov*Math.PI/360));Z?.update(n.position,t),Q?.update(n.position,r),$?.update(n.position),le(t,e.globals.uSnow.value)},setQuality(e){Z?.setQuality(e),Q?.setQuality(e)},pending(){return(Z?.pending()??0)+(Q?.pending()??0)+($?.pending()??0)},dispose(){Z?.dispose(),$?.dispose()}};export{rt as default};