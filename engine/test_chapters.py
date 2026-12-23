import unittest, re, math
from engine import PLAN, generate
from chapters import variants

class Physics(unittest.TestCase):
    def test_mixed(self):
        memory={}
        for seed in range(12):
            qs=generate(0,30,memory,seed)['questions']
            for start in (0,11):
                self.assertEqual({q['chapter'] for q in qs[start:start+11]},set(range(22,33)))
        self.assertEqual(len(memory),11)

    def test_drawings(self):
        for c in range(22,33):
            if c in (22,31):continue
            qs=generate(c,100,seed=33)['questions']
            for k,_,_ in PLAN[c]:
                self.assertEqual({q['geometry'] for q in qs if q['archetype']==k},set(variants[c,k]))
            for q in qs:
                self.assertNotRegex(q['diagram'],r'NaN|Infinity|undefined')
                self.assertTrue(q['slides'])

    def test_recalculate(self):
        checked=set()
        for c in [23,24,25,26,27,28,29,30,32]:
            for q in generate(c,150,seed=11)['questions']:
                k=q['archetype']
                text=q['text']
                numbers=[float(x) for x in re.findall(r'(?<!\w)[0-9]+(?:\.[0-9]+)?',text)]
                if k=='sphere':
                    r,b,h=numbers[:3]
                    value=9*b/(r/100)**2/h
                elif k=='uniform' and q['unknown']=='deltaV':
                    value=-numbers[0]*numbers[1]/100
                elif k=='stored':
                    value=numbers[0]*numbers[1]**2/2
                elif k=='thermal':
                    value=numbers[1]*(1+.004*(numbers[2]-20))
                elif k=='divider':
                    a,b,d=numbers[:3]
                    value=d/(a+b)*b
                elif k=='hand':
                    g=q['geometry']
                    up=(('east' in g)==('in' in g))==('proton' in text)
                    self.assertEqual(q['options'][q['answer']],'Up' if up else 'Down')
                    checked.add(c)
                    continue
                elif k=='parallel':
                    i,j,d=numbers[:3]
                    value=2e-7*i*j/(d*.01)*1e6
                elif k=='dissipation':
                    length,B,speed,R=numbers[:4]
                    value=1000*(B*speed*length/100)**2/R
                elif k=='impedance':
                    a,b,d=numbers[:3]
                    value=math.hypot(a,b-d)
                else:continue
                self.assertAlmostEqual(float(q['options'][q['answer']].split()[0]),value,delta=.00051*abs(value))
                checked.add(c)
        self.assertEqual(len(checked),9)
if __name__=='__main__':unittest.main()
