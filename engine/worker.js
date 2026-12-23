importScripts('runtime/pyodide.js');
const ready = Promise.all([loadPyodide({indexURL:new URL('runtime/',location.href).href}),
 fetch('engine.py').then(r=>r.text())]).then(([py,src])=>{
 py.runPython(src.split("if __name__")[0]);return py;
});
onmessage=async ({data})=>{
 try {
 const py=await ready;
 py.globals.set('request_json',JSON.stringify(data));
 postMessage(JSON.parse(py.runPython('json.dumps(generate(**json.loads(request_json)))')));
 } catch(error){postMessage({error:String(error)})}
};
