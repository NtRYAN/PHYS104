"""Each model describes two independently controllable ratios and a vector experiment."""
from fractions import Fraction as F
from itertools import permutations
from conceptual import card, table, line, arrow, label
ANGLES=('scale','rank','vector','trap','graph','limit')
MODELS={}
def model(key,pages,group,setup,target,x,a,y,b,law,why,vector):
    MODELS[key]=dict(pages=pages,group=group,setup=setup,target=target,
        axes={x:a,y:b},law=law,why=why,vector=vector,angles=ANGLES)

model('22.transfer','4–12','charge','identical initially neutral samples each gain n electrons','total charge magnitude','samples',1,'n',1,r'|Q|=Mne','كل إلكترون يضيف مقدار شحنة أولية، ونجمع شحنات العينات.','electron')
model('22.coulomb','7–14','force','two point charges separated by r','force magnitude','|Q|',1,'r',-2,r'F=k|qQ|/r^2','تؤثر المسافة بمربعها في المقام.','pair')
model('22.sum','15–19','force','two equal positive sources Q at distance r on opposite sides of a fixed bisector at ±30°','net force on a fixed test charge','Q',1,'r',-2,r'F=2k|qQ|\cos(30^\circ)/r^2','المركبتان العرضيتان تتلاشيان وتجمع المركبتان المحوريتان.','pair')
model('22.balance','20–22','force','like charges Q and q with a zero-field point between them, distances rQ and rq measured from that point','squared ratio (rQ/rq)²','Q',1,'q',-1,r'(r_Q/r_q)^2=|Q|/|q|','يتساوى مقدارا المجالين عند نقطة التعادل ويتعاكسان.','null')
model('22.suspend','23–26','force','a suspended ball in equilibrium under horizontal electric force F and weight mg','tan of angle from vertical','F',1,'m',-1,r'\tan\theta=F/(mg)','نقسم اتزان المركبة الأفقية على اتزان الرأسية.','field')
model('22.test','28–29','field','a test charge q in uniform field E','electric force magnitude','|q|',1,'E',1,r'F=|q|E','تتغير القوة مع الشحنة والمجال معًا.','field')
model('22.point','28–29','field','an isolated point source Q at distance r','field strength','|Q|',1,'r',-2,r'E=k|Q|/r^2','المجال يعتمد على شحنة المصدر والمسافة فقط.','source')
model('22.drop','30–37','field','a charged drop held motionless by a vertical electric field','required field strength','m',1,'|q|',-1,r'E=mg/|q|','تعادل القوة الكهربائية الوزن.','drop')
model('22.lines','38–43','field','a field-line map with the same drawing scale, N lines crossing a perpendicular area A uniformly','field strength','N',1,'A',-1,r'E\propto N/A','كثافة الخطوط العمودية تبيّن شدة المجال.','source')
model('22.accel','45–46','motion','a free particle of fixed charge in uniform E','acceleration magnitude','E',1,'m',-1,r'a=|q|E/m','نقسم القوة الكهربائية على الكتلة.','field')
model('22.speed','47–50','motion','a fixed particle accelerating from rest along the force over distance d','squared speed','E',1,'d',1,r'v^2=2|q|Ed/m','الشغل يتحول إلى طاقة حركية تتناسب مع مربع السرعة.','field')
model('22.bend','51–54','motion','a particle entering perpendicular to a uniform field at speed u across plates of length L','transverse displacement magnitude','L',2,'u',-2,r'|y|=|q|EL^2/(2mu^2)','زمن العبور يساوي الطول على السرعة والانحراف يتناسب مع مربعه.','field')

model('30.flux','9–12','induction','a uniform B normal to a loop of area A','flux magnitude','B',1,'A',1,r'|\Phi|=BA','يمر المجال عموديًا خلال المساحة كلها.','normal')
model('30.tilt','12','induction','a loop of fixed area with acute angle θ between its normal and B','flux magnitude','B',1,'cos θ',1,r'|\Phi|=BA\cos\theta','تقاس الزاوية من العمود على سطح الحلقة.','normal')
model('30.faraday','9–11','induction','N turns with fixed nonzero flux change per turn in time T','average emf magnitude','N',1,'T',-1,r'|\bar{\varepsilon}|=N|\Delta\Phi|/T','نحسب تغير الفيض لكل لفة في وحدة الزمن ثم نضرب في عدد اللفات.','loop')
model('30.lenz','9–12','induction','a closed resistive loop with normal field change D in fixed time and area A','induced current magnitude','D',1,'A',1,r'|I|=A|\Delta B|/(RT)','المقدار يتبع تغير الفيض والاتجاه يعارض التغير.','loop')
model('30.square','14–16','induction','a square coil of side d in a normal field ramp of rate s','emf magnitude','d',2,'s',1,r'|\varepsilon|=Nd^2s','مساحة المربع هي مربع الضلع.','loop')
model('30.decay','17–18','induction','a square coil of side d in a normal field B₀ exp(−at), at fixed time and decay rate','emf magnitude','B₀',1,'d',2,r'|\varepsilon|=Nad^2B_0 e^{-at}','مقدار مشتقة المجال المتناقص يساوي ثابت الاضمحلال في المجال اللحظي.','decay')
model('30.separation','20–21','rod','a conducting rod moving perpendicular to B and its length at speed v','equilibrium internal field strength','v',1,'B',1,r'E=vB','عند الاتزان تتعاكس القوتان الكهربائية والمغناطيسية.','internal')
model('30.motion','22','rod','a rod of length L moving perpendicular to its length and B, with B normal to the plane','motional emf magnitude','L',1,'v',1,r'|\varepsilon|=BLv','فرق الجهد يساوي المجال الداخلي في طول القضيب.','rod')
model('30.current','23','rod','a sliding rod on closed rails with normal B, speed v and total resistance R','current magnitude','v',1,'R',-1,r'I=BLv/R','نقسم القوة الدافعة الحركية على المقاومة الكلية.','rod')
model('30.drag','24–25','rod','a sliding rod in a closed circuit of resistance R at fixed speed in normal B','magnetic drag magnitude','B',2,'R',-1,r'F=B^2L^2v/R','يدخل المجال مرتين في التيار ثم في القوة.','drag')
model('30.power','24','rod','a sliding rod at constant speed v on closed rails in normal field B','mechanical input power','B',2,'v',2,r'P=B^2L^2v^2/R','القدرة المبذولة تساوي القدرة الحرارية في المقاومة.','push')
model('30.tau','25–27','rod','a freely sliding rod of mass m on closed rails in normal B','decay time constant','m',1,'B',-2,r'\tau=mR/(BL)^2','زيادة الكتلة تبطئ الاضمحلال وزيادة المجال تسرّعه.','drag')


model('22.density','38–43','field','N radial field lines on a sphere of radius r centered on a point charge','line density','N',1,'r',-2,r'\rho=N/(4\pi r^2)','تتوزع الخطوط على سطح كرة تتناسب مساحتها مع مربع نصف القطر.','source')
model('30.breaker','11–13, 23','induction','a safety breaker with fixed trip threshold and sensing coil resistance R during a uniform flux ramp of magnitude s per turn','ratio of sensing current to trip threshold before opening','s',1,'R',-1,r'I/I_{\rm trip}=Ns/(RI_{\rm trip})','يفتح القاطع عندما تتجاوز النسبة الواحد. نحسب تيار التحسس قبل الفتح من معدل تغيّر الفيض والمقاومة.','loop')

from gauss_potential import register, experiment
register(model)
import cap_current
cap_current.register(model)
import dc_magnet
dc_magnet.register(model)
import sources_inductance
sources_inductance.register(model)
import ac_resonance
ac_resonance.register(model)

DIR=('right','up','left','down')
def vector(r,kind):
    d=r.randrange(4)
    neg=r.choice([False,True])
    sign='−' if neg else '+'
    dx,dy=((1,0),(0,-1),(-1,0),(0,1))[d]
    x,y=200+53*dx,80+53*dy
    u,v=200-53*dx,80-53*dy
    art=arrow(u,v,x,y)
    opts=list(DIR)
    ans=(d+2*neg)%4
    why='الموجب يتبع المجال والسالب يعاكسه.'
    if kind in ('pair','source','null'):
        art=label(u,v+5,'+Q')+label(x,y+5,'P')
        text=f'P lies {DIR[d]} of +Q. '
        if kind=='pair':
            art+=label(x+24,y+5,sign+'q')
            text+=f'Which way does +Q push or pull {sign}q at P?'
            why='الشحنتان المتماثلتان تتنافران والمختلفتان تتجاذبان.'
        elif kind=='source':
            text=f'P lies {DIR[d]} of {sign}Q. Which way does the field point at P?'
            art=art.replace('+Q',sign+'Q')
            why='خطوط المجال تخرج من الموجب وتدخل في السالب.'
        else:
            text+='Where relative to P must a second positive charge lie to cancel the field at P?'
            ans=d
            why='نحتاج مجالًا معاكسًا، لذا نضع الشحنة الموجبة الثانية على الجانب الآخر من النقطة.'
    elif kind=='electron':
        text='Electrons move along the arrow between neutral objects. Which side becomes negative?'
        ans=d
        why='الجسم المستقبل يكتسب إلكترونات سالبة.'
    elif kind=='drop':
        text=f'Which way must E point to suspend a drop of charge {sign}q against gravity?'
        art=arrow(200,60,200,125)+label(200,42,sign+'q')+label(225,117,'mg')
        ans=3 if neg else 1
        why='القوة المطلوبة لأعلى، ويتعاكس اتجاه المجال والقوة للشحنة السالبة.'
    elif kind=='field':
        text=f'The arrow shows E. Which way is the electric force on {sign}q?'
        art+=label(240,60,sign+'q')
    elif kind in ('normal','loop','decay'):
        rising=kind!='decay' and r.choice([True,False])
        side=(200+55*dx,80+55*dy)
        art='<circle cx="200" cy="80" r="55" fill="none" stroke="#b9a9ff" stroke-width="3"/>'
        art+=label(*side,'P','#f2ff00')+label(200,84,'×' if neg else '•')
        text=f'A closed circular loop sees a uniform field {"into" if neg else "out of"} the page. '
        if kind=='normal':
            text+='Which way must its area vector point for positive flux?'
            opts=['into page','out of page','right','left']
            ans=0 if neg else 1
            why='يكون الفيض موجبًا عندما يتجه متجه المساحة مع المجال العمودي.'
        else:
            text+=f'Its magnitude is {"increasing" if rising else "decreasing"}. Which way is conventional current at P?'
            ans=(d+(1 if rising==neg else -1))%4
            why='يعارض المجال المستحث التغيّر. التيار عكس عقارب الساعة يولّد مجالًا للخارج، ومعها للداخل.'
    else:
        art=line(200-49*dy,80+49*dx,200+49*dy,80-49*dx)+arrow(200,80,x,y)
        art+=''.join(label(i,j,'×' if neg else '•') for i in (98,302) for j in (40,80,120))
        text='The arrow shows rod velocity on closed rails. B points '+('into' if neg else 'out of')+' the page. '
        ans=(d+(1 if neg else -1))%4
        why='اتجاه القوة على شحنة موجبة هو حاصل الضرب الاتجاهي للسرعة في المجال.'
        if kind=='internal':
            text=text.replace('on closed rails','in an open circuit')+'Which way does the equilibrium electric field point?'
            ans=(ans+2)%4
            why='المجال الداخلي يعاكس حاصل الضرب الاتجاهي للسرعة في المجال المغناطيسي.'
        elif kind in ('drag','push'):
            text+='Which way is '+('the applied force for constant speed?' if kind=='push' else 'the magnetic drag?')
            ans=(d+2*(kind=='drag'))%4
            why='الكبح يعاكس الحركة والقوة الخارجية اللازمة لثبات السرعة تعاكس الكبح.'
        else: text+='Which way does conventional current flow inside the rod?'
    if kind in ('loop','decay','normal'):
        start=r.randint(20,950)
        stop=r.randint(start+1,990) if rising else r.randint(1,start-1)
        detail=f'B = {start} mT' if kind=='normal' else f'B: {start} → {stop} mT'
    elif kind in ('internal','rod','drag','push'):
        detail=f'v = {r.randint(1,60)} m/s, B = {r.randint(1,500)} mT'
    elif kind=='electron':
        detail=f'{r.randint(2,9500)} electrons'
    elif kind in ('pair','source','null'):
        detail=f'|Q| = {r.randint(1,90)} nC, r = {r.randint(2,80)} cm'
    else:
        detail=f'|q| = {r.randint(1,5000)} nC'
    text=detail+'. '+text
    return text,art,opts[ans],[(o,why) for o in opts if o!=opts[ans]],why

def ratios(r,name,exp):
    candidates=[F(i,j) for i in range(1,10) for j in (1,2,3,4) if i!=j]
    if name in ('samples','n','N'): candidates=[F(i) for i in range(2,13)]
    if name in ('cos θ','sin θ'): candidates=[F(i,10) for i in range(1,10)]
    return r.choice(candidates)

def errors(a,b,p,t):
    z=a**p*b**t
    choices={}
    for value,msg in [(a**p,'أهملت أثر العامل الثاني.'),(b**t,'أهملت أثر العامل الأول.'),
                      (1/z,'عكست النسبة بين الجديد والقديم.'),(a*b,'راجِع الأسس واتجاه التناسب.'),
                      (a**(-p)*b**t,'عكست أثر العامل الأول.'),(a**p*b**(-t),'عكست أثر العامل الثاني.'),
                      (a**(2*p)*b**t,'حسبت أثر العامل الأول مرتين.'),(z*z,'ربّعت النسبة النهائية.')]:
        if value!=z: choices.setdefault(value,msg)
    return z,choices

def plot(p,b,t,x):
    # Window the curve between the two readings so labels stay apart.
    f=lambda i:F(i)**p*b**t
    low,top=sorted([f(1),f(x)])
    Y=lambda i:116-87*float((f(i)-low)/(top-low))
    art=arrow(65,134,375,134)+arrow(65,134,65,10)+label(32,13,'Y/Y₀')
    j=lambda i:1+(x-1)*F(i,60)
    pts=' '.join(f'{95+4*i},{Y(j(i)):.2f}' for i in range(61))
    art+=f'<polyline points="{pts}" fill="none" stroke="#b9a9ff" stroke-width="2"/>'
    for i,u in ((1,95),(x,335)):
        art+=label(u,151,i)
        art+=line(65,Y(i),u,Y(i),'#77849d')+line(u,Y(i),u,134,'#77849d')
        art+=label(32,Y(i)+4,str(f(i)) if i==1 else '?','#f2ff00')
    return art


def build(r,cid,angle):
    from prediction_validation import validate
    for _ in range(40):
        try:
            return validate(_candidate(r,cid,angle))
        except ArithmeticError:
            continue
    raise ValueError('no valid distractor set')

def _candidate(r,cid,angle):
    m=MODELS[cid]
    (x,p),(y,t)=m['axes'].items()
    if r.randrange(2) and y not in ('cos θ','sin θ'): x,p,y,t=y,t,x,p
    a,b=ratios(r,x,p),ratios(r,y,t)
    context=m['setup']
    target=m['target']
    why=m['why']
    law=m['law']
    given=[f'{x} × {a}',f'{y} × {b}']
    params=dict(x=x,a=str(a),b=str(b))
    text=r.choice([f'Consider {context}. ',f'In an experiment with {context}, compare trials. ',f'The setup uses {context}. '])
    text+='Other independent quantities stay fixed. '
    if angle=='vector' and m['vector'].startswith(('geo_','lab_','dc_','coil_','ac_')):
        experiment_fn={'geo':experiment,'lab':cap_current.experiment,'dc':dc_magnet.experiment,'coil':sources_inductance.experiment,'ac':ac_resonance.experiment}[m['vector'].split('_')[0]]
        text,art,correct,wrong,why,law=experiment_fn(r,cid,m)
        given=[text]
        params=dict(scene=text,diagram=art)
        steps=[why,correct]
    elif angle=='vector':
        text,art,correct,wrong,why=vector(r,m['vector'])
        if cid=='22.accel':
            text=text.replace('electric force','acceleration due to E')
        if cid=='22.speed':
            text=text.replace('electric force on','velocity just after release from rest of')
        if cid=='22.bend':
            text=text.replace('electric force on','transverse deflection of')+' Entry velocity is perpendicular to E.'
        if cid=='22.suspend':
            text+=' Ignore the string tension and weight when identifying this force.'
        if cid=='30.breaker':
            text='Before a breaker opens, consider its sensing coil. '+text
        if cid=='30.tau':
            text=text.replace('magnetic drag','acceleration during free magnetic braking')
        if cid=='22.density':
            text+=' P is on a sphere centered at the source.'
        if cid=='22.sum':
            text+=' Identify only this source’s contribution to the net force.'
        law={'loop':'I ∝ −ΔΦ/Δt','decay':'I ∝ −ΔΦ/Δt','normal':'Φ = BA cos θ',
             'electron':'Q = −ne','internal':'E = −v × B','rod':'F = q(v × B)',
             'drag':'F ∝ −v','push':'F_app = −F_drag','drop':'F + mg = 0',
             'null':'E₁ + E₂ = 0','source':'E = kQ r̂/r²','pair':'F = kQq r̂/r²'}.get(m['vector'],'F = qE')
        given=[text]
        params=dict(scene=text,diagram=art)
        steps=[why,correct]
    elif angle=='rank':
        n=r.choice([3,4])
        rows=[]
        values={}
        for _ in range(80):
            a,b=ratios(r,x,p),ratios(r,y,t)
            z=a**p*b**t
            if z in values.values(): continue
            k='ABCD'[len(rows)]
            rows.append([k,f'{x} × {a}',f'{y} × {b}'])
            values[k]=z
            if len(rows)==n: break
        if len(rows)!=n: raise ValueError('insufficient ranking cases')
        params=dict(rows=rows)
        text+='Cases '+', '.join(' '.join(row) for row in rows)+'. '
        art=table(rows)
        given=[' · '.join(row) for row in rows]
        text+=f'Rank {target} from largest to smallest. Each column scales the same reference.'
        order=tuple(sorted(values,key=values.get,reverse=True))
        correct=' > '.join(order)
        wrong=[]
        for seq in r.sample([s for s in permutations(order) if s!=order],3):
            i,j=next((i,j) for i,j in zip(seq,seq[1:]) if values[i]<values[j])
            wrong.append((' > '.join(seq),f'{i} = {values[i]} < {values[j]} = {j}'))
        steps=[f'{k}: {row[1]} , {row[2]} → {values[k]}' for row in rows for k in [row[0]]]
    elif angle=='limit':
        # Keep integer counts and cosines finite. Vary the continuous control.
        if x in ('N','samples','n'):
            x,p,y,t=y,t,x,p
            b=a
        large=x not in ('cos θ','N','samples','n') and r.choice([True,False])
        if x in ('samples','n'): large=True
        if x=='κ' or (cid=='26.temp' and x=='ΔT'):
            x,p,y,t=y,t,x,p
            b=a
        if cid=='26.temp' or x in ('v','u') and cid.startswith('28.'): large=False
        if cid in ('23.inner','23.volume','29.inner','29.enclosed') and x=='r': large=False
        if cid in ('23.outside','29.outer') and x=='r': large=True
        end='∞' if large else '0⁺'
        base=r.randint(2,500)
        params=dict(control=x,end=end,other=str(b),base=base)
        given=[f'{x}/{x}₀: {base} → {end}',f'{y} × {b}']
        art=table([['Control',given[0]],['Fixed change',given[1]]])
        text+=f'In the ideal model, {y} is scaled by {b}. Starting at {base} times the reference {x}, as {x} approaches {end}, what happens to {target} relative to its positive initial value?'
        opts=['approaches zero','grows without bound','stays at the initial value','approaches half the initial value']
        correct=opts[int(large==(p>0))]
        steps=[f'Y/Y₀ = ({x}/{x}₀)^({p}) × ({b})^({t})',correct]
        wrong=[(o,'حدّد إشارة الأس. العامل الثابت الموجب لا يغيّر النهاية.') for o in opts if o!=correct]
    else:
        if angle=='graph':
            a=F(r.randint(2,30)) if x in ('samples','n','N') else F(r.randint(11,60),10)
            params['a']=str(a)
        z,mis=errors(a,b,p,t)
        if len(mis)<3:
            raise ArithmeticError('insufficient independent distractors')
        correct=str(z)
        wrong=[(str(v),msg) for v,msg in r.sample(list(mis.items()),3)]
        steps=[f'Y/Y₀ = ({a})^({p}) × ({b})^({t}) = {z}']
        given=[f'{x} × {a}',f'{y} × {b}']
        art=table([['Factor 1',given[0]],['Factor 2',given[1]]])
        if angle!='graph': text+='Apply '+', '.join(given)+'. '
        if angle=='graph':
            art=plot(p,b,t,a)
            text+=f'Y denotes {target}. The horizontal axis is {x} / initial {x}, with {y} scaled by {b}. Find the missing vertical ratio at the right endpoint.'
            given=[f'{x} × {a}',f'{y} × {b}']
        elif angle=='trap':
            claim=r.choice([correct,r.choice(wrong)[0]])
            params['claim']=claim
            text+=f'A student predicts that {target} changes by a factor of {claim} for the two multipliers shown. Evaluate this claim.'
            fmt=lambda v:'Agree' if v==claim else 'Disagree — factor '+v
            correct=fmt(correct)
            wrong=[(fmt(v),msg) for v,msg in wrong]
            if claim==str(z): steps.append('التوقع يطابق النسبة المحسوبة.')
        else:
            text+=r.choice([f'By what factor does {target} change?',f'Find the new-to-original ratio for {target}.',f'Which multiplier describes {target} after both changes?'])
    if angle=='vector':
        # These direction probes use the prerequisite law shown on these slides.
        pages={'field':'28–29','pair':'13–14','source':'38–43','loop':'9–12',
               'rod':'20–23','drag':'24–25'}.get(m['vector'],m['pages'])
    else:
        pages=m['pages']
    q=card(r,int(cid[:2]),angle,cid,pages,text,law,given,why,steps,art,correct,wrong,angle)
    if angle!='vector' or m['vector'].startswith(('geo_','lab_','dc_','coil_','ac_')): q['solutionSteps']['equations']=[law]
    q['params']=params
    return q

if __name__=='__main__':
    import json
    from pathlib import Path
    graph={}
    for key,m in MODELS.items():
        graph.setdefault(key[:2],{}).setdefault(m['group'],{})[key]=m
    Path(__file__).with_name('coverage.json').write_text(json.dumps(graph,ensure_ascii=False,indent=2),encoding='utf8')
