window.openCircuit=async root=>{
root.innerHTML=`<section id="circuit"><div class="row"><a class="chip" href="#lab/32">→ المختبر</a><span class="chapter" dir="ltr">PHYS 104　/　32</span></div>
<h1 class="page-title">دائرة التقويم والترشيح</h1>
<div class="tools modes"><button class="chip" data-v="9">تشغيل عادي</button><button class="chip" data-v="18">رفع الجهد</button><button class="chip active" data-v="56">حمل زائد</button><button class="chip" id="customRun" aria-expanded="false">ضبط المصدر</button></div>
<form class="sourceSettings panel" hidden>
<label>جهد القمة بعد ثانيتين <output dir="ltr" id="peakLabel">56 V</output><input dir="ltr" type="range" min="9" max="56" value="56" id="peakRun"></label>
<label>تردد المصدر <output dir="ltr" id="freqLabel">50 Hz</output><input dir="ltr" type="range" min="20" max="100" step="5" value="50" id="freqRun"></label>
<button class="pill primary">تطبيق وتشغيل</button></form>
<div class="rig"><div class="panel model"><div class="row"><strong id="status"></strong><span class="chapter" dir="ltr" id="stamp"></span></div>
<div class="bench" dir="ltr"><img src="rlc/view1.png" alt="من اليسار دايود ثم ملف ومكثف ومقاومة ومصباح"><img class="hot" src="rlc/view180.png" alt=""><img class="burn" src="rlc/charred.png" alt=""><canvas width="1040" height="585"></canvas>
<svg id="diagram" viewBox="0 0 720 405" style="display:none" role="img" aria-label="مخطط يبيّن توصيل الدايود والملف على التوالي وتفرّع تيار الملف بين المكثف والحمل">
<g fill="none" stroke="#b8b5ce" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round">
<path d="M76 164V93H167M200 93H250q14 -45 28 0q14 -45 28 0q14 -45 28 0q14 -45 28 0H612V123M612 202V235M612 265V319H76V238"/>
<circle cx="76" cy="201" r="37"/><path d="M52 201q12 -33 24 0t24 0M167 75v36l33 -18zM200 75v36M443 93V191M411 191h64M411 211h64M443 211V319"/>
<path id="resistor" d="M612 123l-14 6 28 12 -28 12 28 12 -28 12 28 12 -14 8v5"/>
<path d="M594 235h36l-18 30zM594 265h36M640 229l18 -18m-9 0h9v9M649 244l18 -18m-9 0h9v9"/>
<circle id="bulb" cx="612" cy="250" r="33" stroke="none"/>
<g stroke="#f2ff00" stroke-width="5"><path id="srcFlow" d="M76 155V93H155M209 93H240M370 93H443M443 319H76V238"/><path id="capFlow" d="M443 93V187M443 215V319"/><path id="ledFlow" d="M443 93H612V119M612 204V230M612 273V319H443"/></g>
</g><g fill="white" text-anchor="middle" font-size="19" font-family="Consolas, monospace">
<text x="113" y="278">AC</text><text x="183" y="51">D</text><text x="306" y="44">100 mH</text><text x="361" y="209">100 µF</text><text id="rLabel" x="543" y="166">220 Ω</text><text x="547" y="256">LED</text><text x="232" y="145" id="iLine"/><text x="440" y="370" id="iCap"/></g></svg></div>
<button class="chip" id="toggleDiagram" aria-pressed="false">عرض مخطط الدائرة</button>
<div class="tools parts"></div><p class="partInfo"></p>
</div><div class="panel meter"><div class="row"><strong>راسم الإشارة</strong><span dir="ltr">80 ms</span></div><canvas width="660" height="270" aria-label="جهد المصدر وجهد المكثف خلال آخر 80 مللي ثانية"></canvas><div class="row legend"><span>المصدر</span><span>جهد المكثف</span></div>
<div class="meters">${['جهد المجسّين','تيار LED','تيار الملف','طور التيار الأساسي','قدرة المقاومة','حرارة المقاومة'].map((l,i)=>`<div>${l}<b dir="ltr" id="m${i}">—</b></div>`).join('')}</div></div></div>
<div class="panel controls"><div class="row"><button id="playRun" class="pill primary">تشغيل</button><button class="chip" id="backRun">إعادة</button><input id="cursor" dir="ltr" aria-label="زمن المحاكاة" type="range" value="0" min="0" max="359" step="1"><select class="chip" dir="ltr" aria-label="السرعة"><option>1×</option><option>0.25×</option><option>0.1×</option></select></div>
<div class="tools jumps"></div><p id="note"></p></div>
<details class="panel"><summary>كيف تعمل الدائرة؟</summary><p>يمر تيار المصدر عبر دايود وملف 100 mH، ثم يتفرّع بين مكثف 100 µF ومسار يضم مقاومة 220 Ω ومصباح LED. يحجب الدايود التيار العكسي، ويخزّن الملف طاقة مغناطيسية، بينما يغذّي المكثف المصباح بين نبضات الشحن. في المخطط، تيار المكثف يساوي تيار الملف ناقص تيار المصباح. الإشارة السالبة تعني أن المكثف يفرغ شحنته.</p>
<p>قارن جهد المصدر بجهد المكثف. زاوية الطور تقارن المركبة الأساسية لتيار المصدر بجهده خلال آخر دورة كاملة. لا تظهر عند غياب تيار قابل للقياس. بعد احتراق المقاومة يبقى المكثف مشحونًا في هذا النموذج.</p>
<p>التردد الافتراضي 50 Hz. القيم المعروضة لحظية وليست فعّالة. الدخان ووقت التلف تقديرات تعليمية، وتجربة الحمل الزائد افتراضية فقط.</p><a href="rlc/simulation_data.json" download class="chip">بيانات الحمل الزائد ↓</a> <button class="chip" id="exportRun">تصدير التجربة الحالية ↓</button></details><details class="panel"><summary>فيديو التجربة في Blender وEffectCraft</summary><video controls playsinline preload="none" poster="rlc/cover.png" src="rlc/experiment.mp4"></video></details></section>`;
const el=root.querySelector('#circuit'),q=s=>el.querySelector(s),all=s=>el.querySelectorAll(s);
const ctx=q('.bench canvas').getContext('2d'),wave=q('.meter canvas').getContext('2d');
let d,frame=0,playing=false,base=0,start=0,mode=56,id,active='coil',pending=0;
const at=await fetch('rlc/anchors.json').then(r=>r.json());
const parts={diode:['الدايود','يسمح بمرور التيار إلى الملف ويحجب رجوعه إلى المصدر.'],coil:['الملف','يقاوم تغيّر التيار. قد يستمر التوصيل بعد هبوط جهد المصدر.'],C:['المكثف','يُشحن عندما يكون تيار الملف أكبر من تيار المصباح، ويفرغ شحنته في الحمل بين النبضات.'],R:['المقاومة','تبدّد قدرة تساوي مربع تيار المصباح مضروبًا في المقاومة. تزداد حرارتها تدريجيًا.'],led:['LED','يزداد السطوع مع تيار الفرع. ينطفئ المصباح عندما ينقطع المسار عبر المقاومة.']};
q('.parts').innerHTML=Object.entries(parts).map(([k,[t]])=>`<button class="chip" data-part="${k}">${t}</button>`).join('');
function part(k){active=k;q('.partInfo').textContent=parts[k][1];all('[data-part]').forEach(b=>b.classList.toggle('active',b.dataset.part===k));if(d)draw()}
all('[data-part]').forEach(b=>b.onclick=()=>part(b.dataset.part));part(active);
function draw(){
 const f=d.frames[frame],t=f.time_s,light=Math.min(1,f.glow/.73);
 q('.hot').style.opacity=light;q('.burn').style.opacity=f.char;
 const lab={normal:'تشغيل مستقر',overload:'تجاوز القدرة الاسمية',smoke:'تصاعد الدخان',open:'انقطاع مسار المصباح'};
 q('#status').textContent=frame===0?'جاهز للتشغيل':lab[f.fault];q('#stamp').textContent=t.toFixed(3)+' s  ·  '+(t<2?9:mode)+' Vpk  ·  '+d.params.freq+' Hz';
 q('#cursor').value=frame;
 [f.voltage_V.toFixed(2)+' V',(f.led_A*1000).toFixed(1)+' mA',(f.current_A*1000).toFixed(1)+' mA',f.phase_deg==null?'—':f.phase_deg.toFixed(1)+'°',f.power_W.toFixed(3)+' W',f.temp_C.toFixed(1)+' °C'].forEach((v,i)=>q('#m'+i).textContent=v);
 const xy=k=>[at[k][0]*1040,at[k][1]*585];
 ctx.clearRect(0,0,1040,585);
 const [x,y]=xy('led'),g=ctx.createRadialGradient(x,y,0,x,y,89);g.addColorStop(0,'rgba(255,99,20,'+light+')');g.addColorStop(1,'transparent');ctx.fillStyle=g;ctx.fillRect(x-90,y-90,180,180);
 const cap=f.current_A-f.led_A;
 for(const [id,current] of [['srcFlow',f.current_A],['capFlow',cap],['ledFlow',f.led_A]]){
  const node=q('#'+id);node.style.strokeDasharray='4 18';node.style.strokeDashoffset=(current>0?-1:1)*frame*3;node.style.opacity=Math.min(1,Math.abs(current)*100)
 }
 q('#bulb').setAttribute('fill','rgba(255,77,30,'+light+')');
 q('#iLine').textContent='I_L = '+(f.current_A*1000).toFixed(1)+' mA';
 q('#iCap').textContent='I_C = '+(cap*1000).toFixed(1)+' mA';
 q('#rLabel').textContent=f.fault==='open'?'OPEN':'220 Ω';
 q('#resistor').setAttribute('stroke-dasharray',f.fault==='open'?'9 20':'none');
 const [r,s]=xy('R');
 if(t>=d.events.smoke)for(let j=0;j<25;j++){
 const age=t-d.events.smoke-j*.043;if(age<0||age>1.3)continue;
 const a=r+Math.sin(age*6+j*.21)*16,b=s-24-age*184,rad=8+age*36;
 const fog=ctx.createRadialGradient(a,b,1,a,b,rad);fog.addColorStop(0,'rgba(150,147,150,'+(.54*(1-age/1.3))+')');fog.addColorStop(1,'transparent');ctx.fillStyle=fog;ctx.fillRect(a-rad,b-rad,rad*2,rad*2)}
 ctx.save();ctx.translate(r,s+44);ctx.rotate(.154);ctx.strokeStyle='#2e234b';ctx.lineWidth=4;
 for(let i=0;i<3&&light>0;i++){let dx=-90+((i+f.travel)%3)*60;ctx.beginPath();ctx.moveTo(dx-8,-8);ctx.lineTo(dx,0);ctx.lineTo(dx-8,8);ctx.stroke()}ctx.restore();
 ctx.beginPath();ctx.arc(...xy(active),46,0,Math.PI*2);ctx.strokeStyle='#9d8df1';ctx.lineWidth=5;ctx.stroke();
 wave.clearRect(0,0,660,270);wave.lineWidth=1;wave.strokeStyle='#86829155';wave.beginPath();
 for(let j=0;j<=8;j++){wave.moveTo(j*82.5,0);wave.lineTo(j*82.5,270);wave.moveTo(0,j*33.75);wave.lineTo(660,j*33.75)}wave.stroke();
 ['#9d8df1','#f2ff00'].forEach((color,k)=>{wave.beginPath();wave.strokeStyle=color;wave.lineWidth=3;for(let j=0;j<=192;j++){let v=d.scope[frame*40-192+j];if(v)wave.lineTo(j*660/192,135-v[k]*110/mode)}wave.stroke()});
 q('#note').textContent=f.fault==='open'?'انفتح مسار المقاومة وانطفأ المصباح. راقب بقاء الجهد على المكثف.':f.fault==='smoke'?'تجاوزت حرارة المقاومة عتبة الدخان المفترضة 175 °C.':f.fault==='overload'?'تجاوزت القدرة 0.25 W. راقب تغيّر الحرارة مع الزمن.':t<2&&mode>9?'بعد ثانيتين ستتغير قمة جهد المصدر من 9 إلى '+mode+' فولت.':'يمر التيار في اتجاه واحد وتتغير شدة الإضاءة مع تيار المصباح.';
}
function stop(){cancelAnimationFrame(id);playing=false;q('#playRun').textContent='تشغيل'}
function seek(n){stop();frame=n;draw()}
function tick(now){if(!el.isConnected)return;frame=Math.min(359,base+Math.floor(Math.max(0,now-start)*.06*parseFloat(q('select').value)));draw();if(frame>=359)stop();else id=requestAnimationFrame(tick)}
function play(){if(!d||!el.isConnected)return;if(playing)return stop();base=frame>=359?0:frame;playing=true;start=performance.now();q('#playRun').textContent='إيقاف';id=requestAnimationFrame(tick)}
q('#toggleDiagram').onclick=e=>{
 const on=q('.bench').classList.toggle('schematic');
 q('#diagram').style.display=on?'block':'none';e.currentTarget.setAttribute('aria-pressed',String(on));
 e.currentTarget.textContent=on?'عرض لوحة التجارب':'عرض مخطط الدائرة';
};
q('#playRun').onclick=play;q('#backRun').onclick=()=>d&&seek(0);q('#cursor').oninput=e=>d&&seek(+e.target.value);
q('select').onchange=()=>{if(playing){stop();play()}};
async function loadMode(n,hz=50,custom=false){
 stop();const serial=++pending;
 const data=custom?solveRLC(n,hz):await fetch('rlc/'+(n===56?'simulation_data':'run'+n)+'.json').then(r=>r.json());
 if(serial!==pending||!el.isConnected)return;mode=n;d=data;q('#peakRun').value=n;q('#freqRun').value=hz;updateLabels();
 let total=0;d.frames.forEach(f=>Object.defineProperty(f,'travel',{value:total+=Math.min(.65,f.led_A*3)}));
 all('[data-v]').forEach(b=>b.classList.toggle('active',+b.dataset.v===n&&!custom));q('#customRun').classList.toggle('active',custom);
 q('.jumps').innerHTML=Object.entries({step:n===9?undefined:2,...d.events}).filter(([,v])=>v!=null).map(([k,v])=>`<button class="chip" data-jump="${Math.ceil(v*60)}">${({step:'رفع الجهد',overload:'تجاوز القدرة',smoke:'الدخان',open:'الانقطاع'})[k]} · ${v.toFixed(3)} s</button>`).join('');
 all('[data-jump]').forEach(b=>b.onclick=()=>seek(+b.dataset.jump));seek(0)
}
function updateLabels(){
 q('#peakLabel').value=q('#peakRun').value+' V';q('#freqLabel').value=q('#freqRun').value+' Hz'
}
q('#customRun').onclick=e=>{const form=q('.sourceSettings');form.hidden=!form.hidden;e.currentTarget.setAttribute('aria-expanded',String(!form.hidden))};
q('.sourceSettings').oninput=updateLabels;
q('.sourceSettings').onsubmit=async e=>{e.preventDefault();await loadMode(+q('#peakRun').value,+q('#freqRun').value,true);play()};
q('#exportRun').onclick=()=>{
 if(!d)return;
 const url=URL.createObjectURL(new Blob([JSON.stringify(d)],{type:'application/json'}));
 const link=document.createElement('a');link.download='simulation_data.json';link.href=url;link.click();setTimeout(()=>URL.revokeObjectURL(url),3000);
};
all('[data-v]').forEach(b=>b.onclick=()=>loadMode(+b.dataset.v));
window.addEventListener('hashchange',stop,{once:true});await loadMode(56)
};
