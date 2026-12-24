(()=>{
 const names={organic:'The Organic Chemistry Tutor',prince:'Physics Prince',sama:'أيمن السماعيل'};
 const lists={prince:'PLxRkgs4bYI6_pOSOfl-JPRTxgziqUnWtP',sama:'PL6vYWV2GV8beR91xdxfNVnBIrl9oLs2o5'};
 const key='p104-lecture-teacher';
 let current='organic';
 try{const saved=localStorage.getItem(key);if(Object.hasOwn(names,saved))current=saved}catch{}
 function clips(ch){
   if(current==='organic')return window.videos[ch]||[];
   return (lectureLists[current][ch]||[]).map(([id,title,page])=>({title,page,url:'https://www.youtube.com/watch?v='+id+'&list='+lists[current]}));
 }
 function picker(){
   return '<label class="chip teacherPicker">اختر المعلم <span aria-hidden="true">⌄</span><select aria-label="اختر المعلم">'+Object.entries(names).map(([id,name])=>'<option value="'+id+'" '+(id===current?'selected':'')+'>'+name+'</option>').join('')+'</select></label>';
 }
 function bind(scope,render){
   const select=scope.querySelector('.teacherPicker select');
   select.onchange=()=>{
     current=select.value;
     try{localStorage.setItem(key,current)}catch{}
     render();
     scope.querySelector('.teacherPicker select').focus({preventScroll:true});
   };
   scope.querySelectorAll('.teacherFallback').forEach(btn=>btn.onclick=()=>{
     select.value='organic';
     select.onchange();
   });
 }
 function rows(ch,make){
   const list=clips(ch);
   if(!list.length)return '<p>لا يوجد شرح للتيار المتردد في قائمة هذا المعلم.</p><button class="chip teacherFallback">التبديل إلى Organic</button>';
   const links=list.map(make);
   if(list.length<=4)return links.join('');
   return links.slice(0,4).join('')+'<details class="moreClips"><summary>بقية المقاطع ('+(links.length-4)+')</summary>'+links.slice(4).join('')+'</details>';
 }
 window.lectures={picker,bind,rows,get name(){return names[current]}};
})();
