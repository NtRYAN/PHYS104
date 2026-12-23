"""Python 3 + Pillow. Bake the same JSON clock into transparent EffectCraft layers."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,math
P=Path(__file__).resolve().parent
data=json.loads((P/'simulation_data.json').read_text())
anchors=json.loads((P/'anchors.json').read_text())
frames=data['frames'];fps=data['fps']
W,H=1600,900
target=P/'hud'
target.mkdir(exist_ok=True)
def font(size):
    for name in ['consolab.ttf','DejaVuSansMono.ttf','Menlo.ttc']:
        try:return ImageFont.truetype(name,size)
        except OSError:pass
    return ImageFont.load_default(size=size)
small,big=font(18),font(30)
yellow='#f2ff00';lav='#b5a8ff';white='#f4f4f5'
def xy(k):return anchors[k][0]*W,anchors[k][1]*H
rx,ry=xy('R')
dx,dy=[b-a for a,b in zip(xy('start'),xy('end'))]
travel=0;offsets=[]
for n,f in enumerate(frames):
    im=Image.new('RGBA',(W,H));g=ImageDraw.Draw(im)
    def panel(rect):
        g.rounded_rectangle(rect,radius=24,fill=(10,10,18,231),outline=(220,220,255,155),width=2)
    panel((32,30,515,218));panel((1110,30,1568,218))
    def text(x,y,s,col=white,ft=small):g.text((x,y),s,col,font=ft)
    text(58,47,'CH1  AC',lav);text(214,47,'CH2  Vc',yellow);text(380,47,'10 ms/div')
    for i in range(9):
        x=58+i*54
        g.line((x,80,x,196),'#383844')
    for y in [80,109,138,167,196]:g.line((58,y,490,y),'#383844')
    idx=round(n*data['scope_Hz']/fps)
    for k,color in enumerate([lav,yellow]):
        path=[(490+(i-idx)*432/192,138-54*data['scope'][i][k]/max(9,data['params']['peak'])) for i in range(max(0,idx-192),idx+1)]
        if len(path)>1:g.line(path,color,width=3)
    text(1138,49,'V CAP',lav);text(1354,49,'I LED',yellow)
    text(1138,82,f"{f['voltage_V']:6.2f} V",white,big)
    text(1354,82,f"{f['led_A']*1000:5.1f} mA",white,big)
    text(1138,133,f"R   {f['temp_C']:5.1f} °C   {f['power_W']:5.2f} W")
    text(1138,167,f"{f['time_s']:05.3f} s    {f['fault'].upper()}",yellow)
    travel+=min(.65,f['led_A']*3)
    offsets.append(round(travel,5))
    if f['led_A']>.00001:
        size=8+f['glow']*15
        for j in range(3):
            a=(travel+j)%3/3-.5
            x=rx+dx*a;y=ry+dy*a+63
            path=[(x-size,y-size),(x,y),(x-size*1.25,y+size*.65)]
            g.line(path,'#14121f',width=12);g.line(path,yellow,width=5)
    im.save(target/f"hud_{n+1:04d}.png",compress_level=2)
# Standalone JS expressions: one per numeric property, local layer start at t=0.
for name,values,formula in [
 ('led-opacity',[round(100*f['glow'],3) for f in frames],'v'),
 ('arrow-position',offsets,f'[{rx:.3f}+{dx:.3f}*((v%3)/3-0.5),{ry+63:.3f}+{dy:.3f}*((v%3)/3-0.5)]'),
 ('volts',[round(f['voltage_V'],2) for f in frames],'v'),
 ('amps',[round(f['led_A'],6) for f in frames],'v')]:
    (P/(name+'.js')).write_text('var data='+json.dumps(values)+';\nvar k=Math.min(data.length-1,Math.max(0,Math.floor(time*'+str(fps)+'+0.00001)));\nvar v=data[k];\n'+formula+';\n')
print('HUD frames',len(frames))
