"""Run with Python 3.10+. SI units. A frame is sampled at its START."""
import math,json,cmath,argparse
from pathlib import Path
from collections import deque
BASE=Path(__file__).resolve().parent
def simulate(peak=9,freq=50,ohms=220,inductance=.1,capacitance=.0001,duration=6,step=2,rate=24000):
    if not(0<peak<=60 and 5<=freq<=120 and ohms in (150,220,330,470) and inductance>0 and capacitance>0 and rate%2400==0 and duration>0):raise ValueError("Invalid parameters")
    # AC -> D -> L with winding resistance -> C || (R + LED).
    # Backward Euler, two possible diode states and two LED states.
    dt=1/rate
    z=inductance/dt
    g=capacitance/dt
    a=1/(z+12+.6)
    v=i=temp=0.
    temp=25.
    events={};frames=[];scope=[]
    width=round(rate/freq)
    buf=deque()
    src=cur=0j
    for k in range(round(duration*60)*(rate//60)):
        t=k*dt
        ph=cmath.exp(-2j*math.pi*freq*t)
        u=-(peak if t>=step else 9)*ph.imag
        R=ohms*(1+.0002*(temp-25))
        b=0 if 'open' in events else 1/(R+2.5)
        h=u-.68+z*i
        # KCL g*(V-Vold) = a*max(h-V,0) - b*max(V-1.85,0)
        if k:
            for aa,bb in ((a,b),(0,b),(a,0),(0,0)):
                w=(g*v+aa*h+bb*1.85)/(g+aa+bb)
                if (aa or h<=w) and (not aa or h>=w) and (bb or not b or w<=1.85) and (not bb or w>=1.85):break
            i=a*max(0,h-w)
            v=w
        led=b*max(0,v-1.85)
        power=R*led**2
        temp+=dt*(power-(temp-25)/320)/.034
        for key,test in [('overload',power>.25),('smoke',temp>=175),('open',temp>=255),('led_overcurrent',led>.35)]:
            if test:events.setdefault(key,round(t,7))
        x,y=u*ph,i*ph
        buf.append((x,y));src+=x;cur+=y
        if len(buf)>width:
            x,y=buf.popleft();src-=x;cur-=y
        if k%(rate//2400)==0:scope.append([round(x,6) for x in (u,v,i,led)])
        if k%(rate//60)==0:
            phase=math.degrees(cmath.phase(cur/src)) if len(buf)==width and abs(src)>1e-6 and abs(cur)>1e-5 else None
            frames.append(dict(frame=len(frames)+1,time_s=t,source_V=u,voltage_V=v,current_A=i,led_A=led,
                phase_deg=phase,power_W=power,temp_C=temp,glow=min(1,(led/.35)**.92),
                char=max(0,min(1,(temp-135)/120)) if 'open' not in events else 1,
                fault='open' if 'open' in events else 'smoke' if 'smoke' in events else 'overload' if power>.25 else 'normal'))
    return dict(fps=60,solver_Hz=rate,scope_Hz=2400,scope_columns=['source_V','voltage_V','current_A','led_A'],
                params=dict(peak=peak,freq=freq,ohms=ohms,L_H=inductance,C_F=capacitance,step_s=step),
                events=events,frames=frames,scope=scope)
def export(data,path):
    path.write_text(json.dumps(data,separators=(',',':'),allow_nan=False))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--peak',type=float,default=56)
    p.add_argument('--freq',type=float,default=50)
    p.add_argument('--ohms',type=int,default=220)
    p.add_argument('--step',type=float,default=2)
    p.add_argument('--duration',type=float,default=6)
    data=simulate(**vars(p.parse_args()))
    export(data,BASE/'simulation_data.json')
    print(data['events'],len(data['frames']))
