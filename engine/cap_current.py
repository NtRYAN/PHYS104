"""Capacitance and transport. Magnitude ratios assume positive references."""
from conceptual import line, arrow, label
from fractions import Fraction as F

def register(model):
    def add(id,pages,group,setup,target,x,p,y,t,law,why):
        model(id,pages,group,setup,target,x,p,y,t,law,why,'lab_'+id)
    add('25.charge','7–8','definition','a capacitor C connected to voltage V','plate charge magnitude','C',1,'V',1,r'Q=CV','تتساوى شحنتا اللوحين مقدارًا وتتعاكسان إشارة.')
    add('25.volts','7–8, 36','definition','an isolated capacitor with charge Q and capacitance C','voltage magnitude','Q',1,'C',-1,r'V=Q/C','عند ثبات الشحنة ينخفض الجهد بزيادة السعة.')
    add('25.plates','10–12','geometry','vacuum plates of overlap area A and gap d, neglecting edges','capacitance','A',1,'d',-1,r'C=\varepsilon_0 A/d','تزيد السعة بزيادة التداخل وتقل باتساع الفجوة.')
    add('25.field','10–12','geometry','parallel plates held at voltage V with gap d','field strength','V',1,'d',-1,r'E=V/d','المجال بين اللوحين يتجه من الجهد الأعلى إلى الأدنى.')
    add('25.parallel','15–16','network','N identical capacitors C in parallel','equivalent capacitance','N',1,'C',1,r'C_{eq}=NC','تتساوى الجهود وتتجمع الشحنات.')
    add('25.series','17–18','network','N identical initially uncharged capacitors C in series','equivalent capacitance','N',-1,'C',1,r'C_{eq}=C/N','تتساوى مقادير الشحنات وتتجمع فروق الجهد.')
    add('25.mixed','15–20, 44','network','N parallel branches each containing two identical capacitors C in series','equivalent capacitance','N',1,'C',1,r'C_{eq}=NC/2','نختزل كل فرع إلى نصف السعة ثم نجمع الفروع.')
    add('25.sharing','25–29','network','two isolated capacitors connected in parallel with nonzero net charge magnitude Q on one common node and total capacitance S','final voltage magnitude','Q',1,'S',-1,r'|V_f|=|Q_{net}|/(C_1+C_2)','نجمع الشحنات بإشاراتها على العقدة المشتركة قبل القسمة على مجموع السعتين.')
    add('25.stored','22–23','energy','a capacitor C charged to voltage V','stored energy','C',1,'V',2,r'U=CV^2/2','الطاقة تتناسب مع مربع الجهد.')
    add('25.isolated','22–23, 31','energy','a disconnected capacitor carrying Q with capacitance C','stored energy','Q',2,'C',-1,r'U=Q^2/(2C)','بعد الفصل تبقى الشحنة ثابتة عند تغيير السعة وحدها.')
    add('25.density','24, 55','energy','uniform vacuum field E occupying volume Ω','total energy','E',2,'Ω',1,r'U=\varepsilon_0 E^2\Omega/2','نضرب كثافة الطاقة في حجم المنطقة.')
    add('25.dielectric','31–32, 53','material','plates of fixed area fully filled with dielectric κ and separated by d','capacitance','κ',1,'d',-1,r'C=\kappa\varepsilon_0 A/d','العازل يزيد السعة سواء اتصلت البطارية أم فُصلت. افترض أن كل قيم κ لا تقل عن واحد.')
    add('25.breakdown','32, 53','material','a dielectric with limiting field B between plates separated by d','maximum voltage magnitude','B',1,'d',1,r'V_{max}=E_{max}d','حد الجهد يساوي مجال الانهيار مضروبًا في المسافة.')
    add('26.flow','7–8','current','charge magnitude Q crossing a section in time t','average current magnitude','Q',1,'t',-1,r'I_{avg}=Q/t','نقسم الشحنة العابرة على الزمن.')
    add('26.carriers','9–11','current','a wire of fixed cross section with carrier concentration n_c and drift speed u','current magnitude','n_c',1,'u',1,r'I=n_c|q|Au','يزداد التيار مع عدد الحوامل في وحدة الحجم وسرعة انجرافها.')
    add('26.drift','9–11, 36–37','current','a wire of fixed carrier concentration carrying current I through area A','drift speed','I',1,'A',-1,r'v_d=I/(n|q|A)','عند ثبات التيار تتطلب المساحة الأصغر سرعة انجراف أكبر.')
    add('26.density','14, 39','current','uniform current I in a cross section A','current density magnitude','I',1,'A',-1,r'J=I/A','كثافة التيار هي التيار لكل وحدة مساحة.')
    add('26.local','14–15','ohm','an ohmic material of conductivity σ in field E','current density magnitude','σ',1,'E',1,r'J=\sigma E','كثافة التيار في اتجاه المجال وتزداد مع الموصلية.')
    add('26.ohm','15–16, 20','ohm','a resistor R across voltage V','current magnitude','V',1,'R',-1,r'I=V/R','يمر التيار الاصطلاحي داخل المقاومة من الجهد الأعلى إلى الأدنى.')
    add('26.wire','16, 19','geometry','a cylindrical wire of fixed resistivity with length L and radius r','resistance','L',1,'r',-2,r'R=\rho L/(\pi r^2)','يدخل نصف القطر تربيعيًا في مساحة المقطع.')
    add('26.coax','21–22','geometry','radial conduction across a coaxial layer with fixed outer to inner radius ratio b/a, resistivity ρ and length L','radial resistance','ρ',1,'L',-1,r'R=\rho\ln(b/a)/(2\pi L)','زيادة الطول توسّع المساحة المتاحة للتيار الشعاعي.')
    add('26.temp','24–25, 46','thermal','a metal of positive temperature coefficient α heated by ΔT within its linear range','fractional resistance increase','α',1,'ΔT',1,r'\Delta R/R_0=\alpha\Delta T','نحسب الزيادة النسبية في المقاومة لا المقاومة الكلية.')
    add('26.power','27–28','power','a device drawing I across voltage V','power absorbed','I',1,'V',1,r'P=IV','القدرة معدل انتقال الطاقة.')
    add('26.joule','28–29','power','a resistor R carrying current I','heating power','I',2,'R',1,r'P=I^2R','عند تثبيت التيار تزداد القدرة بزيادة المقاومة.')
    add('26.voltage','28–29, 54','power','a resistor R held at voltage V','heating power','V',2,'R',-1,r'P=V^2/R','عند تثبيت الجهد تقل القدرة بزيادة المقاومة.')
    add('26.heater','30–32','power','an ideal heater of power P heating mass m of water through a fixed temperature rise','heating time','m',1,'P',-1,r't=mc\Delta T/P','نقسم الحرارة اللازمة على القدرة بافتراض عدم فقد طاقة.')

def network(series,branches):
    art=line(55,22,55,138)+line(345,22,345,138)
    for j in range(branches):
        y=80 if branches==1 else 26+j*108/(branches-1)
        x=55
        for k in range(series):
            u=55+290*(k+.5)/series
            art+=line(x,y,u-5,y)+line(u-5,y-12,u-5,y+12)+line(u+5,y-12,u+5,y+12)
            x=u+5
        art+=line(x,y,345,y)
    return art+label(27,85,'A')+label(372,85,'B')

def experiment(r,cid,m):
    k=cid.split('.')[1]
    why,law=m['why'],m['law']
    a,b=r.sample(range(1,91),2)
    pos=r.choice([True,False])
    options=['left','right','zero','perpendicular to the page']
    ans=options[int(pos)]
    hi,lo=max(a,b),min(a,b)
    left,right=(hi,lo) if pos else (lo,hi)
    if k in ('parallel','series','mixed'):
        n=r.randint(2,4)
        s=1 if k=='parallel' else n if k=='series' else 2
        p=1 if k=='series' else n
        c=r.randint(1,80)
        art=network(s,p)
        text=f'Each capacitor is {c} μF. Find the equivalent in μF between A and B before connecting a {a} V supply.'
        value=F(c*p,s)
        options=list(dict.fromkeys(str(z) for z in [value,F(c*s,p),c*s*p,F(c,s*p),c,F(c,s),c*p,2*c,3*c,4*c]))[:4]
        ans=str(value)
        why+=f' C = {p} × {c} / {s} = {value} μF.'
    elif k=='sharing':
        text=f'Initially isolated capacitors {a} and {b} μF have equal voltage magnitudes. Connect the indicated plates together and the remaining plates together. Final sign of the indicated node relative to the other?'
        art=label(99,38,f'{a} μF')+label(300,38,f'{b} μF')
        for x,plus in [(99,pos),(300,not pos)]:
            art+=line(x-36,76,x+36,76)+line(x-36,94,x+36,94)+label(x,65,'+' if plus else '−')+label(x,119,'−' if plus else '+')
        art+=line(99,76,99,46)+line(99,46,300,46)+line(300,46,300,76)
        options=['positive','negative','zero','depends on the common initial voltage magnitude']
        ans=options[int((a>b)!=pos)]
        why+=' السعة الأكبر تحمل شحنة أكبر عند تساوي الجهد.'
    elif k in ('flow','ohm','local') and r.randrange(2):
        # Use calibrated axes and two marked points, with no implicit origin offset.
        x,y,unit={'flow':('t (s)','Q (mC)','mA'),
                  'ohm':('I (mA)','V (V)','kΩ'),
                  'local':('E (V/m)','J (A/m²)','S/m')}[k]
        a,b=r.sample(range(2,31),2)
        u,v=r.randint(215,306),r.randint(32,80)
        art=arrow(65,126,357,126)+arrow(65,126,65,10)+label(126,16,y)+label(356,149,x)
        art+=line(65,126,u,v,'#f2ff00')+line(u,v,u,126)+line(65,v,u,v)
        art+=label(u,146,a)+label(40,v+5,b)+label(50,143,0)
        target={'flow':'average current','ohm':'resistance','local':'conductivity'}[k]
        text=f'Use the highlighted straight segment from the origin. Find the {target} in {unit}.'
        ans=str(F(b,a))
        options=list(dict.fromkeys(map(str,[F(b,a),F(a,b),F(a*b,2),a*b,b,a])))[:4]
        why=f'الميل يساوي التغير الرأسي على الأفقي، أي {b}/{a} {unit}.'
        law={'flow':r'I=\Delta Q/\Delta t','ohm':r'R=\Delta V/\Delta I','local':r'\sigma=\Delta J/\Delta E'}[k]
        mistakes={str(F(a,b)):'عكست البسط والمقام في الميل.',str(F(a*b,2)):'حسبت مساحة المثلث بدل الميل.',str(a*b):'ضربت الإحداثيين بدل قسمتهما.'}
        return text,art,ans,[(o,mistakes.get(o,'استخدم الإحداثيين معًا لحساب الميل.')) for o in options if o!=ans],why,law
    elif cid.startswith('25'):
        gap=r.randint(26,76)
        art=label(200-gap,23,f'{left} V')+label(200+gap,23,f'{right} V')
        for x in (200-gap,200+gap): art+=line(x,38,x,140)
        text='In the gap, which way does the electric field point?'
        law=r'\vec E:\ V_{high}\to V_{low}'
        why='المجال يتجه من اللوح ذي الجهد الأعلى إلى اللوح ذي الجهد الأدنى.'
        if k in ('dielectric','isolated','stored','volts','charge'):
            fixed=k in ('stored','charge') or (k=='dielectric' and pos)
            target={'isolated':'energy','stored':'energy','volts':'voltage','charge':'charge magnitude','dielectric':'charge magnitude' if fixed else 'voltage'}[k]
            kap=r.randint(2,9)
            art+=f'<rect x="{201-gap}" y="38" width="{2*gap-2}" height="102" fill="#9d8df1" opacity=".28"/>'+label(200,94,f'κ={kap}')
            text=f'Labels show initial potentials. With the capacitor '+('still connected to the same supply' if fixed else 'disconnected from the supply')+f', fill the gap with κ = {kap}. Which way does {target} change?'
            options=[f'× {kap}',f'× 1/{kap}','unchanged',f'× {kap**2}']
            ans=options[int(not fixed)]
            law=r'C^\prime=\kappa C,\quad Q=CV,\quad U=CV^2/2'
            why='يثبت الجهد مع المصدر فتزداد الشحنة والطاقة بنسبة κ. عند الفصل تثبت الشحنة فينخفض الجهد والطاقة إلى 1/κ.'
        if k=='density':
            text='Between the plates, in which direction does the potential decrease most rapidly?'
        if k=='plates':
            text='Which plate carries the positive charge?'
            why='اللوح ذو الجهد الأعلى موجب بالنسبة إلى الآخر.'
            ans=options[int(not pos)]
            law=r'Q=C(V_{left}-V_{right})'
        if k=='breakdown':
            d=r.randint(1,12)
            limit=r.randint(1,30)
            text=f'The gap is {d} μm. Dielectric strength is {limit} MV/m. Compare the field magnitude to the breakdown threshold.'
            options=['above','below','exactly at','cannot determine']
            ans=options[0 if hi-lo>limit*d else 1 if hi-lo<limit*d else 2]
            law=r'E=|\Delta V|/d'
            why=f'المجال يساوي {hi-lo}/{d} MV/m. قارنه مع {limit} MV/m.'
    else:
        radius=r.randint(13,36)
        art=label(48,40,f'{left} V')+label(350,40,f'{right} V')
        for y in [85-radius,85+radius]: art+=line(55,y,345,y)
        for x in (55,345): art+=f'<ellipse cx="{x}" cy="85" rx="10" ry="{radius}" stroke="#aea3ef" fill="none"/>'
        electron=k in ('carriers','drift')
        text='Along this passive metal wire, which way is '+('electron drift?' if electron else 'conventional current?')
        ans=options[int(pos!=electron)]
        law=r'\vec J=\sigma\vec E=nq\vec v_d'
        why='التيار الاصطلاحي مع المجال نحو الجهد الأدنى، والإلكترونات تنجرف بعكسه.'
        if k=='coax':
            art=''.join(f'<circle cx="200" cy="80" r="{z}" stroke="#aea3ef" fill="none"/>' for z in [radius,66])
            art+=label(200,85,f'{left} V')+label(305,85,f'{right} V')+line(266,80,281,80)
            text='Which way does conventional leakage current cross the resistive layer?'
            options=['radially inward','radially outward','clockwise','along the cable axis']
            ans=options[int(pos)]
        if k in ('temp','joule','voltage','power','heater'):
            if k=='temp': a,b=r.sample(range(950,1051),2)
            voltage=k in ('voltage','power') or (k=='heater' and pos)
            art=label(94,48,f'R₁ = {a} Ω')+label(302,48,f'R₂ = {b} Ω')+arrow(158,87,240,87)
            for x in (48,256):
                art+=f'<rect x="{x}" y="74" width="91" height="26" stroke="#aea3ef" fill="none"/>'
            options=['increases','decreases','unchanged','cannot determine']
            if k=='temp':
                text='A metal resistor with positive α changes from R₁ to R₂ in the linear regime. Its temperature …'
                ans=options[int(b<a)]
            else:
                target='time to deliver the same heat' if k=='heater' else 'power'
                text='Replace R₁ with R₂ at constant '+('voltage' if voltage else 'current')+f'. The {target} …'
                ans=options[int((b<a)^voltage^(k=='heater'))]
                law=r'P=I^2R=V^2/R,\quad t=H/P'
                why='تزداد القدرة مع المقاومة عند ثبات التيار وتقل عند ثبات الجهد. زمن توفير نفس الطاقة عكسي مع القدرة.'
    return text,art,ans,[(o,why) for o in options if o!=ans],why,law
