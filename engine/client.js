(()=>{
let worker;
const statsKey='phys104.adaptive.progress';
const stats=()=>{try{return JSON.parse(localStorage.getItem(statsKey)||'{}')||{}}catch{return {}}};
window.recordPractice=(q,right)=>{
 if(!q.adaptive)return;
 const all=stats(), chapter=all[q.chapter]??={};
 chapter[q.archetype]=Math.max(0,Math.min(3,(chapter[q.archetype]||0)+(right?-1:1)));
 try{localStorage.setItem(statsKey,JSON.stringify(all))}catch{}
};
window.smartSet=async(ch,size,mode='balanced')=>{
 const key='phys104.question_signature.v1';
 worker??=new Worker('engine/worker.js?v=14');
 const memory=JSON.parse(localStorage.getItem(key)||'{}');
 const data=await new Promise((resolve,reject)=>{
 const timeout=setTimeout(()=>{worker.terminate();worker=null;reject(Error('تعذّر تحميل بايثون. أعد المحاولة.'))},90000);
 worker.onmessage=e=>{clearTimeout(timeout);resolve(e.data)};
 worker.onerror=e=>{clearTimeout(timeout);worker=null;reject(Error(e.message))};
 worker.postMessage({ch,size,memory,mode,performance:stats()});
 });
 if(data.error)throw Error(data.error);
 localStorage.setItem(key,JSON.stringify(data.memory));
 return data.questions;
};
})();
