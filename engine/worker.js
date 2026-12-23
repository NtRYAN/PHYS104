importScripts('runtime/pyodide.js');
const ready = Promise.all([loadPyodide({indexURL:new URL('runtime/',location.href).href}),
 ...['engine','chapters','laws'].map(name=>fetch(name+'.py?v=11').then(r=>{
 if(!r.ok)throw Error(name+' unavailable');
 return r.text();
 }))]).then(([py,src,chapters,laws])=>{
 py.FS.writeFile('chapters.py',chapters);
 py.FS.writeFile('laws.py',laws);
 py.runPython(src.split("if __name__")[0]);return py;
});
onmessage=async ({data})=>{
 try {
 const py=await ready;
 py.globals.set('request_json',JSON.stringify(data));
 postMessage(JSON.parse(py.runPython('json.dumps(generate(**json.loads(request_json)))')));
 } catch(error){postMessage({error:String(error)})}
};
