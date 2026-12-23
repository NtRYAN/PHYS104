import unittest
from engine import PLAN,generate

class TutorTests(unittest.TestCase):
    def test_all_targets_and_shuffles(self):
        for ch,rows in PLAN.items():
            cases=set()
            for q in generate(ch,150,seed=309)['questions']:
                s=q['solutionSteps']
                cases.add((q['archetype'],q['unknown']))
                self.assertTrue(s['why'] and s['givens'] and s['lines'])
                self.assertEqual(len(s['feedback']),4)
                for i,feedback in enumerate(s['feedback']):
                    self.assertEqual(bool(feedback),i!=q['answer'])
                if 'equations' in s:self.assertTrue(s['substitution'])
            self.assertEqual(cases,{(k,t) for k,targets,_ in rows for t in targets.split()})

    def test_coulomb(self):
        for q in generate(22,100,seed=13)['questions']:
            if q['unknown']!='F':continue
            s=q['solutionSteps']
            self.assertIn('frac',s['equations'][0])
            self.assertEqual(len(s['conversions']),3)
            val=float(q['options'][q['answer']].split()[0])
            for i,opt in enumerate(q['options']):
                if abs(float(opt.split()[0])/val-.0001)<1e-7:
                    self.assertIn('بالسم',s['feedback'][i][0])

if __name__=='__main__':unittest.main()


