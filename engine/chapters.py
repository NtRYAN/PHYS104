"""Chapter-specific physics and vector drawings. Page ranges refer to slidesNN.pdf."""
from math import pi, sqrt, sin, cos, radians
eps=8.85e-12
mu=4*pi*1e-7
# archetype, target rotation, slide range, diagram variants
catalog={
23:'''flux flux area 4–12 surface
gauss enclosed netFlux 13–21 shell
sphere field 27–32 sphere
line density 33–35 wire
plane sheetField 36–38 plane
outside ratio 13–21 shell''',
24:'''voltage potential charge 20–28 point
pair pairEnergy 20–28 pair
sum netPotential 20–28 polygon
uniform deltaV distance 11–19 field
work energy 4–10 field
metal comparison 29–38 sphere''',
25:'''definition Q V 5–8 plates
plate capacitance gap 9–12 plates
network equivalent 13–20 network
stored energy 21–29 plates
dielectric ratio 30–33 plates
sharing comparison 13–20 simple''',
26:'''transport Q time 6–11 wire
drift speed 6–11 wire
ohm resistance voltage 12–22 resistor
material length 12–22 wire
thermal hotResistance 23–25 resistor
power watts 26–33 resistor
stretch ratio 12–22 wire''',
27:'''cell terminal internal 6–14 battery
network equivalent 15–30 network
load current 6–14 battery
branch comparison 15–30 simple
node missing 31–43 node
divider drop 15–30 series''',
28:'''lorentz force B 7–17 particle
hand direction 7–17 particle
orbit radius 18–27 orbit
selector speed 28–32 particle
wireForce wireLength 37–43 magnetWire
bend ratio 18–27 orbit''',
29:'''straight field distance 14–20 cross
ampere circulation 14–20 shell
parallel forcePerLength 11–13 wires
attract direction 11–13 wires
coil turns coilField 21–25 coil
magflux netFlux 26–34 shell''',
30:'''faraday emf turns 8–18 loop
moving speed voltage 19–23 rail
current I 22–24 rail
drag force 24–27 rail
dissipation power 24–27 rail
steady comparison 8–18 loop''',
32:'''rms effective peak 15–25 wave
inductive XL L 26–32 inductor
capacitive XC capacitance 33–39 capacitor
impedance Z 40–53 rlc
phase comparison 40–53 rlc
power watts 54–57 rlc
resonance frequency 58–64 rlc'''}
PLAN={}
variants={}
for c,lines in catalog.items():
    PLAN[c]=[]
    for line in lines.splitlines():
        k,*targets,pages,shape=line.split()
        PLAN[c].append((k,' '.join(targets),pages))
        suffix={'network':['series','parallel','mixed'],'simple':['series','parallel'],
                'polygon':['line','triangle','square'],'rail':['east-in','west-in','east-out','west-out'],
                'particle':['east-in','west-in','east-out','west-out'],
                'magnetWire':['east-in','west-out','west-in','east-out'],
                'loop':['in','out'],'wires':['same','opposite']}.get(shape,['a','b'])
        variants[c,k]=[shape+'-'+x for x in suffix]

def draw(c,k,g,labels):
    shape,v=g.split('-',1)
    a=v=='a'
    offset=0 if a else 24
    def path(d):return f'<path d="{d}" fill="none" stroke-linejoin="round"/>'
    def text(x,y,t):return f'<text x="{x}" y="{y}" text-anchor="middle" fill="#f5efff" stroke="none">{t}</text>'
    def circle(x,y,r):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none"/>'
    def arrow(x,y,u,w):
        dx,dy=u-x,w-y
        z=(dx*dx+dy*dy)**.5
        dx,dy=dx/z,dy/z
        return path(f'M{x} {y}L{u} {w}l{-9*dx+4*dy} {-9*dy-4*dx}M{u} {w}l{-9*dx-4*dy} {-9*dy+4*dx}')
    def part(x,y,t):
        d={'C':'h19m0 -13v26m10 -26v26m0 -13h19','L':'q6 -26 12 0'*4,
           'R':'l6 -8 12 16 12 -16 12 16 6 -8'}[t]
        return path(f'M{x} {y}'+d)
    s=''
    if k=='dielectric':
        s='<rect x="151" y="25" width="98" height="110" rx="5" fill="#403564"/>'
        s+=path('M145 20V140M255 20V140')+text(200,85,'κ')
        if a:s+=path('M145 80H70V10H193M207 10H330V80H255M193 0V23M207 4V16')
        else:s+=path('M145 80H80M255 80H320')+circle(75,80,5)+circle(325,80,5)
    elif k=='stored':
        s=path('M70 45H183M183 17V80M217 17V80M217 45H330')+text(160,34,'+')+text(240,34,'−')
        s+=text(200,107,'U')+text(200,134,'C  ·  V')
        if not a:s+=path('M70 45V105H140M260 105H330V45')
    elif k=='stretch':
        s=path('M95 27H305V61H95ZM42 103H358V121H42Z')+text(200,50,'ℓ')+text(200,149,'ℓ′')
        if not a:s+=arrow(110,82,45,82)+arrow(290,82,355,82)
    elif k=='thermal':
        s=path('M60 92H176M224 92H340')+part(176,92,'R')+text(200,127,'T₀ → T')
        for x in range(170,241,20 if a else 14):s+=path(f'M{x} 68q-8 -9 0 -17t0 -17')
    elif k=='phase':
        s=arrow(60,80,345,80)+arrow(189,135,189,19)+text(208,19,'X_L')+text(211,142,'X_C')+text(356,85,'R')
        if not a:s+=path('M182 80V73H189')
    elif k=='resonance':
        s=arrow(43,131,361,131)+arrow(43,131,43,18)+text(25,23,'I')+text(371,134,'f')
        x=172 if a else 240
        s+=path(f'M52 127C{x-50} 119 {x-30} 111 {x-12} 44 Q{x} 4 {x+12} 44 C{x+26} 100 {x+40} 109 350 123')+text(x,150,'f₀')
    elif shape in ('network','simple','series'):
        t='C' if c==25 else 'R'
        if v=='series' or shape=='series':
            y=68 if a else 84
            s=path(f'M40 {y}H100M148 {y}H252M300 {y}H360')+part(100,y,t)+part(252,y,t)+text(124,y-22,t+'₁')+text(276,y-22,t+'₂')
        else:
            x=240 if v=='mixed' else 200
            s=path(f'M{x-60} 78V35H{x-24}M{x+24} 35H{x+60}V121H{x+24}M{x-24} 121H{x-60}V78M{x+60} 78H365')
            s+=part(x-24,35,t)+part(x-24,121,t)+text(x,20,t+'₁')+text(x,105,t+'₂')
            s+=(path('M35 78H80M128 78H180')+part(80,78,t)+text(104,58,t+'₃')) if v=='mixed' else path('M35 78H140')
    elif shape in ('battery','resistor','rlc','capacitor','inductor'):
        ac=c==32
        items=('RLC' if a else 'CLR') if shape=='rlc' else {'battery':'RR','resistor':'R','capacitor':'C','inductor':'L'}[shape]
        s=path('M180 121H54V44M346 44V121H220')
        prev=54
        for i,t in enumerate(items):
            x=round(54+(i+.5)*292/len(items))-24
            s+=path(f'M{prev} 44H{x}')+part(x,44,t)+text(x+24,22,('r' if i==0 else 'R') if shape=='battery' else t)
            prev=x+48
        s+=path(f'M{prev} 44H346')
        if ac:s+=circle(200,121,20)+text(200,126,'∿')
        else:s+=path('M180 121H194M194 103V139M206 111V131M206 121H220')+text(178,112,'+')
        if not a and shape!='rlc':
            # Move the source above the load while keeping component labels upright.
            import re
            def flip(match):
                return '<g transform="translate(0 '+str(160-2*int(match[1]))+')">'+match[0]+'</g>'
            pieces=re.findall(r'<text [^>]+>[^<]*</text>|<[^>]+/>',s)
            s=''.join(re.sub(r'<text x="[^"]+" y="(\d+)"[^>]*>[^<]*</text>',flip,item) if item.startswith('<text') else '<g transform="translate(0 160) scale(1 -1)">'+item+'</g>' for item in pieces)
    elif shape=='node':
        x=180+offset
        s=arrow(48,65,x,65)+arrow(x,65,350,65)+arrow(x,65,x,132)+text(93,49,'I₁')+text(310,49,'I₂')+text(x+20,110,'?')
    elif shape in ('particle','magnetWire','loop','rail'):
        for x in range(60,360,40):
            for y in (28,57,110,139):s+=text(x,y,'×' if v.endswith('in') else '•')
        left,right=(110,290) if 'east' in v else (290,110)
        if shape=='loop':
            s+=path('M78 15H322V148H78Z')+text(200,86,'N')
            if k=='faraday':s+=path('M71 9H329V154H71Z')+text(37,83,'ΔΦ')
        else:
            if shape=='rail':
                s+=path('M330 39H65V56M65 104V122H330M200 39V122')
                s+=path('M65 56l-8 6 16 12 -16 12 16 12 -8 6') if k!='moving' else path('M65 56V104')
                if k=='drag':s+=arrow(200,46,290 if left<right else 110,46)+text(200,32,'F ext')
                if k=='dissipation':
                    for y in (62,80,98):s+=path(f'M44 {y}q-7 -6 -14 0t-14 0')
            if shape=='magnetWire':s+=path('M40 93H360')+text(200,105,'ℓ')
            if shape=='rail':
                left,right=(200,295) if left<right else (200,105)
                if k not in ('moving','dissipation'):s+=text(40,84,'R')
            s+=arrow(left,80,right,80)+text(175 if shape=='rail' else 200,73,'I' if shape=='magnetWire' else 'v')
            if shape=='particle':
                s+=circle(left,80,12)+text(left,85,labels[0])
                if k=='selector':
                    y1,y2=(44,122) if (left<right)==v.endswith('in') else (122,44)
                    s+=arrow(319,y1,319,y2)+text(336,84,'E')
    elif shape=='orbit':
        s=circle(200,80,48+offset/2)+path(f'M200 80h{48+offset/2}')+text(222,72,'r')+text(200,100,'B ⊥ v')
    elif shape=='coil':
        turns=8 if a else 12
        s=path(f'M{200-turns*10} 90'+'q10 -62 20 0'*turns)+arrow(120,110,280,110)+text(200,132,'B')
    elif shape in ('wire','wires'):
        for i,y in enumerate([50,110] if shape=='wires' else [75]):
            w=8 if v!='b' else 17
            s+=path(f'M52 {y-w}H348M52 {y+w}H348')
            if shape=='wires' or c==26:s+=arrow(135,y,265,y) if not i or v=='same' else arrow(265,y,135,y)
            else:s+=text(200,55,'+   +   +   +   +')
        if c==23:s+=path(f'M198 85v{36+offset}')+text(217,117,'r')
        if c==26:s+=text(200,120,'A · ℓ')+text(200,48,'I →')
    elif shape in ('plates','plane','field'):
        x=126-offset
        s=path(f'M{x} 23V132')
        if shape!='plane':s+=path(f'M{400-x} 23V132')
        for y in (42,79,116):
            s+=arrow(x+10,y,390-x,y)+text(x-15,y+5,'+')
            if shape=='plane':s+=arrow(x-10,y,25,y)
            else:s+=text(415-x,y+5,'−')
        s+=text(200,150,'E' if shape!='plates' else 'd')
    elif shape=='surface':
        angle=labels[0]
        s=arrow(200,80,338,80)+text(350,85,'E')+arrow(200,80,200+62*cos(radians(angle)),80-62*sin(radians(angle)))
        s+=f'<g transform="rotate({-angle} 200 80)">'+path('M200 22V138')+'</g>'+text(70,82,str(angle)+'°')
    elif shape=='wave':
        s=path('M40 80H360M40 16V144')+path(' '.join(('M' if i==0 else 'L')+f'{40+i} {80-50*sin(i*pi/(80 if a else 120))}' for i in range(321)))+text(371,85,'t')
    elif shape in ('point','pair','polygon'):
        pts={'triangle':[(200,24),(151,108),(249,108)],'square':[(150,30),(250,30),(150,130),(250,130)]}.get(v,[(110-offset,80),(290+offset,80)])
        if shape=='point':pts=pts[:1]
        for (x,y),q in zip(pts,labels):s+=circle(x,y,15)+text(x,y+5,q)
        if shape=='point':s+=path(f'M{132-offset} 80H185')+text(155,64,'r')
        if shape!='pair':s+=text(200,85,'P')
        else:s+=path('M135 80H265')+text(200,68,'r')
    else:
        s=circle(200,80,56+offset/3)
        if k=='magflux':
            for y in (53,80,107):s+=arrow(88,y,312,y)
            s+=text(324,85,'B')
        elif shape=='shell':
            for x,y,t in zip([174,222,322],[67,101,80],labels):s+=text(x,y,t)
        elif shape=='sphere':
            radius=56+offset/3
            end=200+radius/labels[-1]
            s+=arrow(200,80,end,80)+text((200+end)/2,70,'r')+text(200,122,'R')
        else:s+=text(200,85,'⊙ I')+arrow(210,80,300+offset,80)+text(275,70,'r')
    return f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{k} · {g}" viewBox="0 0 400 160" stroke="#b9a9ff" stroke-width="2">{s}</svg>'

