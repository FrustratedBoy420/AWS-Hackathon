"""Optional SraVaani and Silero connector. Use a reviewed local model directory.
Explicit --mic captures a fixed interval. A WAV file can be used instead.
"""
import argparse,queue,wave,time,threading
from pathlib import Path
from voice import VoiceWorker,silero_vad,RATE
from kitchen import Session,propose_onions,llm_action,ask_with_strands

def audio_chunks(wav_path,seconds):
 if wav_path:
  with wave.open(wav_path,'rb') as wf:
   if (wf.getframerate(),wf.getnchannels(),wf.getsampwidth(),wf.getcomptype())!=(RATE,1,2,'NONE'):
    raise ValueError('Expected 16 kHz mono PCM16 WAV')
   while block:=wf.readframes(512):yield block
 else:
  import sounddevice as sd
  if not 0<seconds<=300:raise ValueError('For this demo choose 1 to 300 seconds')
  print('Microphone on for',seconds,'seconds.',flush=True)
  with sd.RawInputStream(samplerate=RATE,channels=1,dtype='int16',blocksize=512) as src:
   until=time.monotonic()+seconds
   while time.monotonic()<until:
    block,overflow=src.read(512)
    if overflow:print('Audio gap detected. Check the transcript.',flush=True)
    yield bytes(block)
  print('Microphone off.',flush=True)

def pipeline(chunks,worker):
 # Audio and VAD continue independently while a consumer waits for a transcript or an edit.
 fifo=queue.SimpleQueue()
 def capture():
  try:
   for block in chunks:
    for job in worker.feed(block):fifo.put(job)
  except Exception as e:fifo.put(e)
  finally:
   try:
    for job in worker.stop(wait=False):fifo.put(job)
   except Exception as e:fifo.put(e)
   fifo.put(None)
 thread=threading.Thread(target=capture,daemon=True)
 thread.start()
 while True:
  job=fifo.get()
  if job is None:break
  if isinstance(job,Exception):raise job
  try:yield job.result()
  except Exception as exc:
   print('Untranscribed segment. Check audio.',type(exc).__name__,flush=True)
 thread.join()

def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--model-dir',required=True,help='Local, reviewed SraVaani-1.5 checkpoint folder including model code')
 src=p.add_mutually_exclusive_group(required=True)
 src.add_argument('--wav')
 src.add_argument('--mic',type=int,metavar='SECONDS')
 p.add_argument('--llm',action='store_true')
 p.add_argument('--strands',action='store_true')
 p.add_argument('--dish',choices=['onion','halwa'],default='onion')
 a=p.parse_args()
 if not Path(a.model_dir).is_dir():p.error('Local model folder required')
 from transformers import AutoModel
 from silero_vad import load_silero_vad
 asr=AutoModel.from_pretrained(str(Path(a.model_dir).resolve()),local_files_only=True,trust_remote_code=True).to('cpu').eval()
 voice=VoiceWorker(silero_vad(load_silero_vad()),asr)
 from halwa import Halwa,propose_halwa
 session,propose=(Halwa(),propose_halwa) if a.dish=='halwa' else (Session(),propose_onions)
 try:
  for q in pipeline(audio_chunks(a.wav,a.mic),voice):
   print('Heard>',q,flush=True)
   try:
    prop=propose(session,q,llm_action if a.llm else None)
    if not prop:print('Unresolved or no new fact.');continue
    print('Proposed>',prop['facts'],prop['replaces'])
    if input('Reviewer, apply [y/N]? ').lower().strip()!='y':continue
    state=session.apply(prop)
    print('Draft>',*state['steps'])
   except (TypeError,ValueError,KeyError,OSError) as e:
    print('Review this utterance>',e)
  state=session.snapshot()
  question=state['question']
  if a.strands and question:
   try:
    question=ask_with_strands(state)
    print('Question selected via Strands')
   except Exception as exc:print('Using fixed question.',type(exc).__name__)
  if question:print('Ask>',question)
 finally:session.close()
if __name__=='__main__':main()
