import unittest
from simulate import simulate
from math import isfinite
class Lab(unittest.TestCase):
    def test_normal_and_fault(self):
        safe=simulate()
        self.assertFalse(safe['events'])
        self.assertLess(max(x['power_W'] for x in safe['frames']),.25)
        data=simulate(56)
        e=data['events']
        self.assertTrue(2<e['overload']<e['smoke']<e['open']<6)
        self.assertEqual(len(data['frames']),360)
        self.assertEqual(len(data['scope']),14400)
        for n,f in enumerate(data['frames']):
            self.assertEqual(f['frame'],n+1)
            self.assertAlmostEqual(data['scope'][n*40][1],f['voltage_V'],places=5)
            self.assertTrue(f['voltage_V']>=0 and f['current_A']>=0 and f['led_A']>=0)
            self.assertTrue(0<=f['glow']<=1)
            self.assertTrue(f['phase_deg'] is None or abs(f['phase_deg'])<=180)
            if f['time_s']>e['open']+.001:self.assertEqual(f['led_A'],0)
    def test_kcl(self):
        # Backward Euler residual at every integration step, rounded source data.
        d=simulate(18,rate=2400,duration=.25,step=0)
        for prev,row in zip(d['scope'],d['scope'][1:]):
            u,v,i,j=row
            self.assertAlmostEqual(.0001*2400*(v-prev[1]),i-j,delta=1.5e-6)
            if i>1e-5:self.assertAlmostEqual(.1*2400*(i-prev[2])+12.6*i+v+.68,u,delta=.0003)
    def test_time_refinement(self):
        low,high=[simulate(56,rate=r) for r in [24000,48000]]
        for key in ['smoke','open']:
            self.assertLess(abs(low['events'][key]-high['events'][key]),.025)
        self.assertTrue(all(isfinite(v) for row in high['scope'] for v in row))
if __name__=='__main__':unittest.main()
