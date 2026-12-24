"""Session state travels with the caller. Times are seconds, timestamps Unix ms."""
import json, time, random, hashlib, math
from prediction_validation import validate
from prediction_models import MODELS, ANGLES, build

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,allow_nan=False).encode()).hexdigest()

def now(): return int(time.time()*1000)

def predict_next_concept(user_history, available_concepts):
    records=user_history.get('records',{})
    total=sum(x.get('correct',0) for x in records.values())
    baseline=sum(x.get('correct_time',0) for x in records.values())/max(total,1) or 30
    ranked=[]
    t=now()
    for cid in available_concepts:
        if cid==user_history.get('last'): continue
        s=records.get(cid,{})
        n,c=s.get('attempts',0),s.get('correct',0)
        gap=max(0,t-s.get('last_seen_timestamp',0))/86400000
        parts={'تغطية مفهوم جديد':4 if not n and not s else 0,
               'مراجعة بعد أخطاء سابقة':2*(n-c)/(n+2),
               'وقت الإجابات الصحيحة أطول من متوسطك':min(1,max(0,s.get('correct_time',0)/max(c,1)/baseline-1)),
               'حان وقت المراجعة':min(2,gap/(1+c/2)) if s else 0,
               'تنويع التدريب':.3/(1+n)}
        score=sum(parts.values())/(1+user_history.get('counts',{}).get(cid,0)*.45)
        ranked.append((score,random.random(),cid,max(parts,key=parts.get)))
    if not ranked: raise ValueError('no eligible concept')
    score,_,cid,why=max(ranked)
    return cid,why,score

def predict_and_generate_concept(chapter_id,user_history):
    h=dict(user_history)
    ids=[k for k in MODELS if k.startswith(str(chapter_id)+'.')]
    cid,why,score=predict_next_concept(h,ids)
    records=h['records']=dict(h.get('records',{}))
    s=dict(attempts=0,correct=0,avg_time=0,correct_time=0,last_seen_timestamp=0)
    s.update(records.get(cid,{}))
    previous=s.get('last_angle_used')
    pool=[a for a in ANGLES if a!=previous and a not in s.get('cycle',[])]
    if not pool:
        pool=[a for a in ANGLES if a!=previous]
        s['cycle']=[]
    seen=set(h.get('seen',[]))
    prompts=set(h.get('prompts',[]))
    for _ in range(128):
        angle=random.choice(pool)
        q=build(random,cid,angle)
        variant=digest(q['params'])
        sig=f'{cid}:{angle}:{variant}'
        prompt=digest([q['text'],q['diagram']])
        if sig not in seen and prompt not in prompts: break
    else: raise RuntimeError('variant pool exhausted')
    q.update(concept_id=cid,angle_type=angle,variant_params_hash=variant,question_signature=sig)
    s.update(last_seen_timestamp=now(),last_angle_used=angle,cycle=s.get('cycle',[])+[angle])
    records[cid]=s
    counts=dict(h.get('counts',{}))
    counts[cid]=counts.get(cid,0)+1
    h.update(last=cid,seen=[*h.get('seen',[]),sig],prompts=[*h.get('prompts',[]),prompt],counts=counts,pending=[sig,q['answer']])
    return dict(question=q,reason_selected=why,priority=score,user_history=h)

def record_answer(user_history,signature,choice,elapsed):
    h=dict(user_history)
    pending=h.pop('pending',None)
    if not pending or pending[0]!=signature or choice not in range(4) or not math.isfinite(elapsed) or elapsed<0:
        raise ValueError('invalid or stale response')
    records=h['records']=dict(h['records'])
    s=records[h['last']]=dict(records[h['last']])
    s['attempts']+=1
    s['avg_time']+=(elapsed-s['avg_time'])/s['attempts']
    if choice==pending[1]:
        s['correct']+=1
        s['correct_time']+=elapsed
    return dict(user_history=h)

def dispatch(action=None,**args):
    if action=='predict': return predict_and_generate_concept(**args)
    if action=='answer': return record_answer(**args)
    from adaptive import generate
    return generate(**args)
