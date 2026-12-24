"""Adaptive assembler. Slot counts follow the original chapter catalog."""
import random,json,sys
from engine import PLAN,make,quantity
from chapters import variants
import conceptual as theory
import numerical as calc

def pools(ch):
    original=PLAN[ch]
    numeric=[row for row in original if row[0] not in calc.EXCLUDE]
    # 30: steady has a scaling and an induction case; count it as conceptual.
    conceptual=len(original)-len(numeric)
    return numeric+[('linked','linked','')],conceptual

def chapter_slots(ch,size,rng):
    if ch:return [ch]*size
    order=[]
    while len(order)<size:
        batch=rng.sample(sorted(PLAN),len(PLAN))
        if order and batch[0]==order[-1]:batch.reverse()
        order+=batch
    return order[:size]

def choose(options,seen,last,weights,rng,avoid):
    eligible=[x for x in options if x not in seen]
    if not eligible:
        seen.clear()
        eligible=[x for x in options if x!=last] or options
    eligible=[x for x in eligible if x not in avoid] or eligible
    selected=rng.choices(eligible,[1+min(3,max(0,weights.get(k,0))) for k in eligible])[0]
    seen.append(selected)
    return selected

def geometry(ch,k):
    if (ch,k) in variants:return variants[ch,k]
    if k=='loop':return [a+'-'+b for a in ['series','parallel','mixed'] for b in ['into','out']]
    if k=='motion':return ['east','west']
    if k=='superposition':return ['line','ring','square','triangle']
    return ['wide','compact'] if ch==22 else ['short','long']

def oldest(items,history,rng):
    return max(rng.sample(items,len(items)),key=lambda x:history[::-1].index(x) if x in history else 999)

def generate(ch,size,memory=None,seed=None,mode='balanced',performance=None,user_history=None):
    if ch not in [0,*PLAN] or not 1<=size<=100 or mode not in ('balanced','numerical','conceptual'):raise ValueError('Invalid exam settings')
    rng=random.Random(seed)
    memory={} if memory is None else memory
    result=[]
    for c in chapter_slots(ch,size,rng):
        numeric,count=pools(c)
        m=memory.setdefault(str(c),{'history':[],'recent':[],'last':'','used':[]})
        track=m.setdefault('adaptive',{'numerical':[],'conceptual':[],'topics':{},'position':(c-22)%len(PLAN[c]),'targets':[]})
        # Keep the theory count of the original chapter cycle and space it evenly.
        length=len(PLAN[c])
        i=track['position']
        cat=mode
        if mode=='balanced':
            cat='conceptual' if round((i+1)*count/length)>round(i*count/length) else 'numerical'
            track['position']=(i+1)%length
        weights=(performance or {}).get(str(c),{})
        names=list(theory.ANGLES) if cat=='conceptual' else [row[0] for row in numeric]
        session=[q['archetype'] for q in result if q['chapter']==c and q['category']==cat]
        avoid=session[len(session)//len(names)*len(names):]
        k=choose(names,track[cat],m['last'],weights,rng,avoid)
        history=track['topics'].setdefault(k,[])
        if cat=='numerical':
            row=next(z for z in numeric if z[0]==k)
            if len(track[cat])==1:track['targets']=[]
            targets=[x for x in row[1].split() if quantity(x) not in track['targets']] or row[1].split()
            t=oldest(targets,[x[0] for x in history],rng)
            track['targets'].append(quantity(t))
            form=oldest(geometry(c,k),[x[1] for x in history],rng)
        else:
            indexes=list(range(len(theory.MODELS[c])))
            idx=oldest(indexes,[x[0] for x in history],rng)
            t,form=idx,'theory'
        best=None
        for attempt in range(24):
            if cat=='conceptual':q=theory.build(c,k,idx,rng)
            elif k=='linked':q=calc.chain(c,rng,form in ('wide','short','network-parallel'))
            else:q=make(c,row,t,form,rng)
            if not q:continue
            duplicate=q['text'] in m['recent']
            same=q['question_signature'] in m['history'][-3:]
            if best is None or rank>int(duplicate)*2+int(same):
                rank=int(duplicate)*2+int(same)
                best=q
            if not rank:break
        if best is None:raise ValueError((c,k))
        q=best
        q['category']=cat
        q['adaptive']=True
        history.append([t,form]);del history[:-18]
        m['last']=k
        for key,value,limit in [('history',q['question_signature'],80),('recent',q['text'],24)]:
            m[key]=(m[key]+[value])[-limit:]
        if cat=='conceptual' or k=='linked':
            q['solutionSteps']['equations']=theory.equations(q['solutionSteps']['law'])
        result.append(q)
    # Permute answer slots without detaching feedback from its distractor.
    slots=[]
    while len(slots)<size:slots+=rng.sample(range(4),4)
    slots=slots[:size]
    rng.shuffle(slots)
    for q,slot in zip(result,slots):
        old=q['answer']
        for items in (q['options'],q['solutionSteps']['feedback']):
            items[old],items[slot]=items[slot],items[old]
        q['answer']=slot
    exam=dict(questions=result,memory=memory)
    if user_history is not None and mode!='numerical':
        from predictive import fill_exam
        return fill_exam(exam,user_history)
    return exam

if __name__=='__main__':
    print(json.dumps(generate(int(sys.argv[1]),int(sys.argv[2]),mode=sys.argv[3] if len(sys.argv)>3 else 'balanced'),ensure_ascii=False))
