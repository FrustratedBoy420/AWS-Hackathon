"""Narrow winter demo. A cue can arrive after the milk was poured.
Only the facts in the trial schema are supported. No timings or other ingredients are inferred.
"""
from copy import deepcopy
from decisions import unpack,validate_evidence
from evidence import route

CUES={'dry_water':'the moisture from the carrots has evaporated','softened':'the carrots have softened'}
FIELDS={'carrots_kg','ghee_spoons','milk_cue','milk_stage','sugar_added'}
QUESTIONS={'milk_cue':'Doodh daalne se pehle gajar mein kya nishani dekhte hain?',
           'ghee_spoons':'Ghee kitna tha, ya andaaz se dala tha?'}
DEMO=['Gajar ek kilo thi.', 'Do chamach ghee liya tha.',
      'Nahi, dhai chamach ghee liya tha.', 'Doodh baad mein daalenge.',
      'Ab doodh daal diya.', 'गाजर का पानी सूख जाए तब दूध डालना।','Cheeni daal di.']
class Halwa:
 def __init__(self):
  self.events={}; self.facts={}; self.owners={}
 def close(self):pass
 def apply(self,e):
  t=e['id']
  if t in self.events:
   if e!=self.events[t]:raise ValueError('Conflicting turn ID')
   return self.snapshot()
  if not e['quote'].strip() or e['base']!=len(self.events):raise ValueError('Missing source or stale state')
  f=e['facts']; r=e['replaces']
  if not set(r)<=set(f) or not set(f)<=FIELDS:raise ValueError('Unsupported patch')
  for k,v in f.items():
   if k in ('carrots_kg','ghee_spoons'):
    if type(v) not in (float,int) or not 0<v<100:raise ValueError('Check amount')
   if k=='milk_stage' and v not in ('planned','done'):raise ValueError('Check milk stage')
   if k=='milk_cue' and v not in CUES:raise ValueError('Unknown milk cue')
   if k=='sugar_added' and v is not True:raise ValueError('Unclear sugar')
   progress=k=='milk_stage' and self.facts.get(k)=='planned' and v=='done'
   if k in r and (k not in self.owners or self.owners[k]!=r[k]):raise ValueError('Invalid correction target')
   if k in self.owners and self.facts[k]!=v and not progress and k not in r:raise ValueError('Missing correction target')
  self.events[t]=deepcopy(e)
  self.facts.update(f); self.owners.update({k:t for k in f})
  return self.snapshot()
 def snapshot(self):
  f=self.facts; steps=[]
  if 'carrots_kg' in f:steps.append(f"Carrots · {f['carrots_kg']:g} kg.")
  if 'ghee_spoons' in f:steps.append(f"Ghee · {f['ghee_spoons']:g} spoon(s).")
  if 'milk_cue' in f:steps.append('Before milk, check that '+CUES[f['milk_cue']]+'.')
  if f.get('milk_stage')=='done':steps.append('Milk added.')
  if f.get('milk_stage')=='planned':steps.append('Milk planned, still unconfirmed.')
  if f.get('sugar_added'):steps.append('Sugar added.')
  options={k:v for k,v in QUESTIONS.items() if k not in f}
  return dict(rev=len(self.events),steps=steps,options=options,question=next(iter(options.values()),None),sources=dict(self.owners))
def propose_halwa(s,quote,model=None):
 if not quote.strip():raise ValueError('No transcript')
 history=[(e['quote'],e['facts']) for e in s.events.values()]
 rev=len(history)
 tag=route('halwa',history,quote)
 used=tag is None
 if used and model is None:return None
 if used:tag=model(history,quote,task='halwa')
 facts=unpack('halwa',tag)
 if used:facts,_=validate_evidence(quote,facts)
 facts={k:v for k,v in facts.items() if s.facts.get(k)!=v}
 if not facts:return None
 r={k:s.owners[k] for k,v in facts.items() if k in s.owners and not (k=='milk_stage' and s.facts[k]=='planned' and v=='done')}
 return dict(id=f't{rev+1}',quote=quote,base=rev,facts=facts,replaces=r,title='Local Qwen' if used else 'Evidence rule')
