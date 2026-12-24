import unittest, json, random, math
from pathlib import Path
from fractions import Fraction
from xml.etree import ElementTree
from predictive import (predict_and_generate_concept, predict_next_concept,
                        record_answer, validate, ANGLES, MODELS, build, now)

class PredictTests(unittest.TestCase):
    def test_resonance_curve(self):
        from ac_resonance import resonance
        for q in range(2,8):
            svg=ElementTree.fromstring('<svg>'+resonance(300*q,q)+'</svg>')
            points=[tuple(map(float,p.split(','))) for p in svg.find('polyline').get('points').split()]
            self.assertEqual(min(points,key=lambda p:p[1]),(256,24))
            markers={t.text:float(t.get('x')) for t in svg.findall('text') if t.text in ('A','B','C')}
            self.assertAlmostEqual((markers['C']-markers['A'])/210,1/q)
            for key in ('A','C'):
                x=markers[key]
                (a,b),(c,d)=next((p,s) for p,s in zip(points,points[1:]) if p[0]<=x<=s[0])
                self.assertAlmostEqual(b+(d-b)*(x-a)/(c-a),76,delta=.15)

    def test_series_svg(self):
        import math
        r=random.Random(32)
        for key in ('phase','impedance','power'):
            orders=set()
            for _ in range(160):
                q=build(r,'32.'+key,'vector')
                labels=ElementTree.fromstring(q['diagram']).findall('.//text')
                values={t.text.split()[0]:int(t.text.split()[1]) for t in labels}
                orders.add(tuple(values))
                gap=values['XL']-values['XC']
                z=math.hypot(values['R'],gap)
                answer=q['options'][q['answer']]
                if key=='phase':
                    self.assertEqual(answer,'lags' if gap>0 else 'leads' if gap<0 else 'in phase')
                else:
                    self.assertAlmostEqual(float(Fraction(answer)),z if key=='impedance' else values['R']/z)
            self.assertEqual(len(orders),6)

    def test_ac_phasors(self):
        import re
        r=random.Random(320)
        for key,offset in [('resistor',0),('inductor',-1),('capacitor',1)]:
            for _ in range(100):
                q=build(r,'32.'+key,'vector')
                svg=ElementTree.fromstring(q['diagram'])
                path=next(t for t in svg.findall('.//path') if t.get('stroke')=='#f2ff00')
                x,y,u,v=map(int,re.findall(r'\d+',path.get('d')))
                angle=0 if u>x else 2 if u<x else 1 if v<y else 3
                reference=svg.findall('.//text')[-1].text
                result=(angle+(offset if reference=='V' else -offset))%4
                self.assertEqual(q['options'][q['answer']],['right','up','left','down'][result])

    def test_induction_plot(self):
        r=random.Random(31)
        modes=set()
        for key in ('emf','ramp','measure','energy'):
            for _ in range(150):
                q=build(r,'31.'+key,'vector')
                svg=ElementTree.fromstring(q['diagram'])
                a,b,ms=[int(t.text) for t in svg.findall('.//text')[2:5]]
                answer=q['options'][q['answer']]
                if key=='energy':
                    self.assertEqual(answer,'equal' if a*a==b*b else 'higher' if b*b>a*a else 'lower')
                elif key=='measure':
                    self.assertEqual(Fraction(q['text'].split()[3]),-Fraction(answer)*(b-a)/ms)
                else:
                    modes.add((b>a)-(b<a))
                    L=int(q['text'].split()[2])
                    self.assertEqual(Fraction(answer),Fraction(L*(a-b),ms))
        self.assertEqual(modes,{-1,0,1})

    def test_coil_geometry(self):
        r=random.Random(314)
        for key in ('turns','area','stretch','density'):
            for _ in range(100):
                q=build(r,'31.'+key,'vector')
                coils=ElementTree.fromstring(q['diagram']).findall('.//ellipse')
                counts=[sum(int(t.attrib['cy'])==y for t in coils) for y in (38,118)]
                ratio=counts[1]**2/(counts[0]**2*int(q['text'].split('B is ')[1].split()[0]))
                self.assertEqual(q['options'][q['answer']],'B' if ratio>1 else 'A')

    def test_ampere_path(self):
        r=random.Random(29)
        for _ in range(200):
            q=build(r,'29.ampere','vector')
            svg=ElementTree.fromstring(q['diagram'])
            labels=svg.findall('.//text')
            sense=1 if svg.find('.//path').attrib['d'].startswith('M170 ') else -1
            inside=sum((1 if sym.text=='•' else -1)*int(num.text.split()[0])
                       for sym,num in zip(labels[::2],labels[1::2]) if abs(int(sym.attrib['x'])-195)<65)
            self.assertEqual(int(q['options'][q['answer']]),sense*inside)

    def test_dc_topology(self):
        r=random.Random(27)
        for key in ('series','parallel','mixed'):
            for _ in range(120):
                q=build(r,'27.'+key,'vector')
                rows={}
                for symbol in ElementTree.fromstring(q['diagram']).findall('.//polyline'):
                    y=symbol.attrib['points'].split()[0].split(',')[1]
                    rows[y]=rows.get(y,0)+1
                resistance=int(q['text'].split()[3])
                conductance=sum(Fraction(1,count*resistance) for count in rows.values())
                self.assertEqual(1/conductance,Fraction(q['options'][q['answer']]))

    def test_field_svg_cross_product(self):
        import re
        r=random.Random(28)
        for key in ('force','radius','wire','selector','cross','spectrum','analyzer'):
            for _ in range(120):
                q=build(r,'28.'+key,'vector')
                scene=ElementTree.fromstring(q['diagram'])
                bz=-1 if scene.find('.//text').text=='×' else 1
                x,y,u,v=map(int,re.findall(r'\d+',scene.find('.//path').attrib['d']))
                vx,vy=u-x,y-v
                factor=-1 if '−q' in q['text'] else 1
                if key in ('selector','analyzer'): factor=-1
                fx,fy=factor*vy*bz,-factor*vx*bz
                expected='right' if fx>0 else 'left' if fx<0 else 'up' if fy>0 else 'down'
                self.assertEqual(q['options'][q['answer']],expected)

    def test_network_from_svg(self):
        import re
        r=random.Random(104)
        for key in ('series','parallel','mixed'):
            for _ in range(80):
                q=build(r,'25.'+key,'vector')
                paths=ElementTree.fromstring(q['diagram']).findall('.//path')
                plates={}
                for path in paths:
                    x,y,u,v=map(float,re.findall(r'[0-9.]+',path.attrib['d']))
                    if x==u and v-y==24:
                        plates[y]=plates.get(y,0)+1
                self.assertTrue(plates)
                c=int(q['text'].split()[3])
                equivalent=sum(Fraction(2*c,count) for count in plates.values())
                self.assertEqual(equivalent,Fraction(q['options'][q['answer']]))

    def test_slopes(self):
        r=random.Random(27)
        for key in ('flow','ohm','local'):
            checks=0
            for _ in range(100):
                q=build(r,'26.'+key,'vector')
                if 'straight segment' not in q['text']: continue
                labels=ElementTree.fromstring(q['diagram']).findall('.//text')
                x,y=map(int,[labels[2].text,labels[3].text])
                self.assertEqual(Fraction(y,x),Fraction(q['options'][q['answer']]))
                checks+=1
            self.assertGreater(checks,20)

    def test_models(self):
        r=random.Random(260)
        for cid,m in MODELS.items():
            unique=set()
            for angle in ANGLES:
                for _ in range(100):
                    q=build(r,cid,angle)
                    ElementTree.fromstring(q['diagram'])
                    params=q['params']
                    unique.add((angle,json.dumps(params)))
                    value=q['options'][q['answer']]
                    if angle in ('graph','scale','trap'):
                        x=params['x']
                        y=next(k for k in m['axes'] if k!=x)
                        expected=Fraction(params['a'])**m['axes'][x]*Fraction(params['b'])**m['axes'][y]
                        if angle=='trap':
                            value=params['claim'] if value=='Agree' else value.split()[-1]
                        self.assertEqual(Fraction(value),expected)
            self.assertGreater(len(unique),300,cid)

    def test_sessions(self):
        from jsonschema import Draft202012Validator
        schema=json.loads(Path(__file__).with_name('prediction.schema.json').read_text('utf8'))
        check=Draft202012Validator(schema)
        random.seed(89)
        for ch in range(22,33):
            h={}
            prompts=set()
            for i in range(600):
                result=predict_and_generate_concept(ch,h)
                if i<15 or i%100==0: check.validate(result)
                q=result['question']
                sig=q['question_signature']
                cid=q['concept_id']
                self.assertNotIn(sig,h.get('seen',[]))
                self.assertNotEqual(cid,h.get('last'))
                s=h.get('records',{}).get(cid,{})
                self.assertNotEqual(s.get('last_angle_used'),q['angle_type'])
                self.assertNotIn((q['text'],q['diagram']),prompts)
                prompts.add((q['text'],q['diagram']))
                h=record_answer(result['user_history'],sig,i%4,5+i%30)['user_history']
                with self.assertRaises(ValueError): record_answer(h,sig,0,2)
            self.assertEqual(len(h['records']),13)
            self.assertEqual(sum(s['attempts'] for s in h['records'].values()),600)

    def test_priority(self):
        a=dict(attempts=10,correct=10,correct_time=100,last_seen_timestamp=now())
        for change in [dict(correct=1,correct_time=10),dict(correct_time=600),dict(last_seen_timestamp=1)]:
            h={'records':{'a':a,'b':{**a,**change}}}
            self.assertEqual(predict_next_concept(h,['a','b'])[0],'b')
            self.assertEqual(predict_next_concept(h,['a','b','c'])[0],'c')

    def test_bad_values(self):
        q=build(random,'22.point','scale')
        for v in [math.nan,math.inf,'NaN','Infinity']:
            with self.assertRaises(ValueError): validate(dict(q,bad=v))
        with self.assertRaises(ValueError): validate(dict(q,options=['0.5','1/2','2','3']))
