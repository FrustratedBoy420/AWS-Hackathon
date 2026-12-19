"""Replay actual recognizer transcripts from the previous synthetic-speech audit.
Each clip reuses its correct history. The transcript is input, not the typed reference.
"""
from noise_check import CASES
from run import Cached
from decisions import propose
from evidence import route
import sys,csv,json,time
from pathlib import Path

def requests():
 with open('small.csv',encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
 assert len(rows)==48
 for field in ['reference','transcript']:
  for r in sorted(rows,key=lambda x:int(x['phrase'])):
   i=int(r['phrase'])
   h,f,rep=CASES[i-1];task='onion' if i<=9 else 'halwa'
   yield dict(voice=r['voice'],condition=r['condition'],phrase=i,field=field),task,h,r[field],dict(facts=f,replaces=rep)
def collect(key):
 from llama_cpp import Llama
 llm=Llama(model_path=f'weights/{key}.gguf',n_ctx=768,n_threads=7,n_threads_batch=8,n_batch=512,verbose=False,seed=19)
 cache=Cached(llm,key)
 with open(f'stress-{key}.jsonl','w') as fp:
  for ident,task,h,q,_ in requests():
   if route(task,h,q) is not None:continue
   start=time.perf_counter()
   tag,usage=cache.generate(task,[(h,q)])
   elapsed=time.perf_counter()-start
   print(json.dumps(dict(**ident,reply=tag,seconds=elapsed,usage=usage)),file=fp,flush=True)
   print(ident['phrase'],round(elapsed,2),tag,flush=True)

def score(key):
 out=[]
 logs=iter([json.loads(r) for r in Path(f'stress-{key}.jsonl').read_text().splitlines()])
 for ident,task,h,q,expected in requests():
  tag=route(task,h,q)
  use_model=tag is None
  if use_model:
   log=next(logs)
   assert all(log[k]==v for k,v in ident.items())
   tag=log['reply']
  try:got,note=propose(task,h,q,tag,use_model)
  except (ValueError,KeyError,TypeError) as e:got=None;note=str(e)
  out.append(dict(**ident,quote=q,model_used=int(use_model),tag=tag,expected=json.dumps(expected),
                  got=json.dumps(got),exact=int(got==expected),note=note))
 assert next(logs,None) is None
 for field in ('reference','transcript'):
  part=[r for r in out if r['field']==field]
  print(key,field,'exact',sum(r['exact'] for r in part),'/',len(part),'model calls',sum(r['model_used'] for r in part))
  for cond in ['quiet','noise']:
   print(cond,sum(r['exact'] for r in part if r['condition']==cond),'/',len(part)//2)
 with open(f'stress-{key}.csv','w',encoding='utf-8-sig',newline='') as fp:
  wr=csv.DictWriter(fp,list(out[0]));wr.writeheader();wr.writerows(out)
 return out
if __name__=='__main__':
 key=sys.argv[1] if len(sys.argv)>1 else '4b'
 if '--run' in sys.argv:collect(key)
 score(key)
