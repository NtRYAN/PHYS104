"""Sources and self-inductance, Alqasem 29 and 31."""
from conceptual import arrow, line, label
from fractions import Fraction as F
from math import radians, cos, sin

def register(model):
    def add(key,pages,group,setup,target,x,p,y,t,law,why):
        model(key,pages,group,setup,target,x,p,y,t,law,why,'coil_'+key)
    add('29.element','9–10','Biot-Savart','a fixed current element length perpendicular to the displacement to P','field contribution magnitude','I',1,'r',-2,r'dB=\mu_0 I\,ds/(4\pi r^2)','عنصر التيار الصغير يعطي اعتمادًا عكسيًا على مربع المسافة.')
    add('29.angle','9–10','Biot-Savart','an element of fixed length at fixed distance, with positive sine of the angle θ between current and displacement','field contribution magnitude','I',1,'sin θ',1,r'dB=\mu_0 I\,ds\sin\theta/(4\pi r^2)','الزاوية بين اتجاه التيار ومتجه الإزاحة إلى نقطة الرصد.')
    add('29.pair','12–13','wires','two long parallel wires at fixed separation','force magnitude per unit length','I₁',1,'I₂',1,r'F/\ell=\mu_0 I_1 I_2/(2\pi d)','التياران المتوافقان يتجاذبان والمتعاكسان يتنافران.')
    add('29.length','12–13','wires','a segment of length ℓ in a long wire parallel to a second wire at separation d, both currents fixed','force magnitude on the segment','ℓ',1,'d',-1,r'F=\mu_0 I_1I_2\ell/(2\pi d)','القوة تزيد مع طول الجزء المدروس وتقل بزيادة المسافة.')
    add('29.ampere','15–16','Ampere','a closed path enclosing N equal codirectional currents I','absolute circulation of B','N',1,'I',1,r'|\oint\vec B\cdot d\vec s|=\mu_0NI','نحسب التيار المحصور جبريًا وفق اتجاه المرور على المسار.')
    add('29.outer','17–18','Ampere','a point at r outside a uniform long cylindrical conductor in every trial','field magnitude','I',1,'r',-1,r'B=\mu_0I/(2\pi r)','المسار الخارجي يحصر كامل التيار.')
    add('29.enclosed','19–20','Ampere','a circular path of radius r inside a wire of fixed radius R carrying uniformly distributed current I','enclosed current magnitude','I',1,'r',2,r'I_{in}=I r^2/R^2','نسبة التيار المحصور تساوي نسبة مساحتي المقطعين.')
    add('29.inner','19–20','Ampere','a point r inside a wire of fixed radius R with uniform current distribution','field magnitude','I',1,'r',1,r'B=\mu_0 I r/(2\pi R^2)','التيار المحصور يتناسب مع مربع نصف القطر، ومحيط المسار يتناسب مع نصف القطر.')
    add('29.solenoid','22–25','solenoid','a long solenoid with turn density D and current I','interior field strength','D',1,'I',1,r'B=\mu_0 nI,\quad n=N/\ell','كثافة اللفات هي عددها لكل وحدة طول.')
    add('29.turns','24–25','solenoid','a long solenoid carrying fixed current','interior field strength','N',1,'ℓ',-1,r'B=\mu_0 NI/\ell','زيادة الطول عند ثبات عدد اللفات تقلل كثافتها.')
    add('29.flux','27–28','flux','a uniform field perpendicular to a flat area A','absolute magnetic flux','B',1,'A',1,r'|\Phi_B|=BA','المجال العمودي على السطح يوازي متجه المساحة.')
    add('29.loop','29–31','flux','a rectangular loop beside a long wire with fixed near edge distance c and width a, side b parallel to the wire','absolute flux','I',1,'b',1,r'|\Phi_B|=\frac{\mu_0 Ib}{2\pi}\ln(1+a/c)','المجال يتغير عبر العرض، لذا نكامل من الحافة القريبة إلى البعيدة.')
    add('29.closed','32–33','flux','a closed surface with uniform inward normal field magnitude B on area A and only outward flux elsewhere','total outward contribution magnitude','B',1,'A',1,r'\oint\vec B\cdot d\vec A=0,\quad \Phi_{out}=BA','الفيض الكلي صفر، لذا يعادل الفيض الخارج مقدار الداخل.')
    add('31.emf','10–11, 15','induction','a coil of constant inductance L with current slope magnitude s','self-induced emf magnitude','L',1,'s',1,r'|\varepsilon_L|=L|di/dt|','الإشارة تعارض تغير التيار لا اتجاه التيار نفسه.')
    add('31.ramp','11–13','induction','a fixed inductor with a linear current change of magnitude D during time t','emf magnitude','D',1,'t',-1,r'|\varepsilon_L|=L|\Delta i|/\Delta t','ميل منحنى التيار هو التغير مقسومًا على الزمن.')
    add('31.measure','12–13','induction','measurements of emf magnitude V and nonzero current slope magnitude s across different linear inductors','inferred inductance','V',1,'s',-1,r'L=|\varepsilon_L|/|di/dt|','نقسم مقدار القوة الدافعة على مقدار الميل، ووحدة الناتج هنري.')
    add('31.link','12','induction','different coils carrying fixed nonzero current i, with N turns and per-turn flux magnitude Φ','inductance','N',1,'Φ',1,r'L=N|\Phi|/|i|','نجمع فيض اللفات قبل القسمة على التيار.')
    add('31.perturn','12–14','induction','coils with equal inductance L carrying current i','flux magnitude per turn','i',1,'N',-1,r'|\Phi|=L|i|/N','الفيض لكل لفة هو الفيض المرتبط الكلي مقسومًا على عدد اللفات.')
    add('31.turns','14–16','geometry','a long air solenoid of fixed cross section','inductance','N',2,'ℓ',-1,r'L=\mu_0N^2A/\ell','عدد اللفات يدخل مرة في المجال ومرة في الفيض المرتبط.')
    add('31.area','14–16','geometry','long air solenoids with equal total turns','inductance','A',1,'ℓ',-1,r'L=\mu_0N^2A/\ell','مع ثبات عدد اللفات تزيد السعة الحثية باتساع المقطع وتقل بزيادة الطول.')
    add('31.density','16','geometry','a long air solenoid with turn density D and volume V','inductance','D',2,'V',1,r'L=\mu_0 n^2V,\quad n=N/\ell','نستخدم مربع كثافة اللفات عند كتابة القانون بدلالة الحجم.')
    add('31.stretch','16','geometry','a long air solenoid with fixed turns per unit length','inductance','A',1,'ℓ',1,r'L=\mu_0 n^2 A\ell','ثبات كثافة اللفات يعني إضافة لفات عند زيادة الطول.')
    add('31.energy','18','energy','an inductor L carrying current magnitude i','stored energy','L',1,'i',2,r'U_B=Li^2/2','الطاقة تعتمد على مربع التيار فلا تتغير بعكسه مع ثبات المقدار.')
    add('31.volume','19','energy','a uniform magnetic field in an air solenoid of volume V','total magnetic energy','B',2,'V',1,r'U_B=B^2V/(2\mu_0)','الطاقة الكلية تساوي كثافة الطاقة مضروبة في الحجم.')
    add('31.unit','19','energy','a solenoid storing magnetic energy U uniformly in volume V','magnetic energy density','U',1,'V',-1,r'u_B=U_B/V=B^2/(2\mu_0)','كثافة الطاقة مقدار الطاقة لكل وحدة حجم.')
    add('31.combine','16, 18–19','energy','long air solenoids with turn density D carrying current i','magnetic energy density','D',2,'i',2,r'u_B=\mu_0 n^2i^2/2','نعوض عن المجال داخل الملف ثم نربّع حاصل ضرب كثافة اللفات في التيار.')

def ring(x,y,r):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#b7a8ff" stroke-width="2"/>'

def winding(n):
    return ''.join(f'<ellipse cx="{80+240*j/(n-1)}" cy="80" rx="16" ry="43" fill="none" stroke="#af9bf9" stroke-width="1.6"/>' for j in range(n))

def experiment(r,cid,m):
    chapter,k=cid.split('.')
    a,b=r.sample(range(2,100),2)
    up=r.choice([True,False])
    law,why=m['law'],m['why']
    dirs=['right','up','left','down']
    options=dirs
    if k in ('element','angle'):
        d=r.randrange(4)
        t=r.choice([30,45,60,90,120,135,150]) if k=='angle' else 90
        angle=d*90+(t if up else -t)
        dx,dy=[(1,0),(0,-1),(-1,0),(0,1)][d]
        y=80-55*sin(radians(angle))
        x=200+55*cos(radians(angle))
        art=arrow(200,80,200+49*dx,80+49*dy)+label(200+67*dx,84+67*dy,'I')
        art+=line(200,80,x,y,'#f2ff00')+label(x,4+y,'P','#f2ff00')
        text=f'I = {a} A. The yellow displacement to P makes {t}° with the current element. Which way is dB at P?'
        options=['out of page','into page','along I','toward P']
        ans=options[int(not up)]
        law=r'd\vec B\propto I\,d\vec s\times\hat r'
        why='الدوران الأقصر من سهم التيار إلى الإزاحة عكس عقارب الساعة يعطي مجالًا للخارج، ومعها للداخل.'
    elif k in ('pair','length'):
        other=r.choice([True,False])
        side=r.choice([0,1])
        art=''
        for j,(x,v,i) in enumerate([(125,up,a),(275,other,b)]):
            art+=arrow(x,135 if v else 25,x,25 if v else 135)+label(x+38,83,f'{i} A')
            art+=label(x,154,'A' if j==0 else 'B')
        text=f'Which way does the magnetic force on wire {"AB"[side]} point?'
        ans=dirs[0 if (up==other)==(side==0) else 2]
        why='التياران في الاتجاه نفسه يجذبان السلكين نحو بعضهما، والمتعاكسان يدفعان كل سلك بعيدًا عن الآخر.'
    elif k=='ampere':
        ccw=r.choice([True,False])
        art=ring(195,80,65)+arrow(170 if ccw else 220,145,220 if ccw else 170,145)
        for x,i,pos in [(162,a,up),(228,b,not up),(344,r.randint(1,80),True)]:
            art+=label(x,75,'•' if pos else '×')+label(x,101,f'{i} A')
        text='Find the signed circulation divided by μ₀ in amperes. Follow the arrow. • exits and × enters the page.'
        z=(a-b)*(1 if up==ccw else -1)
        options=list(map(str,[z,-z,a+b,-a-b]))
        ans=str(z)
        law=r'\oint\vec B\cdot d\vec s/\mu_0=\sum I_{in}'
        why='عكس عقارب الساعة يجعل الخارج موجبًا، والعكس صحيح. نستبعد التيار خارج الحلقة.'
    elif k in ('inner','enclosed','outer'):
        d=r.randrange(4)
        dx,dy=[(1,0),(0,-1),(-1,0),(0,1)][d]
        radius=r.randint(22,40) if k=='outer' else r.randint(48,69)
        dist=61 if k=='outer' else 32
        art=ring(200,80,radius)+label(200,85,'•' if up else '×')+label(200+dist*dx,85+dist*dy,'P','#f2ff00')
        text=f'A uniform current of {a} A flows {"out of" if up else "into"} the page. Which way is B at P?'
        ans=dirs[(d+(1 if up else -1))%4]
        why='نوجّه الإبهام مع التيار. المجال مماس للدائرة، عكس عقارب الساعة للتيار الخارج ومعها للداخل.'
    elif k in ('solenoid','turns') and chapter=='29':
        art=winding(r.randint(5,14))
        for x in range(80,321,60):
            art+=label(x,24,'•' if up else '×')+label(x,151,'×' if up else '•')
        text=f'Current is {a} A. Top and bottom symbols show winding current (• out, × in). Which way is B inside?'
        ans=dirs[0 if up else 2]
        why='نلف أصابع اليد اليمنى مع التيار في اللفات، فيشير الإبهام إلى المجال المحوري.'
    elif k=='loop':
        side=r.choice([1,-1])
        x=200+side*r.randint(32,78)
        w=r.randint(50,105)
        art=arrow(200,144 if up else 16,200,16 if up else 144)
        art+=f'<rect x="{min(x,x+side*w)}" y="34" width="{w}" height="92" fill="none" stroke="#ae9aff" stroke-width="2"/>'
        text=f'A long wire carries {a} A as shown. The rectangular loop normal points out of the page. Sign of flux from the wire?'
        options=['positive','negative','zero','depends on loop height']
        ans=options[int(up==(side==1))]
        why='مع تيار صاعد يتجه المجال للداخل يمين السلك وللخارج يساره. نعكس الاتجاه عند عكس التيار.'
    elif k=='flux':
        t=r.choice([0,30,45,60,90,120,135,150,180])
        art=line(110,82,290,82)+arrow(200,82,200,24)+label(225,24,'n')
        art+=arrow(200,82,200+55*sin(radians(t)),82-55*cos(radians(t))).replace('#b9a9ff','#f2ff00')
        text=f'The yellow field ({a} mT) makes {t}° with the indicated normal. Sign of flux?'
        options=['positive','negative','zero','depends on area']
        ans=options[0 if t<90 else 1 if t>90 else 2]
        law=r'\Phi_B=BA\cos\theta'
        why='نقيس الزاوية من العمود ونستخدم إشارة جيب التمام.'
    elif k=='closed':
        art=ring(200,80,r.randint(43,68))+arrow(65,80,178,80)+arrow(222,80,335,80)
        art+=label(84,59,f'{a} mWb')+label(308,59,'?')
        text='The arrows represent all incoming and outgoing magnetic flux through a closed surface. Find the signed outward contribution in mWb.'
        ans=str(a)
        options=[ans,str(-a),'0',str(2*a)]
    else:
        return inductor(r,k,m,a,b,up)
    return text,art,ans,[(o,why) for o in options if o!=ans],why,law

def inductor(r,k,m,a,b,up):
    law,why=m['law'],m['why']
    if k in ('emf','ramp','measure','energy'):
        duration=r.randint(2,25)
        L=r.randint(2,50)
        if k=='energy' and up: b=-a
        if k in ('emf','ramp') and r.randrange(5)==0: b=a
        if k=='measure' and b<a: a,b=b,a
        base=80 if b<0 else 130
        scale=(45 if b<0 else 95)/max(a,b)
        y1,y2=base-a*scale,base-b*scale
        art=arrow(61,139,61,13)+arrow(61,base,368,base)+label(96,15,'i (A)')+label(369,base+18,'t (ms)')
        art+=line(61,y1,300,y2,'#f2ff00')+line(300,y2,300,base)+label(35,y1+4,a)+label(323,y2+3,b)+label(300,base+18,duration)+label(47,base+15,'0')
        slope=F(b-a,duration)
        if k=='energy':
            text=f'L = {L} mH. Compare energy at the end of the ramp to the start.'
            opts=['higher','lower','equal','negative final energy']
            ans=opts[0 if abs(b)>a else 1 if abs(b)<a else 2]
            why+=f' U₂/U₁ = ({b}/{a})².'
        elif k=='measure':
            text=f'Induced emf is {-L*slope} V. What is L in mH?'
            ans=str(L)
            opts=[ans,str(-L),str(L*1000),str(F(L,1000))]
            why+=f' Δi/Δt = {slope} A/ms.'
        else:
            text=f'L = {L} mH. Find the signed self-induced emf in V during this linear segment, using the plotted positive current reference.'
            z=-L*slope
            ans=str(z)
            opts=list(dict.fromkeys(map(str,[z,-z,z*1000,z/1000,F(L*a,duration),-F(L*a,duration),L*a])))[:4]
            law=r'\varepsilon_L=-L\Delta i/\Delta t'
            why+=f' ε = −{L} × ({b} − {a}) / {duration} = {ans} V.'
    elif k in ('link','perturn'):
        n=r.randint(3,14)
        art=winding(n)+arrow(44 if up else 356,80,356 if up else 44,80)+label(200,22,f'N = {n}    |Φ| = {a} μWb per turn')
        text=f'At {b} A the arrow shows the initial magnetic field. After reversing current at unchanged magnitude, which way does B point in this air coil?'
        opts=['left','right','zero','unchanged magnitude but perpendicular to axis']
        ans=opts[int(not up)]
        why+=' في الملف الخطي عكس التيار يعكس المجال والفيض دون تغيير المحاثة.'
    elif k in ('turns','area','stretch','density'):
        n=r.randint(4,8)
        factor=r.choice([2,3])
        fixed=k in ('stretch','density')
        new=n*factor if fixed else n
        art=''
        for j,(count,width) in enumerate([(n,90),(new,90*factor)]):
            y=38+80*j
            art+=label(38,y+4,'AB'[j])
            for i in range(count):
                art+=f'<ellipse cx="{83+width*(i+.5)/count}" cy="{y}" rx="6" ry="23" stroke="#bfaefe" fill="none"/>'
            art+=label(366,y+4,f'{count} t')
        text=f'Two ideal long coils have equal cross section {a} mm². B is {factor} times as long as A. Each ellipse is one turn. Which coil has larger inductance?'
        opts=['A','B','equal','depends on current']
        ans=opts[int(fixed)]
        law=r'\frac{L_B}{L_A}=\left(\frac{N_B}{N_A}\right)^2\frac{\ell_A}{\ell_B}'
        why+=f' L_B/L_A = ({new}/{n})² / {factor} = {F(new**2,n**2*factor)}.'
    else:
        art=''
        for j,(B,direction) in enumerate([(a,up),(b,not up)]):
            x=102+196*j
            art+=label(x,25,f'{"AB"[j]}   {B} mT')
            for y in (54,83,112):
                u,v=(x-60,x+60) if direction else (x+60,x-60)
                art+=arrow(u,y,v,y)
        text='Compare the magnetic energy densities of two equal air volumes. Which is greater?'
        opts=['A','B','equal','opposite signs']
        ans=opts[int(b>a)]
        law=r'u_B=B^2/(2\mu_0)'
        why=f'نقارن مربعي المقدارين {a} و{b}. انعكاس المجال لا يغير إشارة الطاقة.'
    return text,art,ans,[(o,why) for o in opts if o!=ans],why,law
