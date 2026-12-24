import unittest
from adaptive import generate, PLAN
from predictive import MODELS, now


class ExamPrediction(unittest.TestCase):
    def test_exact_slots_and_memory(self):
        for chapter in [0,*PLAN]:
            for mode in ['balanced','conceptual','numerical']:
                before,after,h={},{},{}
                for size in (5,10,15,20,30):
                    base=generate(chapter,size,before,seed=size,mode=mode)
                    exam=generate(chapter,size,after,seed=size,mode=mode,user_history=h)
                    self.assertEqual(before,after)
                    for slot,q in zip(base['questions'],exam['questions'],strict=True):
                        for key in ('chapter','category','archetype','answer'):
                            self.assertEqual(slot[key],q[key])
                        if slot['category']=='numerical':
                            self.assertEqual(slot,q)
                            continue
                        self.assertTrue(q['concept_id'].startswith(str(q['chapter'])+'.'))
                        self.assertTrue(q['reason_selected'])
                        self.assertEqual([i for i,f in enumerate(q['solutionSteps']['feedback']) if not f],[q['answer']])
                        self.assertNotIn(q['question_signature'],h.get('seen',[]))
                    h.update(exam.get('reservations',{}))
                    self.assertEqual(len(h.get('seen',[])),len(set(h.get('seen',[]))))

    def test_weakness_within_slot(self):
        for chapter in PLAN:
            records={k:dict(attempts=10,correct=10,correct_time=100,last_seen_timestamp=now())
                     for k in MODELS if k.startswith(str(chapter)+'.')}
            weak=next(iter(records))
            records[weak].update(correct=0,correct_time=0)
            exam=generate(chapter,5,mode='conceptual',user_history={'records':records})
            self.assertEqual(exam['questions'][0]['concept_id'],weak)
            self.assertNotEqual(exam['questions'][1]['concept_id'],weak)
