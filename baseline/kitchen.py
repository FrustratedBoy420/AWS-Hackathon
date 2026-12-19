"""A reference connector for the butter chicken onion graph. Python 3.11.
Text demo runs offline. Optional live fallback uses a local llama-server.
"""
import argparse
from decisions import unpack,validate_evidence
from evidence import route
from engine import Session

def llm_action(history,quote,task='onion'):
 from local_agent import extract
 return extract(history,quote,task)

def propose_onions(s,quote,model=None):
 if not quote.strip():raise ValueError('No transcript')
 history=[(e['quote'],e['facts']) for e in s.events.values()]
 revision=len(history)
 tag=route('onion',history,quote)
 used=tag is None
 if used and model is None:return None
 if used:tag=model(history,quote)
 facts=unpack('onion',tag)
 if used:facts,_=validate_evidence(quote,facts)
 facts={k:v for k,v in facts.items() if s.state.get(k)!=v}
 if not facts:return None
 r={k:s.owners[k] for k,v in facts.items() if k in s.owners and not (k=='blend_stage' and s.state[k]=='planned' and v=='done')}
 return dict(id=f't{revision+1}',quote=quote,base=revision,facts=facts,replaces=r,
             title='Local Qwen' if used else 'Evidence rule')

def ask_with_strands(state):
 """Optional AWS open-source integration. Select one approved question using the local checkpoint."""
 from local_agent import pick
 options=dict(state.get('options',{}))
 for role,text in [('garnish','Birista ke liye pyaaz kaise kaate the?'),
                   ('gravy','Gravy mein pyaaz daalne se pehle kaate the ya paste banaya tha?')]:
  if role in state and state[role]['status']=='active':options[role]=text
 if not options:return None
 answer=pick(options,state["steps"])
 if answer not in options:raise ValueError('Strands returned an unavailable question')
 return options[answer]

DEMO=['Aaj humne chaar pyaaz liye hain.',
      'Pyaaz gravy ke liye pan mein daal diye.',
      'Ek pehle se birista ke liye alag tha. Baaki sab gravy mein gaye.',
      'Birista ke liye patle lambe slices kiye the.',
      'Gravy ke pyaaz paste bana ke pan mein daale the.',
      'Galat bola, gravy ke pyaaz cubes mein daale the, paste nahi.',
      'Ab hum gravy ko peesenge.',
      'Ho gaya, gravy ab pees li hai.']
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--demo',action='store_true',help='Replay pre-approved development utterances')
 p.add_argument('--llm',action='store_true',help='Use Strands with a local Qwen model for unresolved cases')
 p.add_argument('--strands',action='store_true',help='Ask a Strands agent to select an open question')
 p.add_argument('--dish',choices=['onion','halwa'],default='onion')
 args=p.parse_args()
 from halwa import Halwa,propose_halwa,DEMO as winter
 s,propose,story=(Halwa(),propose_halwa,winter) if args.dish=='halwa' else (Session(),propose_onions,DEMO)
 try:
  it=iter(story) if args.demo else iter(lambda:input('Cook (blank to exit)> '),'')
  for quote in it:
   if args.demo:print('Cook>',quote)
   try:
    event=propose(s,quote,llm_action if args.llm else None)
    if not event:
     print('No confirmed change. Preserve ambiguous wording for review.');continue
    print('Proposal>',event['facts'],'replaces',event['replaces'])
    if not args.demo and input('Apply to draft [y/N]? ').strip().lower()!='y':continue
    state=s.apply(event)
   except (OSError,TypeError,KeyError,ValueError) as e:
    if args.demo:raise
    print('Review this turn>',e);continue
   print('Draft>',*state['steps'])
   if state['question']:
    question=state['question']
    if args.strands:
     try:
      question=ask_with_strands(state)
      print('Question selected via Strands')
     except Exception as e:
      print('Strands unavailable. Using fixed question.',type(e).__name__)
    print('For later>',question)
 finally:s.close()
if __name__=='__main__':main()
