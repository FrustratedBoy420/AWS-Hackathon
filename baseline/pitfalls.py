"""Examples chosen to expose failure modes after developing the rules.
These are qualitative counterexamples, not another estimate of population accuracy.
"""
from evidence import route
import csv
EXAMPLES=[
 ('onion','Agar chaar pyaaz lete toh swaad badal jaata.','hypothetical'),
 ('halwa','Do chamach ghee bilkul nahi daala tha.','negation after a noun'),
 ('onion','Mixer mein pyaaz daalna zaroori hai kya','question without punctuation'),
 ('onion','Kal humne chaar pyaaz liye the, aaj ginne bhool gaye.','a previous batch'),
 ('halwa','हमारी पड़ोसन दो चम्मच घी डालती है, मैं तो अंदाज़ से डालती हूँ।','another cook'),
 ('onion','Mummy ne poocha ki chaar pyaaz le loon','reported question')]
if __name__=='__main__':
 with open('pitfalls.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['task','quote','issue','expected','routed'])
  for t,q,b in EXAMPLES:
   g=route(t,[],q);w.writerow([t,q,b,'skip',g]);print(b,g)
