(() => {
  const escape = text => String(text).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
  const examLabels = {mid1:'النصفي الأول',mid2:'النصفي الثاني',final:'النهائي'};
  const css = `
  .r104{direction:rtl;text-align:right;color:#e6f2fa;--sky:#c3b6ff;--edge:#233443}
  .r104 .r-top,.r104 .r-bar,.r104 .r-line{display:flex;align-items:center;flex-wrap:wrap;gap:8px}
  .r104 .r-top{margin-bottom:16px}
  .r104 .r-top h2{margin:0 auto 0 0;font-size:clamp(17px,2vw,23px);flex:1 1 240px;overflow-wrap:anywhere;text-align:right}
  .r104 .r-btn,.r104 .r-input,.r104 .r-year{font:inherit;font-size:14px;color:#d1e8f3;padding:7px 12px;border-radius:10px;border:1px solid var(--edge);background:#191820;cursor:pointer;min-height:36px;text-decoration:none;max-width:100%}
  .r104 .r-btn:disabled{opacity:.38;cursor:default}
  .r104 .r-btn:not(:disabled):hover,.r104 .r-video:hover{color:var(--sky);border-color:var(--sky)}
  .r104 .r-input{width:65px;text-align:center;direction:ltr;padding:4px;cursor:text}
  .r104 .r-top .r-save,.r104 .r-btn[aria-pressed=true]{color:#06131c;background:var(--sky);border-color:var(--sky)}
  .r104 .r-layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(290px,320px);gap:16px;align-items:start}
  .r104 .r-bar{justify-content:space-between;margin-bottom:10px}
  .r104 .r-stage{direction:ltr;background:#070b10;max-height:72vh;overflow:auto;border-radius:10px;border:1px solid var(--edge);text-align:center;min-height:125px}
  .r104 .r-stage canvas{display:block;margin:0 auto;max-width:none;height:auto}
  .r104 .r-stage iframe{display:block;width:100%;height:70vh;border:0}
  .r104 .r-side{border:1px solid var(--edge);background:#131219;border-radius:16px;min-width:0;padding:16px}
  .r104 .r-side h3{font-size:19px;margin:0 0 8px}
  .r104 .r-line{margin:8px 0;justify-content:space-between}
  .r104 .r-side small,.r104 .r-status{color:#a5bfd0;display:block;font-size:13px;line-height:1.8}
  .r104 .r-status:empty{display:none}
  .r104 .r-year{margin-bottom:12px;width:100%}
  .r104 .r-video{padding:14px 0;text-decoration:none;display:flex;align-items:center;gap:12px;color:#e2eef6;line-height:1.7;border-bottom:1px solid var(--edge)}
  .r104 .r-video span,.r104 .r-timer,.r104 .r-score{color:var(--sky)}
  .r104 .r-timer{font:600 19px monospace}
  .r104 .r-answers{overflow:auto;max-height:46vh;margin-top:12px;padding-inline-end:3px}
  .r104 .r-q{display:flex;align-items:center;gap:4px;justify-content:space-between;direction:ltr;padding:6px 0;border-top:1px solid var(--edge)}
  .r104 .r-q b{font:14px monospace;color:#acc3d7;width:24px}
  .r104 .r-q button{min-width:0;padding:4px;flex:1}
  .r104 .r-q [data-grade="1"][aria-pressed=true]{background:#f2ff00;border-color:#f2ff00}
  .r104 .r-q [data-grade="-1"][aria-pressed=true]{background:#b3a4fb;border-color:#b3a4fb}
  .r104 .r-erase{color:#ffad98}
  .r104 .r-scratch{margin-top:16px}
  .r104 .r-page-group,.r104 .r-zoom{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
  @media(max-width:860px){.r104 .r-layout{grid-template-columns:minmax(0,1fr)}.r104 .r-stage{max-height:58vh}.r104 .r-btn{padding:6px 9px}.r104 .r-year{font-size:13px}.r104 .r-side{padding:12px}.r104 .r-top h2{order:-1;flex-basis:100%}}
  `;

  function answerSheet(side, key, isFinal) {
    const empty = () => ({answers:{},grades:{},count:isFinal?30:15,elapsed:0,review:false});
    let state=empty();
    try {state=JSON.parse(localStorage.getItem(key))||state;} catch {}
    let started=0;
    side.innerHTML=`
      <h3>ورقة الإجابة</h3>
      <div class="r-line"><output class="r-timer" dir="ltr"></output><button class="r-btn r-clock">ابدأ المؤقت</button></div>
      <label class="r-line">عدد الأسئلة <input class="r-input r-count" type="number" min="1" max="100" value="${state.count}"></label>
      <div class="r-line"><span class="r-score"></span><button class="r-btn r-review"></button></div>
      <small class="r-tip"></small><div class="r-answers"></div>
      <div class="r-line"><small class="r-stored"></small><button class="r-btn r-erase">مسح الإجابات</button></div>`;
    const find=s=>side.querySelector(s);
    function elapsed(){return state.elapsed+(started?Date.now()-started:0);}
    function save(){
      try{
        localStorage.setItem(key,JSON.stringify({...state,elapsed:elapsed()}));
        find('.r-stored').textContent='محفوظ على هذا الجهاز';
      }catch{find('.r-stored').textContent='الحفظ غير متاح';}
    }
    function tick(){
      const t=Math.floor(elapsed()/1000);
      find('.r-timer').textContent=[Math.floor(t/3600),Math.floor(t/60)%60,t%60].map(n=>String(n).padStart(2,'0')).join(':');
    }
    function pause(){
      state.elapsed=elapsed();
      started=0;
      find('.r-clock').textContent=state.elapsed?'متابعة':'ابدأ المؤقت';
      tick();
      save();
    }
    function update(){
      let answered=0,correct=0,graded=0;
      for(let i=1;i<=state.count;i++){
        if(state.answers[i]) answered++;
        if(state.grades[i]) graded++;
        if(state.grades[i]===1) correct++;
      }
      find('.r-score').textContent=state.review?
        `صحيح ${correct} · تمت مراجعة ${graded} من ${state.count}`:
        `أجبت عن ${answered} من ${state.count}`;
      find('.r-review').textContent=state.review?'تعديل الإجابات':'مراجعة يدوية';
      find('.r-tip').textContent=state.review?'قارن إجابتك بالحل ثم حدّد ✓ أو ×.':'اضغط على الاختيار مرة أخرى لإلغائه.';
      for(const button of side.querySelectorAll('.r-q button')){
        const n=button.parentElement.dataset.q;
        const pressed=button.dataset.grade?state.grades[n]===Number(button.dataset.grade):state.answers[n]===button.textContent;
        button.setAttribute('aria-pressed',String(pressed));
      }
      save();
    }
    function rows(){
      find('.r-answers').innerHTML=Array.from({length:state.count},(_,i)=>
        `<div class="r-q" data-q="${i+1}"><b>${i+1}</b>
        ${['A','B','C','D','E'].map(c=>`<button class="r-btn" aria-label="سؤال ${i+1}، ${c}" ${state.review?'disabled':''}>${c}</button>`).join('')}
        ${state.review?`<button class="r-btn" aria-label="صحيح ${i+1}" data-grade="1">✓</button><button class="r-btn" aria-label="خطأ ${i+1}" data-grade="-1">×</button>`:''}</div>`).join('');
      update();
    }
    find('.r-clock').onclick=e=>{
      if(started) return pause();
      started=Date.now();
      e.target.textContent='إيقاف مؤقت';
    };
    find('.r-count').onchange=e=>{
      state.count=Math.max(1,Math.min(100,Math.round(+e.target.value)||state.count));
      e.target.value=state.count;
      rows();
    };
    find('.r-review').onclick=()=>{pause();state.review=!state.review;rows();};
    find('.r-erase').onclick=()=>{
      if(!confirm('مسح الإجابات والتصحيح وتصفير المؤقت لهذا النموذج؟')) return;
      state={...empty(),count:state.count};
      started=0;
      pause();
      rows();
    };
    find('.r-answers').onclick=e=>{
      if(!e.target.matches('button')) return;
      const n=e.target.parentElement.dataset.q;
      if(state.review){
        const grade=Number(e.target.dataset.grade);
        if(grade===1&&!state.answers[n])return;
        state.grades[n]=state.grades[n]===grade?0:grade;
      }else{
        const choice=e.target.textContent;
        state.answers[n]=state.answers[n]===choice?'':choice;
        delete state.grades[n];
      }
      update();
    };
    pause();
    rows();
    const timer=setInterval(()=>{if(started)tick();},500);
    window.addEventListener('pagehide',pause);
    return ()=>{pause();clearInterval(timer);window.removeEventListener('pagehide',pause);};
  }

  let closeReader=()=>{};
  window.readPDF=async function(root,item,page=1){
    closeReader();
    if(!item){root.textContent='الملف غير متاح';return;}
    const isExam=!!examLabels[item.group];
    const chapter=Number(item.file.match(/slides(\d+)/)?.[1]);
    const hasLectures=!!window.videos?.[chapter];
    const years=window.years?.[item.file]||[];
    const title=(examLabels[item.group]||'')+' '+item.name;
    const showSide=isExam||hasLectures;
    let total=item.pages, zoom=1,revision=0,task,loading,pdf,activeYear,stopSheet,resizeTimer,disposed=false;
    const limit=n=>Math.max(1,Math.min(total,Math.round(Number(n))||1));
    page=limit(page);
    root.innerHTML=`<style>${css}</style>
      <div class="r104">
      <div class="r-top">
        <button class="r-btn r-back">→ رجوع</button>
        <h2 dir="auto">${escape(title)}</h2>
        <a class="r-btn r-original" rel="noopener" target="_blank" href="${escape(item.file)}">فتح الأصل ↗</a>
        <a class="r-btn r-save" href="${escape(item.file)}" download="${escape(title.trim())}.pdf">تنزيل PDF</a>
      </div>
      ${years.length?`<select class="r-year" aria-label="السنة والفصل">${years.map(y=>`<option value="${y.page}">${escape(y.name)} · ص ${y.page}</option>`).join('')}</select>`:''}
      <div class="${showSide?'r-layout':''}">
        <div style="min-width:0">
          <div class="r-bar">
            <div class="r-page-group"><button class="r-btn r-prev">السابقة</button>
            <input aria-label="رقم الصفحة" class="r-input r-page" type="number" min="1" max="${total}" value="${page}">
            <span class="r-total">من ${total}</span><button class="r-btn r-next">التالية</button></div>
            <div class="r-zoom" dir="ltr"><button class="r-btn r-out" aria-label="تصغير">−</button>
            <button class="r-btn r-fit" title="ملاءمة العرض">100%</button><button class="r-btn r-in" aria-label="تكبير">+</button></div>
          </div>
          <div class="r-status" role="status">جارٍ تحميل الصفحات…</div>
          <div class="r-stage"></div>
        </div>
        ${showSide?'<div class="r-side"></div>':''}
      </div><div class="r-scratch"></div></div>`;
    const view=root.querySelector('.r104');
    const find=s=>view.querySelector(s);
    const stage=find('.r-stage'), side=find('.r-side'), status=find('.r-status');
    if(hasLectures){
     function updateLessons(){
      side.innerHTML='<h3>شرح الفصل '+chapter+'</h3><small dir="auto">'+lectures.name+'</small>'+lectures.picker()+
        lectures.rows(chapter,v=>`<div class="video-row"><a class="r-video" href="${escape(v.url)}" target="_blank" rel="noopener"><span>▶</span>${escape(v.title)}</a>${v.page?`<button class="jump" data-slide="${v.page}">ص ${v.page}</button>`:'<small>إثرائي</small>'}</div>`);
      side.querySelectorAll('[data-slide]').forEach(btn=>btn.onclick=()=>go(+btn.dataset.slide));
      lectures.bind(side,updateLessons);
     }
     updateLessons();
    }
    function controls(){
      find('.r-prev').disabled=page<=1;
      find('.r-next').disabled=page>=total;
      find('.r-page').value=page;
      find('.r-page').max=total;
      find('.r-total').textContent='من '+total;
      find('.r-original').href=item.file+'#page='+page;
      find('.r-fit').textContent=Math.round(zoom*100)+'%';
      find('.r-in').disabled=zoom>=3;
      find('.r-out').disabled=zoom<=.5;
      const year=years.findLast(y=>page>=y.page)?.page||1;
      if(years.length)find('.r-year').value=year;
      if(isExam&&year!==activeYear){
        stopSheet?.();
        activeYear=year;
        const key='phys104-sheet-'+item.id+'-'+year;
        stopSheet=answerSheet(side,key,item.group==='final');
        if(window.renderScratchpadHtml&&window.bindScratchpad){
          find('.r-scratch').innerHTML=window.renderScratchpadHtml(key);
          window.bindScratchpad(key);
        }
      }
    }
    function useBrowser(){
      const frame=document.createElement('iframe');
      frame.title=title;
      frame.src=item.file+'#page='+page+'&zoom='+Math.round(zoom*100);
      stage.replaceChildren(frame);
      status.textContent='إذا لم تظهر الصفحة، اختر «فتح الأصل».';
    }
    async function draw(resetScroll=false){
      const current=++revision;
      task?.cancel();
      controls();
      if(!pdf){if(!loading)useBrowser();return;}
      status.textContent='جارٍ عرض الصفحة…';
      try{
        const sheet=await pdf.getPage(page);
        if(current!==revision||disposed)return;
        const bounds=sheet.getViewport({scale:1});
        const width=Math.max(1,stage.clientWidth)*zoom;
        const resolution=Math.min(2.4,Math.max(1.45,devicePixelRatio),3800/(width*Math.max(1,bounds.height/bounds.width)));
        const viewport=sheet.getViewport({scale:width*resolution/bounds.width});
        const canvas=document.createElement('canvas');
        canvas.width=Math.ceil(viewport.width);
        canvas.height=Math.ceil(viewport.height);
        canvas.style.width=width+'px';
        canvas.setAttribute('aria-label',title+' · صفحة '+page);
        task=sheet.render({canvasContext:canvas.getContext('2d'),viewport});
        await task.promise;
        if(current!==revision||disposed)return;
        task=null;
        stage.replaceChildren(canvas);
        if(resetScroll)stage.scrollTo(0,0);
        status.textContent='';
      }catch(error){
        if(current===revision&&!disposed)useBrowser();
      }
    }
    function go(n){page=limit(n);draw(true);}
    find('.r-page').onchange=e=>go(e.target.value);
    find('.r-page').onkeydown=e=>{if(e.key==='Enter')e.target.blur();};
    find('.r-prev').onclick=()=>go(page-1);
    find('.r-next').onclick=()=>go(page+1);
    find('.r-in').onclick=()=>{zoom=Math.min(3,zoom+.25);draw();};
    find('.r-out').onclick=()=>{zoom=Math.max(.5,zoom-.25);draw();};
    find('.r-fit').onclick=()=>{zoom=1;draw(true);};
    find('.r-back').onclick=()=>{if(history.length>1)history.back();else location.hash='#';};
    if(years.length)find('.r-year').onchange=e=>go(e.target.value);
    const observer=new MutationObserver(()=>{if(!view.isConnected)dispose();});
    observer.observe(document.body,{childList:true,subtree:true});
    function resize(){
      clearTimeout(resizeTimer);
      resizeTimer=setTimeout(()=>{if(pdf)draw();},160);
    }
    window.addEventListener('resize',resize);
    function dispose(){
      if(disposed)return;
      disposed=true;
      observer.disconnect();
      clearTimeout(resizeTimer);
      window.removeEventListener('resize',resize);
      stopSheet?.();
      task?.cancel();
      loading?.destroy?.().catch(()=>{});
    }
    closeReader=dispose;
    controls();
    if(location.protocol==='file:'){useBrowser();return;}
    loading=true;
    try{
      const lib=await import('./pdf.min.mjs');
      if(disposed)return;
      lib.GlobalWorkerOptions.workerSrc=new URL('pdf.worker.min.mjs',document.baseURI).href;
      loading=lib.getDocument({url:item.file,standardFontDataUrl:new URL('.',document.baseURI).href});
      pdf=await loading.promise;
      if(disposed)return;
      total=pdf.numPages;
      page=limit(page);
      await draw(true);
    }catch(error){
      if(!disposed){loading=null;useBrowser();}
    }
  };
})();
