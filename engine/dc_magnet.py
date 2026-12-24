"""PHYS104 Alqasem 27–28. Ratios are magnitudes. Direction probes retain signs."""
from fractions import Fraction as F
from conceptual import arrow, label, line

def register(model):
    def add(key,pages,group,setup,target,x,p,y,t,law,why):
        model(key,pages,group,setup,target,x,p,y,t,law,why,'dc_'+key)
    add('27.source','8–11','battery','a battery with emf ε and total loop resistance S including internal resistance','current','ε',1,'S',-1,r'I=\varepsilon/(R+r)','نجمع المقاومة الداخلية والحمل قبل قسمة القوة الدافعة على المجموع.')
    add('27.loss','10–11','battery','a discharging cell carrying current I with internal resistance r','difference between emf and terminal voltage','I',1,'r',1,r'\varepsilon-V=Ir','الهبوط الداخلي يساوي الفرق بين القوة الدافعة وجهد الطرفين.')
    add('27.terminal','10–13','battery','a battery delivering measured current I to load R','terminal voltage','I',1,'R',1,r'V=IR=\varepsilon-Ir','جهد طرفي البطارية يساوي هبوط الجهد عبر الحمل.')
    add('27.total','12–14','power','a discharging battery of emf ε delivering current I','total power generated','ε',1,'I',1,r'P=I\varepsilon','القدرة الكلية تشمل القدرة المفيدة والفقد الداخلي.')
    add('27.internal','12–14','power','a cell of internal resistance r carrying current I','power dissipated inside the cell','I',2,'r',1,r'P_{int}=I^2r','نستخدم مقاومة البطارية الداخلية ونربّع التيار.')
    add('27.load','12–14, 30','power','a load R across measured terminal voltage V','load power','V',2,'R',-1,r'P_R=V^2/R','نستخدم جهد الحمل الفعلي في حساب القدرة المفيدة.')
    add('27.series','16–18','network','N identical resistors R in series','equivalent resistance','N',1,'R',1,r'R_{eq}=NR','يمر تيار واحد وتتجمع فروق الجهد.')
    add('27.parallel','19–21','network','N identical resistors R in parallel','equivalent resistance','N',-1,'R',1,r'R_{eq}=R/N','الجهد مشترك وتتجمع التيارات.')
    add('27.mixed','22–26','network','N parallel paths each with two resistors R in series','equivalent resistance','N',-1,'R',1,r'R_{eq}=2R/N','نجمع مقاومتي كل مسار ثم نوصل المسارات على التوازي.')
    add('27.branch','19–21, 27–30','network','a branch of resistance R across common voltage V','branch current','V',1,'R',-1,r'I_b=V/R_b','يتوزع التيار وفق مقاومة كل فرع ولا يلزم أن ينقسم بالتساوي.')
    add('27.node','33–34, 40–42','kirchhoff','a node with N equal incoming currents i and one outgoing wire','outgoing current','N',1,'i',1,r'I_{out}=Ni','مجموع التيارات الداخلة يساوي مجموع الخارجة.')
    add('27.loop','35–39','kirchhoff','a loop traversed along current I through a resistor R','magnitude of the voltage drop','I',1,'R',1,r'|\Delta V|=IR','المرور مع التيار يخفض الجهد وعكسه يرفعه.')
    add('27.opposed','35–39','kirchhoff','two opposing ideal sources with nonzero net emf D in a loop of resistance S','loop current magnitude','D',1,'S',-1,r'I=|\varepsilon_1-\varepsilon_2|/S','نطرح القوتين الدافعتين المتعاكستين ونحدد الاتجاه بالمصدر الأكبر.')

    add('28.force','11–17','force','a fixed charge moving perpendicular to B at speed v','magnetic force magnitude','v',1,'B',1,r'F=|q|vB','تتعامد القوة مع السرعة والمجال.')
    add('28.angle','11–17','force','a particle at fixed speed and charge with nonzero angle θ to B and positive sin θ','magnetic force magnitude','B',1,'sin θ',1,r'F=|q|vB\sin\theta','المركبة العمودية للسرعة وحدها تساهم في القوة.')
    add('28.radius','19–21, 23','orbit','a fixed particle moving normally to uniform B','orbit radius','v',1,'B',-1,r'r=mv/(|q|B)','القوة المغناطيسية هي القوة المركزية ولا تغيّر مقدار السرعة.')
    add('28.omega','21, 26','orbit','particles of equal charge magnitude moving in circles','angular speed','B',1,'m',-1,r'\omega=|q|B/m','تختصر السرعة عند قسمة السرعة الخطية على نصف القطر.')
    add('28.period','21','orbit','particles of equal charge magnitude in circular orbits','period','m',1,'B',-1,r'T=2\pi m/(|q|B)','الزمن الدوري يتناسب عكسيًا مع السرعة الزاوية.')
    add('28.helix','22–26','orbit','a fixed particle in helical motion with transverse speed u and fixed axial speed','helix radius','u',1,'B',-1,r'r=mv_\perp/(|q|B)','المركبة الموازية تبقى ثابتة، والمركبة العمودية تحدد نصف القطر.')
    add('28.lorentz','29','crossed','a particle with electric and magnetic forces in the same direction, effective field S = E + vB for perpendicular motion','net force magnitude','|q|',1,'S',1,r'F=|q|(E+vB)','نجمع القوتين كمتجهين، ونجمع المقدارين عند تطابق الاتجاهين فقط.')
    add('28.selector','29–30','crossed','a velocity selector with mutually perpendicular velocity and fields E and B','undeflected speed','E',1,'B',-1,r'v=E/B','يتساوى مقدارا القوتين وتتعاكسان فتختصر الشحنة.')
    add('28.spectrum','31–32','crossed','ions entering an analyzer field B at the same selected speed with measured radius r','mass-to-charge magnitude ratio','B',1,'r',1,r'm/|q|=Br/v','نستخدم مجال التحليل وسرعة الخروج من المنتقي.')
    add('28.analyzer','30–32','crossed','a fixed ion passing selector fields E and B then a fixed analyzer field B₀','analyzer radius','E',1,'B',-1,r'r=mE/(|q|BB_0)','نعوض عن سرعة الدخول بنسبة المجالين في المنتقي.')
    add('28.cyclotron','34–36','accelerator','a given particle in a nonrelativistic cyclotron with maximum radius r','maximum kinetic energy','B',2,'r',2,r'K_{max}=q^2B^2r^2/(2m)','نحسب السرعة عند الحافة ثم نربّعها في قانون الطاقة الحركية.')
    add('28.wire','38–41','wire','a straight wire carrying current I perpendicular to fixed B over length L','magnetic force magnitude','I',1,'L',1,r'F=ILB','يتبع متجه الطول التيار الاصطلاحي.')
    add('28.cross','38–42','wire','a straight wire carrying fixed current at a fixed nonzero angle with positive sine to B','magnetic force magnitude','B',1,'L',1,r'F=ILB\sin\theta','نرتّب الضرب الاتجاهي بحيث يأتي متجه طول السلك قبل المجال.')

def resistor(x,y,w):
    pts=[(x,y),(x+w*.15,y)]+[(x+w*(.2+i*.1),y+(-1)**i*8) for i in range(7)]+[(x+w*.85,y),(x+w,y)]
    return '<polyline points="'+' '.join(f'{u:g},{v}' for u,v in pts)+'" stroke="#c3b5ff" stroke-width="2" fill="none"/>'

def network(rows,cols):
    art=label(22,85,'A')+label(378,85,'B')+line(35,80,55,80)+line(345,80,365,80)
    if rows>1:
        art+=line(55,25,55,135)+line(345,25,345,135)
    for j in range(rows):
        y=80 if rows==1 else round(25+110*j/(rows-1))
        for i in range(cols):
            art+=resistor(55+290*i/cols,y,290/cols)
    return art

def cell(x,up=True):
    w,h=(20,10) if up else (10,20)
    return (line(x,36,x,74)+line(x-w,74,x+w,74)+line(x-h,87,x+h,87)+
            line(x,87,x,128)+label(x+28,69 if up else 102,'+'))

def numeric(ans,others,why):
    vals=list(dict.fromkeys(str(z) for z in [ans,*others]))
    if len(vals)<4: raise ArithmeticError('insufficient choices')
    return str(ans),[(v,why) for v in vals[1:4]]

def circuit(r,k,m):
    law,why=m['law'],m['why']
    a,b=r.sample(range(2,100),2)
    if k in ('series','parallel','mixed'):
        n=r.randint(2,4)
        rows=1 if k=='series' else n
        cols=n if k=='series' else 2 if k=='mixed' else 1
        art=network(rows,cols)
        text=f'Each zigzag is {a} Ω. What is the equivalent resistance in Ω between A and B?'
        z=F(a*cols,rows)
        why+=f' R = {cols} × {a} / {rows} = {z} Ω.'
        ans,wrong=numeric(z,[a*rows*cols,F(a,rows*cols),F(a*rows,cols),a,F(a,rows),2*a,3*a,4*a],why)
    elif k=='branch':
        art=network(2,1)+label(200,56,f'{a} Ω')+label(200,114,f'{b} Ω')
        text='A is at higher potential than B. Which branch carries more current?'
        ans='top' if a<b else 'bottom'
        wrong=[(o,why) for o in ['top','bottom','equal currents','neither conducts'] if o!=ans]
    elif k=='node':
        art=arrow(45,80,200,80)+arrow(200,80,355,80)+line(200,80,200,142)
        art+=label(97,60,f'{a} mA')+label(301,60,f'{b} mA')+label(235,134,'?')
        text='Which way does current flow along the lower wire, and how many mA?'
        direction='down' if a>b else 'up'
        ans=f'{direction} {abs(a-b)}'
        law=r'I_{down}=I_{left}-I_{right}'
        why+=f' I↓ = {a} − {b} = {a-b} mA.'
        wrong=[(o,why) for d in ['up','down'] for v in [a+b,abs(a-b)] if (o:=f'{d} {v}')!=ans]
    elif k=='loop':
        right=r.choice([True,False])
        art=resistor(70,80,260)+label(45,85,'A')+label(355,85,'B')+label(200,128,f'{a} Ω')
        art+=arrow(125 if right else 275,44,275 if right else 125,44)+label(200,28,f'{b} mA')
        text='Find V(B) − V(A) in mV. Arrow shows conventional current.'
        law=r'V_B-V_A=\pm IR'
        ans,wrong=numeric(-a*b if right else a*b,[a*b,-a*b,F(b,a),-F(b,a)],why)
    elif k=='opposed':
        up=r.choice([True,False])
        art=cell(72,up)+cell(328,up)+resistor(72,36,256)+line(72,128,328,128)
        art+=label(29,87,f'{a} V')+label(370,87,f'{b} V')
        text='Two opposing ideal sources drive this loop. In which direction is the current?'
        ans='clockwise' if (a>b)==up else 'counterclockwise'
        wrong=[(o,why) for o in ['clockwise','counterclockwise','zero','depends on resistance'] if o!=ans]
    else:
        up=r.choice([True,False])
        R=r.randint(3,20)
        internal=r.randint(1,5)
        emf=r.randint(3,24)
        art=cell(75,up)+resistor(75,36,244)+line(319,36,319,128)+resistor(75,128,244)
        art+=label(32,87,f'{emf} V')+label(200,19,f'r = {internal} Ω')+label(200,155,f'R = {R} Ω')
        I=F(emf,R+internal)
        values={'source':(I,'loop current in A'),'terminal':(I*R,'terminal voltage in V'),
                'loss':(I*internal,'internal voltage drop in V'),'total':(I*emf,'total source power in W'),
                'internal':(I*I*internal,'internal power loss in W'),'load':(I*I*R,'load power in W')}
        z,target=values[k]
        text=f'Lowercase r is inside the cell. Find the {target}.'
        law=r'I=\varepsilon/(R+r),\quad '+law
        why+=f' I = {emf}/({R}+{internal}) = {I} A.'
        if k=='source':
            choices=[F(emf,R),F(emf,internal),F(emf,R+2*internal),F(emf,2*R+internal)]
        elif k in ('loss','terminal'):
            choices=[emf,I*R,I*internal,emf+I*internal,emf+I*R]
        else:
            choices=[I*emf,I*I*R,I*I*internal,F(emf**2,R),F(emf**2,internal),I*I*(R+2*internal)]
        ans,wrong=numeric(z,choices,why)
    return text,art,ans,wrong,why,law

DIR=('right','up','left','down')
def vec(d):
    return ((1,0),(0,-1),(-1,0),(0,1))[d%4]

def field(inside,n):
    symbol='×' if inside else '•'
    return ''.join(label(34+i*332/(n-1),y,symbol,'#ae9df6')
                   for i in range(n) for y in (22,55,88,121,151)
                   if abs(34+i*332/(n-1)-200)>88)

def magnet(r,k,m):
    d=r.randrange(4)
    inside=r.choice([True,False])
    wire=k in ('wire','cross')
    negative=False if wire else r.choice([True,False])
    turn=1 if inside else -1
    force=(d+turn+2*negative)%4
    dx,dy=vec(d)
    B=r.randint(5,950)
    sign='−' if negative else '+'
    art=field(inside,r.randint(6,11))
    art+=arrow(200-50*dx,80-50*dy,200+50*dx,80+50*dy)
    art+=label(200+24*dy,85-24*dx,'I' if wire else 'v⊥' if k=='helix' else 'v','#f2ff00')
    text=f'B = {B} mT. × means into the page and • means out. '
    why='للمجال الداخل ندوّر اتجاه السهم ربع دورة عكس عقارب الساعة، وللخارج مع عقارب الساعة.'
    opts=DIR
    ans=DIR[force]
    law=r'\vec F_B=q\,\vec v\times\vec B'
    if wire:
        art+=line(200-66*dx+9*dy,80-66*dy-9*dx,200+66*dx+9*dy,80+66*dy-9*dx)
        text+=f'The arrow is conventional current ({r.randint(1,90)} A). Which way is the wire pushed?'
        law=r'\vec F=I\vec L\times\vec B'
    else:
        text+=f'The particle has charge {sign}q (q > 0). '
        if negative: why+=' نعكس النتيجة لأن الشحنة سالبة.'
        if k in ('selector','analyzer'):
            text+='In the velocity selector, which way must E point for straight passage?'
            ans=DIR[(d-turn)%4]
            law=r'\vec E=-\vec v\times\vec B'
            why='نعكس اتجاه حاصل ضرب السرعة في المجال المغناطيسي. إشارة الشحنة تُختصر لأن القوتين تنعكسان معًا.'
        elif k=='lorentz':
            e=r.choice([(d+turn)%4,(d-turn)%4,d])
            ex,ey=vec(e)
            x,y=200-34*dy,80+34*dx
            art+=arrow(x-22*ex,y-22*ey,x+22*ex,y+22*ey).replace('#b9a9ff','#f2ff00')
            art+=label(x+33*ex,4+y+33*ey,'E')
            text+=f'E points {DIR[e]} and E = vB. How large is the net force in units of qvB?'
            diff=(e+2*negative-force)%4
            ans=('2','√2','0','√2')[diff]
            opts=['0','1','√2','2']
            law=r'\vec F=q(\vec E+\vec v\times\vec B)'
            why='القوتان متساويتان مقدارًا. المحصلة ضعف إحداهما عند التطابق، وصفر عند التعارض، وجذر اثنين من إحداهما عند التعامد.'
        elif k in ('omega','period','cyclotron'):
            text+='Viewed on the page, which way does the path turn in this magnetic field alone?'
            opts=['clockwise','counterclockwise','straight','reverses instantly']
            ans=opts[int((force-d)%4==1)]
            why+=' القوة تتجه لمركز الانحناء.'
        elif k in ('radius','spectrum'):
            text+='Which way from the particle is the center of curvature?'
            why+=' القوة المغناطيسية تتجه إلى مركز المدار.'
        elif k=='helix':
            axial=r.choice(['into page','out of page'])
            text+=f'The arrow shows transverse velocity. Initial axial motion is {axial}. What is the axial direction after one half-turn in B alone?'
            opts=['into page','out of page','zero axial speed','depends on charge magnitude']
            ans=axial
            law=r'F_\parallel=0,\quad v_\parallel=\mathrm{constant}'
            why='القوة متعامدة مع المجال، لذلك لا تغير مركبة السرعة الموازية له.'
        elif k=='angle':
            theta=r.choice([0,30,45,60,90,120,135,150,180])
            text+=f'Redirect v to make {theta}° with B without changing speed. Find the new force magnitude divided by the original.'
            opts=['0','1/2','√2/2','√3/2','1']
            ans=opts[[0,30,45,60,90].index(min(theta,180-theta))]
            opts=[ans]+r.sample([o for o in opts if o!=ans],3)
            law=m['law']
            why=f'السرعة الأصلية عمودية على المجال، لذلك النسبة تساوي sin({theta}°) = {ans}.'
        else:
            text+='Which way is the magnetic force?'
    return text,art,ans,[(o,why) for o in opts if o!=ans],why,law

def experiment(r,cid,m):
    chapter,key=cid.split('.')
    return (circuit if chapter=='27' else magnet)(r,key,m)
