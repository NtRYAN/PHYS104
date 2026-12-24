(() => {
 const key='phys104.predict.v1';
 let worker;
 async function ask(action,args){
   worker ||= new Worker('engine/worker.js?v=21');
   const h=JSON.parse(sessionStorage.getItem(key)||'{}');
   h.records=JSON.parse(localStorage.getItem(key)||'{}');
   const result=await new Promise((resolve,reject)=>{
     worker.onmessage=e=>e.data.error?reject(Error(e.data.error)):resolve(e.data);
     worker.onerror=reject;
     worker.postMessage({action,user_history:h,...args});
   });
   const {records,...session}=result.user_history;
   localStorage.setItem(key,JSON.stringify(records));
   sessionStorage.setItem(key,JSON.stringify(session));
   return result;
 }
 const call=(...args)=>navigator.locks?navigator.locks.request(key,()=>ask(...args)):ask(...args);
 window.predictPractice=async(root,ch)=>{
   root.innerHTML='<div class="panel quiz"><div class="row"><strong>تدريب تنبؤي · '+ch+'</strong><button class="pill">رجوع</button></div><article role="status"></article></div>';
   const box=root.querySelector('article');
   const events=new AbortController();
   root.querySelector('button').onclick=()=>{events.abort();startSimulator(root,ch)};
   let started,elapsed;
   document.addEventListener('visibilitychange',()=>{
     if(!box.isConnected)return events.abort();
     if(document.hidden && started!=null){elapsed+=performance.now()-started;started=null}
     else if(!document.hidden)started=performance.now();
   },{signal:events.signal});
   const fail=e=>{console.error(e);box.textContent='تعذّر تحميل التدريب أو حفظ التقدم. تحقق من مساحة تخزين المتصفح ثم أعد المحاولة.'};
   async function next(){
    box.textContent='جارٍ اختيار المفهوم…';
    const {question:q,reason_selected}=await call('predict',{chapter_id:ch});
    if(!box.isConnected)return;
    box.innerHTML='<p class="muted">'+reason_selected+'</p><p dir="ltr">'+q.text+'</p>'+q.diagram+
      '<div class="answers" dir="ltr">'+q.options.map((o,i)=>'<button><b>'+('ABCD'[i])+'</b> '+o+'</button>').join('')+'</div><div class="feedback"></div>';
    elapsed=0;started=document.hidden?null:performance.now();
    const buttons=box.querySelectorAll('button');
    buttons.forEach((b,i)=>b.onclick=async()=>{
      buttons.forEach(el=>el.disabled=true);
      try{
       await call('answer',{signature:q.question_signature,choice:i,elapsed:(elapsed+performance.now()-started)/1000});
       if(!box.isConnected)return;
       buttons[q.answer].classList.add('right');
       if(i!==q.answer)b.classList.add('wrong');
       const out=box.querySelector('.feedback');
       out.innerHTML='<h3>'+(i===q.answer?'إجابة صحيحة':'الإجابة الصحيحة '+ 'ABCD'[q.answer])+'</h3>'+solutionView(q,i)+'<button class="pill primary">السؤال التالي</button>';
       out.querySelector('button').onclick=()=>next().catch(fail);
       window.renderMathInElement?.(out,{delimiters:[{left:'$$',right:'$$',display:true}],throwOnError:false});
       fitTutor();
       out.scrollIntoView({block:'nearest'});
      }catch(e){fail(e)}
    });
    box.parentElement.scrollIntoView({block:'start'});
   }
   next().catch(fail);
 };
})();
