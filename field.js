// Pure Kin-Inspired Structured 3D Point-Cloud WebGL Engine (288 x 288 = 82,944 GPU points)
// Renders Maxwell & Planck studio sculptures + classic PHYS 104 torus field as pure luminous
// architectural micro-points with obsidian silhouette occlusion, strict low-relief zero-distortion
// 3D depth, Kin lilac-white-gold rim lighting, and crisp halftone dot-matrix close-up zoom.
(()=>{
const canvas=document.getElementById('cloud');
const gl=canvas.getContext('webgl',{
 alpha:true,antialias:true,premultipliedAlpha:true,powerPreference:'high-performance'
})||canvas.getContext('experimental-webgl',{alpha:true,antialias:true,premultipliedAlpha:true});

const TAU=2*Math.PI;
const {sin,cos,sqrt,abs,max,min,pow,hypot}=Math;

let seed=104;
function random(){
 seed=(Math.imul(1664525,seed)+1013904223)>>>0;
 return seed/4294967296;
}
const clamp=(n,a=0,b=1)=>n<a?a:n>b?b:n;
const smoothstep=(e0,e1,x)=>{const t=clamp((x-e0)/(e1-e0));return t*t*(3-2*t)};

// 288 x 288 = 82,944 structured grid points:
// - Silky photographic point cloud at Hero & Act II scale (identical to Kin 00:01 & 00:04)
// - Razor-sharp evenly-spaced architectural micro-tile matrix in Macro Acts III & IV (00:06.5 & 00:09)
const GRID=288,COUNT=GRID*GRID;
const DUST_COUNT=420;

if(!gl){
 window.drawField=()=>{};
 return;
}

function compile(type,src){
 const sh=gl.createShader(type);
 gl.shaderSource(sh,src);
 gl.compileShader(sh);
 if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS)){
  console.error('Shader error:',gl.getShaderInfoLog(sh));
 }
 return sh;
}
function link(vsSrc,fsSrc){
 const prog=gl.createProgram();
 gl.attachShader(prog,compile(gl.VERTEX_SHADER,vsSrc));
 gl.attachShader(prog,compile(gl.FRAGMENT_SHADER,fsSrc));
 gl.linkProgram(prog);
 if(!gl.getProgramParameter(prog,gl.LINK_STATUS)){
  console.error('Program link error:',gl.getProgramInfoLog(prog));
 }
 return prog;
}

// (A) Act II Obsidian Floating Cinema Stage SDF shader
const stageProg=link(`
 precision highp float;
 attribute vec2 aQuad;
 varying vec2 vUv;
 void main(){
  vUv=aQuad*.5+.5;
  gl_Position=vec4(aQuad,0.0,1.0);
 }
`,`
 precision highp float;
 varying vec2 vUv;
 uniform vec2 uRes;
 uniform vec4 uStage;
 uniform float uRadius;
 uniform float uAlpha;
 uniform vec2 uBustPx;
 uniform float uBustR;

 float sdRoundBox(vec2 p, vec2 b, float r){
  vec2 q=abs(p)-b+r;
  return length(max(q,0.0))+min(max(q.x,q.y),0.0)-r;
 }
 void main(){
  if(uAlpha<=0.005)discard;
  vec2 px=vec2(vUv.x*uRes.x,(1.0-vUv.y)*uRes.y);
  vec2 center=uStage.xy+uStage.zw*.5;
  vec2 halfSize=uStage.zw*.5;
  float d=sdRoundBox(px-center,halfSize,uRadius);
  if(d>1.5)discard;

  float edgeAA=1.0-smoothstep(-1.0,1.0,d);
  vec2 local=(px-uStage.xy)/max(uStage.zw,vec2(1.0));
  float g1=length((local-vec2(0.5,0.74))*vec2(1.1,1.0));
  vec3 col=mix(vec3(0.088,0.078,0.150),vec3(0.022,0.022,0.032),smoothstep(0.0,0.88,g1));

  // Signature Kin soft warm-gold + lilac halo tucked subtly behind lower bust shoulders
  float gBust=length((px-vec2(uBustPx.x,uBustPx.y+uBustR*.42))/max(uBustR*.92,1.0));
  col+=vec3(0.11,0.115,0.025)*exp(-gBust*gBust*2.4);
  col+=vec3(0.09,0.07,0.16)*exp(-gBust*gBust*1.15);

  float border=smoothstep(-2.0,-0.6,d)*(1.0-smoothstep(-0.6,0.8,d));
  col+=vec3(0.85,0.83,1.0)*border*0.20;

  float a=uAlpha*edgeAA;
  gl_FragColor=vec4(col*a,a);
 }
`);

// (B) Subtle Ambient Parallax Dust shader
const dustProg=link(`
 precision highp float;
 attribute vec4 aDust;
 uniform vec2 uRes;
 uniform float uTime;
 uniform vec2 uMouse;
 uniform float uOpacity;
 uniform float uLight;
 uniform float uDpr;
 varying float vAlpha;
 void main(){
  float px=aDust.x*uRes.x + sin(aDust.w*6.28+uTime*0.14)*14.0 - uMouse.x*aDust.z*34.0;
  float py=aDust.y*uRes.y + cos(aDust.w*5.13+uTime*0.11)*12.0 - uMouse.y*aDust.z*26.0;
  px=mod(px+uRes.x,uRes.x);
  py=mod(py+uRes.y,uRes.y);
  vec2 ndc=vec2(px/uRes.x*2.0-1.0,1.0-py/uRes.y*2.0);
  gl_Position=vec4(ndc,0.98,1.0);
  gl_PointSize=(0.8+aDust.z*1.5)*uDpr;
  float tw=0.55+0.45*sin(uTime*1.3+aDust.w*12.0);
  vAlpha=uOpacity*(uLight>0.5?0.20:0.32)*tw*(0.28+0.72*aDust.z);
 }
`,`
 precision highp float;
 uniform float uLight;
 varying float vAlpha;
 void main(){
  vec2 c=gl_PointCoord-0.5;
  float r=dot(c,c);
  if(r>0.25)discard;
  float soft=1.0-smoothstep(0.04,0.25,r);
  vec3 col=uLight>0.5?vec3(0.45,0.38,0.78):vec3(0.78,0.74,0.98);
  float a=vAlpha*soft;
  gl_FragColor=vec4(col*a,a);
 }
`);

// (C) Pure Obsidian Silhouette Occlusion Pre-Pass (NO visible flat photo — pure #050508 silhouette!)
// Seals giant PHYS 104 cleanly behind Maxwell's & Planck's hair and shoulders while 100% of the
// visible portrait is rendered strictly by the 82,944 glowing Kin-style points!
const maskProg=link(`
 precision highp float;
 attribute vec2 aQuad;
 uniform vec2 uRes;
 uniform vec2 uCenter;
 uniform float uScale;
 uniform float uTurn;
 uniform float uTilt;
 varying vec2 vUv;
 varying vec2 vScreenPx;
 void main(){
  vUv=vec2(aQuad.x*.5+.5, .5-aQuad.y*.5);
  vec3 pos=vec3(aQuad.x*0.69, -aQuad.y*0.69, 0.0);
  float cy=cos(uTurn),sy=sin(uTurn);
  float cx=cos(uTilt),sx=sin(uTilt);
  vec3 r1=vec3(pos.x*cy+pos.z*sy, pos.y, pos.z*cy-pos.x*sy);
  vec3 rot=vec3(r1.x, r1.y*cx-r1.z*sx, r1.y*sx+r1.z*cx);
  float persp=1.0/(1.0-rot.z*0.28);
  vec2 px=uCenter+rot.xy*uScale*persp;
  vScreenPx=px;
  vec2 ndc=vec2(px.x/uRes.x*2.0-1.0, 1.0-px.y/uRes.y*2.0);
  gl_Position=vec4(ndc,0.52,1.0);
 }
`,`
 precision highp float;
 uniform sampler2D uTexA;
 uniform sampler2D uTexB;
 uniform float uMorph;
 uniform float uBurst;
 uniform float uWave;
 uniform float uOpacity;
 uniform vec4 uClipStage;
 uniform float uClipR;
 varying vec2 vUv;
 varying vec2 vScreenPx;

 float sdRoundBox(vec2 p, vec2 b, float r){
  vec2 q=abs(p)-b+r;
  return length(max(q,0.0))+min(max(q.x,q.y),0.0)-r;
 }

 void main(){
  // Morph order: 0 = Torus Field (no silhouette mask), 1 = Maxwell, 2 = Planck
  if(uMorph<0.62)discard;
  if(uClipStage.z>10.0){
   vec2 c=uClipStage.xy+uClipStage.zw*.5;
   if(sdRoundBox(vScreenPx-c,uClipStage.zw*.5-1.5,uClipR)>0.0)discard;
  }
  float t=clamp(uMorph-1.0,0.0,1.0);
  t=t*t*(3.0-2.0*t);
  float mixVis=smoothstep(0.62,0.96,uMorph)*(1.0-smoothstep(0.06,0.45,uBurst))*(1.0-smoothstep(0.02,0.38,uWave));
  if(mixVis<=0.01)discard;

  vec2 uv=vec2((vUv.x-0.5)/0.75+0.5, vUv.y);
  if(uv.x<0.0||uv.x>1.0||uv.y<0.0||uv.y>1.0)discard;

  float lA=dot(texture2D(uTexA,uv).rgb,vec3(0.299,0.587,0.114));
  float lB=dot(texture2D(uTexB,uv).rgb,vec3(0.299,0.587,0.114));
  float L=mix(lA,lB,t);
  float bottomFade=1.0-smoothstep(0.87,0.995,vUv.y);
  float sil=smoothstep(0.038,0.145,L)*bottomFade;
  if(sil<0.02)discard;

  vec3 obsidian=vec3(0.020,0.020,0.024);
  float a=uOpacity*sil*mixVis;
  gl_FragColor=vec4(obsidian*a,a);
 }
`);

// (D) 82,944-Point Pure Kin-Style Structured Point-Cloud Shader
const cloudProg=link(`
 precision highp float;
 attribute vec3 aPosA;
 attribute vec4 aDataA; // lum, mask, rim, warm
 attribute vec3 aPosB;
 attribute vec4 aDataB;
 attribute vec3 aPosC;
 attribute vec4 aDataC;
 attribute vec4 aRand;

 uniform vec2 uRes;
 uniform float uDpr;
 uniform vec2 uCenter;
 uniform float uScale;
 uniform float uTurn;
 uniform float uTilt;
 uniform float uMorph;
 uniform float uBurst;
 uniform float uMacro;
 uniform float uWave;
 uniform float uTime;
 uniform float uOpacity;
 uniform vec2 uMousePx;
 uniform float uMouseHover;

 varying float vLum;
 varying float vMask;
 varying float vRim;
 varying float vWarm;
 varying float vSheen;
 varying float vMacro;
 varying float vTorus;
 varying float vWave;
 varying vec2 vScreenPx;

 void main(){
  float m=clamp(uMorph,0.0,2.0);
  float torusW=1.0-smoothstep(0.0,0.75,m);
  vec3 pos;
  vec4 dat;
  float autoBurst;
  if(m<=1.0){
   float t=m*m*(3.0-2.0*m);
   pos=mix(aPosA,aPosB,t);
   dat=mix(aDataA,aDataB,t);
   autoBurst=sin(t*3.14159265);
  }else{
   float t=(m-1.0);
   t=t*t*(3.0-2.0*t);
   pos=mix(aPosB,aPosC,t);
   dat=mix(aDataB,aDataC,t);
   autoBurst=sin(t*3.14159265);
  }

  float scatter=max(uBurst,autoBurst);
  float mask=dat.y;
  float lum=dat.x;
  float rim=dat.z;
  float warm=dat.w;
  float rnd=fract(aRand.w*7.13);

  if(mask<0.025 && scatter<0.06 && uWave<0.015){
   gl_Position=vec4(2.0,2.0,2.0,1.0);
   gl_PointSize=0.0;
   vMask=0.0;
   return;
  }

  // Gentle organic breathing + original subtle Z-roll on the purple trefoil coil
  float breathe=1.0+0.015*sin(uTime*1.35+pos.y*1.4);
  pos.xy*=breathe;

  // Ethereal particle dust scatter strictly during Field -> Maxwell -> Planck morphs
  if(scatter>0.002){
   float sw=scatter*(0.56+0.48*fract(aRand.w*3.7));
   float ang=aRand.w+uTime*2.0+scatter*3.2;
   vec3 curl=vec3(sin(ang+pos.y*4.0),cos(ang+pos.x*4.0),sin(ang*0.7))*0.13*scatter;
   pos+=aRand.xyz*sw+curl;
  }

  // Strictly clamped noble 3D rotation (matches maskProg identically -> ZERO distortion!)
  float cy=cos(uTurn),sy=sin(uTurn);
  float cx=cos(uTilt),sx=sin(uTilt);
  vec3 r1=vec3(pos.x*cy+pos.z*sy, pos.y, pos.z*cy-pos.x*sy);
  vec3 rot=vec3(r1.x, r1.y*cx-r1.z*sx, r1.y*sx+r1.z*cx);

  // Restore original graceful 0.23 rad diagonal roll on the trefoil coil only
  if(torusW>0.005){
   float rz=(0.23+0.045*sin(uTime*0.25))*torusW;
   float cr=cos(rz),sr=sin(rz);
   rot.xy=vec2(rot.x*cr-rot.y*sr, rot.x*sr+rot.y*cr);
  }

  float persp=1.0/(1.0-rot.z*0.28);
  vec2 screenPx=uCenter+rot.xy*uScale*persp;

  // Original PHYS 104 Full-Screen Undulating Silk Wave Cloud (Act V Finale!)
  if(uWave>0.002){
   float wu=clamp(aPosB.x/1.38+0.5,0.0,1.0);
   float wv=clamp(aPosB.y/1.38+0.5,0.0,1.0);
   float wd=(wu-0.5)*6.2831853;
   float wh=0.13*sin(wd*1.3+wv*4.0+uTime*0.33)+0.07*cos(2.1*wd-3.0*wv+uTime*0.52);
   vec2 wavePx=vec2(
    uRes.x*(wu*1.22-0.11+0.04*sin(6.0*wv+uTime*0.24)),
    uRes.y*(0.16+0.68*wv+wh+0.025*sin(wu*18.0+wv*9.0+uTime))
   );
   float drift=uWave*(1.0-uWave)*rnd;
   vec2 swirlOff=vec2(cos(aRand.w*3.0),sin(aRand.w*3.0))*drift*135.0;
   // Points outside bust silhouette emerge smoothly straight into the wave ribbon
   vec2 fromPx=mask>0.04?screenPx:wavePx+swirlOff*0.6;
   screenPx=mix(fromPx,wavePx,uWave)+swirlOff;
  }

  // Tasteful Kin-style subtle cursor light sheen (NEVER punches a hole, NEVER distorts face!)
  float sheenBoost=0.0;
  if(uMouseHover>0.01){
   vec2 delta=screenPx-uMousePx;
   float dist=length(delta);
   float r=180.0;
   if(dist<r){
    float f=1.0-dist/r;
    float fs=f*f*(3.0-2.0*f);
    vec2 dir=dist>0.5?delta/dist:vec2(0.0,1.0);
    screenPx+=dir*mix(3.0,10.0,uWave)*fs*uMouseHover;
    sheenBoost=fs*0.32*uMouseHover;
   }
  }

  vec2 ndc=vec2(screenPx.x/uRes.x*2.0-1.0, 1.0-screenPx.y/uRes.y*2.0);
  float depthNdc=clamp(0.45-rot.z*0.35,0.02,0.92);
  gl_Position=vec4(ndc,depthNdc,1.0);

  // KIN POINT SIZING + Original Fine Wave Cloud Dot Sizing
  float pitch=(uScale*1.38)/288.0;
  float heroSz=clamp(pitch*1.05,1.15,2.45)*(0.42+0.78*pow(lum,0.82));
  float macroSz=clamp(pitch*0.76,1.35,3.35)*(0.26+0.88*pow(lum,0.88));
  float waveSz=0.72+1.25*rnd;
  float bustSz=mix(heroSz,macroSz,uMacro)*persp;
  float ptSize=mix(bustSz,waveSz,uWave)*(1.0+sheenBoost*0.25);
  gl_PointSize=ptSize*uDpr;

  float liveWave=0.5+0.5*sin(pos.y*2.6-uTime*1.1+pos.x*1.2);
  float bustLum=clamp(lum*(0.90+0.10*liveWave)+sheenBoost*0.22,0.03,1.0);
  float waveLum=0.22+0.68*rnd+sheenBoost*0.25;
  vLum=mix(bustLum,waveLum,uWave);
  float baseMask=max(mask,scatter*0.48*rnd);
  // Thin wave density slightly (keep ~62% of 83K points so it matches the airy silky ribbon of the video!)
  float waveKeep=step(0.36,fract(aRand.w*19.37));
  vMask=mix(baseMask,waveKeep,smoothstep(0.05,0.65,uWave));
  vRim=rim*(1.0-uWave);
  vWarm=warm*(1.0-uWave);
  vSheen=sheenBoost;
  vMacro=uMacro*(1.0-uWave);
  vTorus=torusW*(1.0-uWave);
  vWave=uWave;
  vScreenPx=screenPx;
 }
`,`
 precision highp float;
 uniform float uOpacity;
 uniform vec4 uClipStage;
 uniform float uClipR;

 varying float vLum;
 varying float vMask;
 varying float vRim;
 varying float vWarm;
 varying float vSheen;
 varying float vMacro;
 varying float vTorus;
 varying float vWave;
 varying vec2 vScreenPx;

 float sdRoundBox(vec2 p, vec2 b, float r){
  vec2 q=abs(p)-b+r;
  return length(max(q,0.0))+min(max(q.x,q.y),0.0)-r;
 }

 void main(){
  if(vMask<=0.015)discard;

  if(uClipStage.z>10.0){
   vec2 c=uClipStage.xy+uClipStage.zw*.5;
   if(sdRoundBox(vScreenPx-c,uClipStage.zw*.5-1.5,uClipR)>0.0)discard;
  }

  vec2 pc=gl_PointCoord-0.5;
  float rCircle=dot(pc,pc);
  float dBox=max(abs(pc.x),abs(pc.y));
  float shapeHero=1.0-smoothstep(0.05,0.25,rCircle);
  float shapeMacro=1.0-smoothstep(0.36,0.48,dBox);
  float shape=mix(shapeHero,shapeMacro,vMacro);
  if(shape<=0.02)discard;

  // Kin editorial ramp for Maxwell & Planck
  vec3 cShadow=vec3(0.18,0.16,0.32);
  vec3 cMid=vec3(0.56,0.53,0.82);
  vec3 cLight=vec3(0.86,0.85,0.97);
  vec3 cHighlight=vec3(0.99,0.99,1.00);

  vec3 bustCol=mix(cShadow,cMid,smoothstep(0.04,0.42,vLum));
  bustCol=mix(bustCol,cLight,smoothstep(0.40,0.75,vLum));
  bustCol=mix(bustCol,cHighlight,smoothstep(0.74,0.97,vLum));
  vec3 warmGold=vec3(0.94,0.96,0.68);
  bustCol=mix(bustCol,warmGold,vWarm*(1.0-vMacro*0.78)*0.55);

  // Rich original PHYS 104 signature violet/purple ramp for the 3D Trefoil Coil & Wave Cloud
  vec3 tDeep=vec3(0.396,0.329,0.612);   // #65549c
  vec3 tViolet=vec3(0.616,0.553,0.945); // #9d8df1
  vec3 tLilac=vec3(0.780,0.720,1.000);  // #c7b8ff
  vec3 tGlow=vec3(0.965,0.945,1.000);   // #f6f1ff
  vec3 torusCol=mix(tDeep,tViolet,smoothstep(0.06,0.44,vLum));
  torusCol=mix(torusCol,tLilac,smoothstep(0.42,0.76,vLum));
  torusCol=mix(torusCol,tGlow,smoothstep(0.74,0.98,vLum));

  vec3 col=mix(bustCol,torusCol,max(vTorus,vWave*0.85));

  // Subtle pearl brightening under cursor sheen
  col=mix(col,vec3(1.0,1.0,1.0),vSheen*0.45);

  float waveAlpha=mix(1.0,0.68,vWave);
  float alpha=uOpacity*vMask*shape*waveAlpha*clamp(0.18+vLum*0.92+vRim*0.18,0.0,1.0);
  if(alpha<0.01)discard;
  gl_FragColor=vec4(col*alpha,alpha);
 }
`);

// ============================================================================
// 2. GPU BUFFERS & SILHOUETTE TEXTURES
// ============================================================================
function createBuf(arr){
 const b=gl.createBuffer();
 gl.bindBuffer(gl.ARRAY_BUFFER,b);
 gl.bufferData(gl.ARRAY_BUFFER,arr,gl.STATIC_DRAW);
 return b;
}

function createEmptyTex(){
 const tex=gl.createTexture();
 gl.bindTexture(gl.TEXTURE_2D,tex);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([0,0,0,255]));
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
 return tex;
}
const texA=createEmptyTex(),texB=createEmptyTex();

const quadBuf=createBuf(new Float32Array([-1,-1, 1,-1, -1,1, 1,1]));

const dustArr=new Float32Array(DUST_COUNT*4);
for(let i=0;i<DUST_COUNT;i++){
 dustArr[i*4]=random();
 dustArr[i*4+1]=random();
 dustArr[i*4+2]=random();
 dustArr[i*4+3]=random();
}
const dustBuf=createBuf(dustArr);

const randArr=new Float32Array(COUNT*4);
for(let i=0;i<COUNT;i++){
 const a=random()*TAU,b=(random()-.5)*Math.PI,r=.55+random()*1.15;
 randArr[i*4]=cos(a)*cos(b)*r;
 randArr[i*4+1]=sin(b)*r;
 randArr[i*4+2]=sin(a)*cos(b)*r;
 randArr[i*4+3]=random()*TAU;
}
const randBuf=createBuf(randArr);

const posA=new Float32Array(COUNT*3),datA=new Float32Array(COUNT*4);
const posB=new Float32Array(COUNT*3),datB=new Float32Array(COUNT*4);
const posC=new Float32Array(COUNT*3),datC=new Float32Array(COUNT*4);

// Pre-populate uniform (u,v) grid so Act V wave cloud works instantly even at t=0ms on subpages
for(let r=0;r<GRID;r++){
 const v=r/(GRID-1);
 for(let c=0;c<GRID;c++){
  const idx=r*GRID+c;
  posA[idx*3]=(c/(GRID-1)-.5)*1.38;
  posA[idx*3+1]=(v-.5)*1.38;
 }
}

// Original PHYS 104 3D Trefoil Torus Field in exact 82,944 slots (576 x 144)
(function buildTorus(){
 const rows=576,cols=144;
 let i=0;
 for(let r=0;r<rows;r++){
  const t=TAU*r/rows;
  const x=sin(t)+2*sin(2*t),y=cos(t)-2*cos(2*t),z=-sin(3*t);
  const dx=cos(t)+4*cos(2*t),dy=-sin(t)+4*sin(2*t),dz=-3*cos(3*t);
  const flat=hypot(dx,dy)||1,len=hypot(flat,dz)||1;
  const nx=dy/flat,ny=-dx/flat;
  const bx=-ny*dz/len,by=nx*dz/len,bz=-flat/len;
  for(let c=0;c<cols;c++){
   const a=TAU*c/cols+.25*sin(t*6)+t*2;
   const ca=cos(a),sa=sin(a);
   const u=ca*nx+sa*bx,v=ca*ny+sa*by,w=sa*bz;
   const rnd=random();
   const scattered=rnd<.12;
   const rad=.68+.095*cos(3*t)+.018*sin(6*a+t*11)+(scattered?.68*rnd**3:.016*rnd);
   posC[i*3]=(x+u*rad)/3.55;
   posC[i*3+1]=(y+v*rad-.18)/3.55;
   posC[i*3+2]=(z+w*rad)/3.55;
   datC[i*4]=clamp((.48+.34*w+.24*abs(ca))*(scattered?.42:1),.10,1);
   datC[i*4+1]=1.0;
   datC[i*4+2]=0.3;
   datC[i*4+3]=smoothstep(.55,.95,sin(t*3+a)*.5+.5)*.45;
   i++;
  }
 }
})();

const bufPosA=createBuf(posA),bufDatA=createBuf(datA);
const bufPosB=createBuf(posB),bufDatB=createBuf(datB);
const bufPosC=createBuf(posC),bufDatC=createBuf(datC);

function separableBlur(src,radius){
 const tmp=new Float32Array(COUNT);
 const dst=new Float32Array(COUNT);
 const span=radius*2+1;
 for(let r=0;r<GRID;r++){
  const row=r*GRID;
  let sum=0;
  for(let k=-radius;k<=radius;k++)sum+=src[row+clamp(k,0,GRID-1)];
  for(let c=0;c<GRID;c++){
   tmp[row+c]=sum/span;
   sum+=src[row+clamp(c+radius+1,0,GRID-1)]-src[row+clamp(c-radius,0,GRID-1)];
  }
 }
 for(let c=0;c<GRID;c++){
  let sum=0;
  for(let k=-radius;k<=radius;k++)sum+=tmp[clamp(k,0,GRID-1)*GRID+c];
  for(let r=0;r<GRID;r++){
   dst[r*GRID+c]=sum/span;
   sum+=tmp[clamp(r+radius+1,0,GRID-1)*GRID+c]-tmp[clamp(r-radius,0,GRID-1)*GRID+c];
  }
 }
 return dst;
}

function sampleStudioBust(img,pos,dat,vboPos,vboDat,tex){
 gl.bindTexture(gl.TEXTURE_2D,tex);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);

 const off=document.createElement('canvas');
 off.width=GRID;off.height=GRID;
 const octx=off.getContext('2d',{willReadFrequently:true});
 octx.fillStyle='#000';
 octx.fillRect(0,0,GRID,GRID);

 const iw=img.naturalWidth||img.width,ih=img.naturalHeight||img.height;
 const scaleFit=min(GRID/iw,GRID/ih);
 const dw=iw*scaleFit,dh=ih*scaleFit;
 const dx=(GRID-dw)*.5,dy=(GRID-dh)*.5;
 octx.drawImage(img,0,0,iw,ih,dx,dy,dw,dh);
 const px=octx.getImageData(0,0,GRID,GRID).data;

 const lumGrid=new Float32Array(COUNT);
 const silGrid=new Float32Array(COUNT);
 for(let i=0;i<COUNT;i++){
  const o=i*4;
  const L=(0.299*px[o]+0.587*px[o+1]+0.114*px[o+2])/255;
  lumGrid[i]=L;
  silGrid[i]=smoothstep(0.032,0.135,L);
 }

 // Ultra-smooth gentle low-relief depth (ZERO distorted ears, ZERO stretched nose!)
 const edgeDist=separableBlur(separableBlur(silGrid,16),12);
 const smoothLum=separableBlur(lumGrid,10);
 const microBlur=separableBlur(lumGrid,2);

 let idx=0;
 for(let r=0;r<GRID;r++){
  const v=r/(GRID-1);
  const bottomFade=1.0-smoothstep(0.87,0.995,v);
  for(let c=0;c<GRID;c++){
   const u=c/(GRID-1);
   const L=lumGrid[idx];
   const sil=silGrid[idx]*bottomFade;
   const ed=edgeDist[idx];
   const sL=smoothLum[idx];

   // Gentle unsharp micro-contrast keeps eyes, spectacles, mustache & beard curls razor clear as pure points!
   const sharp=clamp(L+(L-microBlur[idx])*0.38,0,1);
   // Rich balanced photographic curve (no blown-out white forehead, deep sculptural eyes/coat)
   const photoLum=clamp(pow(sharp,0.82)*0.94+0.04,0,1);

   // Subtle noble low-relief 3D depth (~0.13 max -> stays 100% faithful to real portrait at every angle!)
   const z=pow(clamp(ed*1.08,0,1),0.65)*0.11+sL*0.03-0.035;

   // Outer silhouette rim + warm golden shoulder glow (Kin 00:01 & 00:04.5!)
   const rim=smoothstep(0.03,0.26,ed)*(1.0-smoothstep(0.20,0.56,ed));
   const warm=rim*(0.28+0.92*smoothstep(0.38,0.88,v));

   // Exact structured grid (ZERO random noise!) so points look like an architectural Kin scan!
   pos[idx*3]=(u-.5)*1.38;
   pos[idx*3+1]=(v-.50)*1.38;
   pos[idx*3+2]=z;

   dat[idx*4]=photoLum;
   dat[idx*4+1]=sil;
   dat[idx*4+2]=clamp(rim,0,1);
   dat[idx*4+3]=clamp(warm,0,1);
   idx++;
  }
 }

 gl.bindBuffer(gl.ARRAY_BUFFER,vboPos);
 gl.bufferData(gl.ARRAY_BUFFER,pos,gl.STATIC_DRAW);
 gl.bindBuffer(gl.ARRAY_BUFFER,vboDat);
 gl.bufferData(gl.ARRAY_BUFFER,dat,gl.STATIC_DRAW);
}

function loadBust(src,pos,dat,vboPos,vboDat,tex,tag){
 const img=new Image();
 img.decoding='async';
 img.onload=()=>{sampleStudioBust(img,pos,dat,vboPos,vboDat,tex);window.onPortraitReady?.(tag)};
 img.src=src;
}
loadBust('portraits/maxwell_studio.png',posA,datA,bufPosA,bufDatA,texA,'maxwell');
loadBust('portraits/planck_studio.png',posB,datB,bufPosB,bufDatB,texB,'planck');

let width=1,height=1,dpr=1;
function resize(){
 width=innerWidth;height=innerHeight;
 dpr=min(2,devicePixelRatio||1);
 canvas.width=Math.round(width*dpr);
 canvas.height=Math.round(height*dpr);
 gl.viewport(0,0,canvas.width,canvas.height);
}
resize();
addEventListener('resize',resize);

const locStage={
 aQuad:gl.getAttribLocation(stageProg,'aQuad'),
 uRes:gl.getUniformLocation(stageProg,'uRes'),
 uStage:gl.getUniformLocation(stageProg,'uStage'),
 uRadius:gl.getUniformLocation(stageProg,'uRadius'),
 uAlpha:gl.getUniformLocation(stageProg,'uAlpha'),
 uBustPx:gl.getUniformLocation(stageProg,'uBustPx'),
 uBustR:gl.getUniformLocation(stageProg,'uBustR')
};
const locDust={
 aDust:gl.getAttribLocation(dustProg,'aDust'),
 uRes:gl.getUniformLocation(dustProg,'uRes'),
 uTime:gl.getUniformLocation(dustProg,'uTime'),
 uMouse:gl.getUniformLocation(dustProg,'uMouse'),
 uOpacity:gl.getUniformLocation(dustProg,'uOpacity'),
 uLight:gl.getUniformLocation(dustProg,'uLight'),
 uDpr:gl.getUniformLocation(dustProg,'uDpr')
};
const locMask={
 aQuad:gl.getAttribLocation(maskProg,'aQuad'),
 uRes:gl.getUniformLocation(maskProg,'uRes'),
 uCenter:gl.getUniformLocation(maskProg,'uCenter'),
 uScale:gl.getUniformLocation(maskProg,'uScale'),
 uTurn:gl.getUniformLocation(maskProg,'uTurn'),
 uTilt:gl.getUniformLocation(maskProg,'uTilt'),
 uTexA:gl.getUniformLocation(maskProg,'uTexA'),
 uTexB:gl.getUniformLocation(maskProg,'uTexB'),
 uMorph:gl.getUniformLocation(maskProg,'uMorph'),
 uBurst:gl.getUniformLocation(maskProg,'uBurst'),
 uWave:gl.getUniformLocation(maskProg,'uWave'),
 uOpacity:gl.getUniformLocation(maskProg,'uOpacity'),
 uClipStage:gl.getUniformLocation(maskProg,'uClipStage'),
 uClipR:gl.getUniformLocation(maskProg,'uClipR')
};
const locCloud={
 aPosA:gl.getAttribLocation(cloudProg,'aPosA'),
 aDataA:gl.getAttribLocation(cloudProg,'aDataA'),
 aPosB:gl.getAttribLocation(cloudProg,'aPosB'),
 aDataB:gl.getAttribLocation(cloudProg,'aDataB'),
 aPosC:gl.getAttribLocation(cloudProg,'aPosC'),
 aDataC:gl.getAttribLocation(cloudProg,'aDataC'),
 aRand:gl.getAttribLocation(cloudProg,'aRand'),
 uRes:gl.getUniformLocation(cloudProg,'uRes'),
 uDpr:gl.getUniformLocation(cloudProg,'uDpr'),
 uCenter:gl.getUniformLocation(cloudProg,'uCenter'),
 uScale:gl.getUniformLocation(cloudProg,'uScale'),
 uTurn:gl.getUniformLocation(cloudProg,'uTurn'),
 uTilt:gl.getUniformLocation(cloudProg,'uTilt'),
 uMorph:gl.getUniformLocation(cloudProg,'uMorph'),
 uBurst:gl.getUniformLocation(cloudProg,'uBurst'),
 uMacro:gl.getUniformLocation(cloudProg,'uMacro'),
 uWave:gl.getUniformLocation(cloudProg,'uWave'),
 uTime:gl.getUniformLocation(cloudProg,'uTime'),
 uOpacity:gl.getUniformLocation(cloudProg,'uOpacity'),
 uMousePx:gl.getUniformLocation(cloudProg,'uMousePx'),
 uMouseHover:gl.getUniformLocation(cloudProg,'uMouseHover'),
 uClipStage:gl.getUniformLocation(cloudProg,'uClipStage'),
 uClipR:gl.getUniformLocation(cloudProg,'uClipR')
};

function bindAttr(loc,buf,size){
 if(loc<0)return;
 gl.bindBuffer(gl.ARRAY_BUFFER,buf);
 gl.enableVertexAttribArray(loc);
 gl.vertexAttribPointer(loc,size,gl.FLOAT,false,0,0);
}

window.drawField=({
 time=0,x=width*.5,y=height*.5,radius=280,
 turn=0,tilt=0,
 morph=0,burst=0,macro=0,wave=0,
 light=false,opacity=1,
 stage=null,
 mousePx=[width*.5,height*.5],
 mouseHover=0
})=>{
 gl.viewport(0,0,canvas.width,canvas.height);
 gl.clearColor(0,0,0,0);
 gl.clearDepth(1.0);
 gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 gl.enable(gl.BLEND);
 gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);

 // Pass A: Subtle parallax star dust
 gl.disable(gl.DEPTH_TEST);
 gl.depthMask(false);
 gl.useProgram(dustProg);
 bindAttr(locDust.aDust,dustBuf,4);
 gl.uniform2f(locDust.uRes,width,height);
 gl.uniform1f(locDust.uTime,time);
 gl.uniform2f(locDust.uMouse,(mousePx[0]/max(1,width))-.5,(mousePx[1]/max(1,height))-.5);
 gl.uniform1f(locDust.uOpacity,opacity);
 gl.uniform1f(locDust.uLight,light?1.0:0.0);
 gl.uniform1f(locDust.uDpr,dpr);
 gl.drawArrays(gl.POINTS,0,DUST_COUNT);

 if(opacity<.025)return;

 // Pass B: Act II Obsidian Cinema Stage
 const hasStage=stage&&stage.alpha>.015&&stage.w>20&&stage.h>20;
 if(hasStage){
  gl.useProgram(stageProg);
  bindAttr(locStage.aQuad,quadBuf,2);
  gl.uniform2f(locStage.uRes,width,height);
  gl.uniform4f(locStage.uStage,stage.x,stage.y,stage.w,stage.h);
  gl.uniform1f(locStage.uRadius,stage.r);
  gl.uniform1f(locStage.uAlpha,stage.alpha);
  gl.uniform2f(locStage.uBustPx,x,y);
  gl.uniform1f(locStage.uBustR,radius);
  gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
 }

 const clipOn=hasStage&&stage.alpha>.42;

 // Pass C: Pure Obsidian Silhouette Occlusion (blocks PHYS 104 cleanly behind head — ZERO flat photo bleed!)
 gl.useProgram(maskProg);
 bindAttr(locMask.aQuad,quadBuf,2);
 gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texA);
 gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,texB);
 gl.uniform1i(locMask.uTexA,0);
 gl.uniform1i(locMask.uTexB,1);
 gl.uniform2f(locMask.uRes,width,height);
 gl.uniform2f(locMask.uCenter,x,y);
 gl.uniform1f(locMask.uScale,radius*1.38);
 gl.uniform1f(locMask.uTurn,turn);
 gl.uniform1f(locMask.uTilt,tilt);
 gl.uniform1f(locMask.uMorph,morph);
 gl.uniform1f(locMask.uBurst,burst);
 gl.uniform1f(locMask.uWave,wave);
 gl.uniform1f(locMask.uOpacity,opacity);
 gl.uniform4f(locMask.uClipStage,clipOn?stage.x:0,clipOn?stage.y:0,clipOn?stage.w:0,clipOn?stage.h:0);
 gl.uniform1f(locMask.uClipR,clipOn?stage.r:0);
 gl.drawArrays(gl.TRIANGLE_STRIP,0,4);

 // Pass D: Pure Kin-Style 82,944-Point Structured Sculpture (0=Torus Field, 1=Maxwell, 2=Planck)
 gl.useProgram(cloudProg);
 bindAttr(locCloud.aPosA,bufPosC,3);
 bindAttr(locCloud.aDataA,bufDatC,4);
 bindAttr(locCloud.aPosB,bufPosA,3);
 bindAttr(locCloud.aDataB,bufDatA,4);
 bindAttr(locCloud.aPosC,bufPosB,3);
 bindAttr(locCloud.aDataC,bufDatB,4);
 bindAttr(locCloud.aRand,randBuf,4);

 gl.uniform2f(locCloud.uRes,width,height);
 gl.uniform1f(locCloud.uDpr,dpr);
 gl.uniform2f(locCloud.uCenter,x,y);
 gl.uniform1f(locCloud.uScale,radius*1.38);
 gl.uniform1f(locCloud.uTurn,turn);
 gl.uniform1f(locCloud.uTilt,tilt);
 gl.uniform1f(locCloud.uMorph,morph);
 gl.uniform1f(locCloud.uBurst,burst);
 gl.uniform1f(locCloud.uMacro,macro);
 gl.uniform1f(locCloud.uWave,wave);
 gl.uniform1f(locCloud.uTime,time);
 gl.uniform1f(locCloud.uOpacity,opacity);
 gl.uniform2f(locCloud.uMousePx,mousePx[0],mousePx[1]);
 gl.uniform1f(locCloud.uMouseHover,mouseHover);
 gl.uniform4f(locCloud.uClipStage,clipOn?stage.x:0,clipOn?stage.y:0,clipOn?stage.w:0,clipOn?stage.h:0);
 gl.uniform1f(locCloud.uClipR,clipOn?stage.r:0);
 gl.drawArrays(gl.POINTS,0,COUNT);
};
})();
