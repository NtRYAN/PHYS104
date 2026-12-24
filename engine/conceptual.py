"""Slide-bounded symbolic reasoning. Use exact fractions to avoid ranking ties."""
from fractions import Fraction as F
from itertools import permutations,product
from math import sin,cos,pi
from html import escape
ANGLES=('scaling','ranking','direction','trap','graph','boundary')
# chapter, slide pages, physical setup, output, first variable and exponent,
# second variable and exponent, full relation. Positive magnitudes unless noted.
TABLE=r"""
22|8–13|two isolated point charges|force|q|1|r|-2|F=k|qQ|/r²
22|28–33|a point charge|electric field|Q|1|r|-2|E=k|Q|/r²
22|45–53|a particle in a uniform electric field|acceleration|E|1|m|-1|a=|q|E/m
23|4–12|a uniform field normal to a flat surface|electric flux|E|1|A|1|Φ=EA
23|33–35|an infinite line of charge|electric field|λ|1|r|-1|E=λ/(2πε₀r)
23|27–32|a uniformly charged insulating sphere, observation point inside, fixed radius|electric field|Q|1|r|1|E=kQr/R³
24|20–28|a positive point charge with zero potential at infinity|potential|Q|1|r|-1|V=kQ/r
24|11–19|motion along a uniform electric field|potential drop|E|1|d|1|ΔV=−Ed
24|20–28|two positive point charges|interaction energy|q|1|r|-1|U=kqQ/r
25|9–12|an ideal parallel-plate air capacitor|capacitance|A|1|d|-1|C=ε₀A/d
25|21–29|a capacitor at a specified voltage|stored energy|C|1|V|2|U=CV²/2
25|21–29|an isolated charged capacitor|stored energy|Q|2|C|-1|U=Q²/(2C)
25|5–8|a capacitor|plate charge|C|1|V|1|Q=CV
26|12–22|a uniform wire of fixed resistivity|resistance|ℓ|1|A|-1|R=ρℓ/A
26|26–33|a resistor supplied by a voltage source|power|V|2|R|-1|P=V²/R
26|26–33|a resistor supplied with a given current|power|I|2|R|1|P=I²R
26|6–11|steady current|transferred charge|I|1|t|1|Q=It
27|15–30|a single parallel branch at voltage V|branch current|V|1|R|-1|I=V/R
27|6–14|a source with total loop resistance R including internal resistance|current|ε|1|R|-1|I=ε/R
27|15–30|one resistor in a series circuit carrying current I|voltage drop|I|1|R|1|V=IR
28|7–17|a particle moving perpendicular to a magnetic field|magnetic force|v|1|B|1|F=|q|vB
28|18–27|a fixed ion in a circular orbit|orbit radius|v|1|B|-1|r=mv/(|q|B)
28|28–32|a crossed-field velocity selector|selected speed|E|1|B|-1|v=E/B
28|37–43|a straight wire perpendicular to a magnetic field|magnetic force|I|1|B|1|F=BIℓ
29|14–20|a long thin straight wire, point outside|magnetic field|I|1|r|-1|B=μ₀I/(2πr)
29|11–13|two parallel long wires with second current fixed|force per length|I|1|d|-1|F/ℓ=μ₀II₂/(2πd)
29|21–25|a long solenoid with n turns per metre|magnetic field|n|1|I|1|B=μ₀nI
30|8–18|a coil with a uniform change in flux per turn|induced emf|ΔΦ|1|Δt|-1|ε=−NΔΦ/Δt
30|19–23|a sliding rod, velocity, rod and field mutually perpendicular|motional emf|B|1|v|1|ε=Bℓv
30|22–24|a sliding rod on rails perpendicular to the field|induced current|v|1|R|-1|I=Bℓv/R
31|10–15|an inductor, s is the current change rate|self-induced emf|L|1|s|1|ε=−L dI/dt
31|18|an ideal coil|stored energy|L|1|I|2|U=LI²/2
31|16|a long air-core solenoid|inductance|N|2|ℓ|-1|L=μ₀N²A/ℓ
32|26–32|a sinusoidal source and an ideal inductor|inductive reactance|f|1|L|1|X_L=2πfL
32|33–39|a sinusoidal source and an ideal capacitor|capacitive reactance|f|-1|C|-1|X_C=1/(2πfC)
32|54–57|a series RLC circuit at a given rms current|average power|I_rms|2|R|1|P=I_rms²R
"""
MODELS={c:[] for c in range(22,33)}
for line in TABLE.strip().splitlines():
    c,p,setup,out,x,a,y,b,law=line.split('|',8)
    MODELS[int(c)].append((p,setup,out,x,int(a),y,int(b),law))

def label(x,y,t,color='#eeeaff'):
    return f'<text x="{x}" y="{y}" style="fill:{color};font-size:14px" text-anchor="middle">{escape(str(t))}</text>'
def line(x,y,u,v,color='#b9a9ff'):
    return f'<path d="M{x} {y}L{u} {v}" stroke="{color}" stroke-width="2" fill="none"/>'
def arrow(x,y,u,v):
    dx,dy=u-x,v-y
    length=(dx*dx+dy*dy)**.5
    dx,dy=dx/length,dy/length
    return line(x,y,u,v)+''.join(line(u,v,u-9*dx+i*dy,v-9*dy-i*dx) for i in (-5,5))
def diagram(art,desc):
    return f'<div class="sim-visual"><svg viewBox="0 0 400 160" role="img" aria-label="{escape(desc,quote=True)}">{art}</svg></div>'
def card(r,c,k,topic,pages,text,law,givens,why,steps,art,correct,wrong,geometry):
    pairs=[(correct,[])]+[(x,[y]) for x,y in wrong]
    assert len(set(x for x,_ in pairs))==4
    r.shuffle(pairs)
    options,feedback=map(list,zip(*pairs))
    sig=f'{c}:{k}:{topic}:{geometry}'
    return dict(id=f'sim-{sig}-{r.getrandbits(48)}',chapter=c,archetype=k,unknown=topic,
        geometry=geometry,question_signature=sig,slides=pages,text=text,options=options,
        answer=options.index(correct),diagram=diagram(art,' · '.join(givens)),category='conceptual',
        explanation=why+' ⇒ '+correct,solutionSteps=dict(givens=givens,conversions=[],law=law,
        why=why,lines=steps,feedback=feedback))
def table(rows):
    art=''
    w=400/len(rows)
    for j,row in enumerate(rows):
        x=(j+.5)*w
        art+=f'<rect x="{x-w/2+5}" y="12" width="{w-10}" height="136" rx="15" fill="#a99afe" fill-opacity=".065" stroke="#aea3ef" stroke-opacity=".3"/>'
        art+=label(x,39,row[0],'#f2ff00')
        for i,t in enumerate(row[1:]):
            art+=label(x,77+i*41,t)
    return art

def comparison(rows,pairs,style):
    art=table(rows)
    w=400/len(rows)
    for j,pair in enumerate(pairs):
        x=(j+.5)*w
        for i,n in enumerate(pair):
            y=89+i*41
            color=['#b19bff','#87dedf'][i]
            if style==0:
                art+=line(x-w*.32,y,x+w*.32,y,'#373248')
                art+=line(x-w*.32,y,x-w*.32+w*.64*float(n)/4,y,color)
            else:
                for k in range(4):
                    pos=x+(k-1.5)*w*.14
                    art+=f'<circle cx="{pos}" cy="{y}" r="3.5" fill="#38324f"/>'
                    r=3.5*min(1,max(0,float(n)-k))**.5
                    art+=f'<circle cx="{pos}" cy="{y}" r="{r}" fill="{color}"/>'
    return art
def curve(r,x,y,power):
    # normalized axes: curve through the marked point (1,1)
    sx=r.randint(93,155);sy=r.randint(34,57)
    art=arrow(48,133,372,133)+arrow(48,133,48,10)+label(379,151,x)+label(23,19,y)
    pts=[]
    for i in range(1 if power<0 else 0,321):
        val=(i/sx)**power
        if val*sy<=120:pts.append(f'{48+i},{133-sy*val:.2f}')
    return art+f'<polyline points="{" ".join(pts)}" stroke="#f2ff00" stroke-width="3" fill="none"/>'+label(48+sx,151,'1')+label(35,138-sy,'1')+f'<circle cx="{48+sx}" cy="{133-sy}" r="4" fill="#fff"/>'
def build(c,k,index,r):
    if k=='direction':return direction(c,r)
    if k=='graph' and c==32 and index%2==0:return resonance(r)
    if k=='graph' and c in (26,30,31) and index%2==0:return ramp(c,r)
    pages,setup,out,x,a,y,b,law=MODELS[c][index]
    if r.randrange(2):x,y,a,b=y,x,b,a
    topic=str(index)+'-'+x
    intro=r.choice([f'Consider {setup}. ',f'The setup is {setup}. '])+'All other parameters are fixed. '
    if 'inside' in setup:intro+='All points remain inside the sphere. '
    intro+='Use magnitudes. '
    why='نستخدم العلاقة بين الكميات مع تثبيت باقي المعطيات. الأس السالب يعني تناسبًا عكسيًا.'
    def send(prompt,rows,steps,art,good,bad,g):
        return card(r,c,k,topic,pages,intro+prompt,law,rows,why,steps,art,good,bad,g)
    pool=[F(1,3),F(1,2),F(1),F(2),F(3),F(4)]
    def score(z):return z[0]**a*z[1]**b
    if k=='ranking':
        size=r.choice([3,4])
        samples=r.sample(list(product(pool,pool)),36)
        unique={score(z):z for z in samples}
        scores=r.sample(list(unique),size)
        names='ABCD'[:size]
        rows=[(n,sym(x,unique[s][0]),sym(y,unique[s][1])) for n,s in zip(names,scores)]
        order=sorted(names,key=lambda n:-scores[names.index(n)])
        choices=[order[::-1]]
        for i in r.sample(range(size-1),2):
            o=order.copy();o[i],o[i+1]=o[i+1],o[i];choices.append(o)
        def compare(o):
            for i,j in zip(o,o[1:]):
                u,w=scores[names.index(i)],scores[names.index(j)]
                if u<w:return f'وضعت {i} قبل {j} مع أن معامليهما {u} و{w} على الترتيب.'
        return send(f'Rank the {out} from largest to smallest.',[' · '.join(row) for row in rows],
            [f'{n}: ({unique[s][0]})^{a} × ({unique[s][1]})^{b} = {s}' for n,s in zip(names,scores)],
            comparison(rows,[unique[z] for z in scores],r.randrange(2)),' > '.join(order),[(' > '.join(o),compare(o)) for o in choices],str(size)+'-cases')
    if k=='scaling':
        u,v=r.sample([n for n in pool if n!=1],2)
        z=score((u,v))
        bad={}
        for val,msg in [(u**a,'أُهمل تغيّر '+y),(v**b,'أُهمل تغيّر '+x),(u**(-a)*v**b,'انعكس تأثير '+x),(u**a*v**(-b),'انعكس تأثير '+y),(1/z,'انقلبت النسبة'),(1,'التغيّران لا يتلاشيان')]:
            if val!=z:bad.setdefault(str(val),msg)
        if len(bad)<3:return build(c,k,index,r)
        return send(f'Find the new {out} divided by its original value.',[f'{x}′/{x} = {u}',f'{y}′/{y} = {v}'],
            [f'({u})^{a} × ({v})^{b} = {z}'],comparison([('Before',x,y),('After',sym(x,u),sym(y,v))],[(1,1),(u,v)],r.randrange(2)),str(z),list(bad.items())[:3],'two-factors')
    if k=='boundary':
        # Approach zero for direct relations, infinity for inverse ones; avoid invalid geometric limits.
        small=a>0
        if x in ('r','d','ℓ','R','Q','I','B','f') and r.randrange(2) and 'inside' not in setup and 'outside' not in setup and 'solenoid' not in setup:small=not small
        if 'inside' in setup:small=True
        if 'outside' in setup and x=='r':small=False
        if 'solenoid' in setup and x=='ℓ':small=False
        if x in ('N','n'):small=False
        if x=='v':small=True
        end='0⁺' if small else '∞'
        zero=(a>0)==small
        options=['Approaches zero','Grows without bound','Stays at its initial nonzero value','Changes sign repeatedly']
        good=options.pop(0 if zero else 1)
        return send(f'In the ideal formula, as {x} approaches {end}, what happens to the {out}?',[x+' → '+end,y+' ثابت'],
            [f'{x}^{a} → '+('0' if zero else '∞')],table([('Start',x,y),('Limit',x+' → '+end,y)]),good,
            list(zip(options,['انعكس اتجاه التناسب','المتغير داخل القانون فلا تبقى النتيجة ثابتة','الكميات موجبة ولا يوجد تذبذب في الإشارة'])),end)
    if k=='graph':
        powers=[1,2,-1,-2]
        powers.remove(a)
        def option(z):return {1:'Direct linear',2:'Quadratic',-1:'Inverse',-2:'Inverse square'}[z]
        return send(f'The plot shows normalized {out} (vertical) versus {x}. Which dependence fits?', [x+' / '+x+'₀',y+' ثابت'],
            [f'{x} → 2{x}',f'Y′/Y = 2^({a}) = {F(2)**a}'],curve(r,x,'Y',a),option(a),
            [(option(z),f'عند المضاعفة يتنبأ اختيارك بمعامل {F(2)**z} بينما الصحيح {F(2)**a}.') for z in powers],'curve-'+str(a))
    factor=r.choice([2,3,4])
    exps=[1,2,-1,-2]
    claim=r.choice([a,r.choice([z for z in exps if z!=a])])
    def verdict(z):
        return ('Correct' if z==claim else 'Incorrect')+f' · factor {F(factor)**z}'
    return send(f'A student says multiplying {x} by {factor} multiplies the {out} by {F(factor)**claim}. Assess the claim and give the actual factor.',
        [f'{x}′ = {factor}{x}',y+' ثابت'],[f'{factor}^({a}) = {F(factor)**a}'],table([('Before',x,y),('Claim',str(factor)+x,'× '+str(F(factor)**claim))]),
        verdict(a),[(verdict(z),f'هذا يناسب أسًّا قيمته {z} للمتغير {x}، والصحيح {a}.') for z in exps if z!=a],f'claim{claim}')

def direction(c,r):
    flip=r.choice([True,False]);other=r.choice([True,False])
    x=r.randint(99,141);y=r.randint(56,102)
    choices=['Right','Left','Up','Down']
    art=''
    if c in (28,29,30):
        mark='×' if flip else '•'
        art=''.join(label(i,j,mark) for i in range(55,370,42) for j in (25,48,115,139))
    if c==28:
        pos=r.choice([True,False])
        givens=['positive ion' if pos else 'negative ion','v →' if other else 'v ←',mark]
        art+=arrow(x if other else 400-x,80,400-x if other else x,80)+label(200,73,'+q' if pos else '−q')
        correct=2 if ((flip==other)==pos) else 3
        prompt='Which way does the magnetic force act on the moving ion?'
        pages='7–17';law='F = q v × B'
        why='وجّه الأصابع مع السرعة نحو المجال. اعكس اتجاه الإبهام للشحنة السالبة.'
        steps=['v × B : '+('↑' if flip==other else '↓'),'نحتفظ بالاتجاه' if pos else 'نعكس الاتجاه']
    elif c==29:
        art=label(200,86,mark)+line(212 if other else 188,80,200+x if other else 200-x,80)+label(200+x if other else 200-x,68,'P')
        givens=['I '+mark,'P right' if other else 'P left']
        prompt='A long wire is perpendicular to the page. Which way does its magnetic field point at P?'
        correct=3 if flip==other else 2
        pages='14–20';law='B = μ₀I/(2πr)'
        why='الإبهام مع التيار، والتفاف الأصابع يعطي اتجاه المجال المماسي.'
        steps=['الدوران مع الساعة' if flip else 'الدوران عكس الساعة','خذ المماس عند النقطة المطلوبة.']
    elif c==30:
        art+=f'<circle cx="200" cy="80" r="{y//2+17}" fill="none" stroke="#f2ff00" stroke-width="3"/>'
        givens=['B '+mark,'increasing' if other else 'decreasing']
        choices=['Clockwise','Counterclockwise','Zero current','Alternating direction']
        correct=int(flip==other)
        prompt='A closed conducting loop is in the indicated field. Viewed from the front, which way does the induced current flow?'
        pages='9–12';law='ε = −N ΔΦ/Δt'
        why='يعارض المجال المستحث التغيّر في التدفق. لفّ أصابع اليد اليمنى حول اتجاه المجال المستحث.'
        steps=['المجال المستحث خارج الصفحة' if correct else 'المجال المستحث داخل الصفحة']
    elif c==31:
        givens=['I →' if flip else 'I ←','increasing' if other else 'decreasing']
        art=line(45,90,120,90)+line(280,90,355,90)+'<path d="M120 90'+'q10 -54 20 0'*8+'" stroke="#b9a9ff" fill="none"/>'+arrow(x if flip else 400-x,120,400-x if flip else x,120)
        prompt='Which way does the self-induced emf tend to drive current?'
        correct=int(flip==other);pages='10–15';law='ε = −L ΔI/Δt'
        why='تقاوم القوة الدافعة التغيّر في التيار.';steps=['نعكس اتجاه التيار المتزايد.' if other else 'ندعم اتجاه التيار المتناقص.']
    elif c==32:
        choices=['Current leads','Current lags','In phase','No current']
        correct=int(flip)
        angle=r.choice([pi/6,pi/4,pi/3])*(-1 if flip else 1)
        for tag,ph,color in [('V',0,'#ada0ff'),('I',angle,'#f2ff00')]:
            pts=' '.join(f'{i+35},{80-44*sin(i*pi/x+ph):.2f}' for i in range(328))
            art+=f'<polyline points="{pts}" stroke="{color}" stroke-width="2" fill="none"/>'+label(20,40 if tag=='V' else 120,tag,color)
        art+=arrow(35,80,375,80)+label(382,84,'t')
        givens=['V: lavender','I: yellow'];pages='40–53';law='tan φ = (X_L − X_C)/R'
        prompt='Read the two normalized waveforms. What is the phase of current relative to voltage?'
        why='قارن قمتين متجاورتين في نفس الدورة. الإشارة التي تبلغ قمتها أولًا تتقدّم في الطور.'
        steps=['الجهد يبلغ قمته أولًا.' if flip else 'التيار يبلغ قمته أولًا.']
    elif c in (26,27):
        givens=['V_A = 12 V' if flip else 'V_A = 3 V','V_B = 3 V' if flip else 'V_B = 12 V']
        art=label(56,60,'A')+label(344,60,'B')+line(56,80,150,80)+line(250,80,344,80)+'<path d="M150 80l10 -12 20 24 20 -24 20 24 20 -24 10 12" stroke="#f2ff00" fill="none"/>'
        electrons=c==26 and other
        correct=int((not flip)!=electrons)
        prompt='In this resistor, which way do '+('electrons drift?' if electrons else 'positive charges move by convention?')
        pages='6–15' if c==26 else '15–30';law='I = V/R'
        why='يسري التيار الاصطلاحي من الجهد الأعلى إلى الأدنى. انجراف الإلكترونات يعاكسه.'
        steps=['A → B' if flip else 'B → A','نعكس الاتجاه للإلكترونات.' if electrons else 'نستخدم اتجاه التيار الاصطلاحي.']
    else:
        pages={22:'28–33',23:'4–12',24:'11–19',25:'9–12'}[c]
        art=arrow(x if flip else 400-x,y,400-x if flip else x,y)+label(200,y-8,'E')
        if c==23:
            choices=['Positive','Negative','Zero','Undefined']
            correct=int(flip!=other)
            art=art.replace('x="200" y="'+str(y-8)+'"','x="172" y="'+str(y-8)+'"')
            art+=line(200,18,200,142)+arrow(200,124,270 if other else 130,124)+label(200,150,'normal')
            prompt='What is the sign of electric flux through this oriented plane?'
            law='Φ = EA cos θ';why='قارن اتجاه المجال مع العمود المعيّن للسطح.'
            steps=['cos(0°) = 1' if not correct else 'cos(180°) = −1']
        else:
            reverse=(c==22 and other) or c==24 or (c==25 and other)
            correct=int((not flip)!=reverse)
            prompt={22:'Which way is the force on a '+('negative' if other else 'positive')+' test charge?',24:'In which direction does electric potential increase?',25:'Which side contains the '+('positive' if other else 'negative')+' plate producing this uniform field?'}[c]
            law={22:'F = qE · E points away from +Q',24:'ΔV = −Ed',25:'E = |ΔV|/d'}[c]
            why={22:'القوة مع المجال للموجب وعكسه للسالب.',24:'ينخفض الجهد مع اتجاه المجال.',25:'المجال يتجه من اللوح الموجب إلى السالب.'}[c]
            steps=['نعكس اتجاه السهم.' if reverse else 'نتبع اتجاه السهم.']
            if c==25:art+=line(78,25,78,135)+line(322,25,322,135)
        givens=['E →' if flip else 'E ←']
    prompt+=' '+', '.join(givens)+'.'
    if c in (28,29,30):prompt+=' (× into page, • out of page.)'
    good=choices[correct]
    bad=[(v,'اختيار '+v+' لا يتفق مع الاتجاه أو الإشارة المطلوبة. '+steps[-1]) for v in choices if v!=good]
    return card(r,c,'direction','sense',pages,prompt,law,givens,why,steps,art,good,bad,str(int(flip))+'-'+str(int(other))+'-'+str(correct))

def ramp(c,r):
    x,y=r.sample([2,3,4,5,6,8],2)
    unit,axis,vertical = ('C','I','A') if c==26 else ('V','Φ','Wb') if c==30 else ('V','I','A')
    art=arrow(45,135,375,135)+arrow(45,135,45,12)+label(20,18,axis)+label(355,154,'t (s)')
    u=65+30*x;v=126-13*y
    art+=line(45,135,u,v,'#f2ff00')+label(u,151,x)+label(21,v+4,y)+line(u,v,u,135,'#666580')
    n=r.randint(2,8)
    if c==26:
        p='How much charge passes during the triangular current ramp?'
        law='Q = I_avg Δt';val=F(x*y,2);why='الشحنة تساوي المساحة تحت منحنى التيار والزمن. المساحة مثلث.'
        steps=[f'Q = {x} × {y} / 2 = {val} C']
        candidates=[(x*y,'استُخدمت مساحة المستطيل'),(F(y,x),'حُسب الميل'),(F(x,y),'حُسب مقلوب الميل'),(2*x*y,'تضاعفت مساحة المستطيل'),(F(x*y,4),'تكرر القسمة على اثنين')]
    else:
        p=(f'Flux per turn in a {n}-turn coil.' if c==30 else f'Current through a {n} H coil.')+' Find the induced emf magnitude.'
        law='|ε| = N|ΔΦ|/Δt' if c==30 else '|ε| = L|ΔI|/Δt'
        val=F(n*y,x);why='نحتاج ميل الخط لا المساحة تحته. نضرب الميل في عدد اللفات أو معامل الحث حسب المسألة.'
        steps=[f'|ε| = {n} × {y} / {x} = {val} V']
        candidates=[(F(y,x),'أُهمل معامل الضرب'),(F(n*x,y),'انقلب الميل'),(n*y,'أُهمل الزمن'),(n*x*y,'ضُرب الزمن بدل القسمة'),(F(y,n*x),'انعكس معامل الضرب')]
    bad={str(z)+' '+unit:msg for z,msg in candidates if z!=val}
    if len(bad)<3:return ramp(c,r)
    given=[f'Δt = {x} s',f'Δ{axis} = {y} {vertical}']
    return card(r,c,'graph','ramp',{26:'6–11',30:'14–18',31:'10–15'}[c],p+' Vertical axis in '+vertical+'.',law,given,why,steps,art,str(val)+' '+unit,list(bad.items())[:3],f'{x}-{y}')

def resonance(r):
    peak=r.randint(2,5);step=r.choice([10,20,25,50]);q=r.uniform(1.5,4)
    art=arrow(42,133,379,133)+arrow(42,133,42,10)+label(22,19,'I')+label(370,151,'Hz')
    for i in range(1,7):art+=label(42+i*48,149,i*step)
    pts=[]
    for i in range(1,316):
        u=i/(48*peak)
        pts.append(f'{42+i},{133-109/(1+q*q*(u-1/u)**2)**.5:.2f}')
    art+='<polyline points="'+' '.join(pts)+'" stroke="#f2ff00" stroke-width="2" fill="none"/>'
    art+=line(42+48*peak,24,42+48*peak,133,'#736d90')
    return card(r,32,'graph','peak','58–64','A series RLC circuit is driven at fixed voltage. Read its resonant frequency.','X_L = X_C',['V ثابت','R ثابت'],'عند الرنين تتساوى المفاعلتان وتكون الممانعة في أدنى قيمة.',['اقرأ التردد أسفل أعلى نقطة للتيار.'],art,str(peak*step)+' Hz',[(str((peak+i)*step)+' Hz','هذه النقطة ليست قمة التيار.') for i in [-1,1,2]],str(peak))



def equations(law):
    """Translate our closed set of slide relations, not arbitrary user input."""
    import re
    from notation import symbol
    def mathpart(s):
        s=s.replace('−','-').replace('×',r'\times ').replace('√2',r'\sqrt{2}').replace('cosθ',r'\cos\theta ')
        s=s.replace('₁','_1').replace('₂','_2').replace('²','^{2}').replace('³','^{3}')
        for key in ['rms','avg']:
            s=s.replace('_'+key,'_{'+key+'}')
        s=s.replace('Vrms','V_{rms}').replace('Vm','V_m').replace('dI/dt',r'\frac{dI}{dt}')
        s=symbol(s)
        if '/' in s:
            a,b=s.split('/',1)
            if b.startswith('(') and b.endswith(')'):b=b[1:-1]
            return r'\frac{'+a+'}{'+b+'}'
        return s
    lines=[]
    for part in law.split(' · ')[0].split(','):
        left,right=part.replace(' ','').split('=',1)
        lines.append(mathpart(left)+'='+mathpart(right))
    return lines
def sym(x,n):
    x=x.replace('I_rms','Iᵣₘₛ')
    return x if n==1 else x+'/'+str(n.denominator) if n<1 else str(n)+x
