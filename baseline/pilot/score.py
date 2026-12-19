"""Read the three model logs and recompute every score. Use Python 3.11+. No network or LLM needed."""
from pathlib import Path
from decisions import propose
from run import batches
import csv,hashlib,json,sys
KEYS=['4b','gemma','9b']
def js(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def check():
 for line in Path('freeze.txt').read_text().splitlines():
  sha,f=line.split()
  assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==sha, f
def score(key):
 logs=[json.loads(x) for x in Path(key+'.jsonl').read_text().splitlines()]
 assert len(logs)==len(list(batches()))
 rows=[]
 for rec,(name,task,ids,queries) in zip(logs,batches()):
  assert (rec['name'],rec['task'],rec['ids'])==(name,task,ids)
  cases=json.loads(Path(name+'.json').read_text())
  lines=rec['reply'].splitlines()
  for j,i in enumerate(ids):
   c=cases[i]
   want={k:c[k] for k in ['facts','replaces']}
   kind=('correction' if c['replaces'] else 'update' if c['facts'] else 'no-op')
   tag=lines[j][len(str(j+1))+1:].strip() if j<len(lines) and lines[j].startswith(str(j+1)+' ') else '!bad line'
   one=dict(model=key,dataset=name,case=i+1,kind=kind,quote=c['quote'],expected=js(want),tag=tag)
   for col,guard in [('action',False),('screened',True)]:
    try:
     got,note=propose(task,c['history'],c['quote'],tag,guard)
     one[col]=js(got);one[col+'_exact']=int(got==want)
    except (KeyError,TypeError,IndexError,ValueError) as e:
     one[col]='invalid';one[col+'_exact']=0;note=repr(e)
    if guard:one['note']=note
   rows.append(one)
 return sorted(rows,key=lambda r:(r['dataset'],r['case']))
def main(keys):
 check()
 out=[]
 for key in keys:
  rr=score(key);out+=rr
  fresh=[x for x in rr if x['dataset']!='familiar']
  for name,subset in [(k,[x for x in rr if x['dataset']==k]) for k in ['familiar','miraaz_fresh','miraaz_halwa']]+[('new',fresh)]+[(k,[x for x in fresh if x['kind']==k]) for k in ['update','no-op','correction']]:
   print(key,name,len(subset),'action',sum(x['action_exact'] for x in subset),'screened',sum(x['screened_exact'] for x in subset))
 if keys==KEYS:
  with open('results.csv','w',newline='',encoding='utf-8-sig') as fp:
   writer=csv.DictWriter(fp,list(out[0]));writer.writeheader();writer.writerows(out)
if __name__=='__main__':main(sys.argv[1:] or KEYS)
