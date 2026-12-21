import acting
from son import R,read,trim,voices,fx,norm,env,SR,F
from pathlib import Path
import numpy as np,wave,math,os,subprocess,json
def cues(p,y,offset,n):
 if 'mots' in p:return p['mots']
 import re
 mots=re.sub(r'\s+([!?:,;])',r'\1',p.get('sous_titre',p['texte'])).split()
 if 'repères' in p:
  times=[v*SR/n for v in p['repères']]
  if len(times)!=len(mots) or times!=sorted(times) or times[-1]>=1:raise ValueError('Repères de sous-titres incorrects '+str(mots))
  return [[a,min(b,a+SR*.72/n),m] for a,b,m in zip(times,times[1:]+[max(times[-1]+.03,min(.99,(offset+len(y))/n))],mots)]
 if not mots:return []
 e=np.sqrt(np.mean(np.pad(y*y,(0,480-len(y)%480)).reshape(-1,480),axis=1))
 pds=np.array([max(2,len(m.strip('.,?!…')))**.78+(1.6 if m[-1] in '.,?!…' else 0) for m in mots])
 borders=[0.]
 for v in np.cumsum(pds)[:-1]/pds.sum():
  x=np.arange(len(e));j=np.argmin(((x-v*len(e))/6)**2+np.minimum(4,e*37))
  borders.append(float(min(.99,max(borders[-1]+.01,j/len(e)))))
 borders.append(1.)
 return [[(offset+len(y)*a)/n,(offset+len(y)*b)/n,m] for a,b,m in zip(borders,borders[1:],mots)]
def ajout(data,i,y,pan=0):
 v=min(len(data)-i,len(y))
 if v>0:data[i:i+v]+=y[:v,None]*np.sqrt([1-pan,1+pan])
def partition(n,bpm,style):
 y=np.zeros((n,2),'f');step=30/bpm
 chords={'curieux':[[50,57,65,69,76,72,69,65],[46,53,62,69,72,65,62,65],[53,60,65,69,72,79,76,72],[48,55,64,67,74,71,67,64]],'conte':[[48,55,64,67,76,72,67,62],[45,52,60,64,72,69,64,59],[41,48,57,60,67,69,72,65],[43,50,59,62,69,67,62,59]]}[style]
 for j in range(math.ceil(n/SR/step)):
  chord=chords[(j//8)%4];b=int(j*step*SR);k=j%8
  if k==0:
   x=np.arange(int(SR*step*10))/SR
   for a in [0,1,2]:
    w=math.tau*440*2**((chord[a]-69)/12)
    ajout(y,b,.069*(np.sin(w*x)+.7*np.sin(w*1.005*x))*np.minimum(1,x*7)*np.minimum(1,(x[-1]-x)*2),.38*(a-1))
  if k in [0,4]:
   x=np.arange(int(SR*.46))/SR;ajout(y,b,.29*np.sin(6.28*(54*x-3*np.exp(-34*x)))*np.exp(-10*x))
  x=np.arange(int(SR*1.36))/SR;w=math.tau*440*2**((chord[k]-69)/12)
  a=.26*(np.sin(w*x)+.37*np.sin(2.003*w*x)+.16*np.sin(3.01*w*x))*np.exp(-4.6*x)*np.minimum(1,270*x)
  ajout(y,b,a,.32*(-1)**k);ajout(y,b+int(SR*step*1.5),a*.19,-.52*(-1)**k)
 return y
def mix(s,out):
 voices(s)
 tracks=[];starts=[0]
 for p in s['plans']:
  y=norm(trim(read(p['audio'])),.165) if p['texte'] else np.zeros(0)
  if p.get('rire'):
   if p['texte'] or p['rire'] not in ['bref','fort','enfant','groupe','salle']:raise ValueError('Réserver un plan sans dialogue au rire')
   y=norm(trim(read(Path(os.getenv('PM_AUDIO_DIR',R/'audio'))/(p['rire']+'.mp3'))),.16)
   if p.get('duree'):y=y[:int(SR*(p['duree']-.16))]
   y[-960:]*=np.linspace(1,0,min(len(y),960))
  lead=round(p.get('attente',.035)*SR);total=lead+len(y)+int(SR*p.get('pause',.102))
  n=max(6,math.ceil(max(total,p.get('duree',0)*SR)/F))*F
  p.update(frames=n//F,cues=cues(p,y,lead,n))
  a=np.zeros(n,'f');a[lead:lead+len(y)]=y;p['amp']=np.clip(env(a),0,1).tolist();acting.sync(p,a,out)
  if p.get('rire'):p['ha']=p['amp']
  tracks.append(a);starts.append(starts[-1]+n)
 n=starts[-1];vo=np.concatenate(tracks)
 path=s.get('piste') or os.getenv('TOWN')
 if path:
  path=Path(path)
  if not path.is_file():raise FileNotFoundError('Music track not found: '+str(path))
  raw=subprocess.check_output([os.getenv('FFMPEG','ffmpeg'),'-v','error','-i',str(path),'-vn','-ar','48000','-ac','2','-f','f32le','-'])
  music=np.frombuffer(raw,'<f4').reshape(-1,2)
 else:
  music=partition(n,92,'conte')
 music=norm(np.resize(music,(n,2)),.076)*10**(s.get('gain_musique',0)/20)
 vo*=10**(s.get('gain_voix',0)/20)
 gain=np.ones(n//F);effects=np.zeros_like(music)
 for j,(p,a,b) in enumerate(zip(s['plans'],starts,starts[1:])):
  gain[a//F:b//F]=p.get('musique',1)
  for o in p.get('sons',[])+([{'nom':p['son'],'t':p.get('instant',0)}] if 'son' in p else []):
   k=o['nom'];i=a+int((b-a)*o.get('t',0));x=np.arange(int(.53*SR))/SR
   if k=='pop':
    y=.31*np.sin(math.tau*(235*x+1750*x*x))*np.exp(-18*x)+.115*np.sin(math.tau*1174.66*x)*np.exp(-8*x)
   elif k=='tic':
    y=np.zeros(int(SR*(b-a)/SR))
    for h in range(3):
     l=round((.13+h*.26)*len(y));u=x[:len(y)-l];y[l:l+len(u)]=.27*np.sin(math.tau*(660+110*h)*u)*np.exp(-21*u)
   elif k=='pas':y=np.tile(fx('pas',.207,j)*.19,round((b-a)/SR/.207))
   else:y=fx(k,(b-i)/SR,j)*.22
   ajout(effects,i,y*o.get('volume',1),o.get('pan',.2))
 duck=np.clip(np.sqrt((vo.reshape(-1,F)**2).mean(1))*16,0,1)
 control=np.convolve(gain*(1-.59*np.convolve(duck,[.1,.2,.4,.2,.1],'same')),[.2,.6,.2],'same')
 music*=np.interp(np.arange(n)/F,np.arange(len(gain)),control)[:,None]
 def db(x):return float(20*np.log10(1e-8+np.mean(x*x)**.5))
 idx=np.sqrt(np.mean(vo.reshape(-1,F)**2,1))>.047
 if not idx.any():raise ValueError('Narration absente')
 marge=db(vo.reshape(-1,F)[idx])-db(music.reshape(-1,F,2)[idx])
 if marge<7:music*=10**((marge-7)/20)
 for name,signal in [('voix',vo[:,None]),('musique',music),('bruitages',effects)]:
  with wave.open(str(out/(name+'.wav')),'wb') as w:
   w.setparams((signal.shape[1],2,SR,0,'NONE',''));w.writeframes(np.int16(np.clip(signal,-1,1)*32767).tobytes())
 (out/'niveaux.json').write_text(json.dumps(dict(voix=db(vo),musique=db(music),bruitages=db(effects),marge_db=max(7,marge))))
 mix=np.tanh(1.37*(vo[:,None]+music+effects))*.92
 mix[-9600:]*=np.linspace(1,0,9600)[:,None]
 with wave.open(str(out/'mix.wav'),'wb') as w:
  w.setparams((2,2,SR,0,'NONE',''));w.writeframes(np.int16(mix*32767).tobytes())
 (out/'plans.json').write_text(json.dumps(s,ensure_ascii=False,indent=1))
 return vo,starts
