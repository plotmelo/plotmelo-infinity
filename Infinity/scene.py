from math import *
from pathlib import Path
import ctypes as C,numpy as np,random,functools
from PIL import Image,ImageFilter
R=Path(__file__).resolve().parent
def vec(*a):return np.array(a,float)
def unit(v):return v/(np.linalg.norm(v)+1e-10)
def rot(x=0,y=0,z=0):
 a,b,c,d,e,f=cos(x),sin(x),cos(y),sin(y),cos(z),sin(z)
 return np.array([[c*e,c*-f,d],[a*f+b*d*e,a*e-b*d*f,-b*c],[b*f-a*d*e,b*e+a*d*f,a*c]])
@functools.lru_cache(None)
def rgb(c):return tuple(bytes.fromhex(c))
def color(c,k):return bytes(min(255,int(v*k)) for v in rgb(c)).hex()
class Frame:
 def __init__(self,out,p=(0,0,0),m=np.eye(3)):self.out=out;self.p=np.asarray(p);self.m=m
 def at(self,p):return self.p+self.m@p
 def child(self,p,x=0,y=0,z=0,scale=1):return Frame(self.out,self.at(p),self.m@rot(x,y,z)*scale)
 def b(self,p,size,c,r=.2,glow=0):
  self.out.append((*self.at(p),*self.m.T.flat,*size,*rgb(c),r,glow))
 def o(self,p,size,c,g=0):self.b(p,size,c,-1,g)
 def bar(self,p,q,w,c,r=.87,d=None):
  p=np.asarray(p);q=np.asarray(q);u=unit(q-p)
  a=unit(np.cross(u,[0,0,1] if abs(u[2])<.95 else [1,0,0]));b=np.cross(a,u)
  Frame(self.out,self.at((p+q)*.5),self.m@np.array([a,u,b]).T).b([0]*3,[w,np.linalg.norm(q-p)+w*.67,d or w],c,r)
 def curve(self,pts,w,c):
  for p,q in zip(pts,pts[1:]):self.bar(p,q,w,c)
def clamp(t):return max(0,min(1,t))
def ease(t):t=clamp(t);return t*t*(3-2*t)
# smile, surprise, inner brow, eyelid, slant, pitch, shoulder, mouth
EM={'neutre':(.06,0,0,1,0,0,0,0),'colere':(-.5,.1,-1,.78,-.1,.10,.07,.07),'triste':(-.78,0,.92,.72,.05,.22,-.07,0),'decu':(-.55,.14,.7,.81,.07,.15,-.06,.04),'joie':(.94,.18,.12,.8,.07,-.04,.02,.22),'force':(.64,0,.84,.73,-.08,.04,.05,.08),'peur':(-.66,.88,.95,1.15,.06,-.07,.08,.28),'doute':(-.39,.11,-.27,.85,.14,.04,0,0),'choc':(-.05,1,.5,1.25,0,-.12,.08,.51),'gene':(.21,0,.65,.82,-.12,.10,.06,.02),'tendre':(.55,0,.46,.88,.1,.055,0,.04),'soulage':(.79,.12,.83,.66,-.045,.025,-.03,.22),'rire':(1,0,.25,.04,-.1,-.16,.08,.95),'retenir':(.68,0,.34,.61,.09,.16,.12,0),'serieux':(-.18,0,-.44,.95,0,0,0,0)}
EM.update(sarcasme=(.51,.06,-.5,.66,.17,-.09,0,0),jalousie=(-.4,0,-.7,.64,-.07,.05,.04,0),excitation=(1,.72,.25,1.09,.14,-.07,.11,.44),honte=(-.54,0,.55,.51,-.15,.26,.03,.02),nerveux=(.27,.36,.73,1.08,-.09,.05,.07,.12))
def head(h,c,e,gaze,blink,say,rounding,t,amp):
 skin,hair,cut=c['peau'],c['cheveux'],c['coupe'];dark=color(hair,.60);hi=color(hair,1.24);brow='462637';style=c['style']
 smile,shock,frown,lids,asym,_,_,opened=e
 op=min(1.,opened+say*.88+amp*.34)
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
   eye.o((0,.012,0),(.252,.31*eh,.068),'452130')
   eye.o((0,0,.008),(.244,.294*eh,.069),'FFEFDB')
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
 h.o((0,-.086,.431),{'large':(.199,.14,.142),'fin':(.097,.126,.138),'bouton':(.11,.083,.101),'droit':(.124,.163,.126),'rond':(.162,.143,.162)}.get(c.get('nez'),(.145,.113,.131)),color(skin,.98))
 # curved lips and moving jaw
 w=.148+.077*smile+.052*op-.077*rounding
 y=-.245-.042*op
 if op<.085:
  h.curve([(w*j/3,y+smile*.051*(j/3)**2,.437) for j in range(-3,4)],.023,'6F3038')
 else:
  height=.024+.175*op
  h.b((0,y,.435),(w*2,height,.033),'45172B',-1,smile-2)
 h.b((0,.257,-.169),(1.17,.65,.77),hair,.78)
 if cut in ('frise','afro'):
  for j in range(12):
   a=j*.524
   h.o((.47*cos(a),.44+.05*cos(3*a),.31*sin(a)-.02),(.397,.389,.39),hair if j%2 else color(hair,.92))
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
  for s in [-1,1]:h.child((.079*s,-.162,.49),z=-s*.32).o((0,0,0),(.203,.098,.064),hair)
def prop(h,obj):
 if obj in ('tel','appel'):
  h.b((0,0,0),(.21,.385,.055),'1D2237',.56);h.b((0,0,.029),(.177,.34,.012),'32ADB8',.8);h.o((0,-.137,.04),(.036,)*3,'FFF4E1')
 if obj=='marteau':
  h.bar((0,-.076,0),(0,.358,0),.067,'7D3724')
  h.b((0,.345,0),(.324,.169,.159),'632538',.62)
  h.b((0,.345,0),(.082,.18,.165),'FFAC32',.27)
 if obj=='cles':
  h.o((0,0,.066),(.135,.141,.064),'FFBC31')
  for j in [-1,1]:
   f=h.child((0,0,0),z=j*.34);f.b((0,-.146,.071),(.045,.274,.039),'DADDE0');f.b((.021,-.246,.073),(.077,.037,.04),'EFE1B4')
 if obj=='lettre':h.b((0,0,0),(.368,.231,.03),'FFE0A6');h.o((0,0,.018),(.064,)*3,'BE2745')
def actor(stage,c,x,y,z,yaw,t,e,active,say,am,track,phase,gesture,obj,walk,seat,direction,down,roll):
 s=c.get('taille',1);pace=t*14+phase;run=abs(walk)>1;step=sin(pace if run else t*9+phase)*min(1,abs(walk))
 breath=.013*sin(3.43*t+phase);mood=e[6];body=stage.child((x,y,z),y=yaw,scale=s)
 skin,shirt,style=c['peau'],c['haut'],c['style'];edge=color(shirt,.71);cream='FFF1CE';gold='FFBC44'
 hip=.84+breath+abs(step)*.076-.21*seat
 chest=body.child((.028*sin(2*t+phase),hip,0),x=.13*run+.08*am+.035*sin(2*t+phase),y=.1*step,z=.031*sin(t*3+phase)+.045*roll)
 chest.b((0,.42,0),(.79,.927,.526),shirt,.54)
 chest.b((0,.061,0),(.784,.135,.531),edge,.61)
 chest.b((0,.87,0),(.36,.211,.346),skin,.9)
 chest.b((0,.82,0),(.493,.122,.489),cream if style in ('juge','veste') else edge,.72)
 if style in ('juge','veste'):
  chest.b((0,.475,.264),(.14,.66,.035),cream)
  for j in [-1,1]:chest.child((.13*j,.601,.272),z=-j*.42).b((0,0,0),(.137,.49,.063),color(shirt,1.37),.42)
  for j in range(3):chest.o((0,.168+j*.108,.295),(.047,)*3,gold)
  if style=='juge':chest.b((0,.631,.32),(.234,.329,.065),cream)
 else:
  for j in range(2):chest.b((0,.422+.095*j,.245),(.724,.061,.048),cream if j else gold,.67)
 nod=am*.16+say*.054+(.041 if active else .019)*sin(t*6+phase)
 h=chest.child((0,1.38+breath+.014*say-.036*am,.023),x=e[5]+nod+.116*down,y=.26*track-.12*step,z=e[4]+.026*sin(3.3*t+phase)+.062*am)
 blink=clamp((.078-abs((t+phase*1.6)%2.87-1.42))*19)
 head(h,c,e,(track,-down),blink,say,c.get('_round',0),t,am)
 for side in (-1,1):
  q=step*side;ankle=(side*.205,.112+.19*max(0,q),.32*q+.475*seat);knee=(side*.221,.461+.125*q,.067+.239*q+.39*seat)
  body.bar((side*.195,hip,0),knee,.304,'303357');body.bar(knee,ankle,.268,'303357')
  body.b(ankle,(.321,.205,.44),edge,.68);body.b((ankle[0],ankle[1]-.062,ankle[2]),(.335,.091,.47),cream,.65)
  arm=side==direction
  carrying=(arm if obj!='bas' else not arm) and obj
  a=vec(side*.371,.717+mood+.06*am,0)
  gesturebeat=.5-.5*cos(6*t+phase)
  target=vec(side*.501,.014+.054*sin(t*3+phase),.246-.329*q)
  if active:target+=vec(side*.057, .233*gesturebeat,.19*gesturebeat)
  if run:target=vec(side*.479,.29-q*.32,.27-.324*q)
  if am>.001:target+=(vec(side*.29,.39+am*.16,.39)-target)*ease(am*4)
  if seat:target=vec(side*.356,.36,.544)
  if arm and gesture=='pointer':target=vec(side*.82,.623+.075*sin(t*7),.495)
  if carrying and obj=='bas':target=vec(side*.54,.008,.312)
  elif carrying:target=vec(side*.473,.702+.065*sin(t*5),.418)
  if arm and obj=='appel':target=vec(side*.396,.87,.624)
  if arm and obj=='tel':target=vec(side*.626,1.119,.256)
  if arm and obj=='marteau':target=vec(side*.55,.619+.19*max(0,sin(t*5)),.51)
  if c.get('_desk') and not (arm and obj):
   target[1]=max(.571+.048*sin(t*5+phase),target[1]);target[2]=.57
  if arm and c.get('_point') is not None:
   desired=np.linalg.solve(chest.m,c['_point']-chest.p)
   target=target*(1-c['_join'])+desired*c['_join']
   if c['_join']>.999 and np.linalg.norm(target-a)>.855:raise ValueError("Contact hors de portée, rapprocher les mains ou harmoniser les tailles")
  v=target-a;d=min(.855,np.linalg.norm(v));u=unit(v);b=a+u*d;pole=vec(side*.47,-1,-.42)
  elbow=(a+b)*.5+unit(pole-u*pole.dot(u))*sqrt(max(.001,.435**2-d*d))
  if arm and c.get('_record') is not None:c['_record'].append(chest.at(b))
  chest.bar(a,elbow,.253,shirt);chest.o(a,(.273,)*3,shirt);chest.bar(elbow,b,.218,shirt);chest.o(elbow,(.237,)*3,shirt)
  chest.bar(elbow*.23+b*.77,elbow*.09+b*.91,.224,edge)
  palm=chest.child(b,x=.24,y=side*.16,z=side*.15)
  palm.b((0,0,0),(.193,.192,.187),skin,.8)
  for j in range(3):
   finger=palm.child((side*.052*(j-1),-.046,.043),x=.33+.24*gesturebeat)
   finger.b((0,-.023,.047),(.058,.107,.079),skin,.95)
  palm.o((-.086*side,.02,.034),(.088,.122,.09),skin)
  if arm and gesture=='pointer':palm.bar((0,.041,.067),(.16*side,.081,.153),.064,skin)
  if carrying:prop(palm.child((0,.114,.095),y=side*.91 if obj=='tel' else side*.36 if obj=='appel' else .08,z=.16*sin(t*5)),'tel' if obj=='bas' else obj)
def raster(out,W,eye,target,fov,bg='593343',tint=(1.03,.86,.69),sun=(-.58,.74,.72)):
 global lib
 if 'lib' not in globals():lib=C.CDLL(str(R/'lumiere.so'))
 H=round(W*16/9);pic=np.empty((H,W,4),np.uint8)
 arr=np.array(out,np.float32);params=np.array([eye,target,sun,tint,rgb(bg),(fov,np.linalg.norm(np.array(eye)-target),0)],np.float32)
 ptr=lambda a:C.c_void_p(a.ctypes.data)
 lib.draw(W,H,ptr(pic),ptr(arr),len(arr),ptr(params))
 im=Image.fromarray(pic)
 im=Image.composite(im.filter(ImageFilter.GaussianBlur(W/155)),im,im.getchannel(3)).convert('RGB')
 from PIL import ImageChops
 m=im.resize((W//5,H//5)).convert('L').point([min(70,max(0,int((k-170)*.93))) for k in range(256)]).filter(ImageFilter.GaussianBlur(2.3))
 return ImageChops.screen(im,Image.composite(Image.new('RGB',im.size,(243,175,88)),Image.new('RGB',im.size),m.resize(im.size)))
def plant(f,x,y,z,s=1):
 a=f.child((x,y,z),scale=s)
 a.b((0,.176,0),(.46,.371,.431),'DC6E46',.49);a.b((0,.346,0),(.51,.083,.46),'FFB262',.57)
 for j in range(7):
  b=a.child((0,.32,0),y=2.4*j).child((0,0,0),z=.28+.176*j)
  b.o((0,.38,0),(.24,.91,.106),['296953','56B27C','81B75E'][j%3])
def decor(f,loc,t,travel):
 b=f.b;o=f.o;r=random.Random(137)
 if loc=='quai':
  # gradation du soir, dernière rangée de façades, reflets sur le fleuve
  for i in range(32):
   h=i/31;col=bytes(int((1-h)*a+h*c) for a,c in zip([253,132,90],[45,31,104])).hex()
   b((0,.48*i-.7,-15),(74,.50,.12),col,.01,1)
  o((6.7,5.47,-14),(1.72,1.72,.32),'FFDA7D',1.3)
  for j in range(-10,11):
   h=1.6+r.random()*2.2;x=j*1.52
   b((x,h*.5-.35,-11.1),(1.54,h,.92),['4A4069','332C57','6B4369'][j%3])
   a=f.child((x,h-.3,-11.1),z=pi/4)
   a.b((0,0,0),(1.062,1.062,.83),'332849')
   for k in range(3):
    for l in range(2):
     b((x-.34+l*.67,h-.82-k*.86,-10.61),(.28,.44,.03),'FFAD52' if r.random()<.54 else '975663',.03,1)
  b((0,-.55,-6.5),(40,.3,10.6),'382F66')
  for j in range(92):
   x=r.uniform(-8,8);z=r.uniform(-10.2,-2.36)
   b((x+.094*sin(t*3+j),-.38,z),(.32+.18*sin(j+t*2),.034,.051),['E27254','FFAF58','875685','E65052'][j%4],.17,1)
  for j in range(-7,8):
   b((j*.68,-.076,.22),(.676,.146,4.17),'9E4950' if j%2 else '97454F',.08)
   b((j*.68,.48,-1.62),(.076,1.04,.086),'3D2646',.4)
  b((0,1.02,-1.62),(12,.082,.149),'DB703C',.44)
  for j in (-1,1):
   b((j*2.35,2.02,-1.53),(.145,4.04,.148),'3A2747')
   plant(f,j*1.84,0,-1.25,1.11)
  for row in (0,1):
   z=-1.52-row*2.8
   def pos(i):
    x=i*.49
    return (x,3.16+.15*(row*2-1)*x+.044*x*x-row*.43,z)
   for i in range(-13,13):
    f.bar(pos(i),pos(i+1),.019,'392947')
    a=f.child(pos(i),z=.14*sin(i+2*t))
    a.b((0,-.069,0),(.042,.142,.042),'5B3642')
    a.o((0,-.167,0),(.104,.137,.103),'FFCC63' if i%3 else 'F78B56',1.72)
  for j in range(24):
   o((2.61*sin(j*6.66+t*.4),.24+(j*.793+t*.29)%3.1,-.8+.65*cos(j)),(.028,)*3,'FFBA55',1.48)
  return
 if loc=='parc':
  b((0,4,-10),(50,20,.36),'84D9EF',.01,1)
  for j in range(6):b((0,-.116,-6+j*2),(34,.2,2.01),'73BC75')
  b((0,-.044,.28),(60,.08,2.4),'E6BC8C')
  shift=-(travel%3.1)
  for i in range(-3,4):
   x=i*3.1+shift
   a=f.child((x,0,-3.3-.43*(i%2)))
   a.b((0,2.6,-4),(2.81,5.2,1.2),'E8A15C' if i%2 else '4C9CAF')
   for j in range(3):
    for k in range(3):a.b((j*.81-.8,1.6+k*1.28,-3.36),(.48,.79,.06),'FFDA98' if k%2 else '566D92',.2)
   a.b((0,1.2,0),(.37,2.4,.32),'864D37',.55)
   for j in range(5):a.o((.73*sin(j*3),2.68+.54*cos(j*2.7),.3*cos(j)),(1.95,1.76,1.66),['24805B','8BB437','43A467'][j%3])
   for j in range(6):
    a.b((j*.52-1.42,.482,1.42),(.136,.876,.12),'EFCD93')
    a.o((j*.51-1.4,.23,1.75),(.52,.38,.42),'388654')
    a.o((j*.51-1.4,.413,1.83),(.131,.13,.11),'FF9D37' if j%2 else 'FF6353')
   a.b((0,.72,1.39),(3.1,.105,.1),'FFE1A8')
  return
 judge=loc=='tribunal';home=loc=='diner'
 b((0,2.35,-3),(18,6,.25),'693326' if judge else '1D5464' if home else 'B44D42')
 for j in range(-8,9):b((j*.72,-.074,0),(.718,.141,9),'925439' if j%2 else '864931',.04)
 for j in range(-3,4):
  b((j*1.31,1.1,-2.81),(1.272,2.07,.15),'8E4328' if judge else '28515D',.05)
  b((j*1.31,1.12,-2.72),(1.071,1.72,.068),'75321F' if judge else '264153',.05)
 b((0,2.14,-2.66),(14,.074,.21),'E89F42')
 if judge:
  for s in [-1,1]:
   b((s*1.87,2.55,-2.37),(.44,5.15,.42),'A5562D',.13)
   for j in [-1,1]:b((s*1.87+j*.141,2.52,-2.132),(.04,5.1,.05),'FEB35B')
   for j in range(7):b((s*(2.37+j*.179),2.86,-2.32),(.242,4.24,.34),'A61E3B' if j%2 else '741B3D',.84)
   b((s*1.41,2.83,-2.24),(.22,.563,.19),'FFCF78',.75,1.23)
   b((s*1.41,2.53,-2.3),(.338,.09,.28),'DA8443')
  o((0,3.376,-2.49),(1.447,1.447,.122),'EC9738');o((0,3.376,-2.4),(1.31,1.31,.091),'233558')
  b((0,3.35,-2.29),(.076,.77,.07),'FFCA56');b((0,3.54,-2.29),(.934,.071,.074),'FFCA56')
  for s in [-1,1]:
   for k in [-1,1]:f.bar((.38*s,3.54,-2.27),(.38*s+.151*k,3.238,-2.27),.022,'FCCD63')
   o((.38*s,3.21,-2.27),(.422,.113,.11),'FFD575')
  b((0,.588,.691),(6,1.19,.483),'71301F')
  b((0,1.151,.719),(6,.141,.511),'B65B2D');b((0,1.068,.941),(6,.05,.058),'FFB84C')
  for j in range(12):b((j*.47-2.56,.63,.945),(.191,.807,.099),'913F24')
  for j in range(3):b((-1.37,1.322+j*.104,.593),(.6,.094,.395),['195966','84233D','4B2234'][j])
 else:
  b((.11,2.794,-2.56),(3.48,2.962,.18),'E59B50')
  b((.11,2.794,-2.43),(3.31,2.795,.104),'243F70',.07,.93)
  for j in range(10):
   x=j*.321-1.346;h=r.uniform(.36,1.64)
   b((x,1.444+h/2,-2.343),(.32,h,.046),'232544',.03)
   for k in range(int(h/.216)):
    b((x,1.57+k*.208,-2.313),(.125,.093,.025),r.choice(['F5A739','EC6B39','446180']),.18,1.12)
  for i in [-1,0,1]:b((i*1.08+.11,2.833,-2.24),(.07,2.806,.08),'AB5832')
  b((.11,3.37,-2.235),(3.46,.075,.09),'CE7242')
  for s in [-1,1]:
   for j in range(4):b((s*(1.55+j*.157),2.46,-2.164),(.225,3.99,.285),'C0512D' if j%2 else 'DA7141',.84)
   plant(f,s*2.18,0,-1.364,1.81)
   for k in range(3):
    b((s*2.87,1.7+k*.702,-2.24),(1.53,.1,.521),'F9A855')
    for j in range(6):
     hh=r.uniform(.26,.556);b((s*(2.36+j*.18),1.75+k*.702+hh*.5,-2.23),(.141,hh,.196),r.choice(['A93439','FFB641','369685','945451','EFAC73']))
  for j in range(17):
   x=j*.268-2.18
   o((x,3.677-.25*cos(x*2),-1.769),(.091,)*3,'FFD778',1.31)
  if home:
   for s in [-1,1]:
    b((s*.78,.59,-.094),(.8,.119,.703),'512739')
    b((s*.78,1.068,-.438),(.85,1.165,.133),'612635')
    for g in [-1,1]:b((s*.78+.32*g,.331,-.12),(.08,.66,.08),'893A2C')
   b((0,1.21,.932),(3.464,.122,1.283),'B65B36')
   b((0,1.16,.975),(3.47,.177,1.263),'DE7742')
   for s in [-1,1]:
    x=.76*s
    for j in [-1,1]:b((x+j*.39,.615,1.05),(.111,1.2,.111),'833926')
    o((x,1.316,.936),(.774,.094,.698),'FFF1D1');o((x,1.37,.941),(.516,.128,.455),'E89231')
    for j in range(7):o((x+.16*sin(j*3.4),1.415,.928+.14*cos(j*3.4)),(.118,.098,.101),['CD4432','65AD4D','FFC748'][j%3])
    b((x+.436,1.3,1),(.042,.038,.484),'E2DAD0')
    b((x*.42,1.422,.73),(.164,.244,.157),'12706D',.83)
   b((0,1.379,1.1),(.167,.266,.167),'FFD48A',.86)
   o((0,1.586,1.1),(.074,.16+.026*sin(t*9),.071),'FFDC71',1.46)
  else:
   b((0,.54,-1.144),(3.462,.901,.91),'CF7423',.48)
   b((0,1.051,-1.579),(3.446,1.116,.44),'E4952D',.6)
   for j in [-1,1]:f.child((j*1.08,1.145,-1.264),z=.214*j).b((0,0,0),(.71,.71,.265),'1C7276',.59)
def image(s,p,t,W):
 roles=list(s['roles']);loc=p.get('lieu',s['lieu']);court=loc=='tribunal';home=loc=='diner';park=loc=='parc'
 shot=p['plan'];who=p['role'];i=roles.index(who);sec=p['n']/30;u=t/sec;tm=p['start']/30+t
 a=int(round(t*30));voice=p['levels'][a];laugh=p['ha'][a]
 group=shot in ['duo','large','table','suivi'];off=shot=='off'
 people=p.get('distribution') or (roles[1:] if court and i else roles[:1] if court or (home and shot!='duo') else roles)
 if len(people)>3:people=people[:3]
 f=Frame([]);speed=p.get('course',0);travel=speed*(tm*4.4);decor(f,loc,tm,travel)
 idx=people.index(who) if who in people else 0
 places=[(j-(len(people)-1)/2)*(1.55 if home else 1.77) for j in range(len(people))]
 if home and len(places)==1:places=[-.74]
 contact=p.get('contact')
 if contact:
  if len(people)!=2 or not group or loc in ('diner','tribunal'):raise ValueError('Contact réservé au duo debout')
  places=[(-.83 if not j else .83)+(.087*sin(t*3.1) if contact=='danse' else 0) for j in range(2)]
 if p.get('marche'):places[idx]+=(-1 if idx else 1)*p['marche']*(ease(u)-.5)
 x=places[idx];side=-1 if idx else 1
 if len(people)==1:side=-1 if court and i==0 else 1
 targetx=0 if group else x+.061*side
 if shot=='table':targetx=.12
 if 'distribution' in p and len(people)==1 and not home:targetx=places[0]
 # isolated portraits keep the reverse angle on the established side of the axis
 for j,name in enumerate(people):
  if j!=idx and not group:continue
  spec=s['roles'][name].copy();active=name==who
  mood=p['emotion'] if active else p.get('reaction','triste' if off else 'rire' if p.get('rire')=='groupe' else 'doute' if loc=='loft' else 'peur' if speed else 'tendre' if home else 'neutre')
  phase=j*1.536+.43;feel=vec(*EM[mood])
  if active and p.get('nuance'):
   mix=p.get('dosage',.35);feel=feel*(1-mix)+vec(*EM[p['nuance']])*mix
  strength=p.get('intensite',1) if active else .85
  delay=.02 if active else .17+.077*j
  e=vec(*EM['neutre'])*(1-strength)+feel*strength
  e=vec(*EM[p.get('de','neutre') if active else 'neutre'])*(1-ease((t+.066-delay)/.33))+e*ease((t+.066-delay)/.33)
  gaze=1 if j==0 else -1
  if len(people)==1:gaze=side
  turn=gaze*(.63+.18*sin(3*tm+phase))
  down=(1 if p.get('regard')=='bas' else .51 if mood in ['gene','triste','honte'] else 0)*ease(t*5)
  if mood in ['gene','doute','retenir']:turn*=1-1.86*ease((u-.38)*6)
  if active and p.get('regard')=='gauche':turn=-.85
  if active and p.get('regard')=='droite':turn=.85
  if not active and not off:turn*=.31+.69*ease((t-.05)/.21)
  laughamp=p['ha'][max(0,a-int(delay*30))] if mood in ('rire','retenir') else 0
  if mood=='rire':e[7]=.34+.61*laughamp;e[3]=.061;e[5]+=.124*sin(t*16+phase)
  if mood=='retenir':e[7]=.28*laughamp
  if mood=='rire':e[4]+=.148*sin(7*t+phase);e[6]+=.079*sin(t*16+phase)
  if p.get('rire')=='sarcastique' and active:e[4]+=.14;e[3]=.55
  if p.get('rire')=='nerveux' and active:turn=sin(t*8);e[3]=.72;e[7]*=.55
  if mood=='soulage':e[3]*=.32+.68*ease((t-.53)/.58)
  if not active and not off:e[5]+=.079*sin(t*4)*ease(t*2)
  spec['_desk']=court
  if name in p.get('accessoires',{}):spec['objet']=p['accessoires'][name]
  spec['_round']=p['round'][a] if active else 0
  angle=.71 if speed else gaze*(.145+.063*sin(2*t+phase))
  if contact:
   angle=gaze*(.45+.084*sin(t*2.3))
   spec['_point']=vec(-gaze*.085+(.086*sin(t*3.1) if contact=='danse' else 0),1.245+(.30+.25*sin(3.1*t) if contact=='danse' else .052*sin(t*8)),.378)
   spec['_join']=ease(t/.51)
   if 'mesure' in p:spec['_record']=p['mesure']
   if contact=='danse':e[4]+=.084*gaze*sin(3.1*t)
  actor(f,spec,places[j],0,-.69 if home and j else 0,angle,tm,e,active,voice if active else 0,laughamp,turn,phase,p.get('main','') if active else '',p.get('objet',spec.get('objet','')) if active else spec.get('objet',''),2 if speed else .8*sin(pi*u) if p.get('marche') and active else 0,home and j==0,gaze,down,.5*sin(3*tm))
 if loc in ('diner','loft') and s.get('meteo')=='pluie':
  for j in range(35):
   x=1.28*sin(287*j)
   y=1.6+(17.319*j-3.78*tm)%2.39
   f.bar((x,y,-2.208),(x+.032,y+.112,-2.208),.012,'AAD6EC')
 if p.get('chien'):
  dog(f,tm,u,p['chien'])
 if park and speed:
  for j in range(7):
   f.o((((j*.83+tm*3.4)%5)-2.5,2.4*sin(j+tm)+1.85,-.636),(.107,.061,.061),'FFBC3A')
 dist={'duo':8.36,'large':8.28,'suivi':8.12,'table':7.81,'moyen':5.16,'off':4.11,'gros':4.024,'zoom':4.276}[shot]
 if group and len(people)>2:dist+=3.8
 if group and len(people)==1 and shot!='table':dist=8.12 if home else 6.48
 dist*=1-(.16*ease(u*2.7) if shot=='zoom' else .057*ease(u))
 ty={'table':1.532,'duo':1.61,'large':1.55,'suivi':1.49,'moyen':1.89}.get(shot,2.136)-.193*home
 if shot=='table':ty=1.59
 ty+=.027*sin(tm*13) if speed else 0
 angle=p.get('angle',(.041 if group else side*.189)+.114*(u-.5))
 eye=[targetx+dist*sin(angle),ty+(.175 if court else .52)+(.91 if shot=='table' else 0),dist*cos(angle)]
 target=vec(targetx,ty,0)
 if 'camera' in p:
  a,b=p['camera'];v=np.array(a)*(1-ease(u))+np.array(b)*ease(u)
  eye=v[:3];target=v[3:]
 if contact:eye=[1.36*sin(1.3*t),1.96+.19*cos(t*1.6),7.91-1.6*ease(u)];target=vec(0,1.62,0)
 look=p.get('lumiere',s.get('lumiere','naturelle'))
 palette={'velours':((1.24,.68,.44),(.73,.65,.59)), 'lune':((.39,.7,1.31),(-.54,.59,.26)), 'matin':((1.15,.98,.85),(.36,.8,.93)), 'orage':((.42,.5,1.2),(.85,.37,.45))}
 if loc=='quai' and look=='naturelle':return raster(f.out,W,eye,target,p.get('focale',1.24),'753466',(1.18,.72,.54),(.72,.49,.82))
 if look in palette:
  tint,sun=palette[look]
  result=raster(f.out,W,eye,target,p.get('focale',1.24),'38284C',tint,sun)
  if look in ('orage','lune'):
   gain=(.8 if look=='lune' else .65+.62*exp(-((t-.37)/.092)**2))
   result=result.point([min(255,round(i*gain*c)) for c in (.83,.96,1.17) for i in range(256)])
  return result
 return raster(f.out,W,eye,target,p.get('focale',1.24),'722F25' if court else '2B375F',(.99,.78,.62) if home else (1,.94,.76) if park else (1,.85,.77),(-.49,.77,.71))

def dog(f,t,u,kind):
 g=sin(21*t);x=-2.24+4.48*u if kind=='passe' else .01
 a=f.child((x,.035+.06*abs(g),.96),y=1.07 if kind=='passe' else .15)
 a.b((0,.354,0),(.455,.399,.71),'AA5225',.86)
 a.b((0,.645,.321),(.643,.567,.54),'D17A38',.82)
 a.o((0,.548,.585),(.371,.21,.157),'FFE098')
 a.o((0,.59,.668),(.151,.097,.083),'321E2B')
 for k in [-1,1]:
  a.o((k*.131,.696,.591),(.083,.103,.057),'2B1626')
  a.child((k*.321,.737,.301),z=k*(.31+g*.35)).o((0,-.065,0),(.18,.37,.229),'713220')
  for l in [-1,1]:a.bar((k*.136,.27,l*.237),(k*.136,.075,l*.237+g*k*l*.134),.113,'FFD185')
 a.bar((0,.4,-.342),(.21*sin(12*t),.652,-.491),.101,'AB582D')
 prop(a.child((0,.453,.668),z=1.51),'tel')
