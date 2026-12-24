import unittest,random
from xml.etree import ElementTree as ET
from engine import generate as old,PLAN
from adaptive import generate,pools
import conceptual as theory

class Adaptive(unittest.TestCase):
    def test_distribution(self):
        for size in (5,10,15,20,30):
            for seed in range(5):
                before=old(0,size,seed=seed)['questions']
                after=generate(0,size,seed=seed,performance={'22':{'linked':3}})['questions']
                self.assertEqual([q['chapter'] for q in before],[q['chapter'] for q in after])
        for ch in PLAN:
            rows,quota=pools(ch)
            self.assertTrue(5<=len(rows)<=8)
            qs=generate(ch,len(PLAN[ch]),seed=8)['questions']
            self.assertEqual(sum(q['category']=='conceptual' for q in qs),quota)
    def test_cycles(self):
        for c in PLAN:
            for mode in ('conceptual','numerical'):
                memory={}
                expected=set(theory.ANGLES if mode=='conceptual' else [row[0] for row in pools(c)[0]])
                batch=[]
                for seed in range(8):
                    batch.extend(generate(c,15,memory,seed,mode)['questions'])
                for i in range(0,len(batch)-len(expected)+1,len(expected)):
                    self.assertEqual({q['archetype'] for q in batch[i:i+len(expected)]},expected)
                for q in batch:
                    ET.fromstring(q['diagram'])
                    self.assertEqual(len(set(q['options'])),4)
                    s=q['solutionSteps']
                    self.assertTrue(s['equations'])
                    self.assertEqual([i for i,a in enumerate(s['feedback']) if not a],[q['answer']])
    def test_priorities(self):
        def count(w):
            return sum(generate(28,1,seed=i,mode='conceptual',performance={'28':{'ranking':w}})['questions'][0]['archetype']=='ranking' for i in range(250))
        self.assertGreater(count(3),count(0)*1.5)
    def test_direction(self):
        for i in range(100):
            q=theory.direction(28,random.Random(i))
            x=1 if '→' in q['text'] else -1
            z=-1 if ', ×.' in q['text'] else 1
            charge=1 if 'positive ion' in q['text'] else -1
            self.assertEqual(q['options'][q['answer']], 'Up' if -charge*x*z>0 else 'Down')
    def test_ranks(self):
        for c in PLAN:
            for i in range(50):
                q=theory.build(c,'ranking',i%len(theory.MODELS[c]),random.Random(i))
                scores={s[0]:theory.F(s.split(' = ')[-1]) for s in q['solutionSteps']['lines']}
                self.assertEqual(len(scores),len(set(scores.values())))
                self.assertEqual(q['options'][q['answer']],' > '.join(sorted(scores,key=scores.get,reverse=True)))
if __name__=='__main__':unittest.main()

