"""Alqasem 32. Ideal sinusoidal AC and series RLC only."""
from math import pi,sin,cos,sqrt
from fractions import Fraction as F
from conceptual import line, arrow, label
from dc_magnet import resistor

def register(model):
    def add(key,pages,group,setup,target,x,p,y,t,law,why):
        model('32.'+key,pages,group,setup,target,x,p,y,t,law,why,'ac_'+key)
    add('source','10–13','source','a sinusoidal source observed for time t at frequency f','accumulated phase in radians without wrapping','f',1,'t',1,r'\theta=\omega t=2\pi ft','كل دورة تقابل زاوية مقدارها 2π راديان.')
    add('resistor','16–19, 25','resistor','a sinusoidal source with peak voltage V across a pure resistance R','peak current','V',1,'R',-1,r'I_{max}=V_{max}/R','التيار والجهد في المقاومة متفقان في الطور.')
    add('rms','20–25','resistor','a sinusoidal peak voltage V across a resistor R','RMS current','V',1,'R',-1,r'I_{rms}=V_{max}/(\sqrt{2}R)','القيمة الفعالة ليست المتوسط الجبري. نقسم قيمة القمة على جذر اثنين.')
    add('heat','21–24','resistor','a resistor R carrying a sinusoidal peak current I','average power','I',2,'R',1,r'P_{avg}=I_{max}^2 R/2','متوسط مربع الجيب خلال دورة كاملة يساوي النصف.')
    add('inductor','27–32','reactance','a pure inductor L at frequency f','inductive reactance','f',1,'L',1,r'X_L=2\pi f L','تزداد المفاعلة الحثية مع التردد ويتأخر التيار عن الجهد بربع دورة.')
    add('capacitor','34–39','reactance','a pure capacitor C at frequency f','capacitive reactance','f',-1,'C',-1,r'X_C=1/(2\pi f C)','تتناقص المفاعلة السعوية مع التردد ويسبق التيار الجهد بربع دورة.')
    add('impedance','41–46, 50–51','series','a series RLC circuit with measured impedance magnitude Z and peak source voltage V','peak current','V',1,'Z',-1,r'I_{max}=V_{max}/Z,\quad Z=\sqrt{R^2+(X_L-X_C)^2}','نطرح المفاعلتين قبل الجمع التربيعي مع المقاومة.')
    add('phase','43–49','series','a series RLC circuit with nonzero absolute reactance difference D and resistance R','absolute tangent of phase angle','D',1,'R',-1,r'|\tan\phi|=|X_L-X_C|/R','تحدد إشارة فرق المفاعلتين من يسبق الآخر، والمقدار يحدد ميل متجه الجهد.')
    add('power','55–57','power','a series RLC circuit with fixed positive power factor and RMS readings V and I','average power','V',1,'I',1,r'P_{avg}=V_{rms}I_{rms}\cos\phi','نضرب القيم الفعالة في معامل القدرة، وهو يساوي المقاومة مقسومة على الممانعة.')
    add('resonance','59–60','resonance','a series RLC circuit with inductance L and capacitance C','squared resonant angular frequency','L',-1,'C',-1,r'\omega_0^2=1/(LC)','عند الرنين تتساوى المفاعلتان. المطلوب هنا مربع التردد الزاوي.')
    add('peak','59–60','resonance','a series RLC circuit driven at resonance by RMS voltage V','maximum average power','V',2,'R',-1,r'P_{max}=V_{rms}^2/R','تساوي المفاعلتين يجعل الممانعة مساوية للمقاومة ومعامل القدرة واحدًا.')
    add('width','61–63','resonance','a series RLC circuit with resistance R and inductance L','angular bandwidth','R',1,'L',-1,r'\Delta\omega=R/L','عرض النطاق هو الفرق بين الترددين الزاويين عند نصف القدرة العظمى.')
    add('quality','61–63','resonance','a series circuit with resonant angular frequency W and angular bandwidth D','quality factor','W',1,'D',-1,r'Q=\omega_0/\Delta\omega','عند ثبات تردد الرنين يزداد معامل الجودة كلما ضاق النطاق.')

def trace(points,color):
    return '<polyline fill="none" stroke="'+color+'" stroke-width="2" points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)+'"/>'

def circuit(order,values,side):
    x=34 if side else 366
    art=line(34,129,366,129)+line(400-x,129,400-x,52)
    art+=line(x,52,x,71)+line(x,109,x,129)
    art+=f'<circle cx="{x}" cy="90" r="19" fill="none" stroke="#baaafa" stroke-width="2"/>'
    art+=trace([(x-13+i,90-6*sin(2*pi*i/26)) for i in range(27)],'#f2ff00')
    w=332/len(order)
    for j,k in enumerate(order):
        u=34+w*(j+.5)
        art+=label(u,23,values[k])
        art+=line(u-w/2,52,u-34,52)+line(u+34,52,u+w/2,52)
        if k=='R': art+=resistor(u-34,52,68)
        if k=='L':
            art+=f'<path d="M{u-34} 52'+ ' a8.5 12 0 0 1 17 0'*4 +'" stroke="#b9a9ff" stroke-width="2" fill="none"/>'
        if k=='C':
            art+=line(u-34,52,u-6,52)+line(u+6,52,u+34,52)
            for v in (u-6,u+6): art+=line(v,35,v,69)
    return art

def resonance(w,q):
    # P/Pmax = 1/[1+Q²(x-1/x)²], x = omega/omega0.
    lo=(sqrt(4*q*q+1)-1)/(2*q)
    hi=lo+1/q
    x=lambda v:46+210*v
    art=arrow(46,128,377,128)+arrow(46,128,46,10)+label(86,14,'P/Pmax')+label(377,150,'ω')
    art+=line(46,76,358,76,'#73748d')+label(25,80,'½')+label(25,28,'1')
    pts=[(46,128)]
    for j in range(1,301):
        v=j/200
        pts.append((x(v),128-104/(1+q*q*(v-1/v)**2)))
    art+=trace(pts,'#f2ff00')
    for v,name,h in [(lo,'A',76),(1,'B',24),(hi,'C',76)]:
        art+=line(x(v),h,x(v),128)+label(x(v),146,name)
    return art+label(154,43,f'ω₀ = {w}')

def experiment(r,cid,m):
    k=cid[3:]
    law,why=m['law'],m['why']
    R=r.randint(4,90)
    V=r.randint(3,120)
    def result(text,art,correct,values):
        opts=list(dict.fromkeys(str(v) for v in [correct,*values]))
        if len(opts)<4: raise ArithmeticError('duplicate alternative')
        return text,art,opts[0],[(v,why) for v in opts[1:4]],why,law
    if k=='source':
        f=r.randint(20,200)
        sign=r.choice([1,-1])
        j=r.randrange(4)
        art=arrow(26,80,384,80)+label(380,99,'t')+label(50,17,'V')
        art+=trace([(32+i*2,80-sign*48*sin(pi*i/80)) for i in range(161)],'#b9a9ff')
        art+=line(32+80*j,25,32+80*j,135,'#f2ff00')
        text=f'A {f} Hz source has peak {V} V. At the yellow marker, what is the voltage doing?'
        opts=['zero and rising','positive maximum','zero and falling','negative minimum']
        law=r'v=\pm V_{max}\sin(2\pi ft)'
        why='نقرأ موضع الإشارة عند الخط الأصفر ونميّز بين العبور الصاعد والهابط.'
        return result(text,art,opts[(j+2*(sign<0))%4],opts)
    if k in ('resistor','inductor','capacitor'):
        kind={'resistor':'R','inductor':'L','capacitor':'C'}[k]
        vref=r.choice([True,False])
        d=r.randrange(4)
        art=circuit(kind,{kind:f'{kind} = {R} '+{'R':'Ω','L':'mH','C':'μF'}[kind]},r.choice([0,1]))
        dx,dy=[(1,0),(0,-1),(-1,0),(0,1)][d]
        art+=arrow(200,94,200+48*dx,94+26*dy).replace('#b9a9ff','#f2ff00')
        art+=label(131,99,'V' if vref else 'I','#f2ff00')
        text=f'At {V+20} Hz the yellow arrow represents {"voltage" if vref else "current"}. For counterclockwise phasors, which way does the {"current" if vref else "voltage"} phasor point?'
        opts=['right','up','left','down']
        shift={'R':0,'L':-1,'C':1}[kind]*(1 if vref else -1)
        law=r'\phi_V-\phi_I='+{'R':'0','L':r'\pi/2','C':r'-\pi/2'}[kind]
        return result(text,art,opts[(d+shift)%4],opts)
    if k in ('rms','heat'):
        art=circuit('R',{'R':f'{R} Ω'},r.choice([0,1]))
        if k=='rms':
            text=f'The peak source voltage is {V}√2 V. Find RMS current in amperes.'
            return result(text,art,F(V,R),[f'{F(V,R)}√2',F(V,2*R),0])
        text=f'Peak current is {V} mA. Find average heating power in μW.'
        z=V**2*R
        return result(text,art,F(z,2),[z,F(z,4),0])
    if k in ('impedance','phase','power'):
        # Exact Pythagorean triangles keep Z and the power factor unambiguous.
        a,b,c=r.choice([(3,4,5),(4,3,5),(5,12,13),(12,5,13),(8,15,17)])
        s=r.randint(1,12)
        R,Z=a*s,c*s
        gap=b*s*r.choice([-1,1] if k!='phase' else [-1,0,1])
        if not gap: Z=R
        base=r.randint(5,99)
        xl,xc=base+max(gap,0),base+max(-gap,0)
        order=r.sample('RLC',3)
        art=circuit(order,{'R':f'R {R} Ω','L':f'XL {xl} Ω','C':f'XC {xc} Ω'},r.choice([0,1]))
        if k=='phase':
            text='How does the current compare with the source voltage in this series circuit?'
            opts=['leads','lags','in phase','opposite phase']
            why+=f' XL − XC = {gap} Ω.'
            law=r'\tan\phi=(X_L-X_C)/R'
            return result(text,art,opts[0 if gap<0 else 1 if gap>0 else 2],opts)
        if k=='impedance':
            why+=f' Z² = {R}² + ({xl} − {xc})².'
            return result('Find the series impedance magnitude in Ω.',art,Z,[R+xl+xc,R+abs(gap),abs(gap),R])
        text=f'The RMS supply is {V} V. Find the power factor.'
        law=r'\cos\phi=R/\sqrt{R^2+(X_L-X_C)^2}'
        return result(text,art,F(R,Z),[F(abs(gap),Z),F(R,R+abs(gap)),1,0])
    q=r.randint(2,7)
    width=r.randint(30,450)
    w=q*width
    art=resonance(w,q)
    context=f'Angular frequencies are in rad/s. A and C are the half-power points, separated by {width} rad/s. '
    if k=='quality':
        why+=f' Q = {w}/{width}.'
        return result(context+'Find Q.',art,q,[F(1,q),2*q,F(q,2)])
    if k=='width':
        inductance=r.randint(10,90)
        law=r'R=L\Delta\omega'
        why+=f' R = {inductance} × {width} / 1000 Ω.'
        z=F(inductance*width,1000)
        return result(context+f'L = {inductance} mH. Find R in Ω.',art,z,[z*1000,z*q,z/2])
    if k=='peak':
        z=F(V*V,R)
        why+=f' P(B) = {V}²/{R} W.'
        return result(context+f'R = {R} Ω and the RMS supply is {V} V. Find the power at B in watts.',art,z,[z/2,2*z,0])
    text=context+'At which marked point does the source voltage phasor '+r.choice(['lead','lag'])+' the current?'
    law=r'X_L=\omega L,\quad X_C=1/(\omega C)'
    why='قبل القمة تغلب السعة فيتأخر الجهد. بعدها يغلب الحث فيسبق الجهد. عند القمة يتفقان في الطور.'
    return result(text,art,'C' if ' lead ' in text else 'A',['A','B','C','A and C'])
