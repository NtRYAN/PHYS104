// 4-Act Scroll-Choreographed Camera, Strong 3D Mouse Tracking & Home Experience for PHYS 104
(()=>{
const $=selector=>document.querySelector(selector);
const reduce=matchMedia('(prefers-reduced-motion: reduce)');
const opaque=matchMedia('(prefers-reduced-transparency: reduce)');
const clamp=(n,a=0,b=1)=>Math.max(a,Math.min(b,n));
const smooth=n=>{const t=clamp(n);return t*t*(3-2*t)};
const mix=(a,b,t)=>a+(b-a)*t;

// Rich live pointer kinematics for strong 3D head tracking + Lorentz cursor field
const pointer={
 x:0,y:0,dx:0,dy:0,
 px:innerWidth*.5,py:innerHeight*.5,
 smoothPx:innerWidth*.5,smoothPy:innerHeight*.5,
 vx:0,vy:0,hover:0,active:false
};

let home=true,elapsed=0,last=0,previous='',dirty=true;
let currentMorph=0;
const camera={yaw:0,pitch:0,scroll:0,velocity:0};

window.onPortraitReady=()=>{dirty=true};

addEventListener('pointermove',e=>{
 const nx=e.clientX/Math.max(1,innerWidth)-.5;
 const ny=e.clientY/Math.max(1,innerHeight)-.5;
 pointer.x=nx;pointer.y=ny;
 pointer.px=e.clientX;pointer.py=e.clientY;
 pointer.active=true;
});
addEventListener('pointerleave',()=>{pointer.active=false});

function sectionProgress(el,startFrac=.92,spanFrac=.78){
 if(!el)return 0;
 const rect=el.getBoundingClientRect();
 return clamp((innerHeight*startFrac-rect.top)/(innerHeight*spanFrac));
}

function tick(now){
 requestAnimationFrame(tick);
 if(document.hidden||now-last<(home?15:50)&&!dirty)return;
 const dt=Math.min(.05,(now-last)/1000||.016);
 last=now;
 const frozen=reduce.matches||opaque.matches;
 const key=[scrollY,innerWidth,innerHeight,home,document.documentElement.dataset.theme,frozen].join('/');
 if(!dirty&&key===previous&&frozen)return;
 previous=key;dirty=false;

 if(!frozen){
  elapsed+=dt;
  // Snappy spring-damped head tracking toward cursor
  for(const prop of ['x','y']){
   const name='d'+prop;
   const state=prop==='x'?'yaw':'pitch';
   const targetVal=pointer.active?pointer[prop]:0;
   pointer[name]+=(targetVal-camera[state])*dt*48;
   pointer[name]*=Math.exp(-8.8*dt);
   camera[state]+=pointer[name]*dt;
  }
  // Smooth cursor position & velocity for GPU magnetic swirl field
  const prevX=pointer.smoothPx,prevY=pointer.smoothPy;
  const follow=1-Math.exp(-18*dt);
  pointer.smoothPx+=(pointer.px-pointer.smoothPx)*follow;
  pointer.smoothPy+=(pointer.py-pointer.smoothPy)*follow;
  const instVx=(pointer.smoothPx-prevX)/Math.max(.004,dt);
  const instVy=(pointer.smoothPy-prevY)/Math.max(.004,dt);
  pointer.vx+=(instVx-pointer.vx)*(1-Math.exp(-10*dt));
  pointer.vy+=(instVy-pointer.vy)*(1-Math.exp(-10*dt));
  const hoverGoal=pointer.active?1:0;
  pointer.hover+=(hoverGoal-pointer.hover)*(1-Math.exp(-6*dt));
 }

 // Sync subtle CSS cursor spotlight variable for subtle glass sheen on cards
 document.body.style.setProperty('--mx',`${pointer.smoothPx.toFixed(1)}px`);
 document.body.style.setProperty('--my',`${pointer.smoothPy.toFixed(1)}px`);

 const s1=$('.scene-one'),s2=$('.scene-two'),frame=$('.focus-frame'),s3=$('.scene-three'),s4=$('.scene-four'),s5=$('.scene-five');
 const active=Boolean(home&&s1&&s2&&frame&&s3&&s4&&s5);
 const vh=innerHeight,vw=innerWidth;
 const mobile=vw<760;

 let p12=1,p23=0,p34=0,p45=1;
 if(active){
  const fRect=frame.getBoundingClientRect();
  const s2Target=Math.max(1,fRect.top+scrollY+fRect.height/2-vh*.5);
  const raw12=clamp(scrollY/s2Target);
  if(frozen){
   camera.scroll=raw12;camera.velocity=0;
  }else{
   const steps=Math.ceil(dt/.012);
   for(let i=0;i<steps;i++){
    const iv=dt/steps;
    camera.velocity+=(280*(raw12-camera.scroll)-27*camera.velocity)*iv;
    camera.scroll+=iv*camera.velocity;
   }
  }
  p12=frozen?Number(raw12>.48):smooth(.72*raw12+.28*camera.scroll);
  p23=frozen?Number(sectionProgress(s3,.88,.72)>.45):smooth(sectionProgress(s3,.88,.72));
  p34=frozen?Number(sectionProgress(s4,.88,.74)>.45):smooth(sectionProgress(s4,.88,.74));
  p45=frozen?Number(sectionProgress(s5,.88,.76)>.45):smooth(sectionProgress(s5,.88,.76));
 }

 const day=active
  ?smooth((p12-.28)*2.15)*(1-smooth(p23*1.85))
  :Number(document.documentElement.dataset.theme==='light');
 const light=day>.46;
 document.body.classList.toggle('bright',light);
 document.body.classList.toggle('tight',scrollY>70);

 const sky=Math.round(5+238*day);
 document.body.style.setProperty('--sky-color',`rgb(${sky},${sky},${sky+Math.round(day*3)})`);

 if(active){
  const titleEl=$('.scene-title');
  const introEl=$('.intro');
  const dockEl=$('.dock');
  const deskEl=$('.desk');
  const act3El=$('.act-three-copy');
  const act4El=$('.act-four-copy');

  const heroFade=1-smooth(p12*2.2);
  // Subtle opposite-direction parallax on giant PHYS 104 title for true 3D depth!
  const titleShiftX=-camera.yaw*26;
  const titleShiftY=-camera.pitch*14;
  titleEl.style.opacity=heroFade;
  titleEl.style.transform=`translate(calc(-50% + ${titleShiftX.toFixed(1)}px),calc(-50% + ${titleShiftY.toFixed(1)}px)) scale(${1-p12*.22})`;
  introEl.style.opacity=1-smooth(p12*2.4);
  dockEl.style.opacity=1-smooth(p12*2.8);
  dockEl.inert=p12>.26;
  dockEl.style.visibility=p12>.36?'hidden':'visible';

  const deskVis=smooth(p12*2.4)*(1-smooth((p23-.12)*2.1));
  deskEl.style.opacity=clamp(deskVis);
  deskEl.style.transform=`translateY(${(1-smooth(p12*2.2))*24}px)`;

  if(act3El){
   const v3=smooth((p23-.20)*1.9)*(1-smooth((p34-.15)*2.0));
   act3El.style.opacity=clamp(v3,.10,1);
  }
  if(act4El){
   const v4=smooth((p34-.18)*1.85)*(1-smooth((p45-.12)*2.0));
   act4El.style.opacity=clamp(v4,.10,1);
  }
  const act5El=$('.scene-five .detail-copy');
  if(act5El){
   act5El.style.opacity=clamp(smooth((p45-.22)*1.85),.12,1);
  }
 }

 // Sculpture framing across all 4 acts:
 // Act I = Classic PHYS 104 3D Field (0), Act II & III = Maxwell (1), Act IV = Max Planck (2)
 let x=vw*.5,y=vh*.5,radius=Math.min(vw*.24,vh*.31),macro=0,opacity=light?.13:.20;
 let stage=null,burst=0;
 let targetMorph=0;

 if(active){
  const fRect=frame.getBoundingClientRect();

  // Act I: Signature PHYS 104 3D Electromagnetic Field floating cleanly below navbar & inside PHYS 104
  const x1=vw*.5;
  const y1=vh*(mobile?.44:.485);
  const r1=Math.min(vw*(mobile?.33:.205),vh*(mobile?.235:.265));

  // Act II: Morphs cleanly from Field -> James Clerk Maxwell inside the Obsidian Cinema Stage
  const x2=fRect.left+fRect.width*.5;
  const y2=fRect.top+fRect.height*(mobile?.68:.73);
  const r2=Math.min(fRect.width*(mobile?.44:.45),fRect.height*.43);

  // Act III: Dramatic Close-Up 83K Kin Dot-Matrix Maxwell on LEFT
  const x3=mobile?vw*.5:vw*.25;
  const y3=mobile?vh*.32:vh*.595;
  const r3=Math.min(vw*(mobile?.54:.41),vh*(mobile?.42:.585));

  // Act IV: Particle Morph -> Dramatic Close-Up 83K Kin Dot-Matrix Max Planck on RIGHT
  const x4=mobile?vw*.5:vw*.76;
  const y4=mobile?vh*.32:vh*.59;
  const r4=Math.min(vw*(mobile?.54:.41),vh*(mobile?.42:.585));

  x=mix(x1,x2,p12);
  y=mix(y1,y2,p12);
  radius=mix(r1,r2,p12);

  x=mix(x,x3,p23);
  y=mix(y,y3,p23);
  radius=mix(radius,r3,p23);

  x=mix(x,x4,p34);
  y=mix(y,y4,p34);
  radius=mix(radius,r4,p34);

  macro=smooth((p23-.15)*1.45)*(1-smooth(p45*1.6));
  burst=Math.max(Math.sin(p12*Math.PI)*.42,Math.sin(p23*Math.PI)*.16,Math.sin(p34*Math.PI)*.78);
  opacity=mobile?(p23>.2&&p45<.4?.36:1):(1-p45*.18);

  const stageAlpha=smooth((p12-.32)*2.2)*(1-smooth(p23*2.4));
  if(stageAlpha>.01){
   stage={x:fRect.left,y:fRect.top,w:fRect.width,h:fRect.height,r:mobile?24:32,alpha:stageAlpha};
  }

  // Linear progression: 0 (Field) -> 1 (Maxwell in Act II & III) -> 2 (Planck in Act IV) -> Wave Cloud (Act V)
  targetMorph=smooth(p12)+smooth(p34);
 }

 if(frozen)currentMorph=targetMorph;
 else currentMorph+=(targetMorph-currentMorph)*Math.min(1,dt*7.5);

 // Iconic graceful trefoil pose with gentle aesthetic breathing sway (never spins edge-on!)
 // + smoothly clamped noble portrait angle (±8.5° / ±5°) for Maxwell (1) & Planck (2)
 const clampAngle=(v,lim)=>Math.max(-lim,Math.min(lim,v));
 const isScientist=smooth(clamp(currentMorph*1.25));
 const fieldTurn=frozen?-.21:-.21+.14*Math.sin(elapsed*.32)+clampAngle(camera.yaw*.38,0.28);
 const fieldTilt=frozen?.22:.22+.09*Math.cos(elapsed*.28)+clampAngle(camera.pitch*.26,0.20);
 const bustTurn=frozen?0:clampAngle(.035*Math.sin(elapsed*.45)+camera.yaw*.28+(active?mix(0,-.04,p23)+mix(0,.06,p34):0),0.145);
 const bustTilt=frozen?0:clampAngle(.015+.025*Math.cos(elapsed*.38)+camera.pitch*.17,0.09);

 const turn=mix(fieldTurn,bustTurn,isScientist);
 const tilt=mix(fieldTilt,bustTilt,isScientist);

 drawField({
  time:elapsed,
  x,y,radius,
  turn,tilt,
  morph:currentMorph,
  burst,
  macro,
  wave:active?p45:1,
  light,
  opacity,
  stage,
  mousePx:[pointer.smoothPx,pointer.smoothPy],
  mouseHover:frozen?0:pointer.hover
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
 entries.push(['سجلّي وبنك الأخطاء','#history'],['خطة مقرر فيز 104','pdf/plan.pdf'],['دائرة RLC التفاعلية','#circuit']);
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
 <!-- ACT I: Monumental PHYS 104 Electromagnetic Field Hero -->
 <section class="scene-one">
  <h1 class="scene-title" dir="ltr" aria-label="PHYS 104"><span>PHYS</span><span>104</span></h1>

  <div class="intro editorial-intro">
   <h2>الكهرباء والمغناطيسية</h2>
   <p>منصة تفاعلية حية تجمع القوانين، المحاكاة الذكية، والاختبارات السابقة في مكان واحد.</p>
  </div>

  <div class="dock">
   <button class="command" aria-label="ابحث في المنصة"><svg viewBox="0 0 24 24" width="20" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg><span>ابحث عن فصل، قانون أو اختبار…</span><kbd dir="ltr">Ctrl K</kbd></button>
   <button id="down">استكشف المنصة <span>↓</span></button>
  </div>
 </section>

 <!-- ACT II: Crisp Alabaster Light Showcase with Obsidian Cinema Centerpiece -->
 <section class="scene-two">
  <div class="desk">
   <div class="desk-heading row">
    <h2>كل ما تحتاجه، في مكان هادئ</h2>
    ${link(action,title+' ↖','pill')}
   </div>

   <div class="bento">
    <a class="tile" href="#exams">
     ${icon('exam')}
     <h3>الاختبارات السابقة</h3>
     <p>نصفي أول وثانٍ ونهائي بالتصحيح</p>
     <div class="sheets"><i></i><i></i><i></i></div>
    </a>

    <div class="focus-frame" aria-hidden="true">
     <div class="stage-head">
      <span class="stage-pill"><i></i> فيز 104</span>
      <p class="stage-quote">الكهرباء، المغناطيسية، والمختبر<br><span>بين يديك في واجهة واحدة.</span></p>
     </div>
    </div>

    <a class="tile" href="#slides">
     ${icon('slides')}
     <h3>سلايدات القاسم</h3>
     <p>11 فصلًا مع شروحات مرئية</p>
     <div class="thumb"><img src="flux.webp" alt="">${icon('play')}</div>
    </a>

    <a class="tile portrait-tile" href="#sabr">
     <div class="tile-top-row">
      ${icon('sabr')}
      <img class="portrait-badge" src="portraits/maxwell_studio.png" alt="جيمس كليرك ماكسويل" loading="lazy">
     </div>
     <h3>بنك سبر</h3>
     <p>الفصول 22 إلى 25</p>
     <strong>194</strong><small>سؤالًا محلولًا</small>
    </a>

    <a href="${n?'#history':'pdf/plan.pdf'}" class="tile chart">
     <h3>${n?'نتائجك الأخيرة':'توزيع الدرجات'}</h3>
     <div class="bars">${barData.map((v,i)=>`<div><b>${v}%</b><i style="height:${Math.max(4,v*(n?.85:2))}px"></i>${barLabels[i]}</div>`).join('')}</div>
    </a>

    <div class="focus-caption">
     <a href="#lab" class="pill stage-cta">${icon('lab')} المختبر التفاعلي ↖</a>
    </div>
   </div>

   <div class="stage-prompt-wrap">
    <button type="button" class="stage-prompt" id="stageFind">
     <span class="prompt-label">اسأل أو انتقل مباشرة إلى فصل، قانون، أو نموذج اختبار…</span>
     <span class="prompt-chips">
      <span>المحاكي</span><span>القوانين</span><span>الملخص</span>
     </span>
    </button>
   </div>
  </div>
 </section>

 <!-- ACT III: Open-Space Editorial Split — James Clerk Maxwell 65K LiDAR Close-Up -->
 <section class="scene-three">
  <div class="split-wrap">
   <div class="act-three-copy editorial-open">
    <h2>معادلات توحّد<br><span>الكهرباء والمغناطيسية</span></h2>
    <p>من قانون غاوس والجهد الكهربائي حتى فاراداي والتيار المتردد — كل قانون مربوط بتجربته وأسئلته النموذجية.</p>

    <div class="eq-grid" dir="ltr" aria-label="معادلات ماكسويل الأربع">
     <div class="eq-card"><small>GAUSS · E</small><b>∇ · E = ρ / ε₀</b></div>
     <div class="eq-card"><small>GAUSS · B</small><b>∇ · B = 0</b></div>
     <div class="eq-card"><small>FARADAY</small><b>∇ × E = −∂B/∂t</b></div>
     <div class="eq-card accent"><small>AMPÈRE–MAXWELL</small><b>∇ × B = μ₀J + μ₀ε₀∂E/∂t</b></div>
    </div>

    <div class="telemetry-card">
     <div class="row">
      <span class="tel-title">تغطية المقرر · 11 فصلًا</span>
      <span class="tel-num" dir="ltr">CH 22 → 32</span>
     </div>
     <div class="tel-bars" aria-hidden="true">
      <i style="height:42%"></i><i style="height:68%"></i><i style="height:56%"></i>
      <i style="height:82%"></i><i style="height:64%"></i><i style="height:74%"></i>
      <i style="height:52%"></i><i style="height:90%"></i><i style="height:70%"></i>
      <i style="height:60%"></i><i class="peak" style="height:100%"></i>
     </div>
    </div>

    <div class="tools">
     ${link('#laws','استعرض القوانين ↖','pill primary')}
     ${link('#summary','الملخص الشامل','pill')}
     ${link('#exams','الاختبارات','pill')}
    </div>
   </div>
   <div class="split-spacer" aria-hidden="true"></div>
  </div>
 </section>

 <!-- ACT IV: Particle Morph -> Open-Space Editorial Split — Max Planck 83K Dot-Matrix -->
 <section class="scene-four">
  <div class="split-wrap reverse">
   <div class="split-spacer" aria-hidden="true"></div>
   <div class="act-four-copy editorial-open">
    <h2>تدرّب بذكاء<br><span>واختبر فهمك الحي</span></h2>
    <p>انتقل من القراءة إلى التطبيق العملي عبر المحاكي التكيّفي الذكي ومختبر دائرة RLC التفاعلي، مع متابعة فورية لنقاط القوة والأخطاء.</p>

    <div class="quick-cards">
     <a href="#sim" class="mini-card">
      <span class="chapter">AI SIM</span>
      <strong>المحاكي التكيّفي</strong>
      <small>أسئلة ذكية تتكيّف مع مستواك ←</small>
     </a>
     <a href="#circuit" class="mini-card">
      <span class="chapter">RLC · CH 32</span>
      <strong>مختبر دائرة RLC</strong>
      <small>راقب الموجة، الرنين، والحمل ←</small>
     </a>
    </div>

    <div class="tools">
     ${link('#sim','ابدأ المحاكاة الآن ↖','pill primary')}
     ${link('#history','سجلّي وبنك الأخطاء','pill')}
    </div>
   </div>
  </div>
 </section>

 <!-- ACT V: Original Undulating Silk Wave Cloud Finale ("جرّب القوانين") -->
 <section class="scene-five">
  <div class="detail-copy">
   <span class="chapter">PHYS 104 / 22—32</span>
   <h2>جرّب القوانين</h2>
   <p>اختر فصلًا، غيّر المعطيات وشاهد أثرها في التجربة.</p>
   <div class="tools">
    <select class="field" id="pick" aria-label="اختر الفصل">${names.map((name,i)=>`<option value="${i+22}">${22+i} · ${name}</option>`).join('')}</select>
    ${link('#lab/22','افتح التجربة ↖','pill primary')}
   </div>
  </div>
 </section>`;

 $('#pick').onchange=e=>$('.scene-five .detail-copy a').href='#lab/'+e.target.value;
 $('.command').onclick=window.findCourse;
 $('#stageFind').onclick=window.findCourse;
 $('#down').onclick=()=>$('.scene-two').scrollIntoView({behavior:reduce.matches?'instant':'smooth'});
 dirty=true;
};
})();
