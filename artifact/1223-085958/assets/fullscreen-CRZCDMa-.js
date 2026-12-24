import{Ft as e,Hn as t,K as n,Sr as r,St as i,Un as a,_r as o,bt as s,cr as c,dt as l,gr as u,l as d,u as f,xn as p,xt as m}from"./three.core-H9HhZSc1.js";var h=new f;h.setAttribute(`position`,new d(new Float32Array([-1,-1,0,3,-1,0,-1,3,0]),3));var g=new e(-1,1,1,-1,0,1),_=`varying vec2 vUv; void main(){ vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }`,v=`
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
`,y=class{reversed;u={uProj:{value:new o},uDepthK:{value:new o},uCamRot:{value:new s},uCamPos:{value:new u},uViewProj:{value:new m},uPrevViewProj:{value:new m},uPrevCamPos:{value:new u}};first=!0;constructor(e){this.reversed=e}update(e){let t=e.projectionMatrix.elements,n=this.u;n.uPrevViewProj.value.copy(n.uViewProj.value),n.uPrevCamPos.value.copy(n.uCamPos.value),n.uProj.value.set(t[0],t[5],t[8],t[9]),this.reversed?n.uDepthK.value.set(t[10],t[14],1,e.far):n.uDepthK.value.set((t[10]-1)*.5,t[14]*.5,0,e.far),n.uCamRot.value.setFromMatrix4(e.matrixWorld),n.uCamPos.value.setFromMatrixPosition(e.matrixWorld),n.uViewProj.value.multiplyMatrices(e.projectionMatrix,e.matrixWorldInverse),this.first&&(this.first=!1,n.uPrevViewProj.value.copy(n.uViewProj.value),n.uPrevCamPos.value.copy(n.uCamPos.value))}},b=class{name;mat;scene=new t;constructor(e,t,n,r={}){this.name=e,this.mat=new a({name:e,vertexShader:_,fragmentShader:t,uniforms:n,depthTest:!1,depthWrite:!1,toneMapped:!1,blending:0,...r});let o=new i(h,this.mat);o.frustumCulled=!1,this.scene.add(o),this.scene.matrixWorldAutoUpdate=!1}get u(){return this.mat.uniforms}render(e,t,n=0,r=0){e.setRenderTarget(t,n,r),e.render(this.scene,g)}};function x(e,t,i={}){return new r(Math.max(1,e),Math.max(1,t),{type:n,depthBuffer:!1,stencilBuffer:!1,minFilter:l,magFilter:l,generateMipmaps:!1,...i})}var S={format:p,type:c};export{x as a,S as i,v as n,b as r,y as t};