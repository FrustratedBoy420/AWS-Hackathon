"""Score one ASR's transcripts from a CSV, using the same single-turn contracts.
Input: a CSV with speaker, clip, dataset, case, transcript. Fill in recordings.csv
for one recognizer. Use the same clip IDs for every recognizer you compare.
This only measures the ASR-to-action step with a known prior.
"""
import csv, sys,json, time
from pathlib import Path
from decisions import propose
from run import Cached
from evidence import route
def template():
 with open('recordings.csv','w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp)
  w.writerow(['speaker','clip','dataset','case','transcript','script_for_recording'])
  for name in ['miraaz_fresh','miraaz_halwa']:
   for i,case in enumerate(json.loads(Path(name+'.json').read_text()),1):
    w.writerow(['speaker01',f'{name}-{i:02d}',name,i,'',case['quote']])
def evaluate(rows,cache):
 ids=set();data={n:json.loads(Path(n+'.json').read_text()) for n in ['miraaz_fresh','miraaz_halwa']}
 for row in rows:
  sid,clip,name,num,q=[row[f].strip() for f in ['speaker','clip','dataset','case','transcript']]
  if not sid or not clip or (sid,clip) in ids:raise ValueError('blank or duplicate speaker/clip ID')
  ids.add((sid,clip))
  if int(num)<1:raise ValueError('case IDs start at 1')
  c=data[name][int(num)-1]
  h=c['history'];task='halwa' if name=='miraaz_halwa' else 'onion'
  start=time.perf_counter()
  expected={k:c[k] for k in ['facts','replaces']}
  note=''
  tag=None
  origin='missing'
  if q:
   tag=route(task,h,q)
   origin='rule' if tag is not None else 'model'
   if tag is None:tag=cache.generate(task,[(h,q)])[0]
   try:got,note=propose(task,h,q,tag,origin=='model')
   except (KeyError,TypeError,IndexError,ValueError) as e:got=None;note=str(e)
  else:got=None;note='No transcript, counted as failure'
  yield dict(speaker=sid,clip=clip,dataset=name,case=int(num),transcript=q,tag=tag,source=origin,
             expected=json.dumps(expected),actual=json.dumps(got),exact=int(got==expected),
             note=note,seconds=round(time.perf_counter()-start,4))
def main(key,path,dest):
 from llama_cpp import Llama
 if Path(dest).exists():raise ValueError('Choose a new output name')
 with open(path,encoding='utf-8-sig') as fp:rows=list(csv.DictReader(fp))
 if not rows:raise ValueError('empty input')
 if not any(r['transcript'].strip() for r in rows):raise ValueError('The transcript column is empty')
 llm=Llama(model_path=f'weights/{key}.gguf',n_ctx=768,n_threads=7,n_threads_batch=8,n_batch=512,verbose=False,seed=19)
 out=list(evaluate(rows,Cached(llm,key)))
 with open(dest,'x',newline='',encoding='utf-8-sig') as fp:
  w=csv.DictWriter(fp,list(out[0]));w.writeheader();w.writerows(out)
 print('Exact',sum(r['exact'] for r in out),'of',len(out))
if __name__=='__main__':
 if sys.argv[1:]==['--template']:template()
 else:main(*sys.argv[1:])
