"""Ablation of the independently written evidence rules. No edits to model logs."""
import csv,json,sys,hashlib
from pathlib import Path
from score import KEYS,check,score,js
from decisions import propose
from evidence import route

def hybrid_row(row,case):
 task='halwa' if row['dataset']=='miraaz_halwa' else 'onion'
 h,q=case['history'],case['quote']
 raw=route(task,h,q)
 expected=json.loads(row['expected'])
 row['rule']=raw or ''
 row['source']='rule' if raw is not None else 'model'
 # One frozen rule policy for every checkpoint. No extra checks on rule-driven facts.
 if raw is None:
  row['rules_or_skip_exact']=int(not expected['facts'] and not expected['replaces'])
  row['hybrid']=row['screened']
  row['hybrid_exact']=row['screened_exact']
 else:
  try:
   got,_=propose(task,h,q,raw,False)
   row['hybrid']=js(got)
   row['hybrid_exact']=int(got==expected)
  except (KeyError,TypeError,IndexError,ValueError) as e:
   row['hybrid']='invalid';row['hybrid_exact']=0
  row['rules_or_skip_exact']=row['hybrid_exact']
 return row

def load(key):
 data={n:json.loads(Path(n+'.json').read_text()) for n in ('familiar','miraaz_fresh','miraaz_halwa')}
 return [hybrid_row(r,data[r['dataset']][r['case']-1]) for r in score(key)]

def agg(rows):
 return {k:sum(r[k] for r in rows) for k in ('action_exact','screened_exact','rules_or_skip_exact','hybrid_exact')} | {'cases':len(rows),'routed':sum(r['source']=='rule' for r in rows)}

def main(keys):
 check()
 allrows=[]
 for k in keys:
  rr=load(k);allrows+=rr
  fresh=[r for r in rr if r['dataset']!='familiar']
  print(k,'familiar',agg([r for r in rr if r['dataset']=='familiar']))
  print(k,'new',agg(fresh))
  for stratum in ['miraaz_fresh','miraaz_halwa','update','no-op','correction']:
   print(k,stratum,agg([r for r in fresh if stratum in (r['dataset'],r['kind'])]))
 if keys==KEYS:
  with open('ablation.csv','w',newline='',encoding='utf-8-sig') as f:
   w=csv.DictWriter(f,list(allrows[0]));w.writeheader();w.writerows(allrows)
if __name__=='__main__':main(sys.argv[1:] or KEYS)
