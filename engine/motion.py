"""Run with Python, Playwright, Edge and EffectCraft CLI. Produces a portable example."""
import json,subprocess,sys,shutil,os,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
from engine import generate
root=Path(__file__).resolve().parent/'motion'
root.mkdir(exist_ok=True)
cli=sys.argv[1] if len(sys.argv)>1 else shutil.which('effectcraft-cli') or next((Path(os.getenv('LOCALAPPDATA','.'))/'Programs/ArtCraft').glob('*/effectcraft-cli.exe'))
qs=[next(q for q in generate(c,12,seed=14)['questions'] if q['archetype']==k) for c,k in [(22,'superposition'),(31,'loop')]]
steps=[]
def cmd(command,**params):steps.append(dict(command=command,params=params))
cmd('comp.new',name='PHYS104 • Rayan',width=1280,height=720,frameRate=2,duration=12,background='#090910',open=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge')
    page=b.new_page(viewport=dict(width=1280,height=720))
    for j,q in enumerate(qs):
        cmd('comp.addMarker',time=j*6,comment=q['question_signature'])
        cmd('comp.addMarker',time=j*6+4,comment='Solution')
        for i in range(12):
            opts=''.join(f'<div style="color:{"#f2ff00" if i>=8 and a==q["answer"] else "white"}">{chr(65+a)} · {v}</div>' for a,v in enumerate(q['options']))
            page.set_content(f'''<style>body{{background:radial-gradient(at 70% 0%,#302748,#090910 65%);color:white;font:26px/1.35 Arial;margin:50px 80px}}small{{color:#b9a9ff;letter-spacing:3px}}svg{{width:680px;display:block;margin:auto}}section{{display:flex;justify-content:space-around;background:#ffffff10;padding:20px;border-radius:24px}}footer{{font-size:22px;text-align:center;margin:20px;color:#f2ff00}}</style>
            <small>PHYS 104 &nbsp; / &nbsp; CH {q["chapter"]} &nbsp; · &nbsp; RAYAN</small>
            <p>{q["text"]}</p>{q["diagram"]}<section>{opts}</section><footer>{q["explanation"] if i>=8 else ""}</footer>
            <div style="position:absolute;bottom:20px;width:{(i+1)*92}px;background:#9d8df1;height:4px"></div>''')
            page.screenshot(path=root/f'card_{j*12+i+1:04d}.png')
    b.close()
cmd('file.import',paths=[str(root/'card_0001.png')],sequence=True,frameRate=2,addToComp=True)
cmd('layer.transform',layer='#1',op='fit')
p=root/'Questions.ecproj'
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'commands.json'
    f.write_text(json.dumps(steps),'utf8')
    subprocess.run([cli,'run','--empty','--commands',f,'--save-as',p],cwd=root,check=True)
p.write_text(p.read_text('utf8').replace(json.dumps(str(root)+os.sep)[1:-1],''),'utf8')
subprocess.run([cli,'render-frame','--project',p,'--frame','21','--max-side','700','--out',root/'preview.png'],cwd=root,check=True)
