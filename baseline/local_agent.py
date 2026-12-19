"""Optional Strands provider for a local Qwen3.5-4B GGUF. Text-only and tool-free.
Both agents share one llama.cpp instance and enforce a response grammar.
"""
import json,os,time
from functools import lru_cache
from threading import Lock
from strands import Agent
from strands.models.model import Model
from decisions import COMMON,RULES,active,grammar

_LOCK=Lock()
@lru_cache(maxsize=1)
def load():
 from llama_cpp import Llama
 return Llama(model_path=os.environ.get('MIRAAZ_GGUF','weights/4b.gguf'),n_ctx=1024,
              n_threads=7,n_threads_batch=8,n_batch=512,verbose=False,seed=19)

class LocalQwen(Model):
 def __init__(self,gbnf):
  self.gbnf=gbnf;self.cfg={'model_id':'miraaz-qwen35-4b'}
 def update_config(self,**kwargs):self.cfg.update(kwargs)
 def get_config(self):return self.cfg.copy()
 async def structured_output(self,*args,**kwargs):
  raise NotImplementedError('Only the text stream with an explicit grammar is supported')
  yield {}
 async def stream(self,messages,tool_specs=None,system_prompt=None,**kwargs):
  from llama_cpp import LlamaGrammar
  if tool_specs:raise ValueError('No tools permitted in local selection')
  if not system_prompt:
   system_prompt=''.join(b.get('text','') for b in (kwargs.get('system_prompt_content') or []))
  user=''.join(b.get('text','') for b in messages[-1]['content'])
  if not user or not system_prompt:raise ValueError('Missing Strands input')
  prompt=('<|im_start|>system\n'+system_prompt+'<|im_end|>\n<|im_start|>user\n'+user+
          '<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n')
  with _LOCK:
   llm=load()
   llm.reset()
   start=time.perf_counter()
   reply=llm(prompt,temperature=0,grammar=LlamaGrammar.from_string(self.gbnf,verbose=False),
             max_tokens=20,stop=['<|im_end|>'])
  text=reply['choices'][0]['text']
  usage=reply['usage']
  yield {'messageStart':{'role':'assistant'}}
  yield {'contentBlockStart':{'contentBlockIndex':0,'start':{}}}
  yield {'contentBlockDelta':{'contentBlockIndex':0,'delta':{'text':text}}}
  yield {'contentBlockStop':{'contentBlockIndex':0}}
  yield {'messageStop':{'stopReason':'end_turn'}}
  yield {'metadata':{'usage':{'inputTokens':usage['prompt_tokens'],'outputTokens':usage['completion_tokens'],
                              'totalTokens':usage['total_tokens']},'metrics':{'latencyMs':round((time.perf_counter()-start)*1000)}}}

def complete(system,user,gbnf):
 agent=Agent(model=LocalQwen(gbnf),system_prompt=system,callback_handler=None)
 return str(agent(user)).strip()

def extract(history,quote,task='onion'):
 if any(t in quote for t in ('<|','|>')):raise ValueError('Review control tokens')
 ctx=' '.join(f'{k}={v}' for k,v in active(history)[0].items()) or '-'
 return complete(COMMON+'\n'+RULES[task],f'Prior: {ctx}\nLatest: {quote}',grammar(task,1))
def pick(options,steps):
 rule='root ::= '+' | '.join(json.dumps(k) for k in options)+'\n'
 return complete('Select one open cooking question. Prioritize changes to the order of operations, then texture. Reply with one allowed key only.',
                 json.dumps(dict(options=options,draft=steps),ensure_ascii=False),rule)
