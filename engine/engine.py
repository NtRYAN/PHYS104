"""PHYS104 | Rayan. Pure Python, also executed unchanged in Pyodide."""
import math, random, json
from itertools import product

# Each row is a separate law or reasoning task. Distinct targets within a chapter.
PLAN={
22:[('field','E r Q','28–33'),('coulomb','F separation','8–13'),
    ('scale','ratio','8–9'),('direction','direction','29–31'),
    ('motion','acceleration speed','45–53'),('superposition','resultant','31–37')],
31:[('self','emf L slope','10–15'),('energy','energy I','18'),
    ('scale','ratio','16'),('opposition','direction','10–12'),
    ('loop','current resistance','6, 8'),('density','density B','19'),
    ('solenoid','inductance length','16')]}
import chapters, laws, tutor
PLAN.update(chapters.PLAN)
MU=4*math.pi*1e-7
def fmt(x):
    return f'{x:.4g}' if isinstance(x,(float,int)) else x

def svg(ch,kind,g,sign):
    def label(x,y,t):
        return f'<text x="{x}" y="{y}" fill="#f4f4ff" stroke="none" font-size="15" text-anchor="middle">{t}</text>'
    def path(d):
        return f'<path d="{d}" fill="none"/>'
    def dot(x,y,t):
        return f'<circle cx="{x}" cy="{y}" r="15" fill="#383155"/>'+label(x,y+5,t)
    a=''
    if ch==22:
        if kind=='superposition':
            pts={'line':[(85,79),(315,79)],'triangle':[(140,80),(200,20)],
                 'square':[(145,25),(255,25),(255,135),(145,135)],
                 'ring':[(200,20),(290,110),(110,110)]}[g]
            if g=='ring':pts=[(200,20),(252,110),(148,110)]
            for x,y in pts:a+=path(f'M200 80L{x} {y}')+dot(x,y,sign)
            a+=label(200,86,'P')
        elif kind=='motion':
            for y in (30,80,130):a+=path(f'M50 {y}H350 l-10 -6 m10 6 l-10 6')
            if g=='west':a='<g transform="translate(400 0) scale(-1 1)">'+a+'</g>'
            a+=dot(110 if g=='east' else 290,80,'+')+label(200,22,'E')
        else:
            left,right=(82,318) if g.startswith('wide') else (126,274)
            if g=='left':left,right=right,left
            a=path(f'M{left} 80H{right}')+dot(left,80,sign)+label(200,66,'r')
            a+=dot(right,80,'+') if kind=='coulomb' or (kind=='scale' and 'force' in g) else label(right,74,'P')
    else:
        if kind=='loop':
            def resistor(x,y):
                return path(f'M{x} {y}l6 -7 12 14 12 -14 12 14 6 -7')+label(x+24,y-10,'R')
            a=path('M60 42V143H340V42')
            if g.startswith('series'):
                a+=path('M60 42H115M163 42H237M285 42H340')+resistor(115,42)+resistor(237,42)
            else:
                a+=path('M60 42H148V21H176M224 21H252V63H224M176 63H148V42M252 42H340')
                a+=resistor(176,21)+resistor(176,63)
                if g.startswith('mixed'):
                    a=path('M60 42V143H340V42H252V21H224M176 21H148V63H176M224 63H252V42M148 42H128M80 42H60')+resistor(80,42)+resistor(176,21)+resistor(176,63)
            for x,y in product(range(100,321,40),(94,125)):a+=label(x,y,sign)
        else:
            turns=6 if g=='short' else 10
            x=200-12*turns
            a=path(f'M45 90H{x}'+' q12 -54 24 0'*turns+'H355')+label(200,41,'N')+label(200,125,'ℓ')
            if kind in ('self','opposition','energy'):a+=label(64 if g=='short' else 335,65,'I →' if g=='short' else '← I')
            if kind=='density':a+=label(200,82,'B →')
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 160" role="img" aria-label="'+kind+' · '+g+'" stroke="#b9a9ff" stroke-width="2">'+a+'</svg>'

def make(ch,row,target,g,rng):
    labels=[]
    kind,_,pages=row
    pick=rng.choice
    n=lambda:rng.randint(2,19)
    sign=pick(['+','−']) if ch==22 else ('×' if g.endswith('into') else '•')
    def result(prompt,unit,law,values):
        if ch==23 and kind in ('line','plane','gauss') or ch==25 and kind=='plate':
            prompt+=' Use ε₀ = 8.85 × 10⁻¹² F/m.'
        if ch==29 and kind not in ('magflux','attract'):
            prompt+=' Use μ₀ = 4π × 10⁻⁷ T·m/A.'
        opts=list(dict.fromkeys((fmt(x)+' '+unit).strip() for x in values))
        if len(opts)<4:return None
        opts=opts[:4]
        good=opts[0]
        solution,errors=tutor.worked(ch,kind,target,g,prompt,unit,law,values)
        reasons={}
        for x,diagnosis in zip(values[1:],errors):
            key=(fmt(x)+' '+unit).strip()
            if key!=good:reasons.setdefault(key,[]).append(diagnosis)
        rng.shuffle(opts)
        solution['feedback']=[[] if key==good else reasons[key] for key in opts]
        geometry=g+('-force' if kind=='scale' and ch==22 and 'F′' in prompt else '')
        signature=f'{ch}:{kind}:{target}:{geometry}'
        return dict(id=f'sim-{signature}-{rng.getrandbits(48)}',chapter=ch,archetype=kind,
                    unknown=target,geometry=geometry,question_signature=signature,slides=pages,
                    text=prompt.replace('Find ',pick(['Calculate ','Determine ','Find '])).replace('A proton starts from rest',pick(['A proton starts from rest','A stationary proton is released'])).replace('A long solenoid',pick(['A long solenoid','An air-core solenoid'])).replace('Current rises by',pick(['The current increases by','Current rises by'])).replace('Field magnitude at P?',pick(['Field magnitude at P?','How strong is the electric field there?']))+(' Use k = 9 × 10⁹ N·m²/C².' if ch==22 and kind in ('coulomb','field','superposition') else ''),
                    solutionSteps=solution,options=opts,answer=opts.index(good),explanation=f'{law} ⇒ {good} · سلايدات {ch} ص {pages}',
                    diagram='<div class="sim-visual">'+(chapters.draw(ch,kind,geometry,labels) if ch in chapters.PLAN else svg(ch,kind,geometry,sign))+'</div>')
    def numeric(t,u,law,x,*errors):
        return result(t,u,law,[x,*errors])
    if ch in chapters.PLAN:return laws.build(ch,kind,target,g,rng,result,labels)
    if kind=='scale':
        a,b=rng.sample([2,3,4,5],2)
        if pick([True,False]):
            factor=pick([.5,1.25,1.5,2])
            prompt=('A source charge' if ch==22 else 'The number of turns of a long solenoid')+f' changes to {factor*100:g}% of its initial value. All other parameters stay fixed. Find the percentage change in '+('field magnitude at P.' if ch==22 else 'inductance.')
            exponent=1 if ch==22 else 2
            return numeric(prompt,'%','E ∝ |Q|' if ch==22 else 'L ∝ N²',100*(factor**exponent-1),100*factor**exponent,100*(1-factor**exponent),100*(factor**(3-exponent)-1),100/factor)
        if ch==22:
            t=f'One charge is multiplied by {a} and the separation is divided by {b}. Find F′/F.'
            law='F ∝ q/r²'
        else:
            t=f'A long solenoid has {b} times as many turns and its length is divided by {a}. Area unchanged. Find L′/L.'
            law='L ∝ N²/ℓ'
        return numeric(t,'',law,a*b*b,a*b,a/b**2,b*b/a,a*a*b)
    if kind=='direction':
        sense=pick(['field','force on a negative test charge'])
        right=((sign=='+')==(sense=='field'))==(g=='right')
        return result(f'At P, {n()} cm to the {g} of a {sign}{n()} nC source, which way does the {sense} point?','','F = qE · E points away from +Q',
                      ['Right' if right else 'Left','Left' if right else 'Right','Up','Down'])
    if kind=='superposition':
        q,r=n(),n()*2
        x=9e9*q*1e-9/(r*.01)**2
        count={'square':4,'triangle':2,'line':2,'ring':3}[g]
        shape={'square':'corners of a square','triangle':'two perpendicular rays','line':'opposite rays','ring':'vertices of an equilateral triangle'}[g]
        return numeric(f'{count} identical charges of {sign}{q} nC lie on {shape}, each {r} cm from P (the center or common vertex). Find the net field magnitude at P.','N/C',
                       'E = |Σ Eᵢ| · '+('√2 k|q|/r²' if g=='triangle' else 'symmetric vectors cancel'),
                       math.sqrt(2)*x if g=='triangle' else 0,count*x,x,0 if g=='triangle' else math.sqrt(2)*x)
    if ch==22:
        q,r,z=n(),n()*2,n()
        e=9*q/(r*.01)**2
        f=e*z*.001
        if kind=='motion':
            field,t=n()*100,n()
            acc=1.60e-19*field/1.67e-27
            stem=f'A proton starts from rest in E = {field} N/C for {t} ns. Use m = 1.67 × 10⁻²⁷ kg, q = 1.60 × 10⁻¹⁹ C. '
            if target=='speed':return numeric(stem+'Final speed?','m/s','v = qEt/m',acc*t*1e-9,acc*t,acc*t*1e-6,acc)
            return numeric(stem+'Acceleration?','m/s²','a = qE/m',acc,acc*1.67e-27,acc/field,acc*field)
        if target=='E':return numeric(f'A {sign}{q} nC charge is {r} cm from P. Field magnitude at P?','N/C','E = k|Q|/r²',e,e*r*.01,e/1e4,e*1000,e*2)
        if target=='Q':return numeric(f'At {r} cm, E = {e:.6g} N/C. Source charge magnitude?','nC','|Q| = Er²/k',q,q*100/r,q*1e4,q/1000)
        if target=='F':return numeric(f'Charges {sign}{q} nC and +{z} μC are {r} cm apart. Force magnitude?','mN','F = k|qQ|/r²',f,f*r*.01,f/1e4,f*1000)
        stem=f'Charges {sign}{q} nC and +{z} μC exert {f:.6g} mN.' if kind=='coulomb' else f'At P, a {sign}{q} nC charge produces {e:.6g} N/C.'
        return numeric(stem+' Find the distance.','cm','r = √(k|qQ|/F)' if kind=='coulomb' else 'r = √(k|Q|/E)',r,r/100,r*r/100,r*100)
    L,i,dt=n()*10,n()/10,n()*5
    if kind=='opposition':
        rising=pick([True,False])
        to_left=rising==(g=='short')
        initial=rng.randint(2,40)
        final=initial+rng.randint(1,10) if rising else rng.randint(1,initial-1)
        way='right' if g=='short' else 'left'
        description=pick([f'Current to the {way} changes from {initial} to {final} mA.',f'An inductor carries {initial} mA toward the {way}. A moment later it carries {final} mA in the same direction.'])
        return result(description+' Which way does the self-induced emf tend to drive current?','','ε = −L ΔI/Δt',
                      ['Left' if to_left else 'Right','Right' if to_left else 'Left','Zero','Depends on L'])
    if kind=='self':
        rate=i/(dt*.001)
        v=L*.001*rate
        if target=='L':return numeric(f'A current change of {i} A in {dt} ms induces |ε| = {v:.6g} V. Find L.','mH','L = |ε|Δt/|ΔI|',L,L*.001,L*1000,L/dt)
        if target=='slope':return numeric(f'L = {L} mH and ε = −{v:.6g} V. Find dI/dt.','A/s','dI/dt = −ε/L',rate,-rate,rate*.001,rate*1000)
        return numeric(f'Current rises by {i} A in {dt} ms through {L} mH. Signed self-induced emf?','V','ε = −L ΔI/Δt',-v,v,-v*1000,-v*.001)
    if kind=='energy':
        u=L*i*i/2
        if target=='I':return numeric(f'A {L} mH coil stores {u:g} mJ. Current magnitude?','A','I = √(2U/L)',i,i/math.sqrt(2),i*i,i*math.sqrt(1000))
        return numeric(f'A {L} mH inductor carries {i:g} A. Stored energy?','mJ','U = LI²/2',u,2*u,u/i,u*.001,u*1000)
    if kind=='loop':
        area,b,R=n()*10,n(),n()
        v=area*1e-4*b/dt
        stem=f'A single loop of area {area} cm² has perpendicular B ({"into" if sign=="×" else "out of"} the page) increasing by {b} mT in {dt} ms. Neglect self-inductance. '
        topology=g.split('-')[0]
        factor={'series':2,'parallel':.5,'mixed':1.5}[topology]
        stem+={'series':'Two equal resistors in series. ','parallel':'Two equal resistors in parallel. ','mixed':'One resistor in series with two in parallel, all equal. '}[topology]
        stem+='Flux links only the main loop. '
        mA=v*1000/(factor*R)
        if target=='resistance':return numeric(stem+f'Total current is {mA:.6g} mA. Find each resistance.','Ω',f'R_eq = {factor}R = A|ΔB|/(IΔt)',R,R*factor,R*1e4,R*.001)
        return numeric(stem+f'R = {R} Ω each. Total induced current magnitude?','mA',f'I = A|ΔB|/(R_eq Δt), R_eq = {factor}R',mA,mA*factor,mA*.001,mA*1e4)
    if kind=='density':
        b=n()*5
        u=(b*.001)**2/(2*MU)
        if target=='B':return numeric(f'Magnetic energy density in air is {u:.6g} J/m³. Find B.','mT','B = √(2μ₀u)',b,b/math.sqrt(2),b*.001,b*b*.001)
        return numeric(f'A long air-core coil produces {b} mT. Magnetic energy density?','J/m³','u = B²/(2μ₀)',u,2*u,u*1e6,u/(b*.001))
    N,A,length=n()*100,n(),n()+30
    x=MU*N*N*A*1e-4/(length*.01)*1000
    stem=f'Long air-core solenoid, {N} turns, cross-section {A} cm². '
    if target=='length':return numeric(stem+f'L = {x:.6g} mH. Length?','cm','ℓ = μ₀N²A/L',length,length/N,length*.01,length*1e4)
    return numeric(stem+f'Length {length} cm. Inductance?','mH','L = μ₀N²A/ℓ',x,x/N,x*1e4,x*.001)

def quantity(t):
    return {'current':'I','inductance':'L','separation':'r'}.get(t,t)

def generate(ch,size,memory=None,seed=None):
    rng=random.Random(seed)
    state={} if memory is None else memory
    if ch==0:
        order=[]
        while len(order)<size:
            block=rng.sample(sorted(PLAN),len(PLAN))
            if order and order[-1]==block[0]:block.reverse()
            order.extend(block)
        batches={c:iter(generate(c,order[:size].count(c),state,rng.getrandbits(48))['questions']) for c in sorted(set(order[:size]))}
        return {'questions':[next(batches[c]) for c in order[:size]],'memory':state}
    m=state.setdefault(str(ch),dict(used=[],last='',history=[],recent=[]))
    rows=PLAN[ch]
    out=[]
    for _ in range(size):
        if len(m['used'])==len(rows):m['used']=[]
        eligible=[v for v in rows if v[0] not in m['used'] and v[0]!=m['last']]
        seen={q['archetype'] for q in out[len(out)//len(rows)*len(rows):]}
        row=rng.choice([v for v in eligible if v[0] not in seen] or eligible)
        kind,targets,_=row
        shapes=['line','triangle','square','ring'] if kind=='superposition' else (['wide','compact'] if ch==22 else ['short','long'])
        if kind=='loop':shapes=[a+'-'+b for a,b in product(('series','parallel','mixed'),('into','out'))]
        if kind=='motion':shapes=['east','west']
        if kind=='direction':shapes=['right','left']
        if ch in chapters.PLAN:shapes=chapters.variants[ch,kind]
        def age(sig):return m['history'][::-1].index(sig) if sig in m['history'] else 999
        def prefix(t):return f'{ch}:{kind}:{t}:'
        def recent(t):return next((i for i,s in enumerate(reversed(m['history'])) if s.startswith(prefix(t))),999)
        cycle=m['history'][-len(m['used']):] if m['used'] else []
        taken={quantity(sig.split(':')[2]) for sig in cycle}
        local={quantity(q['unknown']) for q in out[len(out)//len(rows)*len(rows):]}
        available=[v for v in targets.split() if quantity(v) not in taken]
        candidates=[v for v in available if quantity(v) not in local] or available
        t=max(rng.sample(candidates,len(candidates)),key=recent)
        g=max(rng.sample(shapes,len(shapes)),key=lambda x:age(prefix(t)+x))
        for attempt in range(100):
            q=make(ch,row,t,g,rng)
            if q and (q['text'] not in m['recent'] or attempt>50):break
        if not q:raise ValueError(kind)
        m['last']=kind
        m['used'].append(kind)
        m['history']=(m['history']+[q['question_signature']])[-80:]
        m['recent']=(m['recent']+[q['text']])[-18:]
        out.append(q)
    return {'questions':out,'memory':state}

if __name__=='__main__' and '__file__' in globals():
    import sys
    print(json.dumps(generate(int(sys.argv[1]),int(sys.argv[2])),ensure_ascii=False))
