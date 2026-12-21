"""Interprétation superposée au rig World 2. Unités en secondes puis images 30 Hz."""
from scene import *
from smoothing import smooth_channel
import subprocess,wave,hashlib,json,tempfile,os
D=Path(__file__).parent
def sync(p,signal,out):
 if not p.get('texte') or not any(a.get('parle') for a in p['acteurs']):return
 pcm=(np.clip(signal,-1,1)*32767).astype('<i2').tobytes()
 dest=out/('labial-'+hashlib.sha256(pcm).hexdigest()[:20]+'.json')
 try:
  if not dest.exists():
   with tempfile.TemporaryDirectory(dir=out) as d:
    name=Path(d)/'mono.wav'
    with wave.open(str(name),'wb') as w:
     w.setparams((1,2,48000,0,'NONE',''));w.writeframes(pcm)
    r=subprocess.run([os.getenv('RHUBARB',str(D/'rhubarb/rhubarb')),'-r','phonetic','-f','json','--threads','1',name],capture_output=True,timeout=45,check=True)
    data=json.loads(r.stdout)['mouthCues']
    if not any(x['value']!='X' for x in data):raise ValueError('aucune bouche')
    tmp=Path(d)/'result.json';tmp.write_text(json.dumps(data));tmp.replace(dest)
  shapes={'A':(0,0),'B':(.19,-.18),'C':(.46,-.1),'D':(.94,0),'E':(.44,.67),'F':(.27,1),'G':(.12,.05),'H':(.39,-.06),'X':(0,0)}
  cues=json.loads(dest.read_text());n=p['frames'];v=np.zeros((n,2))
  for x in cues:v[round(x['start']*30):round(x['end']*30)]=shapes[x['value']]
  p['levres']=[[round(float(k),3) for k in smooth_channel(ch.tolist(),30,10,.64)] for ch in v.T]
  for j in np.flatnonzero(v[:,0]==0):p['levres'][0][j]=0
 except (ValueError,OSError,KeyError,subprocess.SubprocessError) as e:
  p['secours_labial']=str(e);print('Retour amplitude',e)
def pose(c,a,e,u,t,h,talk):
 jeu=a.get('jeu','');c['_act']=jeu;c['_u']=u
 if talk or a.get('parle'):
  if a.get('_lip') is not None:c['_lip'],c['_round']=a['_lip']
 w=ease(u*5);v=w*ease((1-u)*7)
 beat=sin(pi*u)**2
 if jeu=='rire':
  pulse=a.get('_ha',.5+.45*sin(t*16))
  c['_jeu']=w*(-.12+.19*pulse);c['_bend']=w*(.27-.47*pulse);c['_lean']=.105*sin(t*7)*v
  e[5]=.22-.48*pulse;e[7]=.21+.76*pulse;e[3]=.05+.43*(1-w);e[6]=.112*pulse
 if jeu=='sanglot':
  pulse=sin(21*t+.9*sin(t*5))
  c['_jeu']=-.119*w+.023*pulse;c['_bend']=.13*w;c['_lean']=-.056*w
  e[3]=.74-.65*ease((u-.35)*4);e[5]=.018+.12*w+.038*pulse;e[7]=.09+.085*pulse
  c['_larme']=w
 if jeu=='question':
  c['_lean']=-.116*beat;c['_bend']=.08*v;e[4]+=.084*v;e[1]+=.52*beat
 if jeu in ('accuse','proteste'):
  thrust=sin(2*pi*u-.6)
  c['_bend']=(.17 if jeu=='accuse' else -.086)*v
  c['_lean']=.07*thrust*v;c['_jeu']=.061*v*thrust
  e[5]+=.067*sin(11*t);e[6]+=.079*v
 if jeu=='chute':
  k=ease((u-.36)/.32);hop=sin(pi*clamp((u-.36)/.32));bounce=sin(pi*clamp((u-.68)/.17))
  c['_tilt']=1.57*k-.14*sin(pi*clamp((u-.19)/.17))-.1*bounce
  c['_offset']=(.903*k,.694*k+.40*hop+.137*bounce,0)
  e[3]=1.23-.99*ease((u-.66)*28)*ease((.88-u)*16)
  e[7]=.63*hop+.16;e[5]=-.18*hop
 if jeu=='caresse':c['_bend']=.064*w;c['_lean']=-.034*w;c['_cible']=a.get('_cible')
def armature(c,target,side,arm,t):
 j=c.get('_act');u=c.get('_u',0)
 if not j:return target
 h=ease(u*5);wave=sin(7*t);b=side
 if j=='rire':q=vec(.19*b,.286+.09*wave,.511) if arm else vec(.47*b,.91+.08*wave,.512)
 elif j=='sanglot':q=vec(.246*b,1.12+.08*sin(9*t),.59) if arm else vec(.25*b,.31,.525)
 elif j=='accuse' and arm:q=vec(.41*b,.68+.09*wave,.53)
 elif j=='proteste' and arm:q=vec(.04*b,.51+.11*wave,.53)
 elif j=='proteste':q=vec(b*(.71+.1*wave),.74+.21*sin(7*t+b),.315)
 elif j=='question' and arm:q=vec(b*.67,.44+.16*wave,.525)
 elif j=='chute':
  k=sin(pi*clamp((u-.25)/.45));q=vec(b*(.45+.4*k),.14+1.07*k,.43)
 elif j=='caresse' and arm:q=vec(.59+.082*sin(t*6),.176+.044*sin(t*12),.45)
 else:return target
 return target*(1-h)+q*h
def cat(f,o,t,u,hand):
 fur=o.get('couleur','393149');cream='FFF1D1';rose='FE8797'
 nod=.028*sin(t*12)
 f.o((0,.318,0),(.49,.57,.53),fur)
 f.o((0,.289,.173),(.296,.401,.249),cream)
 for s in (-1,1):
  f.o((s*.193,.166,-.023),(.224,.28,.321),fur)
  f.b((s*.124,.129,.19),(.139,.21,.159),fur,.74)
  f.o((s*.124,.063,.211),(.16,.108,.188),cream)
 pts=[(.18+.053*k,.16+.52*(k/9)**2+.09*sin(t*5-k*.4),-.14+.098*cos(t*4+k*.21)) for k in range(10)]
 f.curve(pts,.09,fur);f.o(pts[-1],(.108,)*3,cream)
 h=f.child((0,.589+nod,.066),z=.092*sin(t*6),y=-.12+.14*sin(t*3))
 h.b((0,0,0),(.627,.483,.474),fur,.84)
 for s in (-1,1):
  ear=h.child((s*.216,.212,0),z=-s*(.36+.14*sin(9*t)))
  for k in range(6):
   ear.o((0,k*.033,0),(.205-k*.031,.115,.14-k*.017),fur)
  ear.o((0,.048,.048),(.099,.14,.05),rose)
  if u<.26 or u>.75:
   h.o((s*.134,.022,.22),(.137,.16,.054),'90F5BF',.3)
   h.o((s*.132,.024,.241),(.074,.141,.032),'201632')
   h.o((s*.132-.016,.057,.261),(.036,)*3,'FFFDF3',1)
  else:h.curve([(s*.067,.014,.235),(s*.14,.055,.239),(s*.197,.012,.223)],.021,'FDE298')
  h.o((s*.058,-.084,.225),(.14,.099,.063),cream)
  for k in (-1,1):h.bar((s*.118,-.077,.244),(s*.35,-.091+.046*k,.22),.009,cream)
 h.o((0,-.045,.263),(.064,.046,.032),rose)
 if o.get('poisson'):
  fish=h.child((0,-.155,.296),z=.1*sin(t*9))
  fish.o((0,0,0),(.371,.161,.102),'FF6030')
  for s in (-1,1):fish.o((.205,s*.034,0),(.126,.096,.04),'FFA227')
  fish.o((-.1,.012,.056),(.052,)*3,'FFF9EA');fish.o((-.1,.012,.082),(.024,)*3,'271831')
def checkpaths(s):
 flags=[]
 for i,p in enumerate(s['plans']):
  seen=set()
  for k in range(p['frames']):
   u=k/max(1,p['frames']-1);pts=[]
   for a in p['acteurs']:
    pt=vec(a['x'],a.get('y0',a.get('y',0)),a.get('z',0));pt+=(vec(*a.get('fin',pt))-pt)*(u if a.get('action') in ('marche','course') else ease(u))
    role=s['roles'][a['id']];r=.38*role['taille']*role['largeur']*a.get('echelle',1)
    for name,q,r2 in pts:
     pair=(a['id'],name)
     if pair not in seen and np.linalg.norm(q-pt)<r+r2:
      flags.append(dict(plan=i+1,image=k,risque='proximité des racines',acteurs=pair));seen.add(pair)
    pts.append((a['id'],pt,r))
 return flags

def direct(s):
 if not s.get('direction'):return
 for p in s['plans']:
  actors=p.get('acteurs',[])
  for a in actors:
   speaking=bool(p.get('texte')) and a['id']==p.get('role','narrateur')
   a.setdefault('parle',speaking)
   if len(actors)==2:
    other=actors[1-actors.index(a)]
    side=1 if other.get('x',0)>a.get('x',0) else -1
    a.setdefault('angle',side*.58);a.setdefault('yeux',side*.75);a.setdefault('main',side)
   if 'jeu' not in a:
    guess={'rire':'rire','pleurs':'sanglot','colere':'accuse','choc':'proteste','doute':'question'}.get(a.get('emotion'))
    if p.get('chat') and a.get('action')=='caresse':guess='caresse'
    if guess:a['jeu']=guess
  if len(actors)==1 and actors[0].get('jeu')=='chute':
   a=actors[0];r=s['roles'][a['id']].get('taille',1);x=a.get('x',0)-.44*r
   p.setdefault('camera',[x,1.58*r,7.15*r,x,1.36*r,0,1.025])

def passgift(p,u):
 o=p['transfert'];names=o['de'],o['a']
 if names[0]==names[1] or any(sum(a['id']==name for a in p['acteurs'])!=1 for name in names):raise ValueError('Transfert entre deux acteurs distincts requis')
 source,target=[next(a for a in p['acteurs'] if a['id']==name) for name in names]
 k=1 if source['x']<target['x'] else -1
 m=vec(*o.get('centre',[(source['x']+target['x'])/2,1.36,.52]))
 m[0]+=k*.37*(ease((u-.56)/.36)+ease((u-.07)/.36)-1)
 m[1]+=.082*sin(pi*ease((u-.07)/.86))-.045*ease((u-.68)/.31)
 release=ease((u-.53)/.31);reach=ease((u-.17)/.29)
 return m,{names[0]:(k,m-vec(.248*k,0,0),1-release),names[1]:(-k,m+vec(.248*k,0,0),reach)}
def package(f,m,o):
 g=f.child(m);r=o.get('ruban','FFE486')
 g.b((0,0,0),(.30,.298,.29),o.get('couleur','D22853'),.23)
 g.b((0,.112,0),(.329,.081,.315),o.get('couvercle','F94068'),.25)
 g.b((0,0,0),(.054,.312,.323),r,.08)
 for i in [-1,1]:
  g.child((i*.05,.195,0),z=i*.43).o((0,0,0),(.134,.065,.057),r)
