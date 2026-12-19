import unittest
from halwa import Halwa,DEMO,propose_halwa
class Winter(unittest.TestCase):
 def test_correction_and_late_cue(self):
  s=Halwa()
  for i,q in enumerate(DEMO,1):
   p=propose_halwa(s,q)
   if i==3:self.assertEqual(p['replaces'],{'ghee_spoons':'t2'})
   if i==5:self.assertEqual(p['replaces'],{})
   snap=s.apply(p)
   self.assertEqual(snap,s.apply(p))
   if i==4:self.assertIn('Milk planned, still unconfirmed.',snap['steps'])
  self.assertEqual(s.facts['ghee_spoons'],2.5)
  self.assertEqual(snap['sources']['milk_cue'],'t6')
  self.assertTrue(snap['steps'][2].startswith('Before milk'))
  self.assertEqual(snap['steps'][3],'Milk added.')
  self.assertIsNone(snap['question'])
 def test_stale(self):
  s=Halwa();old=propose_halwa(s,DEMO[1])
  s.apply(propose_halwa(s,DEMO[0]))
  with self.assertRaises(ValueError):s.apply(old)
 def test_typed(self):
  s=Halwa()
  for name,val in [('milk_stage','maybe'),('milk_cue','looks right'),('carrots_kg',False),('sugar_added','yes')]:
   with self.assertRaises(ValueError):s.apply(dict(id='t1',base=0,quote='x',facts={name:val},replaces={}))
   self.assertEqual(s.facts,{})
