// A per-surface displacement texture bends the backdrop at the glass rim.
(()=>{
 const defs=document.createElementNS('http://www.w3.org/2000/svg','svg');
 defs.setAttribute('width',0);defs.setAttribute('height',0);
 defs.style.position='absolute';
 document.body.append(defs);
 const cache=new Map();
 function lens(el){
  const w=Math.round(el.offsetWidth),h=Math.round(el.offsetHeight);
  if(!w||!h||w*h>900000||matchMedia('(prefers-reduced-transparency:reduce)').matches)return;
  const r=Math.min(w/2,h/2,parseFloat(getComputedStyle(el).borderTopLeftRadius)||24);
  const key='rim'+w+'x'+h+'r'+Math.floor(r);
  if(!cache.has(key)){
   if(cache.size>54){
    const unused=[...cache.keys()].find(id=>![...watched].some(item=>item.style.getPropertyValue('--lens').includes(id+'"')));
    if(unused){document.getElementById(unused)?.remove();cache.delete(unused)}
   }
   const texture=document.createElement('canvas');
   texture.width=w;texture.height=h;
   const ctx=texture.getContext('2d');
   const image=ctx.createImageData(w,h);
   for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const vx=x-Math.min(w-r,Math.max(r,x));
    const vy=y-Math.min(h-r,Math.max(r,y));
    const len=Math.hypot(vx,vy);
    const t=Math.max(0,Math.min(1,(r-len)/Math.min(14,r)));
    const power=len?104*Math.sin(t*Math.PI)*Math.pow(1-t,.42)/len:0;
    const i=4*(y*w+x);
    image.data[i]=128-vx*power;
    image.data[i+1]=128-vy*power;
    image.data[i+2]=128;image.data[i+3]=255;
   }
   ctx.putImageData(image,0,0);
   defs.insertAdjacentHTML('beforeend',`<filter id="${key}" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
   <feImage href="${texture.toDataURL()}" width="${w}" height="${h}" preserveAspectRatio="none" result="lens"/>
   <feGaussianBlur in="SourceGraphic" stdDeviation=".6" result="soft"/>
   <feDisplacementMap in="soft"  in2="lens" scale="24" xChannelSelector="R" yChannelSelector="G"/>
   </filter>`);
   cache.set(key,true);
  }
  el.style.setProperty('--lens','url("#'+key+'")');
 }
 const resize=new ResizeObserver(entries=>{
  for(const {target} of entries){
   clearTimeout(target.glassTimeout);
   target.glassTimeout=setTimeout(()=>{if(target.isConnected)lens(target)},130);
  }
 });
 const watched=new Set();
 const observe=()=>{
  for(const el of watched)if(!el.isConnected){resize.unobserve(el);watched.delete(el)}
  document.querySelectorAll('.bar,.command,.tile,.optic,.panel,#finder,.sim-settings,.r-side,.lab-panel').forEach(el=>{
   if(!watched.has(el)){watched.add(el);resize.observe(el)}
  });
 };
 const observer=new MutationObserver(observe);
 observer.observe(document.querySelector('main'),{childList:true});
 observe();
})();
