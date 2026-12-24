(()=>{
 const pdf='pdf/PHYS104-Rayan.pdf';
 let source;
 const ids=[...Array.from({length:11},(_,i)=>String(i+22)),'si'];
 const entry=id=>'#summary/'+id;
 window.openSummary=async(root,param,names)=>{
   const titles=[...names,'الثوابت والوحدات'];
   let saved;
   try{saved=localStorage.getItem('phys104.summary.chapter')}catch{}
   const id=ids.includes(param)?param:ids.includes(saved)?saved:'22';
   const index=ids.indexOf(id);
   const page=index*2+3;
   root.innerHTML=`<section class="guide">
    <div class="panel guideHero">
     <img src="summary-cover.webp" alt="غلاف ملخص فيز 104" width="140" height="198">
     <div><span class="chapter" dir="ltr">PHYS 104 &nbsp; / &nbsp; RAYAN</span>
      <h1>ملخص الكهرباء والمغناطيسية</h1>
      <p>سلايدات د. عبدالعزيز القاسم · عربي وإنجليزي · ٢٥ صفحة</p>
      <div class="guideActions"><a class="pill primary" href="${pdf}" download="PHYS104-Rayan.pdf">تحميل PDF ↓</a>
      <a class="chip" href="${pdf}" target="_blank" rel="noopener">فتح الملف ↗</a></div>
     </div>
    </div>
    <div class="guideBody">
     <aside class="panel"><h2>فهرس الملخص</h2>
     ${ids.map((v,j)=>`<a href="${entry(v)}" ${id===v?'aria-current="page"':''}><b>${v.toUpperCase()}</b>${titles[j]}</a>`).join('')}
     <select aria-label="اختر فصل الملخص">${ids.map((v,j)=>`<option value="${v}" ${id===v?'selected':''}>${v.toUpperCase()} · ${titles[j]}</option>`).join('')}</select></aside>
     <div class="guideRead"><div class="guideInfo"><strong>${titles[index]}</strong><a href="${pdf}#page=${page}" target="_blank" rel="noopener">ص <bdi dir="ltr">${page}${id==='si'?'':'–'+(page+1)}</bdi> ↗</a></div>
      <div class="guidePages" aria-busy="true">جارٍ فتح الملخص…</div>
      <div class="guideActions">${index?'<a class="chip" href="'+entry(ids[index-1])+'">→ السابق</a>':''}
      ${id==='si'?'':'<a class="chip" href="#sim/'+id+'">تدرّب على الفصل</a>'}
      ${index<11?'<a class="pill primary" href="'+entry(ids[index+1])+'">التالي ←</a>':''}</div>
     </div>
    </div></section>`;
   const box=root.querySelector('.guidePages');
   root.querySelector('.guide select').onchange=e=>location.hash=entry(e.target.value);
   try{
     source??=fetch('summary-pages.html?v=1').then(async r=>{
       if(!r.ok)throw Error(r.status);
       return new DOMParser().parseFromString(await r.text(),'text/html');
     });
     const doc=await source;
     if(!box.isConnected)return;
     const pages=[...doc.querySelectorAll('section')].slice(index*2,index*2+2);
     if(!pages.length)throw Error('Missing pages');
     box.replaceChildren(...pages.map(p=>p.cloneNode(true)));
     for(const el of box.querySelectorAll('.eq')){
       const parts=el.textContent.split(/,?\s*\\q?quad\s*/);
       el.replaceChildren();
       for(const part of parts){
         const term=document.createElement('span');
         katex.render(part,term,{displayMode:true,throwOnError:false});
         el.append(term);
       }
       if(el.scrollWidth>el.clientWidth)el.tabIndex=0;
     }
     if(param)root.querySelector('.guideBody').scrollIntoView({block:'start'});
     try{localStorage.setItem('phys104.summary.chapter',id)}catch{}
   }catch(err){
     source=null;
     box.innerHTML='<a class="chip" href="'+pdf+'#page='+page+'">تعذّر عرض البطاقات. اقرأ الفصل في ملف PDF ↗</a>';
   }finally{box.setAttribute('aria-busy','false')}
 };
})();
