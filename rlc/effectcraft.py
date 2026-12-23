"""python effectcraft.py [path to effectcraft-cli.exe]"""
import json,subprocess,shutil,sys,tempfile,os
from pathlib import Path
P=Path(__file__).resolve().parent
data=json.loads((P/'simulation_data.json').read_text())
cli=sys.argv[1] if len(sys.argv)>1 else shutil.which('effectcraft-cli') or next((Path(os.getenv('LOCALAPPDATA','.'))/'Programs/ArtCraft').glob('*/effectcraft-cli.exe'),None)
if not cli:raise SystemExit('Pass the path to effectcraft-cli as the first argument.')
steps=[]
def command(id,**params):steps.append(dict(command=id,params=params))
duration=len(data['frames'])/data['fps']
command('comp.new',name='RLC | Rayan',width=1600,height=900,frameRate=data['fps'],duration=duration,background='#090910',open=True)
command('layer.newSolid',name='Studio',width=1600,height=900,color='#090910')
for folder,prefix,label in [('frames','circuit','Cycles | RLC'),('hud','hud','Scope + meter + current')]:
    files=[P/folder/f'{prefix}_{i+1:04d}.png' for i in range(len(data['frames']))]
    if not all(x.is_file() for x in files):raise SystemExit(f'Missing {folder} frames')
    command('file.import',paths=[str(files[0])],sequence=True,frameRate=data['fps'],addToComp=True)
    command('layer.transform',layer='#1',op='fit')
    command('layer.rename',layer='#1',name=label)
for k,t in dict(step=data['params']['step_s'],**data['events']).items():
    if 0<=t<duration:command('comp.addMarker',time=t,comment=k+' | %.6f s'%t)
with tempfile.TemporaryDirectory() as tmp:
    commands=Path(tmp)/'build.json'
    commands.write_text(json.dumps(steps),encoding='utf8')
    subprocess.run([str(cli),'run','--empty','--commands',str(commands),'--save-as',str(P/'RLC.ecproj')],cwd=P,check=True)


