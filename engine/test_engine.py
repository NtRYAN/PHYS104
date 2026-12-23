import unittest
from engine import generate,PLAN,quantity
from xml.etree import ElementTree as ET
class TestEngine(unittest.TestCase):
    def test_cycles(self):
        for ch,rows in PLAN.items():
            memory={}
            batch=[]
            for i in range(50):
                batch.extend(generate(ch,30,memory,seed=i)['questions'])
            for start in range(0,len(batch),len(rows)):
                block=batch[start:start+len(rows)]
                for key in ('archetype','unknown'):
                    self.assertEqual(len(set(quantity(q[key]) for q in block)),len(block))
            for q in batch:
                self.assertEqual(4,len(set(q['options'])))
                self.assertIn(q['options'][q['answer']],q['explanation'])
                self.assertEqual(q['question_signature'],':'.join(str(q[k]) for k in ('chapter','archetype','unknown','geometry')))
                ET.fromstring(q['diagram'])
    def test_units(self):
        for q in generate(31,100,seed=2)['questions']:
            if q['unknown']=='emf':
                import re
                i,t,l=map(float,re.findall(r'[0-9.]+(?= (?:A|ms|mH))',q['text']))
                self.assertAlmostEqual(float(q['options'][q['answer']].split()[0]),-i*l/t,delta=.001*i*l/t)
if __name__=='__main__':unittest.main()
