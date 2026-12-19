"""One utterance per independent request. Only the constant system text is cached."""
import sys,time,json,ctypes
from pathlib import Path
from decisions import make_prompt,grammar
SETS=[('familiar','onion'),('miraaz_fresh','onion'),('miraaz_halwa','halwa')]
def batches():
 for name,task in SETS:
  rows=json.loads(Path(name+'.json').read_text())
  for i,c in enumerate(rows):
   yield name,task,[i],[(c['history'],c['quote'])]

class Cached:
 def __init__(self,llm,key):
  self.llm=llm;self.key=key;self.task=None
 def generate(self,task,rows):
  import llama_cpp as lc
  llm=self.llm
  prefix_end='<|turn>user\n' if self.key=='gemma' else '<|im_start|>user\n'
  prompt=make_prompt(self.key,task,rows)
  tokens=llm.tokenize(prompt.encode(),add_bos=True,special=True)
  ctx=llm._ctx.ctx
  if self.task!=task:
   llm.reset()
   prefix=prompt.split(prefix_end)[0]+prefix_end
   self.p=llm.tokenize(prefix.encode(),add_bos=True,special=True)
   assert tokens[:len(self.p)]==self.p
   llm.eval(self.p)
   size=lc.llama_state_get_size(ctx)
   self.buf=(ctypes.c_uint8*size)()
   self.n=lc.llama_state_get_data(ctx,self.buf,size)
   assert 0<self.n<=size
   self.task=task
  else:
   assert tokens[:len(self.p)]==self.p
   llm.reset()
   if lc.llama_state_set_data(ctx,self.buf,self.n)!=self.n:raise RuntimeError('cache restore failure')
   llm.n_tokens=len(self.p)
   llm.input_ids[:llm.n_tokens]=self.p
  g=lc.LlamaGrammar.from_string(grammar(task,1),verbose=False)
  out=[]
  for t in llm.generate(tokens[len(self.p):],reset=False,temp=0.0,grammar=g):
   if lc.llama_vocab_is_eog(lc.llama_model_get_vocab(llm._model.model),t):break
   out.append(t)
   if len(out)>=20:break
  return llm.detokenize(out).decode().strip(),dict(prompt_tokens=len(tokens),prefix_tokens=len(self.p),completion_tokens=len(out))
def main(key):
 from llama_cpp import Llama
 llm=Llama(model_path=f'weights/{key}.gguf',n_ctx=768,n_threads=7,n_threads_batch=8,n_batch=512,verbose=False,seed=19)
 print(key,'loaded',flush=True)
 cache=Cached(llm,key)
 with open(key+'.jsonl','w') as fp:
  for name,task,ids,rows in batches():
   start=time.perf_counter()
   result,usage=cache.generate(task,rows)
   dur=time.perf_counter()-start
   print(name,ids[0]+1,round(dur,2),result,flush=True)
   print(json.dumps(dict(name=name,task=task,ids=ids,reply=result,seconds=dur,usage=usage),ensure_ascii=False),file=fp,flush=True)
if __name__=='__main__':main(sys.argv[1])
