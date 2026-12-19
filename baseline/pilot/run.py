import sys,time,random,json
from pathlib import Path
from decisions import infer
SETS=[('familiar','onion',10),('miraaz_fresh','onion',10),('miraaz_halwa','halwa',8)]
def batches():
 for name,task,n in SETS:
  rows=json.loads(Path(name+'.json').read_text())
  order=list(range(len(rows)))
  random.Random(713).shuffle(order)
  for start in range(0,len(rows),n):
   ids=order[start:start+n]
   yield name,task,ids,[(rows[i]['history'],rows[i]['quote']) for i in ids]
def main(key):
 from llama_cpp import Llama
 llm=Llama(model_path=f'weights/{key}.gguf',n_ctx=2048,n_threads=7,n_threads_batch=8,n_batch=512,verbose=False,seed=19)
 print(key,'loaded',flush=True)
 with open(key+'.jsonl','w') as fp:
  for name,task,ids,rows in batches():
   start=time.perf_counter()
   result,usage=infer(llm,key,task,rows)
   dur=time.perf_counter()-start
   print(name,len(result.splitlines()),round(dur,2),usage,flush=True)
   print(json.dumps(dict(name=name,task=task,ids=ids,reply=result,seconds=dur,usage=usage),ensure_ascii=False),file=fp,flush=True)
if __name__=='__main__':main(sys.argv[1])
