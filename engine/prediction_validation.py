import json, re
from fractions import Fraction

def validate(q):
    raw=json.dumps(q,allow_nan=False,ensure_ascii=False)
    if re.search(r'\b(?:nan|infinity|inf)\b',raw,re.I):
        raise ValueError('nonfinite')
    def key(s):
        s=' '.join(s.lower().split())
        if not s: raise ValueError('blank')
        try: return Fraction(s)
        except ValueError: return s
    if len(q['options'])!=4 or len(set(map(key,q['options'])))!=4:
        raise ValueError('ambiguous choices')
    i=q['answer']
    if type(i)!=int or not 0<=i<4 or [j for j,x in enumerate(q['solutionSteps']['feedback']) if not x]!=[i]:
        raise ValueError('invalid key')
    return q
