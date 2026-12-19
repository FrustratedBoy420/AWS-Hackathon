"""Constrained local decoding of one proposed update per independent transcript.
The model sees previous confirmed values and the current quote only. No weights are trained.
"""
import json, re, unicodedata
from quantity_guard import onion_range

ONION={
 'skip':{}, 'pan':{'in_pan':True}, 'remainder':{'remainder':True},
 'pieces':{'gravy_form':'pieces'},'slices':{'gravy_form':'slices'},
 'cubes':{'gravy_form':'cubes'},'paste':{'gravy_form':'paste'},'gravyOther':{'gravy_form':'other'},
 'garnishThin':{'garnish_cut':'thin slices'}, 'garnishChopped':{'garnish_cut':'chopped'},
 'garnishOther':{'garnish_cut':'other'},'mixerOnion':{'mixer_for':'onions'},
 'mixerGingerGarlic':{'mixer_for':'ginger-garlic'},'mixerOther':{'mixer_for':'other'},
 'planBlend':{'blend_stage':'planned'}, 'doneBlend':{'blend_stage':'done'}}
HALWA={
 'skip':{},'planMilk':{'milk_stage':'planned'},'doneMilk':{'milk_stage':'done'},
 'sugarAdded':{'sugar_added':True},'waterGone':{'milk_cue':'dry_water'},'soft':{'milk_cue':'softened'}}
FIELDS={'total':'count','reserve':'reserved','split':'reserved','ghee':'ghee_spoons','carrots':'carrots_kg'}
COMMON="""Track family cooking in Hindi, English and Hinglish. Each numbered row is a SEPARATE kitchen. Before | is prior confirmed state. After | is the cook's latest utterance. Return one line per row, just its number, a space and the single best new action. Never carry information between rows.
Use skip for questions, uncertainty, ranges, forbidden or negated acts, no relevant new facts. For corrections choose the NEW affirmative fact, even if the old one is negated. No guessing from a standard recipe. N means a numeral."""
RULES={
'onion':"""Butter chicken. Choose from these actions:
total N = exact total onions taken or corrected. reserve N = set N onions aside. split N = N reserved AND all remaining onions assigned to gravy. remainder = rest explicitly assigned to gravy. pan = onions added to pan with no cut specified.
For gravy onions AT PAN ENTRY choose the stated form over pan: pieces (cut, shape unclear), slices, cubes (diced), paste (pre-ground), gravyOther. For birista or garnish ONLY: garnishThin (thin slices), garnishChopped, garnishOther.
When mixer contents are explicit: mixerOnion, mixerGingerGarlic (adrak lahsun), mixerOther. Sound alone proves nothing. For blending gravy later: planBlend (will grind, peesenge), doneBlend (actually blended). Future pan additions are skip.""",
'halwa':"""Gajar ka halwa. Choose from these actions:
ghee N = exact spoons of ghee, carrots N = exact kilograms of carrot. Use decimals where needed (dedh 1.5, dhai 2.5, aadha 0.5, 500 g = 0.5 kg).
waterGone = wait for carrot water to evaporate before milk. soft = wait until carrots soften before milk. Prefer a specific explicit cue over a generic milk plan.
planMilk = milk addition is intended for later. doneMilk = milk has actually gone in. sugarAdded = sugar already added. Mere future sugar, no evidence or unrelated statements are skip."""
}
def active(history):
 state={}; ids={}
 for i,(_,fields) in enumerate(history,1):
  for k,v in fields.items():state[k]=v; ids[k]='t'+str(i)
 return state,ids

def make_prompt(key,task,rows):
 system=COMMON+'\n'+RULES[task]
 lines=[]
 for i,(history,quote) in enumerate(rows,1):
  context=' '.join(f'{k}={v}' for k,v in active(history)[0].items()) or '-'
  lines.append(f"{i} {context} | {quote}")
 user='\n'.join(lines)
 if key=='gemma':return '<|turn>system\n'+system+'<turn|>\n<|turn>user\n'+user+'<turn|>\n<|turn>model\n'
 return '<|im_start|>system\n'+system+'<|im_end|>\n<|im_start|>user\n'+user+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
def grammar(task,n):
 root='root ::= '+' '.join(json.dumps(('\n' if i>1 else '')+str(i)+' ')+' choice' for i in range(1,n+1))
 opts=[json.dumps(c) for c in (ONION if task=='onion' else HALWA)]
 opts+=[json.dumps(c+' ')+' qty' for c in (['total','reserve','split'] if task=='onion' else ['ghee','carrots'])]
 qty='[1-9] [0-9]?' if task=='onion' else '[0-9] [0-9]? ("." [0-9] [0-9]?)?'
 return root+'\nchoice ::= '+' | '.join(opts)+'\nqty ::= '+qty+'\n'

def infer(llm,key,task,rows):
 from llama_cpp import LlamaGrammar
 prompt=make_prompt(key,task,rows)
 constraint=LlamaGrammar.from_string(grammar(task,len(rows)),verbose=False)
 reply=llm(prompt,temperature=0,grammar=constraint,max_tokens=220,stop=['<|im_end|>','<turn|>'])
 return reply['choices'][0]['text'],reply['usage']

def unpack(task,tag):
 table=ONION if task=='onion' else HALWA
 if tag in table:return dict(table[tag])
 category,number=tag.split()
 if category not in (['total','reserve','split'] if task=='onion' else ['ghee','carrots']):raise ValueError(tag)
 val=int(number) if task=='onion' else float(number)
 if not val>0:raise ValueError(tag)
 facts={FIELDS[category]:val}
 if category=='split':facts['remainder']=True
 return facts

def validate_evidence(quote,facts):
 s=unicodedata.normalize('NFC',quote.lower()).strip().replace('\u093c','')
 if s.endswith(('?', '？')):return {},'question'
 if any(x in s for x in ['not sure','pata nahi','yaad nahi','याद नहीं','पक्का नहीं','पता नहीं','maybe ','शायद ','shayad ']):
  return {},'uncertain'
 if 'count' in facts and onion_range(s):return {},'range'
 if 'mixer_for' in facts and not any(x in s for x in ['मिक्सर','मिक्सी','ग्राइंडर','ब्लेंडर','mixer','grinder','mixie','mixi','blender','jar','जार']):
  return {},'unsupported mixer'
 if any(k in facts for k in ['in_pan','sugar_added']) and any(x in s for x in ['मत ',' mat ','अभी नहीं','not yet','abhi nahi','will add','डालेंगे','daalenge','dalenge']):
  return {},'not completed'
 return facts,''

def propose(task,history,quote,tag,guard=False):
 from engine import Session
 state,owners=active(history)
 f=unpack(task,tag)
 note=''
 if guard:f,note=validate_evidence(quote,f)
 f={k:v for k,v in f.items() if state.get(k)!=v}
 r={k:owners[k] for k,v in f.items() if k in owners and not (k in ['blend_stage','milk_stage'] and state[k]=='planned' and v=='done')}
 if task=='onion':
  s=Session()
  try:
   for i,(q,prev) in enumerate(history,1):s.apply(dict(id=f't{i}',quote=q,facts=prev))
   s.apply(dict(id=f't{len(history)+1}',quote=quote,facts=f,replaces=r))
  finally:s.close()
 return {'facts':f,'replaces':r},note
def decide(llm,key,task,history,quote):
 """Single-row preview. Treat replacements as proposals requiring confirmation."""
 text,_=infer(llm,key,task,[(history,quote)])
 if not text.startswith('1 '):raise ValueError(text)
 return propose(task,history,quote,text[2:].strip(),True)
