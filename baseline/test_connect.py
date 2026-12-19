from concurrent.futures import Future
from unittest.mock import Mock
import unittest
from connect import pipeline
def complete(text):
 f=Future()
 f.set_result(text)
 return f
class Integration(unittest.TestCase):
 def test_serial_read(self):
  w=Mock()
  w.feed.side_effect=[[complete('a')],[],[complete('b')]]
  w.stop.return_value=[complete('c')]
  self.assertEqual(list(pipeline([b'x',b'y',b'z'],w)),['a','b','c'])
  w.stop.assert_called_once_with(wait=False)
 def test_still_flushes_after_capture_error(self):
  def error():
   yield b'a'
   raise RuntimeError('gap')
  w=Mock();w.feed.return_value=[];w.stop.return_value=[]
  with self.assertRaisesRegex(RuntimeError,'gap'):list(pipeline(error(),w))
  w.stop.assert_called_once()
