(()=>{
 const escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
 const pretty=s=>escape(s).replace(/10\^(-?\d+)/g,'10<sup>$1</sup>').replace(/(\d+(?:\.\d+)?)[eE]([+-]?\d+)/g,(_,m,e)=>m+' × 10<sup>'+Number(e)+'</sup>');
 const formula=s=>'<div class="tutorMath" dir="ltr">$$'+escape(s)+'$$</div>';
 const calculation=s=>{
   const parts=s.split(String.raw` \approx `);
   if(parts.length===2 && s.length>38)return formula(parts[0])+formula(String.raw`\approx `+parts[1]);
   return formula(s);
 };
 window.fitTutor=()=>{
   document.querySelectorAll('.tutorMath').forEach(box=>{
     const child=box.querySelector('.katex-display');
     if(!child||!box.clientWidth)return;
     child.style.fontSize='';
     const ratio=(box.clientWidth-8)/child.scrollWidth;
     if(ratio<1)child.style.fontSize=Math.max(.75,ratio*.98)+'em';
   });
 };
 window.addEventListener('resize',window.fitTutor);
 const row=s=>'<div class="tutorLine" dir="auto">'+pretty(s)+'</div>';
 const rules={
 'E ∝ |Q|':String.raw`E\propto |Q|`,'L ∝ N²':String.raw`L\propto N^2`,
 'F ∝ q/r²':String.raw`F\propto \frac{q}{r^2}`,'L ∝ N²/ℓ':String.raw`L\propto \frac{N^2}{\ell}`,
 'F = qE · E points away from +Q':String.raw`\vec F=q\vec E`,
 'ε = −L ΔI/Δt':String.raw`\varepsilon=-L\frac{\Delta I}{\Delta t}`,
 'F = q v × B':String.raw`\vec F=q\,\vec v\times\vec B`,
 'E = 0 inside, ΔV = 0':String.raw`E=0 \implies \Delta V=0`,
 'Q = CV, same series charge':String.raw`Q=CV`,
 'I = V/R, same series current':String.raw`I=\frac{V}{R}`,
 'Parallel currents attract and antiparallel currents repel.':String.raw`\frac{F}{\ell}=\frac{\mu_0 I_1 I_2}{2\pi d}`,
 'ΣΦ = 0':String.raw`\sum_i\Phi_i=0`,'∮B·dA = 0':String.raw`\oint\vec B\cdot d\vec A=0`,
 'ΔΦ = 0':String.raw`\varepsilon=-N\frac{\Delta\Phi}{\Delta t}`,
 'tan φ = (X_L − X_C)/R':String.raw`\tan\varphi=\frac{X_L-X_C}{R}`,
 'Φ = Qᵢₙ/ε₀':String.raw`\Phi=\frac{Q_{\rm in}}{\varepsilon_0}`,
 'U = CV²/2':String.raw`U=\frac{CV^2}{2}`,'U = Q²/(2C)':String.raw`U=\frac{Q^2}{2C}`,
 'Aℓ constant, R = ρℓ/A':String.raw`A\ell=\text{constant},\quad R=\frac{\rho\ell}{A}`,
 'r ∝ v/B':String.raw`r\propto\frac{v}{B}`,'|ε| = N|ΔΦ|/Δt':String.raw`|\varepsilon|=N\frac{|\Delta\Phi|}{\Delta t}`,
 'a = qE/m':String.raw`a=\frac{qE}{m}`
 };
 window.tutorValue=pretty;
 window.solutionView=(q,i)=>{
  const s=q.solutionSteps;
  const best=q.options[q.answer];
  if(!s){
   const law=q.explanation.split(' ⇒ ')[0];
   return (rules[law]?formula(rules[law]):row(law))+row(best)+'<small>محاولة محفوظة بالإصدار السابق. الخطوات التفصيلية متاحة في المحاولات الجديدة.</small>';
  }
  const wrong=s.feedback[i];
  const alert=wrong.length?'<aside class="whyWrong"><strong>وين الخطأ؟</strong> اخترت <bdi dir="ltr">'+pretty(q.options[i])+'</bdi><div>'+(wrong.length>1?'هذه النتيجة تتوافق مع أكثر من احتمال':'هذا الاختيار يطابق الخطأ التالي')+'</div>'+wrong.map(x=>'<div>• '+pretty(x)+'</div>').join('')+'</aside>':'';
  let index=0;
  const step=(title,body)=>'<section class="tutorStep"><h4><span>'+(++index)+'</span>'+title+'</h4>'+body+'</section>';
  const eq=s.equations||[rules[s.law]];
  return '<div class="tutor" dir="rtl">'+alert+
   step('المعطيات','<div class="tutorData">'+s.givens.map(row).join('')+'</div>')+
   (s.conversions.length?step('تحويل الوحدات والنسب',s.conversions.map(row).join('')):'')+
   step('القانون','<div class="lawCard">'+eq.map(x=>x?formula(x):row(s.law)).join('')+'</div><div>'+pretty(s.why)+'</div>')+
   step(s.substitution?'التعويض والحساب':'تطبيق الفكرة',s.substitution?s.substitution.map(calculation).join(''):s.lines.map(row).join(''))+
   '<div class="tutorAnswer">النتيجة <bdi dir="ltr">'+pretty(best)+'</bdi></div>'+
   '<div class="muted">سلايدات الفصل '+q.chapter+' · الصفحات <bdi dir="ltr">'+escape(q.slides)+'</bdi></div></div>';
 };
})();
