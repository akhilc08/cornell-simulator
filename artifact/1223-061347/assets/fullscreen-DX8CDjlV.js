import{Cn as e,Ct as t,Gn as n,J as r,Lt as i,St as a,Wn as o,l as s,pt as c,u as l,ur as u,vr as d,wr as f,wt as p,yr as m}from"./three.core-5Eoan6uy.js";var h=new l;h.setAttribute(`position`,new s(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3));var g=new i(-1,1,1,-1,0,1),_=`varying vec2 vUv; void main(){ vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }`,v=`
#ifndef FA_DEPTH
#define FA_DEPTH
uniform vec4 uProj;      // P00, P11, P20, P21
uniform vec4 uDepthK;    // x, y: view distance = y / (depth + x); z: 1 when depth is reversed (sky = 0); w: far
uniform mat3 uCamRot;    // view to world
uniform vec3 uCamPos;
bool isSky(float d) { return uDepthK.z > .5 ? d <= 0. : d >= 1.; }
/** Distance along the camera axis, metres. */
float viewDist(float d) { return isSky(d) ? uDepthK.w : uDepthK.y / (d + uDepthK.x); }
/** View-space ray with z = -1. */
vec3 viewRay(vec2 uv) { return vec3((uv * 2. - 1. + uProj.zw) / uProj.xy, -1.); }
vec3 worldRay(vec2 uv) { return uCamRot * viewRay(uv); }
#endif
`,y=class{reversed;u={uProj:{value:new m},uDepthK:{value:new m},uCamRot:{value:new a},uCamPos:{value:new d},uViewProj:{value:new t},uPrevViewProj:{value:new t},uPrevCamPos:{value:new d}};first=!0;constructor(e){this.reversed=e}update(e){let t=e.projectionMatrix.elements,n=this.u;n.uPrevViewProj.value.copy(n.uViewProj.value),n.uPrevCamPos.value.copy(n.uCamPos.value),n.uProj.value.set(t[0],t[5],t[8],t[9]),this.reversed?n.uDepthK.value.set(t[10],t[14],1,e.far):n.uDepthK.value.set((t[10]-1)*.5,t[14]*.5,0,e.far),n.uCamRot.value.setFromMatrix4(e.matrixWorld),n.uCamPos.value.setFromMatrixPosition(e.matrixWorld),n.uViewProj.value.multiplyMatrices(e.projectionMatrix,e.matrixWorldInverse),this.first&&(this.first=!1,n.uPrevViewProj.value.copy(n.uViewProj.value),n.uPrevCamPos.value.copy(n.uCamPos.value))}},b=class{name;mat;scene=new o;constructor(e,t,r,i={}){this.name=e,this.mat=new n({name:e,vertexShader:_,fragmentShader:t,uniforms:r,depthTest:!1,depthWrite:!1,toneMapped:!1,blending:0,...i});let a=new p(h,this.mat);a.frustumCulled=!1,this.scene.add(a),this.scene.matrixWorldAutoUpdate=!1}get u(){return this.mat.uniforms}render(e,t,n=0,r=0){e.setRenderTarget(t,n,r),e.render(this.scene,g)}};function x(e,t,n={}){return new f(Math.max(1,e),Math.max(1,t),{type:r,depthBuffer:!1,stencilBuffer:!1,minFilter:c,magFilter:c,generateMipmaps:!1,...n})}var S={format:e,type:u};export{x as a,S as i,v as n,b as r,y as t};