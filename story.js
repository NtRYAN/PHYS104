(()=>{
const $=selector=>document.querySelector(selector);
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
const opaque=matchMedia('(prefers-reduced-transparency: reduce)');
const clamp=n=>Math.max(0,Math.min(1,n));
const smooth=n=>clamp(n)**2*(3-2*clamp(n));
const mix=(a,b,t)=>a+(b-a)*t;
const pointer={x:0,y:0,dx:0,dy:0};
let home=true,paused=false,elapsed=0,last=0,previous='',dirty=true;
const camera={yaw:0,pitch:0,scroll:0,velocity:0};
addEventListener('pointermove',e=>{
 pointer.x=e.clientX/innerWidth-.5;
 pointer.y=e.clientY/innerHeight-.5;
});
function tick(now){
 requestAnimationFrame(tick);
 if(document.hidden||now-last<(home?26:60)&&!dirty)return;
 const dt=Math.min(.06,(now-last)/1000);
 last=now;
 const frozen=paused||reduce.matches||opaque.matches;
 const key=[scrollY,innerWidth,innerHeight,home,document.documentElement.dataset.theme,frozen].join('/');
 if(!dirty&&key===previous&&frozen)return;
 previous=key;dirty=false;
 if(!frozen){
  elapsed+=dt;
  for(const prop of ['x','y']){
   const name='d'+prop;
   const state=prop==='x'?'yaw':'pitch';
   pointer[name]+=(pointer[prop]-camera[state])*dt*36;
   pointer[name]*=Math.exp(-9*dt);
   camera[state]+=pointer[name]*dt;
  }
 }
 const hero=$('.scene-one'),frame=$('.focus-frame'),detail=$('.scene-three');
 const active=home&&hero&&frame&&detail;
 const vh=innerHeight;
 const mobile=innerWidth<760;
 const target=active?frame.getBoundingClientRect():null;
 const goal=active?clamp(scrollY/Math.max(1,frame.offsetHeight/2+target.top+scrollY-vh*.5)):1;
 if(frozen||!active){
  camera.scroll=goal;camera.velocity=0;
 }else{
  const steps=Math.ceil(dt/.012);
  for(let i=0;i<steps;i++){
   const interval=dt/steps;
   camera.velocity+=(320*(goal-camera.scroll)-29*camera.velocity)*interval;
   camera.scroll+=interval*camera.velocity;
  }
 }
 const intro=frozen?Number(goal>.48):smooth(.72*goal+.28*camera.scroll);
 const progress=active?(vh*.87-detail.getBoundingClientRect().top)/(.78*vh):1;
 const wave=frozen?Number(progress>.4):smooth(progress);
 const day=active?smooth((intro-.3)*2.3)*(1-smooth(wave*1.7)):Number(document.documentElement.dataset.theme==='light');
 const light=day>.46;
 document.body.classList.toggle('bright',light);
 document.body.classList.toggle('tight',scrollY>70);
 const tint=Math.round(5+239*day);
 document.body.style.setProperty('--sky-color',`rgb(${tint},${tint},${tint+Math.round(day)})`);
 if(active){
  $('.scene-title').style.opacity=1-smooth(intro*2);
  $('.scene-title').style.transform=`translate(-50%,-50%) scale(${1-intro*.3})`;
  $('.intro').style.opacity=1-smooth(intro*2.1);
  $('.desk').style.opacity=smooth(intro*2.8);

  $('.dock').style.opacity=1-smooth(intro*3);
  $('.dock').inert=intro>.28;
  $('.dock').style.visibility=intro>.38?'hidden':'visible';
 }
 const radius=Math.min(innerWidth*(mobile?.435:.232),vh*(mobile?.265:.303));
 const endRadius=active?Math.min(target.width,target.height)*.385:radius;
 const fy=active?target.top+target.height/2-19:vh*.5;
 const fx=active?target.left+target.width/2:innerWidth/2;
 const scrollTurn=frozen?0:intro*1.08+wave*.85+camera.velocity*.065;
 drawField({
  time:elapsed,
  x:mix(innerWidth*.5,fx,intro),y:mix(vh*(mobile?.395:.435),fy,intro),
  radius:mix(radius,endRadius,intro),
  turn:scrollTurn-.21+.2*Math.sin(elapsed*.29)+camera.yaw*.68,
  tilt:.22+.14*Math.cos(elapsed*.32)+camera.pitch*.72,
  wave,light,workspace:intro,
  opacity:active?1-wave*.58:light?.14:.21
 });
}
window.setSceneMode=isHome=>{
 home=isHome;dirty=true;
 camera.scroll=isHome?0:1;camera.velocity=0;
};
requestAnimationFrame(tick);
window.setupFinder=({names,navigation,pdf,read,examGroups})=>{
 const finder=$('#finder'),input=finder.querySelector('input');
 const entries=Object.entries(navigation).map(([key,title])=>[title,'#'+key]);
 entries.push(['سجلّي وبنك الأخطاء','#history'],['خطة مقرر فيز 104','pdf/plan.pdf']);
 names.forEach((title,i)=>{
  const n=i+22;
  entries.push(['سلايدات · '+n+' '+title,pdf('slides'+n)],['تجربة · '+n+' '+title,'#lab/'+n],['محاكاة · '+n+' '+title,'#sim/'+n]);
  videos[n].forEach(v=>entries.push(['شرح · '+v.title,v.url]));
 });
 files.filter(f=>examGroups[f.group]).forEach(f=>{
  if(years[f.file])years[f.file].forEach(y=>entries.push([examGroups[f.group]+' · '+y.name,read(f,y.page)]));
  else entries.push([examGroups[f.group]+' · '+f.name,read(f)]);
 });
 const clean=v=>v.toLowerCase().replace(/[أإآ]/g,'ا').replace(/[٠-٩]/g,n=>'٠١٢٣٤٥٦٧٨٩'.indexOf(n)).replace(/\s+/g,'');
 function search(){
  const q=clean(input.value);
  const list=entries.filter(([name])=>clean(name).includes(q)||clean(name).replace(/ال/g,'').includes(q.replace(/ال/g,'')));
  $('#matches').innerHTML=list.slice(0,30).map(([title,url])=>`<a class="row entry" href="${url}" ${url.startsWith('#')?'':'target="_blank" rel="noopener"'}>${title}<span>↖</span></a>`).join('')||'<p>جرّب رقم الفصل أو اسم الموضوع.</p>';
 }
 window.findCourse=()=>{search();finder.showModal();input.focus();input.select()};
 input.oninput=search;
 input.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();$('#matches a')?.click()}};
 $('#matches').onclick=e=>{if(e.target.closest('a'))finder.close()};
 finder.addEventListener('click',e=>{if(e.target===finder)finder.close()});
 document.addEventListener('keydown',e=>{
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();findCourse()}
  if(e.key==='Escape')$('.bar').classList.remove('expanded');
 });
 $('#menu').onclick=()=>$('.bar').classList.toggle('expanded');
 $('.bar').addEventListener('click',event=>{
  const link=event.target.closest('a');
  if(link){$('.bar').classList.remove('expanded');if(link.hash===location.hash)scrollTo(0,0)}
 });
};
window.renderStory=(root,{load,icon,link,names,pdf})=>{
 const scores=load('history',[]).slice(0,6).reverse();
 const n=scores.length;
 const tally=scores.map(h=>Math.round(100*h.score/h.total));
 const barData=n?tally:[15,15,30,40];
 const barLabels=n?scores.map((_,i)=>i+1):['نصفي ١','نصفي ٢','عملي','نهائي'];
 const title=load('current',null)?'تابع المحاولة':'خطة المقرر';
 const action=title==='تابع المحاولة'?'#quiz':'pdf/plan.pdf';
 root.innerHTML=`
 <section class="scene-one">
  <h1 class="scene-title" dir="ltr" aria-label="PHYS 104"><span>PHYS</span><span>104</span></h1>
  <div class="intro"><h2>الكهرباء والمغناطيسية</h2><p>فيز 104 <i></i> جامعة الملك سعود</p></div>
  <div class="dock">
   <button class="command" aria-label="ابحث في المنصة"><svg viewBox="0 0 24 24" width="22" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg><span>ابحث عن فصل، قانون أو اختبار…</span><kbd dir="ltr">Ctrl K</kbd></button>
   <button id="pause" aria-label="إيقاف الحركة" class="optic"></button>
   <button id="down">استكشف المنصة <span>↓</span></button>
  </div>
 </section>
 <section class="scene-two">
 <div class="desk">
  <div class="desk-heading row"><h2>مساحة الدراسة</h2>${link(action,title+' ↖','pill')}</div>
  <div class="bento">
   <a class="tile" href="#exams">${icon('exam')}<h3>الاختبارات السابقة</h3><p>نصفي أول وثانٍ ونهائي</p><div class="sheets"><i></i><i></i><i></i></div></a>
   <div class="focus-frame" aria-hidden="true"></div>
   <a class="tile" href="#slides">${icon('slides')}<h3>سلايدات القاسم</h3><p>11 فصلًا مع شروحات مرئية</p><div class="thumb"><img src="flux.webp" alt="">${icon('play')}</div></a>
   <a class="tile" href="#sabr">${icon('sabr')}<h3>بنك سبر</h3><p>الفصول 22 إلى 25</p><strong>194</strong> سؤالًا</a>
   <a href="${n?'#history':'pdf/plan.pdf'}" class="tile chart"><h3>${n?'نتائجك الأخيرة':'توزيع الدرجات'}</h3>
   <div class="bars">${barData.map((v,i)=>`<div><b>${v}%</b><i style="height:${Math.max(3,v*(n?.85:2))}px"></i>${barLabels[i]}</div>`).join('')}</div></a>
   <div class="focus-caption"><a href="#lab" class="pill">${icon('lab')} المختبر التفاعلي ↖</a></div>
  </div>
 </div>
 </section>
 <section class="scene-three"><div class="detail-copy">
 <span class="chapter">PHYS 104 / 22—32</span>
 <h2>جرّب القوانين</h2><p>اختر فصلًا، غيّر المعطيات وشاهد أثرها في التجربة.</p>
 <div class="tools"><select class="field" id="pick" aria-label="اختر الفصل">${names.map((name,i)=>`<option value="${i+22}">${22+i} · ${name}</option>`).join('')}</select>
 ${link('#lab/22','افتح التجربة ↖','pill primary')}</div>
 </div></section>`;
 $('#pick').onchange=e=>$('.detail-copy a').href='#lab/'+e.target.value;
 $('.command').onclick=window.findCourse;
 $('#down').onclick=()=>$('.scene-two').scrollIntoView({behavior:reduce.matches?'instant':'smooth'});
 function pauseLabel(){
  $('#pause').innerHTML=paused?'▶':'Ⅱ';
  $('#pause').setAttribute('aria-label',paused?'تشغيل الحركة':'إيقاف الحركة');
  $('#pause').hidden=reduce.matches||opaque.matches;
 }
 pauseLabel();
 $('#pause').onclick=()=>{paused=!paused;pauseLabel();dirty=true};
 dirty=true;
};
})();
