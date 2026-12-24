"""Chapter-specific coverage and signed experiments from slides23/24."""
from conceptual import arrow, line, label

def register(model):
    def add(key,pages,group,setup,target,x,a,y,b,law,why,kind):
        model(key,pages,group,setup,target,x,a,y,b,law,why,'geo_'+kind)
    add('23.plane','5–7','flux','a flat surface normal to uniform E','absolute flux','E',1,'A',1,r'|\Phi|=EA','عند التعامد يمر كامل المجال عبر المساحة.','projection')
    add('23.angle','5–7, 43–45','flux','a fixed area with acute angle θ between E and the normal','flux','E',1,'cos θ',1,r'\Phi=EA\cos\theta','الزاوية مع العمود وليست مع السطح.','projection')
    add('23.patch','8–10','flux','a small curved-surface element of area dA with local normal field component En','local flux magnitude','|En|',1,'dA',1,r'|d\Phi|=|E_n|dA','نجمع مساهمات المركبة العمودية بإشاراتها.','projection')
    add('23.cube','11–12','flux','a cube of side L with E perpendicular to one face','flux magnitude on that face','E',1,'L',2,r'|\Phi_f|=EL^2','يتساوى فيض الوجهين المتقابلين مقدارًا ويتعاكس إشارة.','cube')
    add('23.enclosed','14–21, 48–51','gauss','a closed surface enclosing N identical positive charges q','net flux','N',1,'q',1,r'\Phi=Nq/\varepsilon_0','المجموع الجبري للشحنات الداخلية وحده يحدد الفيض الكلي.','inside')
    add('23.surface','14–15','gauss','a spherical Gaussian surface of radius r centered on a point charge with uniform radial field magnitude E on the surface','absolute enclosed charge','E',1,'r',2,r'|Q|=4\pi\varepsilon_0 r^2 E','نضرب شدة المجال في مساحة الكرة ثم في سماحية الفراغ.','radial')
    add('23.outside','27–28','sphere','a uniformly charged insulating sphere observed at r outside it in every trial','field magnitude','|Q|',1,'r',-2,r'E=k|Q|/r^2','خارج الكرة نستخدم الشحنة كلها.','radial')
    add('23.volume','29–31','sphere','a Gaussian sphere of radius r wholly within uniform volume charge density ρ','absolute enclosed charge','|ρ|',1,'r',3,r'|Q_{in}|=4\pi|\rho|r^3/3','الشحنة المحصورة تتناسب مع حجم الكرة الداخلية.','radial')
    add('23.inner','29–32','sphere','a location r inside a uniformly charged solid insulating sphere of density ρ','field strength','|ρ|',1,'r',1,r'E=|\rho|r/(3\varepsilon_0)','يختصر مربع نصف القطر من الحجم فيبقى المجال خطيًا.','radial')
    add('23.wire','33–35','line','an infinite uniform line of charge at perpendicular distance r','field strength','|λ|',1,'r',-1,r'E=|\lambda|/(2\pi\varepsilon_0r)','مساحة الجانب الأسطواني تتناسب مع نصف القطر.','wire')
    add('23.cylinder','33–35','line','a coaxial Gaussian cylinder of length L enclosing a uniform infinite line charge λ','absolute net flux','|λ|',1,'L',1,r'|\Phi|=|\lambda|L/\varepsilon_0','الغطاءان لا يساهمان لأن المجال يوازيهما.','cap')
    add('23.sheet','36–38','sheet','a pillbox through an infinite uniform sheet with cap area A and charge density σ','absolute flux through one cap','|σ|',1,'A',1,r'|\Phi_f|=|\sigma|A/(2\varepsilon_0)','يشترك الغطاءان بالتساوي في الفيض الكلي.','sheet')
    add('23.density','54–55','sheet','a uniformly charged surface with total area A','surface charge density magnitude','|Q|',1,'A',-1,r'|\sigma|=|Q|/A','نقسم الشحنة على كامل المساحة المشحونة.','sheet')

    add('24.energy','5–8','work','a charge q crossing potential difference ΔV','potential energy change magnitude','|q|',1,'|ΔV|',1,r'|\Delta U|=|q\Delta V|','تتحدد إشارة تغير الطاقة بإشارتي الشحنة وفرق الجهد.','energy')
    add('24.voltage','7–8','work','a known potential energy change ΔU for a probe q','potential difference magnitude','|ΔU|',1,'|q|',-1,r'|\Delta V|=|\Delta U|/|q|','الجهد طاقة لكل وحدة شحنة.','potential')
    add('24.external','9','work','an external agent moving q slowly with no kinetic energy change','absolute external work','|q|',1,'|ΔV|',1,r'|W_{ext}|=|q\Delta V|','الشغل الخارجي يساوي تغير طاقة الوضع عند ثبات الطاقة الحركية.','external')
    add('24.ev','10','work','N electrons each accelerated through the same voltage magnitude V','total energy gain in eV','N',1,'V',1,r'K_{\rm total}/\mathrm{eV}=N(V/\mathrm{V})','عبور إلكترون واحد فرق جهد فولت في اتجاه التسارع يكسبه إلكترون فولت.','electron')
    add('24.uniform','12–13','uniform','a displacement d along uniform field E','potential drop magnitude','E',1,'d',1,r'|\Delta V|=Ed','ينخفض الجهد في اتجاه المجال.','potential')
    add('24.level','14–17','uniform','parallel equipotential planes separated by normal distance d with potential difference ΔV in uniform E','field strength','|ΔV|',1,'d',-1,r'E=|\Delta V|/d','المجال عمودي على سطوح تساوي الجهد.','level')
    add('24.speed','18–19','uniform','a proton released from rest moving distance d along uniform E','squared speed','E',1,'d',1,r'v^2=2eEd/m_p','نقص طاقة الوضع يساوي الزيادة في الطاقة الحركية.','proton')
    add('24.point','21','sources','an isolated point source Q at distance r with zero potential at ∞','potential magnitude','|Q|',1,'r',-1,r'|V|=k|Q|/r','الجهد كمية قياسية تتناقص مع المسافة لا مربعها.','point')
    add('24.sum','22, 25–26','sources','two identical positive charges Q each at distance r from P','potential at P','Q',1,'r',-1,r'V_P=2kQ/r','نجمع الجهود جبريًا دون تحليلها إلى مركبات.','sum')
    add('24.pair','23','sources','a pair of point charges at fixed separation','interaction energy magnitude','|q₁|',1,'|q₂|',1,r'|U|=k|q_1q_2|/r','إشارة طاقة الزوج هي إشارة حاصل ضرب الشحنتين.','pair')
    add('24.triangle','24','sources','three identical charges q at the vertices of an equilateral triangle of side r','system energy','|q|',2,'r',-1,r'U=3kq^2/r','توجد ثلاثة أزواج مستقلة ويُحسب كل زوج مرة واحدة.','triangle')
    add('24.insert','27–28','sources','a charge q brought from ∞ to P at potential V due to fixed sources','potential energy change magnitude','|q|',1,'|V|',1,r'|\Delta U|=|qV_P|','جهد النقطة يُحسب من المصادر قبل إدخال الشحنة.','insert')
    add('24.metal','30–37','conductors','an isolated conducting sphere in electrostatic equilibrium with radius R','field strength just outside','|Q|',1,'R',-2,r'E=|\sigma|/\varepsilon_0=k|Q|/R^2','المجال داخل المعدن صفر وخارجه مباشرة عمودي على السطح.','metal')

def experiment(r,cid,m):
    kind=m['vector'][4:]
    a,b=r.sample(range(1,101),2)
    sign=r.choice([-1,1])
    other=r.choice([-1,1])
    art=''
    opts=['positive','negative','zero','cannot be determined']
    def signed(v): return opts[0 if v>0 else 1 if v<0 else 2]
    law=m['law']
    why=m['why']
    if kind in ('cube','projection'):
        from math import radians,cos,sin
        angle=r.choice([r.randint(0,89),90,r.randint(91,180)])
        t=radians(angle)
        art=line(200,17,200,148)+arrow(200,80,302,80)+label(318,85,'n')
        art+=arrow(200,80,200+64*cos(t),80-64*sin(t))+label(62,95,f'{angle}°')
        text=f'E = {a} N/C makes {angle}° with the indicated normal of a {b} cm² element. Sign of its flux?'
        ans=signed(90-angle)
        law=r'\Phi=EA\cos\theta'
        why='جيب التمام موجب قبل ٩٠° وصفر عندها وسالب بعدها.'
        if kind=='cube':
            text=f'A closed cube of side {b} cm is in this uniform {a} N/C field at {angle}° to one face normal. Sign of total flux?'
            art+=line(95,17,200,17)+line(95,148,200,148)+line(95,17,95,148)
            ans='zero'
            law=r'\oint\vec E\cdot d\vec A=0'
    elif kind=='inside':
        out=r.randint(1,99)*other
        art='<ellipse cx="150" cy="80" rx="117" ry="67" stroke="#ae9aff" fill="none"/>'
        art+=label(95,65,f'{sign*a:+} nC')+label(196,97,f'{other*b:+} nC')+label(327,55,f'{out:+} nC')
        text='The oval represents a closed surface. What is the sign of net outward flux?'
        ans=signed(sign*a+other*b)
        law=r'\Phi=(q_1+q_2)/\varepsilon_0'
        why+=f' المحصلة الداخلية {sign*a+other*b} nC.'
    elif kind in ('wire','sheet','radial','cap','metal'):
        side=r.choice([-1,1])
        px=190+side*110
        shape='sphere'
        art='<circle cx="190" cy="80" r="65" stroke="#ac9bf1" fill="none"/>'
        if kind in ('wire','sheet','cap'):
            art=line(190,12,190,145)
            shape='infinite uniform sheet' if kind=='sheet' else 'infinite uniform vertical line charge'
        if cid in ('23.inner','23.volume'): px=190+side*44
        art+=label(190,84,'+' if sign>0 else '−')+label(px,84,'P','#f2ff00')
        opts=['left','right','zero field','tangent to surface']
        ans=opts[int(sign*side>0)]
        text=f'For the {"positive" if sign>0 else "negative"} {shape}, what is the direction of E at P, {a} cm from the center or axis?'
        why='بالتماثل يتجه المجال بعيدًا عن التوزيع الموجب ونحو السالب.'
        if shape=='sphere':
            text=text.replace('sphere','uniformly charged solid insulating sphere').replace(' or axis','')
        if kind=='sheet': text=text.replace('center or axis','sheet')
        if kind=='metal':
            inner=r.choice([True,False])
            text=f'A conducting sphere carries {sign*a:+} nC in equilibrium. Direction of E '+('inside the metal?' if inner else 'just outside at P?')
            if inner:
                ans='zero field'
                art=art.replace(f'x="{px}"',f'x="{190+side*38}"')
            why=m['why']+' يتجه للخارج للشحنة الموجبة وللداخل للسالبة.'
        if kind=='cap':
            art+=line(80,30,300,30)+line(80,130,300,130)
            text=f'A coaxial Gaussian cylinder surrounds an infinite vertical line with λ = {sign*a} nC/m. Sign of flux through the top cap?'
            opts=['positive','negative','zero','depends on radius']
            ans='zero'
            why=m['why']
            law=r'\vec E\cdot\hat n=0'
    elif kind in ('point','sum','pair','triangle','insert'):
        art=label(85,95,f'{sign*a:+} nC')+label(315,95,f'{other*b:+} nC')+line(85,108,315,108)
        text='Sign of the electrostatic energy of the pair relative to infinite separation?'
        ans=signed(sign*other)
        if kind in ('sum','point'):
            art+=label(200,75,'P')
            text='P is midway between the charges. Sign of the total potential at P relative to ∞?'
            ans=signed(sign*a+other*b)
            law=r'V=k(q_1+q_2)/r'
            why='نجمع الشحنتين بإشارتيهما لتساوي المسافتين.'
            if kind=='point':
                art=label(85,95,f'{sign*a:+} nC')+label(315,95,'P')
                text=f'P is {b} cm from this point charge. Sign of its potential relative to ∞?'
                ans=signed(sign)
                law=r'V=kQ/r'
                why='إشارة الجهد تساوي إشارة المصدر.'
        if kind=='insert':
            text=f'A {sign*a:+} nC charge moves from ∞ to P where V = {other*b:+} V. Sign of ΔU?'
            art=label(70,80,'∞')+arrow(100,75,260,75)+label(311,80,f'{other*b:+} V')
            law=r'\Delta U=qV'
        if kind=='triangle':
            art=line(130,134,270,134)+line(130,134,200,13)+line(200,13,270,134)
            art+=label(94,139,f'{sign*a:+}')+label(306,139,f'{sign*a:+}')+label(246,24,f'{other*b:+}')
            text='Equilateral triangle, charges in nC. Sign of total electrostatic energy relative to infinite separation?'
            ans=signed(a*a+2*sign*other*a*b)
            law=r'U=k(q_1q_2+q_2q_3+q_3q_1)/r'
            why+=f' مجموع الجداءات بوحدة nC² يساوي {a*a+2*sign*other*a*b}.'
    else:
        art=arrow(200-100*other,48,200+100*other,48)+label(200,31,'E')
        art+=label(100,124,'A')+label(300,124,'B')
        text=f'Uniform E = {a} N/C. A to B is {b} cm to the right. '
        if kind in ('electron','proton'):
            opts=['left','right','no acceleration','perpendicular to E']
            ans=opts[int(other*(1 if kind=='proton' else -1)>0)]
            text+='Which way does a free '+kind+' accelerate?'
            law=r'\vec a=q\vec E/m'
            why='البروتون مع المجال والإلكترون عكسه.'
        elif kind=='level':
            art+=line(100,18,100,139)+line(300,18,300,139)
            text+='Each vertical line is an equipotential. Sign of V(B) − V(A)?'
            ans=signed(-other)
            law=r'\Delta V=-\vec E\cdot\Delta\vec r'
            why='ينخفض الجهد على امتداد المجال.'
        elif kind=='potential':
            text+='Sign of V(B) − V(A)?'
            ans=signed(-other)
            law=r'\Delta V=-\vec E\cdot\Delta\vec r'
            why='ينخفض الجهد على امتداد المجال.'
        else:
            text+=f'A {sign*r.randint(1,90):+} nC charge moves slowly from A to B. Sign of '+('external work?' if kind=='external' else 'ΔU?')
            ans=signed(-other*sign)
            law=r'W_{ext}=\Delta U=-q\vec E\cdot\Delta\vec r'
            why+=' ينخفض الجهد مع المجال ثم نضرب في الشحنة بإشارتها.'
    return text,art,ans,[(o,why) for o in opts if o!=ans],why,law
