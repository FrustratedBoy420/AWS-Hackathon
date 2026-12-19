import unittest,csv
from unittest.mock import Mock
from kitchen import DEMO,Session,propose_onions
from replay import evaluate
class Tests(unittest.TestCase):
 def setUp(self):
  self.s=Session()
  self.addCleanup(self.s.close)
 def test_correction(self):
  s=self.s
  for i,q in enumerate(DEMO,1):
   e=propose_onions(s,q)
   self.assertIsNotNone(e)
   state=s.apply(e)
   if i==6:
    self.assertEqual(e['replaces'],{'gravy_form':'t5'})
    self.assertNotIn('garnish',state['recomputed'])
  self.assertEqual(s.state['portions'],{'gravy':3,'garnish':1})
  self.assertEqual(s.state['gravy_form'],'cubes')
  self.assertEqual(s.state['garnish_cut'],'thin slices')
  self.assertEqual(s.state['blend'],'done')
 def test_no_writes_until_approval(self):
  m=Mock(return_value='slices')
  prop=propose_onions(self.s,'Woh lambe wale the.',m)
  m.assert_called_once()
  self.assertEqual(prop['facts'],{'gravy_form':'slices'})
  self.assertEqual(len(self.s.events),0)
  self.s.apply(propose_onions(self.s,DEMO[0]))
  with self.assertRaises(ValueError):self.s.apply(prop)
 def test_skip(self):
  self.assertIsNone(propose_onions(self.s,'Kya chaar pyaaz the?'))
 def test_missing_transcript(self):
  with open('recordings.csv',encoding='utf-8-sig') as fp:rows=list(csv.DictReader(fp))
  self.assertEqual(len(rows),46)
  self.assertEqual(sum(r['exact'] for r in evaluate(rows,None)),0)
 def test_mixed(self):
  with open('recordings.csv',encoding='utf-8-sig') as fp:rows=list(csv.DictReader(fp))
  for r in rows:r['transcript']=r['script_for_recording']
  stub=Mock();stub.generate.return_value=('skip',{})
  replay=list(evaluate(rows,stub))
  self.assertEqual(len(replay),46)
  self.assertEqual(sum(x['exact'] for x in replay),37)
if __name__=='__main__':unittest.main()
