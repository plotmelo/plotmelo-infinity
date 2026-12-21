from pathlib import Path
import os,json,hashlib,sys,subprocess
from studio.runtime6 import supervise,valid
R=Path(__file__).resolve().parent
cache=R/'cache'
def voices(s):
 from portable import runtime,weights
 runtime()
 
 cache.mkdir(exist_ok=True)
 todo={}
 for i,p in enumerate(s['plans']):
  if not p['texte']:continue
  voice=s['roles'][p['role']]['voix']
  pace={'triste':.93,'peur':1.12,'colere':1.10,'decu':.94,'tendre':.96,'joie':1.06}.get(p['emotion'],1.035)
  recipe=dict(texte=p['texte'],voix=voice,debit=p.get('debit',pace),graine=p.get('seed',648))
  key=hashlib.sha256(json.dumps([recipe,'pocket-4.0.1-fr-v1']).encode()).hexdigest()[:24]
  dest=cache/(key+'.wav')
  p['audio']=str(dest)
  if s.get("voix")=="secours" or not valid(dest):todo[key]=dict(recipe,sortie=str(dest))
 if todo:
  pending=list(todo.values())
  try:
   if s.get('voix')=='secours':raise RuntimeError('Secours choisi')
   weights()
   for i in range(0,len(pending),12):supervise(pending[i:i+12])
  except (RuntimeError,subprocess.SubprocessError,OSError) as exc:
   if s.get('voix') not in ('secours','auto'):raise
   print('SECOURS eSpeak NG',exc,flush=True)
   for p in s['plans']:
    if 'audio' not in p:continue
    dest=Path(p['audio'])
    if valid(dest) and s.get('voix')!='secours':continue
    row=todo[dest.stem];actual=cache/('fr-'+dest.name)
    if not valid(actual):synth_backup(dict(row,sortie=str(actual)))
    p.update(audio=str(actual),moteur='espeak')


def synth_backup(r):
 import tempfile
 out=Path(r['sortie'])
 with tempfile.TemporaryDirectory() as d:
  raw=Path(d)/'voice.wav'
  subprocess.run([os.getenv('PM_ESPEAK_PYTHON',os.getenv('PM_TTS_PYTHON',sys.executable)),str(R/'studio/secours7.py'),str(raw)],input=json.dumps(r),text=True,check=True,timeout=18)
  subprocess.run([os.getenv('FFMPEG','ffmpeg'),'-y','-v','error','-i',str(raw),'-ar','48000','-ac','1',str(out)],timeout=20,check=True)
  out.with_suffix('.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest())

if __name__=='__main__':
 for f in sys.argv[1:]:voices(json.load(open(f)))
