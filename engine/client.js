(()=>{
let worker;
const predictionKey='phys104.predict.v1';
const fallback=new Map();
function read(store){
 if(fallback.has(store))return fallback.get(store);
 try{return JSON.parse(store.getItem(predictionKey)||'{}')||{}}
 catch{return {}}
}
function write(store,value){
 try{
   store.setItem(predictionKey,JSON.stringify(value));
   fallback.delete(store);
 }catch{
   // Keep the current quiz usable even when browser storage is full.
   fallback.set(store,value);
 }
}
// View timing is per attempt and per position, including revisits before answering.
let active=null;
function pause(){
 if(!active || active.start==null)return;
 const {times,index,start}=active;
 times[index]=(times[index]||0)+(performance.now()-start)/1000;
 active.start=null;
}
document.addEventListener('visibilitychange',()=>{
 if(document.hidden)pause();
 else if(active)active.start=performance.now();
});
window.stopPracticeClock=()=>{pause();active=null};
window.practiceView=(state,q)=>{
 stopPracticeClock();
 if(!q.concept_id || state.answers[state.position]!=null)return;
 const index=state.position;
 active={index,times:state.practiceTimes??={},start:document.hidden?null:performance.now()};
 const viewed=state.practiceViewed??={};
 if(viewed[index])return;
 const records=read(localStorage), session=read(sessionStorage);
 const id=q.concept_id;
 const s=records[id]??={attempts:0,correct:0,avg_time:0,correct_time:0};
 if(!s.cycle || s.cycle.includes(q.angle_type))s.cycle=[];
 s.cycle.push(q.angle_type);
 s.last_angle_used=q.angle_type;
 s.last_seen_timestamp=Date.now();
 session.last=id;
 session.counts??={};
 session.counts[id]=(session.counts[id]||0)+1;
 write(localStorage,records);
 write(sessionStorage,session);
 viewed[index]=true;
 return true;
};
const statsKey='phys104.adaptive.progress';
const stats=()=>{try{return JSON.parse(localStorage.getItem(statsKey)||'{}')||{}}catch{return {}}};
window.recordPractice=(q,right)=>{
 if(!q.adaptive)return;
 if(q.concept_id && active){
   pause();
   const elapsed=active.times[active.index]||0;
   active=null;
   const records=read(localStorage);
   const s=records[q.concept_id]??={attempts:0,correct:0,avg_time:0,correct_time:0,cycle:[q.angle_type],last_angle_used:q.angle_type};
   s.attempts++;
   s.avg_time+=(elapsed-s.avg_time)/s.attempts;
   if(right){s.correct++;s.correct_time+=elapsed}
   s.last_seen_timestamp=Date.now();
   write(localStorage,records);
 }
 const all=stats(), chapter=all[q.chapter]??={};
 chapter[q.archetype]=Math.max(0,Math.min(3,(chapter[q.archetype]||0)+(right?-1:1)));
 try{localStorage.setItem(statsKey,JSON.stringify(all))}catch{}
};
window.smartSet=async(ch,size,mode='balanced')=>{
 const key='phys104.question_signature.v1';
 worker??=new Worker('engine/worker.js?v=22');
 const memory=JSON.parse(localStorage.getItem(key)||'{}');
 const data=await new Promise((resolve,reject)=>{
 const timeout=setTimeout(()=>{worker.terminate();worker=null;reject(Error('تعذّر تحميل بايثون. أعد المحاولة.'))},90000);
 worker.onmessage=e=>{clearTimeout(timeout);resolve(e.data)};
 worker.onerror=e=>{clearTimeout(timeout);worker=null;reject(Error(e.message))};
 const user_history=mode==='numerical'?undefined:{...read(sessionStorage),records:read(localStorage)};
 worker.postMessage({ch,size,memory,mode,performance:stats(),user_history});
 });
 if(data.error)throw Error(data.error);
 if(data.reservations)write(sessionStorage,{...read(sessionStorage),...data.reservations});
 localStorage.setItem(key,JSON.stringify(data.memory));
 return data.questions;
};
})();
