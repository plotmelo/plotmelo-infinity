from pathlib import Path
import numpy as np,onnxruntime as ort,os,ctypes as c,unicodedata,json,wave,hashlib
D=Path(__file__).resolve().parent
P=Path(os.environ['PM_ESPEAK_DIR']) if 'PM_ESPEAK_DIR' in os.environ else Path(__import__('espeakng_loader').__file__).resolve().parent
MODEL=Path(os.environ.get('PM_MODEL_DIR',D/'models'))
l=c.CDLL(str(P/'libespeak-ng.so'));l.espeak_TextToPhonemes.restype=c.c_char_p
if l.espeak_Initialize(2,0,os.fsencode(P/'espeak-ng-data'),0)<=0 or l.espeak_SetVoiceByName(b'fr'):raise RuntimeError('eSpeak fr indisponible')
o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1
net=ort.InferenceSession(str(MODEL/'fr_FR-upmc-medium.onnx'),o,providers=['CPUExecutionProvider'])
conf=json.loads((MODEL/'fr_FR-upmc-medium.onnx.json').read_text())
m=conf['phoneme_id_map']
def ipa(s):
 b=s.replace("’","'").encode();ptr=c.c_char_p(b);out=[]
 while ptr.value:
  v=l.espeak_TextToPhonemes(c.byref(ptr),1,2).decode()
  if v:out.append(v)
 return unicodedata.normalize("NFD",' '.join(out))
def speak(name,text,speed):
 cache=D/'prises';cache.mkdir(exist_ok=True)
 key=hashlib.sha256(json.dumps([name,text,speed,'upmc-medium-1',ort.__version__]).encode()).hexdigest()
 dest=cache/(key+'.wav')
 if dest.is_file():
  try:
   with wave.open(str(dest)) as f:
    if f.getnframes()>2000 and len(f.readframes(f.getnframes()))==f.getnframes()*2:return dest
  except (wave.Error,EOFError):pass
 if not .65<=speed<=1.5 or len(text)>480:raise ValueError('Débit 0,65 à 1,5 et maximum 480 caractères par réplique.')
 ph=ipa(text)
 ids=m['^']+sum((m[v]+m['_'] for v in ph if v in m),[])+m['$']
 if len(ids)<3:raise ValueError('Réplique sans phonème')
 y=net.run(None,dict(input=np.array([ids],'int64'),input_lengths=np.array([len(ids)],'int64'),scales=np.array([.50,1/speed,.333],'f'),sid=np.array([conf['speaker_id_map'][name]],'int64')))[0].flatten()
 a=np.flatnonzero(abs(y)>.012*abs(y).max())
 if not len(a):raise ValueError('Synthèse vide')
 y=y[max(0,a[0]-1102):a[-1]+2600]
 t=dest.with_suffix('.%s.tmp'%os.getpid())
 with wave.open(str(t),'wb') as f:
  f.setparams((1,2,22050,0,'NONE',''));f.writeframes((y*.91/abs(y).max()*32767).astype('<i2').tobytes())
 t.replace(dest);return dest
