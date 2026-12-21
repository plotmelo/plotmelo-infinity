from scene import *
import acting
EM.update(pleurs=(-.87,.17,1,.54,.04,.27,-.11,.26),fierte=(.74,.22,-.34,.83,.08,-.13,.034,.05),degout=(-.81,.1,-.35,.61,.18,.04,.05,.22),reflexion=(.04,0,.1,.76,-.22,.11,0,0),confusion=(-.34,.26,.4,1,.24,.05,0,.11))
def actor(stage,c,x,y,z,yaw,t,e,active,say,am,track,phase,gesture,obj,walk,seat,direction,down,roll):
 s=c.get('taille',1);pace=t*14+phase;run=abs(walk)>1;step=sin(pace if run else t*9+phase)*min(1,abs(walk))
 breath=.013*sin(3.43*t+phase);mood=e[6];body=stage.child(vec(x,y,z)+s*vec(*c.get('_offset',(0,0,0))),y=yaw,z=c.get('_tilt',0),scale=s)
 body.m=body.m@np.diag([c.get('largeur',1),1,1])
 if c.get('_traj'):
  dist=c['_traj']/s;step=sin(dist*4.12)*min(1,abs(walk))
 skin,shirt,style=c['peau'],c['haut'],c['style'];edge=color(shirt,.71);cream='FFF1CE';gold='FFBC44'
 hip=.84+c.get("_jeu",0)+breath+abs(step)*.076-.21*seat
 chest=body.child((.028*sin(2*t+phase),hip,0),x=c.get('_bend',0)+.13*run+.08*am+.035*sin(2*t+phase),y=.1*step,z=c.get('_lean',0)+.031*sin(t*3+phase)+.045*roll)
 chest.b((0,.42,0),(.91,.938,.57),shirt,.23)
 chest.b((0,.061,0),(.91,.131,.58),edge,.61)
 chest.b((0,.87,0),(.36,.211,.346),skin,.9)
 chest.b((0,.82,0),(.493,.122,.489),cream if style in ('juge','veste') else edge,.72)
 if style in ('juge','veste'):
  chest.b((0,.475,.299),(.14,.66,.035),cream)
  for j in [-1,1]:chest.child((.13*j,.601,.313),z=-j*.42).b((0,0,0),(.137,.49,.063),color(shirt,1.37),.42)
  for j in range(3):chest.o((0,.168+j*.108,.332),(.047,)*3,gold)
  if style=='juge':chest.b((0,.631,.32),(.234,.329,.065),cream)
 elif c.get('tenue')=='college':
  for j in (-1,1):
   chest.child((j*.362,.44,.28),z=j*.06).b((0,0,0),(.09,.79,.048),cream)
   chest.b((.232*j,.268,.303),(.203,.17,.036),edge,.32)
   chest.b((.232*j,.349,.329),(.206,.033,.021),cream)
  chest.b((0,.43,.306),(.043,.77,.037),gold)
  chest.b((0,.693,.33),(.072,.103,.043),cream)
  chest.o((-.201,.601,.316),(.18,.18,.038),cream)
  chest.o((-.201,.601,.344),(.117,.117,.031),'E84C42')
 elif c.get('tenue')=='marin':
  for j in range(5):chest.b((0,.2+.118*j,.286),(.86,.053,.021),cream)
  for j in [-1,1]:chest.child((.13*j,.74,.306),z=j*.72).b((0,0,0),(.16,.36,.07),'F23F34')
 elif c.get('tenue')=='salopette':
  chest.b((0,.33,.287),(.85,.51,.055),'305486')
  for j in (-1,1):
   chest.b((j*.291,.656,.304),(.129,.437,.049),'43659E');chest.o((j*.29,.531,.335),(.072,)*3,gold)
  chest.b((0,.367,.322),(.354,.244,.041),'587BAA')
 elif c.get('tenue')=='laine':
  for j in range(9):chest.b((-.368+j*.092,.419,.289),(.028,.69,.023),color(shirt,1.14))
  chest.b((0,.822,.097),(.88,.183,.614),'FFAE3C',.71);chest.b((-.2,.59,.357),(.21,.41,.095),'EE7A36')
 else:
  for j in range(2):chest.b((0,.422+.095*j,.284),(.812,.061,.048),cream if j else gold,.67)
 if c.get("insigne"):
  chest.b((.248,.625,.30),(.18,.18,.045),gold,.86);chest.o((.248,.627,.33),(.088,.09,.024),"C92A43")
 if c.get("capuche"):
  chest.b((0,.843,-.179),(.818,.254,.49),edge,.9)
  for side in (-1,1):chest.bar((.16*side,.846,.31),(.173*side,.568,.306),.023,cream)
 nod=am*.16+say*.054+(.041 if active else .019)*sin(t*6+phase)
 h=chest.child((0,1.351+breath+.014*say-.036*am,.023),x=e[5]+nod+.244*down,y=.26*track-.12*step,z=e[4]+.026*sin(3.3*t+phase)+.062*am)
 if c.get('_jeu',0)<-.02:chest.m=chest.m@rot(.12)
 blink=clamp((.078-abs((t+phase*1.6+.12*sin(2*t+phase))%(2.52+.44*sin(phase))-1.42))*19)
 head(h.child((0,0,0),scale=c.get("tete",.878)),c,e,(track,-down),blink,say,c.get('_round',0),t,am)
 for side in (-1,1):
  q=step*side;ankle=(side*.205,.112+.19*max(0,q),.32*q+.475*seat);knee=(side*.221,.461+.125*q,.067+.239*q+.39*seat)
  if c.get('_traj') and not seat:
   v=(dist/1.52+(side>0)*.5)%1;lift=max(0,sin((v-.5)*tau))
   stride=(.38-1.52*v) if v<.5 else -.38+.76*ease((v-.5)*2)
   ankle=(side*.205,.112+lift*(.29 if run else .157),stride)
   knee=(side*.214,.46+.17*lift,.08+stride*.51+.21*lift)
   q=stride/.38
  if c.get('_act')=='chute':
   k=sin(pi*clamp((c['_u']-.27)/.45))
   ankle=vec(*ankle)+k*vec(.31*side,.228,side*.44)
   knee=vec(*knee)+k*vec(.17*side,.09,.18*side+.114)
  body.bar((side*.195,hip,0),knee,.363,c.get('bas','31355D'),.25);body.bar(knee,ankle,.34,c.get('bas','31355D'),.24)
  body.b(ankle,(.367,.212,.48),c.get("baskets",edge),.68);body.b((ankle[0],ankle[1]-.062,ankle[2]),(.374,.091,.5),cream,.65)
  for k in range(2):body.b((ankle[0],ankle[1]+.093,ankle[2]+.052+.056*k),(.215,.029,.026),cream)
  arm=side==direction
  carrying=(arm if obj!='bas' else not arm) and obj
  a=vec(side*.484,.717+mood+.06*am,0)
  gesturebeat=.5-.5*cos(6*t+phase)
  target=vec(side*.562,.014+.054*sin(t*3+phase),.246-.329*q)
  if active:target+=vec(side*.057, .233*gesturebeat,.19*gesturebeat)
  if run:target=vec(side*.556,.29-q*.32,.27-.324*q)
  if am>.001:target+=(vec(side*.29,.39+am*.16,.39)-target)*ease(am*4)
  if seat:target=vec(side*.356,.36,.544)
  if arm and gesture=='pointer':target=vec(side*.82,.623+.075*sin(t*7),.495)
  if carrying and obj=='bas':target=vec(side*.54,.008,.312)
  elif carrying:target=vec(side*.473,.702+.065*sin(t*5),.418)
  if arm and obj=='appel':target=vec(side*.336,.703,.536)
  if arm and obj=='tel':target=vec(side*.626,1.119,.256)
  if arm and obj=='marteau':target=vec(side*.55,.619+.19*max(0,sin(t*5)),.51)
  if c.get('_desk') and not (arm and obj):
   target[1]=max(.571+.048*sin(t*5+phase),target[1]);target[2]=.57
  if arm and c.get('_point') is not None:
   desired=np.linalg.solve(chest.m,c['_point']-chest.p)
   target=target*(1-c['_join'])+desired*c['_join']
   if c['_join']>.999 and np.linalg.norm(target-a)>.855:raise ValueError("Contact hors de portée, rapprocher les mains ou harmoniser les tailles")
  if gesture in ("envol","salut","demande") and (arm or gesture=="envol"):
   h=ease((t-c.get("_start",0))/.33);target=target*(1-h)+vec(side*(.89+.107*sin(t*9)),.98+.258*sin(t*10+side),.31)*h
  if gesture=='caresse' and arm:target=vec(side*.65,.22+.097*sin(t*9),.43)
  if gesture=='accueil':target=vec(side*.87,.46+.06*sin(t*4),.531)
  if gesture=='essuie' and arm:target=vec(side*.216,1.245,.46)
  if not carrying:target=acting.armature(c,target,side,arm,t)
  if arm and c.get('_cible') is not None:
   target=np.linalg.solve(chest.m,c['_cible']-chest.p)
   target-=.052*unit(target-a)
  if arm and '_grip' in c:
   goal,k=c['_grip'];local=np.linalg.solve(chest.m,goal-chest.p)
   target=(1-k)*target+k*(local-.052*unit(local-a))
  v=target-a;d=min(.855,np.linalg.norm(v));u=unit(v);b=a+u*d;pole=vec(side*.47,-1,-.42)
  elbow=(a+b)*.5+unit(pole-u*pole.dot(u))*sqrt(max(.001,.435**2-d*d))
  if arm and c.get('_record') is not None:c['_record'].append(chest.at(b))
  chest.bar(a,elbow,.313,shirt,.37);chest.o(a,(.31,)*3,shirt);chest.bar(elbow,elbow*.115+b*.885,.277,shirt,.32);chest.o(elbow,(.28,)*3,shirt)
  chest.bar(elbow*.23+b*.77,elbow*.09+b*.91,.284,edge,.31)
  palm=chest.child(b+.052*unit(b-elbow),x=.24,y=side*.16,z=side*.15)
  if '_palms' in c:c['_palms'].append(palm.p)
  if arm and '_hand' in c:c['_hand'].append(palm.p)
  palm.b((0,0,0),(.217,.219,.23),skin,.8)
  for j in range(3):
   finger=palm.child((side*.052*(j-1),-.046,.043),x=.33+.24*gesturebeat)
   finger.b((0,-.023,.047),(.058,.107,.079),skin,.95)
  palm.o((-.086*side,.02,.034),(.088,.122,.09),skin)
  if arm and gesture=='pointer':palm.bar((0,.041,.067),(.16*side,.081,.153),.064,skin)
  if carrying:prop(palm.child((0,.114,.095),y=side*.91 if obj=='tel' else side*.36 if obj=='appel' else .08,z=.16*sin(t*5)),'tel' if obj=='bas' else obj)

def head(h,c,e,gaze,blink,say,rounding,t,amp):
 skin,hair,cut=c['peau'],c['cheveux'],c['coupe'];dark=color(hair,.60);hi=color(hair,1.24);brow='462637';style=c['style']
 smile,shock,frown,lids,asym,_,_,opened=e
 op=min(1.,opened+say*.88+amp*.34)
 if '_lip' in c:op=c['_lip']
 w0,h0,r0={'long':(1.05,1.13,.77),'carre':(1.15,1.063,.49),'large':(1.19,1.01,.71),'ovale':(1.083,1.084,.91),'coeur':(1.091,1.025,.82),'rond':(1.12,1.045,.89)}.get(c.get('visage'),(1.11,1.035,.73))
 h.b((0,-.018*op,0),(w0,h0+.035*op,.855),skin,r0)
 if c.get('senior'):
  for y in (.314,.354):h.curve([(-.14,y,.434),(0,y-.017,.435),(.14,y,.434)],.009,color(skin,.77))
 for s in (-1,1):
  h.o((s*.555,-.047,0),(.175,.29,.185),skin);h.o((s*.581,-.04,.055),(.084,.15,.087),color(skin,.82))
  if cut in ('queue','carre','chignon'):h.o((s*.59,-.193,.05),(.086,)*3,'FFCA51')
  eyeform={'fins':.78,'doux':.92,'grands':1.074,'ronds':1.03,'amande':.89}.get(c.get('yeux'),1)
  x=s*(.208+c.get('ecart',0));eh=max(.02,lids*eyeform*(1-blink)*(1+s*asym*.48))
  if eh>.24:
   eye=h.child((x,.026,.419),y=.095*s)
   eye.o((0,.012,0),(.233,.285*eh,.068),'452130')
   eye.o((0,0,.008),(.226,.269*eh,.069),'FFEFDB')
   iris=eye.child((gaze[0]*.046,gaze[1]*.047*eh,.04))
   iris.o((0,0,0),(.152,.199*min(1,eh),.038),'391C28')
   iris.o((0,-.022*eh,.01),(.125,.138*min(1,eh),.029),c.get('iris','99512D' if style!='juge' else '305764'))
   iris.o((0,.009,.023),(.106,.133*min(1,eh),.02),'22152C')
   iris.o((-.026,.043*min(1,eh),.039),(.047,.052,.017),'FFFFFF',1.25)
   iris.o((.033,-.027,.036),(.019,)*3,'FFE99A',1)
  else:h.curve([(x-.096,.0,.436),(x,.042*smile,.452),(x+.096,0,.424)],.031,brow)
  height=.245+shock*.051+s*asym*.39
  h.curve([(x-s*.105,height+.063*frown,.44),(x+s*.018,height+.026,.439),(x+s*.108,height-.049*frown,.415)],.046 if style!='juge' else .063,brow if style!='juge' else 'EFF2EA')
  for j in range(3):h.o((x+s*(.043+.031*j),-.139-.011*(j%2),.423-j*.004),(.014,.017,.013),color(skin,.72))
  if c.get('lunettes'):
   pts=[(x+.164*cos(j*pi/9),.012+.173*sin(j*pi/9),.517) for j in range(19)]
   h.curve(pts,.021,'342033')
   if s>0:h.bar((-.05,.026,.519),(.05,.026,.519),.018,'342033')
  if style=='maman' or c.get('senior'):
   h.curve([(x+.083*s,-.089,.431),(x+.13*s,-.11,.41)],.011,'B86853')
   if frown>.7:h.o((x,-.085,.46),(.04,.043,.018),'B7DDFF')
 h.o((0,-.086,.431),{'large':(.199,.14,.142),'fin':(.097,.126,.138),'bouton':(.11,.083,.101),'droit':(.124,.163,.126),'rond':(.162,.143,.162)}.get(c.get('nez'),(.118,.095,.102)),color(skin,.98))
 # curved lips and moving jaw
 w=max(.055,.148+.065*smile+.053*op-.093*rounding)
 y=-.245-.042*op
 if op<.085:
  h.curve([(w*j/3,y+smile*.051*(j/3)**2,.437) for j in range(-3,4)],.023,'6F3038')
 else:
  height=.024+.175*op
  h.b((0,y,.435),(w*2,height,.033),'45172B',-1,smile-2)
 h.b((0,.257,-.169),(1.17,.65,.77),hair,.78)
 if c.get('barbe'):
  h.b((0,-.394,.138),(1.016,.303,.53),dark,.85)
  for j in [-1,1]:h.child((j*.436,-.254,.306),z=-j*.4).o((0,0,0),(.17,.448,.17),hair)
 if c.get('_larme',0)>.1:
  for j in [-1,1]:
   yy=.22*((t*1.4+j*.21)%1)*c['_larme'];h.o((j*.21,-.119-yy,.459),(.045,.079,.038),'81CEFF',1.11)
 if c.get('_act')=='sanglot':
  for j in [-1,1]:
   h.curve([(j*.2,-.08,.46),(j*.216,-.165,.448),(j*.226,-.228-.05*sin(6*t+j),.44)],.023,'A5EEFF')
   h.o((j*.226,-.229-.05*sin(6*t+j),.45),(.043,.062,.032),'D3FAFF')
 if cut in ('meche','vagues','rideau','tresses'):
  h.b((0,.456,-.033),(1.177,.365,.893),hair,.9)
  for j in [-1,1]:
   h.b((j*.501,.228,0),(.211,.43,.49),dark,.88)
   if cut in ('rideau','tresses'):
    for k in range(7):
     x=j*(.563+.04*sin(k*2.9+t*.66));h.o((x,.34-.153*k,.147 if cut=='tresses' else -.071),(.24,.269,.292 if cut=='tresses' else .59),hair if k%2 else color(hair,1.12))
    h.o((j*.57,-.603,.151),(.211,.12,.24),'FF7861')
  for k in range(10):
   x=(k-4.5)*.108;side=1 if cut=='meche' or x<0 else -1
   b=h.child((x,.486+.065*cos(k*.56),.302-.28*x*x),z=side*(.72+.13*sin(k)))
   b.o((0,0,0),(.257,.407,.321),color(hair,.89+.085*(k%4)))
   b.o((-.041,.03,.127),(.029,.213,.024),color(hair,1.36))
 elif cut in ('frise','afro'):
  for j in range(12):
   a=j*.524
   h.o((.432*cos(a),.50+.06*cos(3*a),.35*sin(a)-.02),(.389,.365,.363),hair if j%2 else color(hair,.92))
  h.o((0,.56,-.1),(1.06,.45,.86),hair)
  for s in (-1,1):
   for j in range(3):h.o((s*.506,.34-.142*j,-.027),(.234,.268,.4),hair)
 else:
  if cut in ('carre','chignon','queue'):
   h.b((0,.019,-.308),(1.285,1.15,.599),hair,.8)
   for s in (-1,1):
    h.child((s*.519,.08,.109),z=s*(.11+.024*sin(t*4))).o((0,0,0),(.221,.99 if cut=='carre' else .69,.465),hair)
   if cut!='carre':h.o((.14,.604,-.325),(.58,.58,.52),hair)
   if cut=='queue':h.child((.41,.4,-.33),z=.52+.19*sin(t*8)).o((0,-.37,0),(.4,1.22,.418),hair)
  for j in range(6):
   f=h.child((.31-.138*j,.478+.048*sin(j-.5),.265-.031*abs(j-2)),z=.55-j*.044)
   f.o((0,0,0),(.449,.302,.385),hair if j%2 else color(hair,1.10))

 if style=='juge' or c.get('moustache'):
  for s in [-1,1]:h.child((.084*s,-.152,.49),z=-s*.32).o((0,0,0),(.186,.073,.052),hair)

