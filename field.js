// Particle geometry and depth projection. Local coordinates use a unit-radius cloud.
(()=>{
const canvas=document.getElementById('cloud');
const ctx=canvas.getContext('2d',{alpha:true});
const TAU=2*Math.PI;
let seed=104;
function random(){
 seed=(Math.imul(1664525,seed)+1013904223)>>>0;
 return seed/4294967296;
}
const {sin,cos,sqrt}=Math;
const samples=[];
const rows=570,columns=88;
for(let row=0;row<rows;row++){
 const t=TAU*row/rows;
 const x=sin(t)+2*sin(2*t),y=cos(t)-2*cos(2*t),z=-sin(3*t);
 const dx=cos(t)+4*cos(2*t),dy=-sin(t)+4*sin(2*t),dz=-3*cos(3*t);
 const flat=Math.hypot(dx,dy),length=Math.hypot(flat,dz);
 const nx=dy/flat,ny=-dx/flat;
 const bx=-ny*dz/length,by=nx*dz/length,bz=-flat/length;
 for(let col=0;col<columns;col++){
  const a=TAU*col/columns+.25*sin(t*6)+t*2;
  const ca=cos(a),sa=sin(a);
  const u=ca*nx+sa*bx,v=ca*ny+sa*by,w=sa*bz;
  const scattered=random()<.16;
  const r=.68+.095*cos(3*t)+.018*sin(6*a+t*11)+(scattered?.75*random()**3:.018*random());
  samples.push({
   x:(x+u*r)/3.56,y:(y+v*r-.28)/3.56,z:(z+w*r)/3.56,
   u,v,w,t,noise:random(),gain:(scattered?.35:1)*(.45+random()*.55),
   sx:row/rows,sy:col/columns,flare:random()>.996
  });
 }
}
const dust=Array.from({length:460},()=>[random(),random(),random(),random()]);
const tones=['#65549c','#8671c4','#9d8df1','#b7a4ff','#d1c4ff','#ece5ff','#fffaff'];
const lightTones=['#85799c','#81739f','#7360aa','#6b55b1','#6048ab','#53369c','#382376'];
let width,height,dpr;
function size(){
 width=innerWidth;height=innerHeight;
 dpr=Math.min(2,devicePixelRatio);
 canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);
 ctx.setTransform(dpr,0,0,dpr,0,0);
}
size();addEventListener('resize',size);
window.drawField=({time,x,y,radius,turn,tilt,wave,light,opacity,workspace})=>{
 ctx.clearRect(0,0,width,height);
 const color=light?lightTones:tones;
 ctx.fillStyle=color[4];
 for(const [u,v,depth,phase] of dust){
  ctx.globalAlpha=opacity*(.09+.45*phase);
  const s=depth*1.45+.3;
  ctx.fillRect(width*u+12*sin(phase*6+time*.11)+turn*depth*15,height*v+depth*tilt*45,s,s);
 }
 if(opacity<.04)return;
 const sy=sin(turn),cy=cos(turn),sx=sin(tilt),cx=cos(tilt);
 const angle=.23+workspace*.53+.045*sin(.25*time);
 const sa=sin(angle),ca=cos(angle);
 const scale=radius*(1+.021*sin(time*1.35));
 const centerDepth=wave<1?1-wave:0;
 const glow=ctx.createRadialGradient(x,y,0,x,y,scale*1.32);
 glow.addColorStop(0,light?'#988add16':'#9475ff20');
 glow.addColorStop(.55,light?'#886af90e':'#9d8df119');
 glow.addColorStop(1,'#9d8df100');
 ctx.globalAlpha=opacity;ctx.fillStyle=glow;
 ctx.fillRect(x-scale*1.4,y-scale*1.4,scale*2.8,scale*2.8);
 const step=wave>.99&&opacity<.3?5:width<620?2:1;
 const size=Math.min(2.4,Math.max(1.18,scale*.0067));
 for(let i=0;i<samples.length;i+=step){
  const p=samples[i];
  let px=0,py=0,lum=0,s=0;
  if(wave<1){
   const a=p.x*cy+p.z*sy,b=p.z*cy-p.x*sy;
   const up=p.y*cx-b*sx,deep=p.y*sx+b*cx;
   const facing=p.v*sx+(p.w*cy-p.u*sy)*cx;
   if(facing<-.18&&wave<.03&&!p.flare)continue;
   const perspective=1/(1-deep*.17);
   const rim=(1-Math.abs(facing))**3;
   const shine=.5+.5*sin(p.t*6-time*1.8);
   lum=Math.max(.04,Math.min(1,(.44+deep*.38+.32*rim-.24*p.v+.13*shine)*p.gain*1.3));
   const breath=scale*perspective*(1+.016*sin(3*p.t+time));
   px=x+(a*ca-up*sa)*breath;py=y+(a*sa+up*ca)*breath;
   s=size*(.38+lum)*perspective;
  }
  if(wave>0){
   const u=p.sx,v=p.sy;
   const d=(u-.5)*6.28;
   const h=.13*sin(d*1.3+v*4+time*.33)+.07*cos(2.1*d-3*v+time*.52);
   const waveX=width*(u*1.22-.11+.04*sin(6*v+time*.24));
   const waveY=height*(.18+.68*v+h+.025*sin(u*18+v*9+time));
   const drift=wave*(1-wave)*p.noise;
   px=px*centerDepth+waveX*wave+drift*140*cos(p.t*4);
   py=py*centerDepth+waveY*wave+drift*140*sin(p.t*4);
   lum=lum*centerDepth+wave*(.24+.64*p.noise);
   s=s*centerDepth+wave*(.6+1.15*p.noise);
  }
  if(px<0||px>width||py<0||py>height)continue;
  ctx.globalAlpha=opacity*Math.min(1,lum*1.3);
  ctx.fillStyle=color[Math.min(6,Math.floor(lum*6.9))];
  if(p.flare&&wave<1){
   ctx.globalAlpha*=.18;ctx.fillRect(px-3*s,py-3*s,s*6,s*6);
   ctx.globalAlpha=Math.min(1,opacity);ctx.fillStyle=color[6];s*=1.4;
  }
  ctx.fillRect(px,py,s,s);
 }
 ctx.globalAlpha=1;
};
})();
