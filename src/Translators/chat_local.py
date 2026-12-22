import json,re
from pathlib import Path
def chat_translate(payload):
 data=json.loads(payload)
 if data['dir'] not in ('en','es','pt','in_es') or not 0<len(data['lines'])<=8:raise ValueError()
 out=[]
 models={}
 for line in data['lines']:
  if not isinstance(line,str) or len(line)>400 or re.search(r'(^\s*[/!#]|https?:|www\.|[\r\n<>])',line,re.I):
   out.append(line);continue
  direction=data['dir']
  if direction in ('pt','in_es'):
   target='es' if direction=='in_es' else 'pt'
   lang=detect(line)
   if lang==target:
    out.append(line);continue
   key=lang+target
  else:key='pt'+direction
  if not re.search(r'[^\W\d_]{2}',line) or re.fullmatch(r'[\w-]+',line) and not re.search('[aeiouyáéíóúãõâêôàü]',line,re.I):
   out.append(line);continue
  greetings={'enes':'Hola','ptes':'Hola','pten':'Hi','enpt':'Oi','espt':'Oi'}
  if re.fullmatch(r'(oi|olá|ola|hello|hey|hi|hola)[!?.]*',line,re.I):
   out.append(greetings[key]+line.lstrip('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZáÁ'));continue
  result=translate_line(line,key,models)
  if re.sub(r'\W','',line).casefold()==re.sub(r'\W','',result).casefold():result=line
  out.append(result)
 return json.dumps(out,ensure_ascii=False)
def detect(s):
 words=set(re.findall(r'[^\W\d_]+',s.lower()))
 scores=[len(words.intersection(x.split())) for x in (
 'eu vou vai vamos vem espera preciso precisamos alguém quem pode posso quero não nao sim valeu obrigado obrigada ajuda ajudar você voce vcs seu sua com por para pra meu minha já tem grupo de um uma os as bora oi aqui cadê trocar onde estou sou falta ainda qual como dar fazer usar isso tá ele beleza pega sem bom dia boa noite',
 'ayuda necesito necesitamos puedo voy gracias estoy quieres vamos una un por el la las los del tienes quiero alguien quién eres soy está tengo cómo dónde ahora hola usar puedes ven espera aquí listo sí',
 'we need go you your i me can my a the at he she want please who come this how are is do does will has have am in what hi hello help join looking for no get ready wait healer first use should where let thanks with to now party group here change good morning start kill not yes invite switch take more class why') ]
 if re.search('[ãõç]',s.lower()):return 'pt'
 if re.search('[¿¡ñ]',s.lower()):return 'es'
 if scores[0] and scores[0]>=max(scores[1:]):return 'pt'
 return 'es' if scores[1]>scores[2] else 'en'
terms=re.compile(r"\b(?:Lord of Order|Legion Revenant|ArchPaladin|StoneCrusher|Void Highlord|Chaos Avenger|Dragon of Time|ArchMage|Ultra (?:Speaker|Nulgath|Dage)|Champion Drakath|Drakath|Nulgath|Dage|Battleon|Yulgar|LoO|AP|SC|CAv|LR|VHL|AF|TK|DPS|DoT|HoT|HP|MP|taunts?|healers?|debuffs?|buffs?|decay|aggro|cooldown|haste|aura|[\w]+-\d+|\d+)\b",re.I)
def translate_line(line,key,models):
 names=[]
 def protect(m):
  names.append(m[0]);return 'ZX'+str(len(names))+'Z'
 masked=terms.sub(protect,line)
 if not re.search(r'[a-zA-Z]',re.sub(r'ZX\d+Z','',masked)):return line
 if key.startswith('pt'):
  masked=re.sub(r'^(?:eu )?posso ir de (ZX\d+Z)',r'Posso jogar como \1',masked,flags=re.I)
  masked=re.sub(r'^(?:eu )?vou de (ZX\d+Z)',r'Vou jogar como \1',masked,flags=re.I)
  masked=re.sub(r'\bdar (?:o )?(primeiro )?(ZX\d+Z)',r'usar o \1\2',masked,flags=re.I)
 if key not in models:
  import ctranslate2 as ct,sentencepiece as sp
  from model_store import model_folder
  folder=model_folder(key)
  if key=='enpt':
   src,tgt=[sp.SentencePieceProcessor(model_file=str(folder/(x+'.spm'))) for x in ('source','target')]
  else:
   src=tgt=sp.SentencePieceProcessor(model_file=str(folder/'sentencepiece.model'))
   folder=folder/'model'
  models[key]=ct.Translator(str(folder),device='cpu',compute_type='int8',intra_threads=2,inter_threads=1),src,tgt
 model,src,tgt=models[key]
 for msg,pattern in [(masked,r'ZX\s*(\d+)\s*Z'),(re.sub(r'ZX(\d+)Z',r'[\1]',masked),r'\[\s*(\d+)\s*\]')]:
  inp=src.encode(msg,out_type=str)+(['</s>'] if key=='enpt' else [])
  result=model.translate_batch([inp],beam_size=2,num_hypotheses=2,max_decoding_length=min(300,len(inp)*3+10),repetition_penalty=1.04)[0]
  for toks in result.hypotheses:
   text=(''.join(toks).replace('▁',' ') if key!='enpt' else tgt.decode(toks)).strip()
   if not text or text.startswith(('/','!','#')) or sorted(map(int,re.findall(pattern,text)))!=list(range(1,len(names)+1)):continue
   text=re.sub(pattern,lambda m:names[int(m[1])-1],text)
   if key.endswith('pt'):
    text=re.sub(r'(?i)^podes ajudar-me', 'Você pode me ajudar',text)
    text=re.sub(r'(?i)^podes ', 'Você pode ',text)
    text=re.sub(r'(?i)^precisas ', 'Você precisa ',text)
    text=re.sub(r'(?i)^queres ', 'Você quer ',text)
    text=re.sub(r'(?i)^tens ', 'Você tem ',text)
    text=text.replace('ajudar-me','me ajudar').replace('ajudar-te','te ajudar')
   if key=='pten':
    text=re.sub(r'(?i)\bplay (?:like |as )?(healer|tank)\b',r'play as a \1',text)
   if not re.search(r'ZX\d|<unk>|[\r\n]',text):return text
  if not names:break
 return line
