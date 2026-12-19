"""Rule-only sensitivity check. Twelve synthetic scripts, two voices, paired noise.
A missing rule becomes skip, even when a model could have recovered the update.
This stress check has no relationship to SraVaani's word error rate.
"""
import json,csv
from pathlib import Path
from decisions import propose
from evidence import route

count=('चार प्याज़',{'count':4})
reserved=('एक अलग',{'reserved':1})
pan=('पैन में डाला',{'in_pan':True})
ghee=('दो चम्मच घी',{'ghee_spoons':2})
plan=('अब ग्रेवी पीसेंगे',{'blend_stage':'planned'})
CASES=[
 ([],{'count':4},{}),
 ([],{},{}),
 ([count],{'reserved':1},{}),
 ([count,reserved],{'remainder':True},{}),
 ([count,pan],{'mixer_for':'ginger-garlic'},{}),
 ([count,pan],{},{}),
 ([count,pan],{'gravy_form':'pieces'},{}),
 ([count,pan],{'blend_stage':'planned'},{}),
 ([count,pan,plan],{'blend_stage':'done'},{}),
 ([ghee],{'ghee_spoons':2.5},{'ghee_spoons':'t1'}),
 ([],{},{}),
 ([],{'milk_cue':'dry_water'},{}),
]
def check(rows):
 result=[]
 for row in rows:
  i=int(row['phrase'])
  h,f,r=CASES[i-1]
  expect={'facts':f,'replaces':r}
  task='onion' if i<=9 else 'halwa'
  for field in ('reference','transcript'):
   q=row[field]
   tag=route(task,h,q)
   try:got=propose(task,h,q,tag or 'skip')[0]
   except (ValueError,TypeError,KeyError):got='invalid'
   result.append(dict(voice=row['voice'],phrase=i,condition=row['condition'],field=field,text=q,tag=tag or 'fallback-skip',expected=json.dumps(expect),exact=int(got==expect)))
 return result
def main():
 with open('small.csv',encoding='utf-8-sig') as fp:rows=list(csv.DictReader(fp))
 assert len(rows)==48
 out=check(rows)
 for field in ('reference','transcript'):
  part=[x for x in out if x['field']==field]
  print('rules only',field,sum(r['exact'] for r in part),len(part))
 with open('noise.csv','w',newline='',encoding='utf-8-sig') as fp:
  wr=csv.DictWriter(fp,list(out[0]));wr.writeheader();wr.writerows(out)
if __name__=='__main__':main()
