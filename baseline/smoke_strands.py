"""Real local Strands + Qwen smoke test. Both the fallback action and question use the model."""
from kitchen import Session,propose_onions,llm_action,ask_with_strands,DEMO
from halwa import Halwa,DEMO as WINTER,propose_halwa
from local_agent import extract
import time
s=Session()
try:
 for q in DEMO[:3]:s.apply(propose_onions(s,q))
 start=time.perf_counter()
 question=ask_with_strands(s.snapshot())
 print('Strands question',question,'seconds',round(time.perf_counter()-start,2),flush=True)
 assert question in ['Birista ke liye pyaaz kaise kaate the?','Gravy mein pyaaz daalne se pehle kaate the ya paste banaya tha?']
finally:s.close()
w=Halwa()
for q in WINTER[:5]:w.apply(propose_halwa(w,q))
q='Meri nishani ye hai ki doodh daalne se pehle gajar ekdum naram ho jaye.'
start=time.perf_counter()
event=propose_halwa(w,q,llm_action)
print('Strands cue',event,'seconds',round(time.perf_counter()-start,2),flush=True)
assert event and event['title']=='Local Qwen' and event['facts']=={'milk_cue':'softened'}
print(w.apply(event)['steps'])
