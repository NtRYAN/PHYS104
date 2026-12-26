(()=>{
const root=document.querySelector('#content');
const $=selector=>document.querySelector(selector);
const paths={
  moon:'M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10Z',
  sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1',
  calc:'M7 2h10q3 0 3 3v14q0 3-3 3H7q-3 0-3-3V5q0-3 3-3M8 7h8m-8 5h.2m3.8 0h.2m3.8 0h.2M8 17h.2m3.8 0h.2m3.8 0h.2',
  history:'M3 11a9 9 0 1 1 2 7M3 5v6h6m3-4v6l3 2',
  arrow:'M20 12H4m7-7-7 7 7 7',open:'M18 18 6 6m0 10V6h10',
  exam:'M15 2H6a2 2 0 0 0-2 2v16q0 2 2 2h12q2 0 2-2V7L15 2Zm0 0v6h5M8 12h7m-7 5h4',
  slides:'M2 4h20M4 4v12h16V4M12 16v5m-4 1 4-3 4 3M7 12l4-4 3 3 3-3',
  sabr:'M2 5q5-2 10 1 5-3 10-1v15q-5-2-10 1-5-3-10-1V5Zm10 1v15',
  lab:'M2 12h4l3-9 5 18 3-9h5',
  play:'M7 4v16l13-8Z',sim:'M13 2 3 14h8l-1 8 11-13h-9z'
};
function icon(key){
 return `<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[key]}"/></svg>`
}
const names=['المجالات الكهربائية','توزيع الشحنة وقانون غاوس','الجهد الكهربائي','السعة والعوازل','التيار والمقاومة','دوائر التيار المستمر','المجالات المغناطيسية','مصادر المجال المغناطيسي','قانون فاراداي','الحث الذاتي','دوائر التيار المتردد'];
const sections=['3, 4, 5, 6','2, 3, 4','1, 2, 3, 6','1, 2, 3, 4, 5','1, 2, 4, 6','1, 2, 3','1, 2, 3, 4','1, 2, 3, 4, 5','1, 2','1, 3','1–7'];
const navigation={home:'الرئيسية',exams:'الاختبارات',slides:'السلايدات',summary:'الملخص',sabr:'سبر',sim:'المحاكي',lab:'المختبر',laws:'القوانين'};
const examGroups={mid1:'النصفي الأول',mid2:'النصفي الثاني',final:'النهائي'};
const read=(item,page=1)=>'#read/'+files.indexOf(item)+'/'+page;
const pdf=(file,page=1)=>read(files.find(f=>f.file==='pdf/'+file+'.pdf'),page);
const sessionData=new Map();
function save(key,value){
 try{localStorage.setItem('p104-'+key,JSON.stringify(value));sessionData.delete(key)}
 catch{sessionData.set(key,value)}
}
function load(key,fallback){
 if(sessionData.has(key))return sessionData.get(key)??fallback;
 try{return JSON.parse(localStorage.getItem('p104-'+key)||'null',(field,value)=>
  field==='title'&&typeof value==='string'?value.replace(/47-2 حل ابو اسامة$/, '1447-2'):value)??fallback}
 catch{return fallback}
}
const link=(href,label,cls='chip')=>`<a class="${cls}" href="${href}">${label}</a>`;
const heading=(text)=>`<h1 class="page-title">${text}</h1>`;
const math=()=>renderMathInElement(root,{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],throwOnError:false});
$('#nav').innerHTML=Object.entries(navigation).map(([id,label])=>link('#'+id,label,'')).join('');
$('#history').innerHTML=icon('history')+'سجلّي';
$('#history').title='سجلّي';
$('#calc').innerHTML=icon('calc');
initCasio991($('#calcModal'),[$('#calc')]);
function theme(mode){
 document.documentElement.dataset.theme=mode;
 $('#theme').innerHTML=icon(mode==='dark'?'sun':'moon');
 save('mode',mode);
}
theme(load('mode','dark'));
$('#theme').onclick=()=>{
 if(document.body.classList.contains('immersive')){
  const selector=document.body.classList.contains('bright')?'.scene-one':'.scene-two';
  $(selector).scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth'});
 }else theme(document.documentElement.dataset.theme==='dark'?'light':'dark');
};
document.addEventListener('keydown',e=>{if(e.key==='Escape')$('#calcModal').classList.add('hidden')});
function home(){
 renderStory(root,{load,icon,link,names,pdf});
}

const recentPapers={mid112:past4,mid113:past1,mid29:past2,final7:past3};
const stem=f=>f.file.slice(4,-4);
const examLink=(f,p=1)=>'#exam/'+files.indexOf(f)+'/'+p;
function paperRows(file,page){
 const rows=examCrops[file+'_'+page];
 // The second crop is the option strip of Q1, now included in the first card.
 return file==='final6'?rows?.filter(([pg,j])=>pg!==1||j!==1):rows;
}
function formatExamName(raw){
 const s=String(raw).trim()
  .replace(/^481$/,'1448-1')
  .replace(/^1441-1440-/,'1440/1441-')
  .replace(/^(\d{2})\s*-\s*(\d{2})\s*S$/i,'14$1/14$2-S')
  .replace(/^(\d{2})\s*-\s*S$/i,'14$1-S')
  .replace(/^(\d{2})(?=\s*-)/,'14$1');
 const m=s.match(/^(\d{4}(?:\/\d{4})?)\s*-\s*([123]|S)(?:\s*(.*))?$/i);
 if(!m)return s;
 const terms={'1':'الفصل الأول','2':'الفصل الثاني','3':'الفصل الثالث','S':'الفصل الصيفي'};
 const note=(m[3]||'').trim();
 return `${m[1]} هـ · ${terms[m[2].toUpperCase()]||m[2]}${note?' · '+note:''}`;
}
function startPaper(f,p){
 const file=stem(f),year=years[f.file]?.find(v=>v.page===p);
 const rawName=year?.name||f.name.replace(/^481$/,'1448-1');
 const name=formatExamName(rawName);
 const tag=({mid1:'M1',mid2:'M2',final:'F'})[f.group]+' - '+rawName.replace(/14(\d\d)/g,'$1').replace(/ هـ · الفصل (الأول|الثاني|الثالث)/,(_,n)=>' - '+(['الأول','الثاني','الثالث'].indexOf(n)+1));
 const title=examGroups[f.group]+' · '+(recentPapers[file]?formatExamName(['final7','mid112'].includes(file)?'1447-2':'1448-1'):name);
 const rows=paperRows(file,p);
 const items=recentPapers[file]||rows?.map(([page,j],i)=>({
  id:'scan-'+file+'-'+page+'-'+j,tag,page,source:f.file,context:rows.slice(Math.max(0,i-6),i).map(([pg,k])=>'archive/'+file+'_'+pg+'_'+k+'.webp'),scan:'archive/'+file+'_'+page+'_'+j+'.webp'
 }));
 if(!items)return location.replace('#exams/'+f.group);
 const current=load('current',null);
 if(current?.questions[0]?.id===items[0].id&&current.title===title){location.replace('#quiz');return}
 runQuiz(title,items);
}
function questionView(item){
 if(!item.scan)return item;
 const key=item.scan.split('/').pop().split('?')[0].replace('.webp','');
 const card=window.examCards[key];
 if(card?.derived && card.text && card.options){
   return {...item,include:false,pic:null,diagram:null,fig:null,...card};
 }
 return {...item,...card};
}
function paperCard(q,position){
 const tag=q.tag?.replace(/حل ابو اسامة|محلول/g,'').trim()||('M'+q.id[4]+' - 48 - 1');
 const stamp='['+tag.replace(/\s*-\s*/g,' - ')+']';
 const src=q.fig||(!q.text||q.include?q.pic||q.scan:null);
 const figure=q.diagram||(src?`<a href="${src}" target="_blank" rel="noopener"><img loading="lazy" src="${src}" alt="${q.fig?'رسم':'صورة'} السؤال ${position+1}، اضغط للتكبير"></a>`:'');
 return `<article class="sheet" dir="ltr"><div class="stamp">${stamp}</div>
 ${q.text?`<div class="stem" dir="auto">${q.text}</div>`:''}
 ${figure?`<div class="diagramFrame ${q.fig||q.diagram?'figureOnly':'fullScan'}">${figure}</div>${src&&!q.diagram?'<button class="examZoom" type="button">تكبير '+(q.fig?'الرسم':'السؤال')+'</button>':''}`:''}</article>`;
}
document.addEventListener('click',event=>{
 const trigger=event.target.closest('.examZoom,.diagramFrame a');
 if(!trigger||event.ctrlKey||event.metaKey)return;
 const original=trigger.closest('.sheet')?.querySelector('.diagramFrame img');
 if(!original)return;
 event.preventDefault();
 const dialog=document.createElement('dialog');
 dialog.className='examLens';
 dialog.setAttribute('aria-label','تكبير الصورة');
 dialog.innerHTML='<form method="dialog"><button>إغلاق</button><label>التكبير <input type="range" min="100" max="450" step="25" value="100"></label><output></output></form><div dir="ltr" tabindex="0"><img></div>';
 const img=dialog.querySelector('img'),slider=dialog.querySelector('input'),pane=dialog.querySelector('div');
 img.alt=original.alt;img.src=original.src;
 slider.oninput=()=>{
  const x=(pane.scrollLeft+pane.clientWidth/2)/pane.scrollWidth;
  img.style.width=slider.value+'%';
  pane.scrollLeft=pane.scrollWidth*x-pane.clientWidth/2;
  dialog.querySelector('output').value=slider.value+'%';
 };
 dialog.onclose=()=>dialog.remove();
 document.body.append(dialog);
 dialog.showModal();
 slider.value=Math.min(225,Math.max(100,Math.round(original.naturalWidth/pane.clientWidth*4)*25));
 slider.oninput();
 pane.scrollLeft=0;
});
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey||e.repeat||!$('.sourceQuiz #next')||$('dialog[open]')||!$('#calcModal').classList.contains('hidden')||e.target.closest('input,textarea,select,[contenteditable=true]'))return;
 const k=e.key.toUpperCase();
 const selector=({ARROWLEFT:'#next',ARROWRIGHT:'#prev',F:'#flag'})[k]||(/^[A-E]$/.test(k)?'[data-option="'+letters.indexOf(k)+'"]':'');
 if(selector){e.preventDefault();$(selector)?.click()}
});
function exams(group='mid1'){
 if(!examGroups[group])group='mid1';
 const items=files.filter(f=>f.group===group);
 const collection=items.find(f=>years[f.file]);
 const practice={mid1:window.past1,mid2:window.past2,final:window.past3}[group];
 const recent=items.filter(i=>i!==collection).reverse().map(f=>({item:f,rawName:f.name,name:formatExamName(f.name),page:1,hint:f.pages+' صفحات'}));
 const archived=[...years[collection.file]].reverse().map(f=>({...f,rawName:f.name,name:formatExamName(f.name),item:collection,hint:'ص '+f.page+'–'+f.endPage}));
 root.innerHTML=heading('الاختبارات السابقة')+`<div class="row"><div class="tools">${Object.entries(examGroups).map(([id,title])=>link('#exams/'+id,title,'chip '+(group===id?'active':''))).join('')}</div><input class="field" type="search" placeholder="ابحث بالسنة أو الفصل" aria-label="بحث في الاختبارات"></div><div class="list"></div>`;
 if(practice?.length){
 const year=formatExamName(group==='final'?'1447-2':'1448-1');
 const banner=document.createElement('div');
 banner.className='panel row group';
 banner.innerHTML='<div><h3>'+examGroups[group]+' · '+year+'</h3><p class="muted">'+practice.length+' سؤالًا مع التصحيح والشرح</p></div><button class="pill primary">حلّ النموذج التفاعلي</button>';
 banner.querySelector('button').onclick=()=>runQuiz(examGroups[group]+' · '+year,practice);
 $('.list').before(banner);
 }
 function render(){
 const query=$('.field').value.trim().replace(/[٠-٩]/g,n=>'٠١٢٣٤٥٦٧٨٩'.indexOf(n)).replace(/\s/g,'');
 const list=(rows,title)=>{const matches=rows.filter(r=>(r.name+' '+(r.rawName||'')).replace(/\s/g,'').includes(query));
 return matches.length?`<h2 class="group">${title}</h2><div class="grid">${matches.map(r=>`<article class="panel paperLink"><a href="${examLink(r.item,r.page)}"><div class="row"><span class="chapter">${examGroups[group]}</span>${icon('open')}</div><h3 class="group" dir="rtl">${r.name}</h3><span class="muted">${(recentPapers[stem(r.item)]||paperRows(stem(r.item),r.page))?.length} سؤال · ${gradingHint(stem(r.item),r.page)}</span></a></article>`).join('')}</div>`:''};
 $('.list').innerHTML=list(recent,'ملفات الربيدة')+list(archived,'أرشيف التجميعات')||'ما لقينا اختبارًا بهذه السنة.';
 }
 $('.field').oninput=render;render();
}
function slides(){
 root.innerHTML=heading('سلايدات د. عبدالعزيز القاسم')+`<div class="teacherTop"><span class="muted" aria-live="polite">شروحات <bdi>${lectures.name}</bdi> حسب موضوع كل فصل</span><div class="teacherButtons">${lectures.picker()}${link('pdf/plan.pdf','خطة 4472 ↗')}</div></div><div class="grid group">${names.map((name,i)=>{
 const ch=i+22;
 return `<section class="panel chapter-card"><div class="row"><span class="chapter">CH ${ch}</span>${link('#lab/'+ch,icon('lab')+' تجربة')}</div><h3>${name}</h3><p class="muted">الأقسام المطلوبة <bdi>${sections[i]}</bdi></p>
 <div class="tools">${link(pdf('slides'+ch),'عرض السلايدات','chip primary')}${link('#sim/'+ch,'تدرّب')}</div>
 ${lectures.rows(ch,v=>`<div class="video-row"><a target="_blank" rel="noopener" class="clip" href="${v.url}">${icon('play')}${v.title}</a>${v.page?link(pdf('slides'+ch,v.page),'ص '+v.page,'jump'):'<small class="muted">إثرائي</small>'}</div>`)}</section>`}).join('')}</div>`;
 lectures.bind(root,slides);
}
function bank(){
 root.innerHTML=heading('بنك سبر')+`<div class="row"><span class="muted">أسئلة النصفي الأول والنهائي المتاحة في سبر للفصول 22–25</span>${link(pdf('review0'),'المراجعة التمهيدية')}</div>
 <div class="cards group">${names.slice(0,4).map((name,i)=>`<section class="panel"><span class="chapter">CH ${22+i}</span><h3>${name}</h3><p class="sub">${sabr.filter(q=>q.chapter===22+i).length} سؤالًا</p><div class="tools group"><button class="chip primary" data-ch="${22+i}">حلّ الأسئلة</button>${link(pdf('sabr'+(22+i)),'الملف الأصلي')}</div></section>`).join('')}</div>
 <section class="panel group"><h2>تدرّب حسب الاختبار</h2><div class="tools group"><select class="field" aria-label="اختر الاختبار">${[...new Set(sabr.map(q=>q.tag))].map(t=>`<option value="${t}">${t.startsWith('F')?'نهائي':'نصفي أول'} 14${t.split('-').slice(1).join('-')} · ${sabr.filter(q=>q.tag===t).length} سؤال</option>`).join('')}</select><button class="pill primary" id="bytag">ابدأ التدريب</button></div></section>`;
 root.querySelectorAll('[data-ch]').forEach(b=>b.onclick=()=>runQuiz('سبر · '+names[b.dataset.ch-22],sabr.filter(q=>q.chapter===+b.dataset.ch)));
 $('#bytag').onclick=()=>runQuiz('سبر · '+$('.field').value,sabr.filter(q=>q.tag===$('.field').value));
}

const formulas=[
 ['المجال وقوة كولوم','F=k|q_1q_2|/r^2','\\vec E=\\vec F/q_0','E=k|q|/r^2','\\vec p=q\\vec d','\\vec\\tau=\\vec p\\times\\vec E'],
 ['التدفق والشحنة المحصورة','\\Phi_E=EA\\cos\\theta','\\oint\\vec E\\cdot d\\vec A=Q_{in}/\\varepsilon_0','E_{wire}=\\lambda/(2\\pi\\varepsilon_0 r)','E_{sheet}=\\sigma/(2\\varepsilon_0)'],
 ['الجهد وطاقة الوضع','\\Delta V=-\\int_a^b\\vec E\\cdot d\\vec s','V=k\\sum_i q_i/r_i','U=qV','U_{12}=kq_1q_2/r'],
 ['المكثفات والعوازل','C=Q/\\Delta V','C=\\kappa\\varepsilon_0 A/d','C_{parallel}=\\sum C_i','1/C_{series}=\\sum 1/C_i','U=C(\\Delta V)^2/2'],
 ['قانون أوم والقدرة','I=dQ/dt','I=n|q|Av_d','R=\\rho L/A','\\Delta V=IR','P=I\\Delta V=I^2R'],
 ['كيرشوف ودوائر الشحن','R_{series}=\\sum R_i','1/R_{parallel}=\\sum 1/R_i','\\sum I_{in}=\\sum I_{out}','\\sum\\Delta V=0','q(t)=C\\mathcal E(1-e^{-t/RC})'],
 ['القوة المغناطيسية','\\vec F=q\\vec v\\times\\vec B','r=mv_\\perp/(|q|B)','\\vec F=I\\vec L\\times\\vec B','\\tau=NIAB\\sin\\theta'],
 ['أمبير والمجال حول سلك','B=\\mu_0 I/(2\\pi r)','B_{center}=\\mu_0 NI/(2R)','B_{solenoid}=\\mu_0 nI','\\oint\\vec B\\cdot d\\vec s=\\mu_0 I_{in}'],
 ['فاراداي ولنز','\\Phi_B=BA\\cos\\theta','\\mathcal E=-N\\,d\\Phi_B/dt','|\\mathcal E|=B\\ell v\\quad(\\perp)'],
 ['المحث وطاقة المجال','L=N\\Phi_B/I','\\mathcal E_L=-L\\,dI/dt','U_B=LI^2/2','\\tau_{RL}=L/R'],
 ['المفاعلة والرنين','\\omega=2\\pi f','X_L=\\omega L','X_C=1/(\\omega C)','Z=\\sqrt{R^2+(X_L-X_C)^2}','I_{rms}=V_{rms}/Z','\\omega_0=1/\\sqrt{LC}','P_{avg}=I_{rms}V_{rms}\\cos\\phi']
];
function laws(){
 root.innerHTML=heading('القوانين والثوابت')+`<input type="search" class="field" placeholder="ابحث بالفصل أو الموضوع" aria-label="بحث في القوانين"><div class="panel group" dir="ltr">${['k=8.99\\times10^9\\ \\mathrm{N\\,m^2/C^2}','e=1.602\\times10^{-19}\\ \\mathrm C','\\varepsilon_0=8.85\\times10^{-12}\\ \\mathrm{F/m}','\\mu_0\\approx4\\pi\\times10^{-7}\\ \\mathrm{H/m}'].map(eq=>`<div class="formula">$${eq}$</div>`).join('')}</div>
 <div class="grid">${formulas.map(([title,...eqs],i)=>`<section class="panel"><div class="row"><span class="chapter">CH ${i+22}</span>${link('#lab/'+(22+i),'جرّب')}</div><h3 class="group">${title}</h3>${eqs.map(eq=>`<div class="formula">$${eq}$</div>`).join('')}</section>`).join('')}</div>`;
 math();
 $('.field').oninput=e=>root.querySelectorAll('.grid .panel').forEach((el,i)=>el.hidden=!(names[i]+el.textContent).includes(e.target.value.trim()));
}
function lab(chapter){
 root.innerHTML=heading('المختبر التفاعلي')+'<a href="#circuit" class="panel rlcEntry"><div><span class="chapter">RLC · CH 32</span><h2>دائرة التقويم والترشيح</h2><p class="muted">جرّب الحمل الزائد وراقب الإشارة والحرارة ←</p></div><img src="rlc/view1.png" alt=""></a><div id="experiment"></div><div id="drift"></div>';
 const target=$('#experiment');
 function showDrift(){
 $('#drift').innerHTML=target.querySelector('select')?.value==='26'?`<section class="panel group"><h3>التيار الاصطلاحي وحركة الإلكترونات</h3><p class="sub">يمثّل الصف العلوي اتجاه التيار الاصطلاحي إلى اليمين. تنجرف الإلكترونات في السلك المعدني بالاتجاه المعاكس.</p><img class="drift" src="drift.webp" alt="الشحنات الموجبة إلى اليمين والإلكترونات إلى اليسار"></section>`:'';
 }
 openLab(target,chapter);
 target.addEventListener('change',showDrift);
 showDrift();
}
const corrections={'sabr-22-61':1,'sabr-24-48':3,'sabr-24-25':0};
const letters=['A','B','C','D','E'];
function correct(q){
 const raw=corrections[q.id]??q.correct_answer??q.answer;
 const index=typeof raw==='string'?letters.indexOf(raw.trim().toUpperCase()):raw;
 return Number.isInteger(index)&&index>=0&&index<(q.options?.length||4)?index:null;
}
function gradingHint(file,page){
 const rows=recentPapers[file]||paperRows(file,page)||[];
 const count=rows.filter(row=>Number.isInteger(correct(Array.isArray(row)?window.examCards[file+'_'+row.join('_')]||{}:row))).length;
 if(count&&count===rows.length&&rows.every(row=>Array.isArray(row)&&window.examCards[file+'_'+row.join('_')]?.derived))return 'تصحيح وشرح · مفتاح مستنتج من الحل';
 return !count?'لا يوجد مفتاح لهذا النموذج · تُحفظ إجاباتك دون درجة':count<rows.length?'تصحيح جزئي · '+count+' من '+rows.length:'تصحيح آلي';
}
const finishLabel='إنهاء الاختبار وإظهار النتيجة';
const accepted={'sabr-24-25':[0,1],'sabr-24-59':[2,3],'sabr-24-70':[2,3]};
const mark=(q,n)=>accepted[q.id]?.includes(n)??(n===correct(q));
function examRows(state){
 return state.questions.map((item,i)=>{
   const q=questionView(item),choice=state.answers[i],key=correct(q);
   const status=!Number.isInteger(key)?'manual':choice==null?'skipped':mark(q,choice)?'right':'wrong';
   return {q,choice,key,status,i};
 });
}
function submitPaper(state,title){
 const rows=examRows(state);
 const scored=rows.filter(r=>r.status!=='manual');
 const mistakes=load('mistakes',{});
 for(const {q,i,status} of scored){
   if(status==='right')delete mistakes[q.id];
   else mistakes[q.id]=state.questions[i];
 }
 const attemptId=crypto.randomUUID();
 const result={attemptId,status:'completed',title,score:scored.length?scored.filter(r=>r.status==='right').length:null,total:scored.length,seconds:Math.floor(state.seconds),date:new Date().toLocaleDateString('ar-SA')};
 const snapshot={...result,answers:state.answers,flags:state.flags,questions:state.questions.map(({context,...q})=>q)};
 save('lastPaper',snapshot);
 save('current',null);
 save('mistakes',mistakes);
 const known=new Set(Object.values(recentPapers).flat().map(q=>q.id));
 const entry={...snapshot,questions:snapshot.questions.map(q=>known.has(q.id)?q.id:q)};
 save('history',[entry,...load('history',[])].slice(0,100));
 location.replace('#results');
}
function fitExamMath(d){
 for(const eq of d.querySelectorAll('.reviewWhy .katex')){
  eq.style.fontSize='';
  const width=eq.closest('.stepText,.reviewWhy').clientWidth;
  if(width>0&&eq.offsetWidth>width-8)eq.style.fontSize=(parseFloat(getComputedStyle(eq).fontSize)*(width-8)/eq.offsetWidth)+'px';
 }
}
window.addEventListener('resize',()=>root.querySelectorAll('.modelSteps[open]').forEach(fitExamMath));
function paperResults(id){
 const state=id?load('history',[]).find(h=>h.attemptId===id):load('lastPaper',null);
 if(state){
  const known=new Map(Object.values(recentPapers).flat().map(q=>[q.id,q]));
  state.questions=state.questions.map(q=>typeof q==='string'?known.get(q):q);
 }
 if(!state)return location.replace('#history');
 const rows=examRows(state);
 const labels={wrong:'إجابة خاطئة',skipped:'بدون إجابة',manual:'مراجعة يدوية',right:'إجابة صحيحة'};
 const counts=Object.fromEntries(Object.keys(labels).map(k=>[k,rows.filter(r=>r.status===k).length]));
 const total=rows.length-counts.manual;
 const option=(q,i)=>i==null?'لم تُجب':`<bdi dir="ltr">${letters[i]}${q.options?.[i] && q.options[i]!==letters[i]?' · '+q.options[i]:''}</bdi>`;
 function review({q,i,key,choice,status}){
   const why=window.examExplanation(q,choice,key,letters);
   return `<article class="panel reviewItem" data-result="${status}" data-number="${i+1}" tabindex="-1">
   <div class="row"><strong>السؤال ${i+1} ${state.flags?.[i]?'⚑':''}</strong><b>${labels[status]}</b></div>
   <div class="reviewChoices"><span>إجابتك · ${option(q,choice)}</span>
   ${status==='manual'?'<span>لا يتوفر مفتاح تصحيح</span>':status==='right'?'':'<span>الصحيحة · '+option(q,key)+'</span>'}</div>
   ${paperCard(q,i)}
   <div class="reviewOptions" dir="ltr">${(q.options||letters.slice(0,4)).map((v,j)=>`<div class="${j===key?'model':j===choice&&key!=null?'miss':''}"><b>${letters[j]}</b> ${v===letters[j]?'':v} <small dir="rtl">${j===choice?'اختيارك ':''}${j===key?'✓ الإجابة الصحيحة':''}</small></div>`).join('')}</div>

   ${why||q.solutionPic?'<details class="modelSteps"><summary class="chip">إظهار الشرح</summary>':''}
   ${why?'<div class="reviewWhy">'+why.replaceAll('\n','<br>')+'</div>':''}
   ${q.solutionPic?'<img loading="lazy" class="paper" src="'+q.solutionPic+'" alt="خطوات الحل">':''}
   ${why||q.solutionPic?'</details>':''}
   <button class="chip returnScore">العودة إلى النتيجة النهائية ↑</button>
   ${q.url?'<a class="chip" target="_blank" rel="noopener" href="'+q.url+'">شرح السؤال ↗</a>':''}
   </article>`;
 }
 const ordered=Object.keys(labels).flatMap(k=>rows.filter(r=>r.status===k));
 root.innerHTML=`<section class="quiz sourceQuiz paperResults">
 <div class="panel"><div class="row"><h2>نتيجة ${state.title}</h2><strong class="reviewScore" dir="ltr">${total?counts.right+' / '+total:'—'}</strong></div>
 ${rows.some(r=>r.q.derived)?'<p class="muted">مفتاح التصحيح مستنتج من حل المسائل، وليس مفتاحًا رسميًا.</p>':' '}
 <p>الوقت المستغرق · ${Math.floor(state.seconds/60)} د ${Math.floor(state.seconds%60)} ث</p>
 <div class="tools group" dir="ltr">${rows.map(r=>`<button class="counter ${r.status}" data-review="${r.i+1}">${r.i+1}</button>`).join('')}</div>
 <p>${counts.right} صحيحة · ${counts.wrong} خاطئة · ${counts.skipped} متروكة${counts.manual?' · '+counts.manual+' للمراجعة اليدوية':''}</p>
 ${counts.manual?'<p class="muted">الأسئلة بلا مفتاح تصحيح مستبعدة من الدرجة.</p>':''}
 <div class="tools">${link('#exams','الاختبارات')}${link('#history','السجل وبنك الأخطاء')}<button class="chip" id="retryPaper">إعادة الاختبار</button></div></div>
 <div class="tools group reviewFilters">${[['all','الكل'],['wrong','الأخطاء'],['skipped','المتروكة'],['manual','مراجعة يدوية'],['right','الصحيحة']].filter(([k])=>k==='all'||counts[k]).map(([k,label])=>`<button class="chip" data-show="${k}" aria-pressed="${k==='all'}">${label} · ${counts[k]??rows.length}</button>`).join('')}</div>
 ${ordered.map(review).join('')}</section>`;
 const filters=root.querySelectorAll('[data-show]');
 filters.forEach(btn=>btn.onclick=()=>{
   filters.forEach(b=>b.setAttribute('aria-pressed',String(btn===b)));
   root.querySelectorAll('[data-result]').forEach(card=>card.hidden=btn.dataset.show!=='all'&&card.dataset.result!==btn.dataset.show);
 });
 root.querySelectorAll('[data-review]').forEach(b=>b.onclick=()=>{
  const card=root.querySelector('[data-number="'+b.dataset.review+'"]');
  if(card.hidden)root.querySelector('[data-show="all"]').click();
  card.focus({preventScroll:true});card.scrollIntoView({block:'start'});
 });
 root.querySelectorAll('.returnScore').forEach(b=>b.onclick=()=>{scrollTo(0,0);root.querySelector('[data-review]').focus({preventScroll:true})});
 root.querySelectorAll('.modelSteps').forEach(d=>d.addEventListener('toggle',()=>{
  if(d.open)fitExamMath(d);
 }));
 $('#retryPaper').onclick=()=>runQuiz(state.title,state.questions);
 math();
}
function quiz(state){
 if(state.questions[0]?.id.startsWith('scan-mid112-')&&state.questions.length===past4.length)state.questions=past4;
 const {questions,answers,position}=state;
 const title=state.title.replace(/حل ابو اسامة|محلول/g,'').trim();
 const old=questions[position];
 if(old.id.startsWith('past3-')&&!old.text)questions[position]=past3.find(x=>x.id===old.id)||old;
 const q=questionView(questions[position]),graded=Number.isInteger(correct(q)),sourceQuiz=q.id.startsWith('past')||!!q.scan,choice=answers[position],answered=choice!=null;
 const deferred=sourceQuiz && state.title!=='مراجعة الأخطاء';
 const count=answers.filter(v=>v!=null).length;
 const explanation=(q.explanation||q.why||window.solutions?.[q.id]||'').replaceAll('\n','<br>');
 const flags=state.flags??={};
 if(practiceView(state,q))save('current',state);

 const prev=sourceQuiz?null:sabr.filter(s=>s.chapter===q.chapter&&s.page<q.page&&s.tag===q.tag).at(-1);
 root.innerHTML=`<section class="quiz ${sourceQuiz?'sourceQuiz':''}"><div class="row"><button id="exit" class="chip">→ حفظ وخروج</button><h2>${title.replace(/\d{4}-\d/g,n=>`<bdi>${n}</bdi>`)}</h2><span dir="ltr" id="elapsed"></span></div>
 <div class="panel"><div class="row"><span>السؤال ${position+1} من ${questions.length}</span>${sourceQuiz?`<button id="flag" class="chip" aria-pressed="${!!flags[position]}">⚑ ${flags[position]?'محدّد للمراجعة':'حدّد للمراجعة'}</button>`:''}
 ${q.scan?'':`<span class="chapter">CH ${q.chapter} ${q.adaptive?(q.category==="conceptual"?"· مفاهيمي":"· حسابي"):""} ${!sourceQuiz&&q.tag?'· '+q.tag:''}</span>`}</div>
 ${q.reason_selected?'<div class="muted">اختيار تنبؤي · '+q.reason_selected+'</div>':''}
 ${sourceQuiz?paperCard(q,position):q.image?`<div class="question">${prev?`<details ${q.id.startsWith('past3-')?'open':''}><summary class="muted">عرض السؤال السابق في المصدر</summary><img class="paper" src="${prev.image}" alt="المعطيات السابقة"></details>`:''}<img class="paper" src="${q.image}" alt="سؤال ${position+1} من ${title}"></div>`:`<div class="question" dir="ltr">${q.text}</div>${q.diagram||''}`}
 <div class="answers" dir="ltr">${(q.options||letters.slice(0,4)).map((opt,i)=>`<button aria-label="${letters[i]}" ${q.options?`aria-describedby="option-${i}"`:''} aria-pressed="${choice===i}" data-option="${i}" ${opt==='غير ظاهر في النسخة الأصلية'?'disabled':''} class="${!deferred&&answered&&graded?(mark(q,i)?'right':i===choice?'wrong':''):''}"><b>${letters[i]}</b>${q.options?`<span id="option-${i}" dir="auto">${q.solutionSteps?tutorValue(opt):opt}</span>`:""}</button>`).join('')}</div>
 ${deferred?`<div class="muted reviewNotice" role="status">${answered?'تم حفظ اختيارك · يمكنك تغييره قبل التسليم':'يظهر التصحيح بعد إنهاء الاختبار'}</div>`:!graded?`<div class="muted">تدريب بدون تصحيح آلي · ${count} من ${questions.length} إجابات محفوظة</div>
 ${answered?`<div class="explain">تم حفظ إجابتك · ${letters[choice]}<p>يمكنك فتح الملف الكامل بعد الإجابة عن جميع الأسئلة.</p></div>`:''}`:answered?`<div class="explain"><strong>${mark(q,choice)?'إجابة صحيحة':'الإجابة الصحيحة '+(accepted[q.id]||[correct(q)]).map(i=>letters[i]).join(' أو ')}</strong>${q.id.startsWith('sim-')&&q.explanation?solutionView(q,choice):`<p>${explanation}</p>`}
 ${q.solutionPic?`<details class="solution"><summary>خطوات الحل من ملف الاختبار</summary><img src="${q.solutionPic}" alt="خطوات الحل"></details>`:''}
 <div class="tools">${q.scan?'':'<button class="chip" id="tryLab">تجربة الفصل</button>'}${q.url?`<a class="chip" target="_blank" rel="noopener" href="${q.url}">شرح السؤال ↗</a>`:''}${!sourceQuiz&&q.page?link(pdf('sabr'+q.chapter,q.page+(q.solution?1:0)),q.solution?'الحل الأصلي':'صفحة المصدر'):''}</div></div>`:''}
 ${deferred?'<button id="reviewBefore" class="chip">مراجعة الإجابات</button>':''}
 <div class="row qnav"><button class="chip" id="prev" ${position?'':'disabled'}>${sourceQuiz?'→ السؤال السابق':'السابق'}</button><button class="chip" id="end">${deferred?'إنهاء الاختبار':'إنهاء ('+count+'/'+questions.length+')'}</button><button class="pill primary" id="next">${position+1===questions.length?deferred?'مراجعة الإجابات':'النتيجة':sourceQuiz?'السؤال التالي ←':'التالي ←'}</button></div>
 </div>${sourceQuiz?`<div class="tools">${!deferred&&answered&&q.scan&&!graded&&q.pic?`<details class="context"><summary class="chip">صورة السؤال قبل التنظيف</summary><img src="${q.scan}" alt="صورة المصدر للمراجعة"></details>`:""}${q.context?.length?`<details class="context"><summary class="chip">معطيات الأسئلة السابقة</summary>${[...q.context].reverse().map((src,i)=>paperCard(questionView(questions[position-i-1]),position-i-1)).join("")}</details>`:""}${!deferred&&answered&&q.original?`<a class="chip" href="${q.original}" target="_blank" rel="noopener">صورة السؤال الأصلية ↗</a>`:''}</div>`:''}${renderScratchpadHtml(q.id)}<div class="tools group" dir="ltr">${questions.map((v,i)=>`<button class="counter ${i===position?'current ':''}${flags[i]?'flagged ':''}${answers[i]==null?'':deferred||!Number.isInteger(correct(questionView(v)))?'selected':mark(questionView(v),answers[i])?'right':'wrong'}" data-go="${i}">${i+1}</button>`).join('')}</div></section>`;
 bindScratchpad(q.id);
 math();
 if(!deferred&&answered&&q.solutionSteps){fitTutor();document.fonts.ready.then(fitTutor)}
 if(sourceQuiz)$('#flag').onclick=()=>{flags[position]=!flags[position];persist();quiz(state)};
 if(!deferred&&answered&&!q.scan){
 const demo=document.createElement('div');
 $('.explain').after(demo);
 $('#tryLab').onclick=e=>{
 if(demo.childElementCount){demo.replaceChildren();e.currentTarget.textContent='تجربة الفصل';return}
 openLab(demo,q.chapter);
 e.currentTarget.textContent='إغلاق التجربة';
 demo.scrollIntoView({block:'nearest'});
 };
 }
 const clock=$('#elapsed');
 const update=()=>clock.textContent=new Date((state.seconds+Math.floor((Date.now()-state.start)/1000))*1000).toISOString().slice(11,19);
 update();clearInterval(timer);timer=setInterval(update,1000);
 function persist(){
 state.seconds+=(Date.now()-state.start)/1000;
 state.start=Date.now();
 save('current',state);
 }
 function go(i){
 stopPracticeClock();
 state.position=i;
 persist();quiz(state);scrollTo(0,0);
 }
 root.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>go(+b.dataset.go));
 root.querySelectorAll('[data-option]').forEach(b=>b.onclick=()=>{
 if(!deferred&&answered&&graded)return;
 answers[position]=+b.dataset.option;
 if(q.adaptive)recordPractice(q,mark(q,answers[position]));
 persist();quiz(state);
 $('.explain')?.scrollIntoView({block:q.solutionSteps?'start':'nearest',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth'});
 });
 $('#exit').onclick=()=>{stopPracticeClock();persist();location.hash='history'};
 $('#prev').onclick=()=>go(position-1);
 $('#next').onclick=()=>position===questions.length-1?(deferred?$('#reviewBefore').click():finish()):go(position+1);
 $('#end').onclick=finish;
 if(deferred&&position===questions.length-1){
  $('#reviewBefore').style.display='none';
  $('#end').setAttribute('aria-label',finishLabel);
 }
 if(deferred)$('#reviewBefore').onclick=()=>{
  persist();
  root.innerHTML=`<section class="quiz panel"><h2>مراجعة الإجابات</h2><p>${count} من ${questions.length} · يمكنك تعديل اختيارك قبل التسليم</p>
  <div class="tools group" dir="ltr">${questions.map((_,i)=>`<button class="chip" data-check="${i}">${i+1} · ${letters[answers[i]]||'—'} ${flags[i]?'⚑':''}</button>`).join('')}</div>
  <div class="tools group"><button class="pill primary" id="submitReview">${finishLabel}</button><button class="chip" id="resumeReview">عودة للأسئلة</button><button class="chip" id="saveReview">حفظ وخروج</button></div></section>`;
  scrollTo(0,0);
  root.querySelectorAll('[data-check]').forEach(b=>b.onclick=()=>go(+b.dataset.check));
  $('#resumeReview').onclick=()=>quiz(state);
  $('#submitReview').onclick=finish;
  $('#saveReview').onclick=()=>{persist();location.hash='history'};
 };
 function finish(){
 if(count<questions.length&&!confirm('باقي '+(questions.length-count)+' سؤال بدون إجابة. تنهي المحاولة؟'))return;
 clearInterval(timer);persist();
 if(deferred)return submitPaper(state,title);
 const errors=load('mistakes',{});
 let score=0;
 questions.forEach((item,i)=>{
 if(mark(item,answers[i])){score++;delete errors[item.id]}
 else errors[item.id]=item;
 });
 save('mistakes',errors);
 save('history',[{title,score,total:questions.length,date:new Date().toLocaleDateString('ar-SA'),seconds:state.seconds},...load('history',[])].slice(0,100));
 save('current',null);
 root.innerHTML=`<div class="panel quiz"><h2>نتيجتك في ${title}</h2><h1 dir="ltr">${score} / ${questions.length}</h1><div class="tools group">${link('#history','السجل وبنك الأخطاء','pill primary')}${link('#sim','محاولة جديدة')}</div></div>`;
 scrollTo(0,0);
 }
}
let timer;
window.runQuiz=(title,questions)=>{
 if(!questions.length)return;
 const last=load('current',null);
 if(last?.answers.some(v=>v!==null)){
  const drafts=load('drafts',[]);
  drafts.unshift(last);
  save('drafts',drafts.slice(0,6));
 }
 save('current',{status:'in_progress',title,questions,answers:questions.map(()=>null),position:0,seconds:0});
 location.hash='quiz';
};
function reviewedScore(h){
 if(h.status!=='completed'||!Array.isArray(h.questions)||!Array.isArray(h.answers)||
    !h.questions.every(q=>q?.scan)||!h.questions.some(q=>/(?:final0_109_2|final2_6_2|mid11_\d+_\d+|mid16_2_6|final6_4_3)\.webp$/.test(q.scan)))return h;
 const graded=examRows(h).filter(r=>r.status!=='manual');
 return {...h,total:graded.length,score:graded.filter(r=>r.status==='right').length};
}
function records(){
 const drafts=load('drafts',[]).filter(d=>d.status!=='completed');
 const active=load('current',null),current=active?.status==='completed'?null:active,errors=Object.values(load('mistakes',{})),history=load('history',[]).map(reviewedScore);
 root.innerHTML=heading('سجلّي')+`<div class="tools">${load('lastPaper',null)?link('#results','مراجعة آخر اختبار'):''}${current?link('#quiz','تابع '+current.title,'pill primary'):''}<button class="chip" id="retry" ${errors.length?'':'disabled'}>بنك الأخطاء · ${errors.length}</button></div>
 ${drafts.length?'<h3 class="group">محاولات معلّقة</h3>':''}
 <div class="tools">${drafts.map((d,i)=>`<button class="chip" data-draft="${i}">${d.title} · ${d.answers.filter(v=>v!==null).length}/${d.questions.length}</button>`).join('')}</div>
 <div class="list">${history.map(h=>`<div class="row entry"><div><h3>${h.title}</h3><span class="muted">${h.date} · ${Math.floor(h.seconds/60)} د ${Math.floor(h.seconds%60)} ث</span></div><b dir="ltr">${h.total?h.score+' / '+h.total:'—'}</b>${h.status==='completed'&&h.questions?link('#results/'+h.attemptId,'عرض المراجعة والإجابات النموذجية','chip'):''}</div>`).join('')||'<p class="sub">تظهر هنا نتائج سبر والمحاكي بعد إنهاء المحاولة.</p>'}</div>`;
 root.querySelectorAll('[data-draft]').forEach(btn=>btn.onclick=()=>{
  const [draft]=drafts.splice(Number(btn.dataset.draft),1);
  if(current)drafts.unshift(current);
  save('drafts',drafts);save('current',draft);location.hash='quiz';
 });
 $('#retry').onclick=()=>runQuiz('مراجعة الأخطاء',errors);
}
function route(){
 stopPracticeClock();
 clearInterval(timer);
 const [id,param,page]=location.hash.slice(1).split('/');
 root.className='wrap';
 document.body.classList.toggle('immersive',!id||id==='home');
 document.querySelector('.bar').classList.remove('expanded');
 window.setSceneMode(!id||id==='home');
 scrollTo(0,0);
 $('#calcModal').classList.add('hidden');
 document.querySelectorAll('.bar a').forEach(a=>a.classList.toggle('active',a.getAttribute('href')==='#'+(id||'home')));
 switch(id){
 case 'exam':if(examGroups[files[param]?.group])return startPaper(files[param],+page||1);break;
 case 'results':return paperResults(param);
 case 'exams':return exams(param);
 case 'slides':return slides();
 case 'summary':return openSummary(root,param,names);
 case 'sabr':return bank();
 case 'sim':return startSimulator(root,+param);
 case 'circuit':return openCircuit(root);
 case 'lab':return lab(+param||22);
 case 'laws':return laws();
 case 'history':return records();
 case 'read':if(examGroups[files[param]?.group]){
 const f=files[param],entry=years[f.file]?.find(v=>v.page<=+page&&v.endPage>=+page);
 return startPaper(f,entry?.page||1);
 }if(files[param])return readPDF(root,files[param],+page||1);break;
 case 'quiz':{
 const state=load('current',null);
 if(state?.status==='completed')return location.replace('#results');
 if(state)return quiz({...state,start:Date.now()});
 location.replace('#history');return;
 }
 }
 root.classList.add('home');home();
}
setupFinder({names,navigation,pdf,read:examLink,examGroups});
window.addEventListener('hashchange',route);
route();
})();
