importScripts('runtime/pyodide.js');
const modules=['engine','chapters','laws','tutor','notation','numerical','conceptual','adaptive','prediction_validation','gauss_potential','cap_current','dc_magnet','sources_inductance','ac_resonance','prediction_models','predictive'];
const ready=Promise.all([loadPyodide({indexURL:new URL('runtime/',location.href).href}),
 ...modules.map(name=>fetch(name+'.py?v=22').then(r=>{
 if(!r.ok)throw Error(name+' unavailable');
 return r.text();
 }))]).then(([py,...sources])=>{
 modules.forEach((name,i)=>py.FS.writeFile(name+'.py',sources[i]));
 py.runPython('from predictive import dispatch as generate; import json');
 return py;
});
onmessage=async ({data})=>{
 try {
 const py=await ready;
 py.globals.set('request_json',JSON.stringify(data));
 postMessage(JSON.parse(py.runPython('json.dumps(generate(**json.loads(request_json)))')));
 } catch(error){postMessage({error:String(error)})}
};
