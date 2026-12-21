from scene import *
def auto(s):
 s.setdefault('roles',{}).setdefault('narrateur',{'voix':'marius'})
 for i,p in enumerate(s['plans']):
  p.setdefault('role','narrateur');s['roles'][p['role']].setdefault('voix','marius')
  p.setdefault('acteurs',[]);p.setdefault('lieu','rue')
  for a in p['acteurs']:
   c=s['roles'][a['id']]
   g=c.get('age','adulte')
   c.setdefault('taille',dict(enfant=.69,ado=.87,senior=.93).get(g,1))
   c.setdefault('tete',dict(enfant=1.09,ado=.95).get(g,.878))
   c.setdefault('largeur',dict(enfant=.91,senior=1.06).get(g,1))
   c.setdefault('senior',g=='senior')
  choix=p.get('cadre','duo' if len(p['acteurs'])>1 else 'large' if not p['acteurs'] else 'reaction' if '?' in p.get('texte','') else 'moyen')
  p.setdefault('camera',dict(duo=[.51,2,7,0,1.51,0,1.09],large=[3,4,10,0,2,0,1.03],reaction=[-.27,2.1,3.54,0,2,0,1.37],moyen=[.53,1.67,5.63,0,1.63,0,1.23],aerien=[7,16,19,0,3,-2,.78])[choix])
  p.setdefault('graine',s.get('ville',21))
  if s.get('vivant') and p['lieu'] in ('ville','rue'):p.setdefault('vie',True)
  for e in p.get('effets',[]):
   if e.get('son',True):p.setdefault('sons',[]).append(dict(nom={'portail':'vent','impact':'coup','eclair':'cles'}.get(e['type'],'pop'),t=e.get('t',.2),volume=.58))
def vie(f,p,t,u):
 from ville import box,arbre,fig
 r=random.Random(p['graine'])
 if p['lieu'] in ('ville','rue','place'):
  for j in range(3):
   b=f.child(((t*1.65+j*5+2)%16-8,.03,-3.3),y=1.57)
   c=r.choice(['CC3844','FFC547','35AAAA'])
   b.b((0,.445,0),(1.19,.67,2.25),c,.44)
   b.b((0,.887,-.13),(1.076,.64,1.39),'305164',.43)
   b.b((0,1.243,-.13),(1.124,.154,1.43),c,.6)
   for k in (-1,1):
    box(b,(k*.582,.88,-.14),(.067,.65,.124),c)
    box(b,(k*.372,.5,1.131),(.248,.141,.04),'FFF0AF',1.36)
    for l in (-1,1):
     b.o((k*.578,.251,l*.679),(.221,.5,.5),'272436');b.o((k*.679,.251,l*.679),(.071,.272,.272),'CCBDB8')
  for j in range(3):
   a=dict(id=str(j),x=(-6+j*4.67+t*.86),z=-5.4,angle=1.57,action='marche',emotion='neutre')
   fig(f,dict(roles={str(j):dict(peau=['D98A52','804129','F6B17F'][j],cheveux='482336',haut=['FFD859','E24377','16838B'][j],coupe=['frise','queue','court'][j],taille=.77)}),a,t,u,0,0)
 if p['lieu'] in ('chambre','salon'):
  for side in [-1,1]:
   b=f.child((side*2.15,0,-1.23))
   box(b,(0,1,0),(.087,2,.087),'BA6D39')
   b.b((0,2,0),(.67,.59,.65),'FFAD4D',.38,1.34);b.o((0,1.71,0),(.3,.18,.3),'FFDE86',1.52)
   for i in range(5):box(b,(0,.07+i*.127,0),(.75,.113,.504),['D45558','259177','F8B655'][i%3])
def special(f,p,u,t):
 for e in p.get('effets',[]):
  v=(u-e.get('t',.2))/e.get('duree',.7)
  if not 0<v<1:continue
  name=e['type'];c=e.get('couleur','6DFAFF');g=f.child(e['p'],scale=e.get('taille',1)*min(1,sin(v*pi)*4))
  if name=='portail':
   for j in range(32):
    b=g.child((0,0,0),z=j*tau/32+t*.94)
    b.b((0,1.26,0),(.268,.081,.123),c,.7,1.45)
    b.o((0,1.399+.051*sin(7*j+5*t),0),(.095,)*3,'FFF8D6',1.41)
  if name=='eclair':
   q=vec(0,3,0)
   for j in range(10):
    b=vec(.16*sin(j*77+t*30),2.7-.3*j,0);g.bar(q,b,.063,c);q=b
  for j in range(21):
   a=j*2.4;d=(.13+(j%5)*.24)*(.38+v*1.26)
   b=g.child((d*cos(a),d*sin(a)+v*.44,.2*sin(j)),z=t*2)
   for k in [1,-1]:b.b((0,0,0),(.118 if k>0 else .03,.118 if k<0 else .03,.036),c if j%3 else 'FFF8C6',.3,1.72)
def chien(f,t,u,kind):
 g=sin(12*t)*(.07 if kind=="repos" else 1);x=-2.24+4.48*u if kind=='passe' else .01
 a=f.child((x,-.034+.024*abs(g),.0),y=1.07 if kind=='passe' else .15)
 a.b((0,.354,0),(.455,.399,.71),'AA5225',.86)
 a.b((0,.645,.321),(.643,.567,.54),'D17A38',.82)
 a.o((0,.548,.585),(.371,.21,.157),'FFE098')
 a.o((0,.59,.668),(.151,.097,.083),'321E2B')
 for k in [-1,1]:
  a.o((k*.131,.696,.591),(.083,.103,.057),'2B1626')
  a.child((k*.321,.737,.301),z=k*(.31+g*.35)).o((0,-.065,0),(.18,.37,.229),'713220')
  for l in [-1,1]:a.bar((k*.136,.27,l*.237),(k*.136,.075,l*.237+g*k*l*.134),.113,'FFD185')
 a.bar((0,.4,-.342),(.21*sin(12*t),.652,-.491),.101,'AB582D')
 a.b((0,.467,.218),(.489,.133,.336),'00969C',.71);a.o((0,.416,.403),(.107,.12,.038),'FFD143')
 for k in (-1,1):a.o((k*.121,.719,.622),(.026,)*3,'FFF7ED',1.31)
 if kind=='balle':
  a.o((0,.432,.72),(.23,)*3,'EC3232');a.o((0,.429,.73),(.233,.044,.232),'FFBC27')
def audit(s):
 alerts=[]
 for j,p in enumerate(s['plans'],1):
  def flag(k,msg):
   row=[j,k,msg]
   if row not in alerts:alerts.append(row)
  for m in p.get('titres',[]):
   if not .09<m.get('y',.22)<.82 or abs(.5-m.get('x',.5))+.26*m.get('taille',.076)*len(m['texte'])>.45:flag(0,'titre à vérifier')
  if not .1<=p.get('sy',.702)<=.8:flag(0,'sous-titres hors zone')
  for u in [0,.25,.5,.75,1]:
   k=round(u*(p['frames']-1));cam=np.array(p['camera']);cam=cam+(np.array(p.get('vers',cam))-cam)*ease(u)
   eye=cam[:3];front=unit(cam[3:6]-eye);right=unit(np.cross(front,[0,1,0]));up=np.cross(right,front)
   positions=[]
   for a in p['acteurs']:
    q=vec(a['x'],a.get('y',0),a.get('z',0));q+=(vec(*a.get('fin',q))-q)*u
    scale=s['roles'][a['id']]['taille']*a.get('echelle',1)
    if any(np.linalg.norm(q-v)<.65*scale for v in positions):flag(k,'torses proches')
    positions.append(q.copy())
    q[1]+=scale*(2.18-.21*(a.get('action')=='assis'))+u*u*a.get('monte',0)
    d=q-eye;z=front.dot(d)
    if z<=0 or abs(d.dot(right))*cam[6]>.272*z or abs(d.dot(up))*cam[6]>.488*z:flag(k,'tête hors cadre possible '+a['id'])
  for a,b,w in p['cues']:
   if a>=b or a<0 or b>1.001:flag(0,'repères invalides '+w)
 return alerts
