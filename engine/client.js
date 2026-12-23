(()=>{
let worker;
window.smartSet=async(ch,size)=>{
 const key='phys104.question_signature.v1';
 worker??=new Worker('engine/worker.js?v=11');
 const memory=JSON.parse(localStorage.getItem(key)||'{}');
 const data=await new Promise((resolve,reject)=>{
 const timeout=setTimeout(()=>{worker.terminate();worker=null;reject(Error('تعذّر تحميل بايثون. أعد المحاولة.'))},90000);
 worker.onmessage=e=>{clearTimeout(timeout);resolve(e.data)};
 worker.onerror=e=>{clearTimeout(timeout);worker=null;reject(Error(e.message))};
 worker.postMessage({ch,size,memory});
 });
 if(data.error)throw Error(data.error);
 localStorage.setItem(key,JSON.stringify(data.memory));
 return data.questions;
};
})();
