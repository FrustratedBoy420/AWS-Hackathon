"""Small demonstration of an evidence check for the starter's count field.
Only a single onion range in a single clause is handled. Keep uncertainty visible.
"""
import re, unicodedata
NUMS=[
 ("one","ek","एक"),("two","do","दो"),("three","teen","तीन"),("four","char","chaar","चार"),
 ("five","panch","paanch","पांच","पाँच"),("six","chhe","six","छह","छः"),("seven","saat","सात"),
 ("eight","aath","आठ"),("nine","nau","नौ"),("ten","das","दस")]
N={w:i for i,row in enumerate(NUMS,1) for w in row}
N.update({str(i):i for i in range(1,101)})
ONIONS={'प्याज','प्याजों','pyaaz','pyaz','pyaaj','pyaj','onion','onions'}
def onion_range(text):
 # Keep Hindi vowel marks. A generic \w split breaks words in Devanagari.
 text=unicodedata.normalize('NFC',text).casefold().replace('\u093c','')
 text=''.join(str(unicodedata.digit(c)) if c.isdecimal() else c for c in text)
 parts=[p for p in re.split(r'[।.!?;,\n]',text) if p.strip()]
 # Ignore a trailing uncertainty aside only when it mentions no additional quantity.
 if len(parts)==2 and any(w in parts[1] for w in ("yaad nahi","याद नहीं","पक्का नहीं","not sure")) and not set(parts[1].split()).intersection(N):
  parts=parts[:1]
 if len(parts)!=1:return None
 t=re.sub('[-–—/]',' - ',parts[0]).split()
 numbers=[i for i,v in enumerate(t) if v in N]
 if len(numbers)!=2:return None
 a,b=numbers
 if b+1>=len(t) or t[b+1] not in ONIONS:return None
 join=t[a+1:b]
 if join and join not in [['या'],['ya'],['or'],['to'],['से'],['se'],['-']]:return None
 lo,hi=sorted((N[t[a]],N[t[b]]))
 if hi==lo or (not join and hi!=lo+1):return None
 return (lo,hi)
def guard(text,facts,replaces):
 # Pending ranges are sidecar observations. They are never sent to the integer-only reducer.
 facts,replaces=dict(facts),dict(replaces)
 bounds=onion_range(text)
 review=None
 if bounds:
  review={'field':'count','min':bounds[0],'max':bounds[1],'source':text,
          'target':replaces.pop('count',None),'status':'review'}
  facts.pop('count',None)
 return facts,replaces,review

if __name__=='__main__':
 cases=[
 ('Do ya teen pyaaz', (2,3)),('4–6 onions',(4,6)),('पाँच से छह प्याज़',(5,6)),
 ('सात या आठ प्याज',(7,8)),('५-७ प्याज',(5,7)),('eight or nine onions',(8,9)),
 ('teen chaar pyaaz',(3,4)),('one onion',None),('Nahi, total paanch pyaaz liye the.',None),
 ('Two tomatoes and three onions',None),('3-4 tomatoes, one onion',None),
 ('दो नहीं, ढाई चम्मच घी',None),('Ek birista ke liye, baaki teen gravy mein',None),
 ('3 onions and 4 cloves',None),('four onions',None),('1 onion in pan 2 onions for topping',None)]
 for text,want in cases:assert onion_range(text)==want,(text,want,onion_range(text))
 assert guard('two or three onions',{'count':2,'in_pan':True},{'count':'t1'})[:2]==({'in_pan':True},{})
 print('Passed',len(cases),'range controls and one field-isolation check.')
