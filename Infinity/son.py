from pathlib import Path
import numpy as np,subprocess,wave,math,os
from vocal import R,voices
SR=48000;F=1600
def read(file):
 return np.frombuffer(subprocess.check_output([os.getenv('FFMPEG','ffmpeg'),'-v','error','-i',str(file),'-ac','1','-ar',str(SR),'-f','f32le','-'],timeout=25),np.float32)
def trim(y):
 x=np.flatnonzero(abs(y)>.012*max(abs(y).max(),.01))
 if not len(x):raise ValueError('Son silencieux')
 return y[max(0,x[0]-2900):x[-1]+4200]
def norm(y,g):
 return y*min(g/(np.mean(y*y)**.5+.0001),.93/(abs(y).max()+.00001))
def env(y,rate=1):
 a=y.reshape(-1,F); rms=np.sqrt((a*a).mean(1));e=np.clip(rms/max(np.percentile(rms,91),.063)*rate,0,1)
 return np.convolve(e,[.16,.68,.16],'same')
def fx(kind,dur,seed):
 n=int(SR*dur);x=np.arange(n)/SR;r=np.random.default_rng(seed);a=r.normal(size=n)
 if kind in ('coup','pas','porte'):
  y=(np.sin(6.28*(119*x-24*x*x))+.37*a)*np.exp(-22*x)
  if kind=='porte':y+=np.roll(y,13440)*.74
 elif kind=='pluie':y=(np.convolve(a,np.ones(10),'same')*.19+a*.034)
 elif kind=='sonnerie':y=(np.sin(6.28*787*x)+np.sin(6.28*1049*x))*np.exp(-(x%.38)*7)*.4
 elif kind=='sifflet':y=np.sin(6.28*(1890*x-840*x*x))*np.exp(-7*x)
 elif kind=='cles':y=(np.sin(6.28*2812*x)+np.sin(6.28*3810*x))*np.exp(-15*(x%.126))*.17
 elif kind=='vent':y=np.convolve(a,np.ones(70),'same')*.02
 else:raise ValueError(kind)
 return y*np.minimum(1,np.minimum(x,dur-x)*95)
def score(n,loc):
 # Original plucked notes with a soft second harmonic and drifting sustain
 if loc=="quai":
  music=np.zeros(n)
  for j,i in enumerate(range(0,n,int(SR*.38))):
   x=np.arange(min(n-i,int(SR*2.04)))/SR
   chord=[[41,57,60,65,69,60],[38,57,62,65,69,72],[34,53,58,62,65,67],[36,55,60,64,67,62]][j//6%4]
   freq=440*2**((chord[j%6]-69)/12)
   note=(np.sin(math.tau*freq*x)+.41*np.sin(math.tau*freq*2.003*x)+.14*np.sin(math.tau*freq*3.007*x))
   music[i:i+len(x)]+=note*(1-np.exp(-65*x))*np.exp(-2.2*x)*min(1.3,.58+i/n)
  return music
 y=np.zeros(n);gap={'diner':.74,'parc':.214,'tribunal':.382,'loft':.31}[loc]
 notes={'diner':[50,57,65,69,60,67,64,55,46,53,62,69,48,55,64,67],'tribunal':[41,0,60,57,0,45,0,55,48,0,62,0,57,53,52,0],'loft':[38,0,57,0,53,0,52,0,41,0,60,0,59,57,53,52],'parc':[48,60,67,69,0,64,0,60,43,59,62,64,0,67,64,62]}[loc]
 for j,t in enumerate(range(0,n,int(gap*SR))):
  midi=notes[j%len(notes)]
  if not midi:continue
  f=440*2**((midi-69)/12);q=np.arange(min(n-t,int(SR*gap*4.3)))/SR
  pulse=(1-np.exp(-q*85))*np.exp(-q*(1.9 if loc=='diner' else 6))
  y[t:t+len(q)]+=pulse*(np.sin(6.283*f*q)+.39*np.sin(12.58*f*q)+.19*np.sin(6.297*f*q))
 return y
def timing(s):
 # Recalage par images entières. Protéger les temps forts choisis par l'auteur.
 media=[]
 for p in s['plans']:
  data=trim(read(p['audio'])) if p.get('audio') else np.zeros(0)
  lead=round(p.get('avant',.08)*30)
  minimum=max(6,round(p.get('duree',0)*30))
  end=lead+math.ceil(len(data)/F)
  n=max(minimum,end+round(30*p.get('apres',.16)))
  media.append([p,lead,data,n,max(minimum,end+1)])
 if s.get('cible') is not None:
  initial=sum(m[3] for m in media)
  left=round(float(s['cible'])*30)-initial
  for _ in range(7):
   for m in media:
    p=m[0]
    if left==0:break
    if not p['texte'] or any(k in p for k in ('apres','silence','rire','duree')):continue
    if left<0 and m[3]<=m[4]:continue
    extra=1 if left>0 else -1
    m[3]+=extra;left-=extra
  if left:
   raise ValueError(f"Durée mesurée {initial/30:.2f} s pour {s['cible']} s demandées. "+("Ajouter du jeu ou des répliques" if left>0 else "Raccourcir les répliques")+f" ({abs(left)/30:.2f} s au minimum). Les prises sont en cache.")
 return media

def prepare(s,job):
 voices(s)
 pieces=[];cursor=0
 for i,(p,lead,data,n,_) in enumerate(timing(s)):
  p.update(n=n,start=cursor,lead=lead)
  speech=np.zeros(n*F);ha=np.zeros_like(speech);sounds=np.zeros_like(ha)
  def add(buf,x,j=0):
   start=max(0,j);w=x[max(0,-j):][:len(buf)-start]
   if len(w):buf[start:start+len(w)]+=w
  if len(data):
   data=norm(data,.138);add(speech,data,lead*F)
   if lead<0:
    if cursor==0:raise ValueError('Interruption initiale')
    add(pieces[-1][0],data[:abs(lead)*F],len(pieces[-1][0])+lead*F)
  if p.get('rire'):
   mode=p['rire'];name={'retenu':'bref','nerveux':'fort','sarcastique':'bref'}.get(mode,mode)
   laugh=read(R/'audio'/(name+'.mp3'))
   if mode=='nerveux':laugh=laugh[10000:88000]
   if mode=='sarcastique':laugh=laugh[7000:]
   if name=='groupe':laugh=laugh[9600:];add(ha,norm(read(R/'audio/salle.mp3'),.054),9500)
   if name=='enfant':laugh=laugh[44000:]
   if name=='fort':laugh=laugh[18200:]
   add(ha,norm(laugh,.108 if mode!='retenu' else .059))
   ha*=np.minimum(1,np.arange(len(ha))[::-1]/12100)
  if p.get('son'):add(sounds,fx(p['son'],n/30,i)*(.105 if p['son']!='sifflet' else .043))
  if p.get('objet')=='cles':add(sounds,fx('cles',.43,i)*.092,4700)
  if p.get('course') or p.get('marche'):
   for j in range(0,n,7 if p.get('course') else 13):add(sounds,fx('pas',.23,i+j)*.082,j*F)
  pieces.append((speech,ha,sounds));cursor+=n
  p['levels']=env(speech,1.3).tolist();p['ha']=env(ha,1.17).tolist()
  sp=np.abs(np.fft.rfft(speech.reshape(-1,F)*np.hanning(F)))
  # Approximation acoustique de l'arrondissement, sans alignement forcé
  p['round']=(np.clip(sp[:,9:25].sum(1)/(sp[:,9:88].sum(1)+1)-.37,0,.52)*np.array(p['levels'])*1.6).tolist()
  p['end']=min(n,lead+round(len(data)/F))
 speech,ha,fxs=[np.concatenate(a) for a in zip(*pieces)]
 music=score(len(speech),s['lieu'])*s.get('musique',.048)
 duck=np.interp(np.arange(len(speech)),np.arange(cursor)*F,np.convolve(env(speech+ha),np.ones(7)/7,'same'))
 music*=1-.76*duck
 if s['lieu']=='parc':fxs+=.046*fx('vent',cursor/30,8)
 mix=speech+ha+music+fxs
 mix+=np.pad(mix[:-3720],(3720,0))*.069
 for p in s['plans']:
  if p.get('silence'):mix[p['start']*F:(p['start']+p['n'])*F]=0
 mix*=np.minimum(1,np.arange(len(mix))[::-1]/9810)
 mix=.93*np.tanh(mix*1.14)
 with wave.open(str(job/'mix.wav'),'wb') as w:w.setparams((1,2,SR,0,'NONE',''));w.writeframes((mix*32767).astype('<i2').tobytes())
 return cursor
