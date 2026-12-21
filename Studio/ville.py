import cine
from rig import *
from PIL import ImageDraw,ImageFont,ImageChops,ImageEnhance
I=Path(__file__).resolve().parent
def box(f,p,s,c,g=0):f.b(p,s,c,.015,g)
iv='FFF1CE';teal='17516B';ink='263458';coral='E53C35';gold='FFB327'
def arbre(f):
 box(f,(0,1.2,0),(.3,2.4,.31),'74422E')
 for i in range(5):
  f.b((.58*cos(2.4*i),2.42+.281*i,.6*sin(2.4*i)),(1.48,1.49,1.6),['267456','2B9960','5FB83F','88BE3F','ABD747'][i],.79)
def maison(f,i,light=False):
 c=['F99058','F0BA69','75CEC1','F8DAA2','EF8A79','9FC4DE'][i%6];h=6.4+2.35*(i%2);tile=['BC4831','354D72','D64B39'][i%3]
 box(f,(0,h/2,-2.5),(5.96,h,5),c)
 for j in [0,2.95,h-.12]:box(f,(0,j,0),(6,.225,.29),iv)
 for s in (-1,1):
  box(f,(s*2.83,h/2,.01),(.24,h,.21),iv)
  roof=f.child((0,h+.64,-2.5+s*1.41),x=.423*s)
  box(roof,(0,0,0),(6.34,.196,3.21),tile)
  for b in range(6):box(roof,(0,.106,b*.52-1.36),(6.34,.034,.036),color(tile,.8))
 box(f,(1.89,h+1.05,-2.63),(.57,2.36,.54),c);box(f,(1.89,h+2.26,-2.63),(.71,.18,.67),iv)
 for x in [-1.89,0,1.89]:
  for j in range(3+i%2):
   y=1.42+2.13*j;door=x==0 and j==0
   box(f,(x,y-.13,.058),(1.24,2.7 if door else 1.76,.17),iv)
   box(f,(x,y-.14,.152),(1.07,2.55 if door else 1.57,.04),'924333' if door else ('FFBD52' if light else '285B7D'),1 if light and not door else 0)
   if door:f.o((.39,1.25,.214),(.12,)*3,gold);continue
   box(f,(x,y+.16,.192),(1.14,.067,.06),iv);box(f,(x,y-.13,.192),(.059,1.62,.06),iv)
   box(f,(x,y-1,.133),(1.41,.138,.45),iv)
   for s in (-1,1):box(f,(x+s*.736,y-.116,.105),(.242,1.69,.122),teal if i%2 else '2F8C83')
   if (j+i)%2==0:
    box(f,(x,y-.839,.316),(1.09,.21,.23),'AF5637')
    for k in range(4):box(f,(x-.393+k*.26,y-.675,.31),(.26,.21+.06*(k%2),.24),['62A534','FF5251','F6AB35','58983F'][k])
 for j in range(11):
  f.child((j*.491-2.455,2.68,.608),x=.32).b((0,0,0),(.494,.121,1.21),coral if j%2 else iv,.025)
  box(f,(j*.491-2.455,2.382,1.16),(.485,.26,.12),coral if j%2 else iv)
def hall(f):
 box(f,(0,4.4,-2),(10,9,4),'E6B586')
 for j in (.14,4.38,8.85,9.21):box(f,(0,j,0),(10.7,.247,.86),iv)
 for x in [-4.6,-2.07,2.07,4.6]:
  box(f,(x,4.42,.235),(.44,8.83,.746),iv)
  for j in (.48,4.21,8.46):box(f,(x,j,.27),(.721,.32,.94),iv)
 for x in [-3.35,0,3.35]:
  for y in [2,6.64]:
   box(f,(x,y,.04),(2 if x else 3.2,3.54,.18),iv)
   box(f,(x,y,.15),(1.79 if x else 3,3.22,.11),'244067' if x or y>3 else '683048')
   for k in [-1,0,1]:box(f,(x+k*(.46 if x else .76),y,.223),(.079,3.23,.085),iv if x else gold)
   for k in [-1,1]:box(f,(x,y+k*.48,.223),(1.82 if x else 3,.091,.086),iv)
 for j in range(7):box(f,(0,9.43+j*.228,-2),(10.22-j*.756,.244,5.2-j*.57),'345178')
 box(f,(0,10.36,-.17),(3.3,3.71,2),iv)
 for j in range(5):box(f,(0,12.37+j*.261,-.18),(3.81-j*.675,.264,2.82-j*.48),ink)
 f.o((0,10.61,.91),(2.66,2.66,.25),ink);f.o((0,10.61,1),(2.43,2.43,.23),'FFE5A0')
 for j in range(12):box(f.child((0,10.61,1.14),z=j*pi/6),(0,1.01,0),(.055,.175,.064),ink)
 f.bar((0,10.61,1.15),(-.49,10.93,1.15),.087,ink);f.bar((0,10.61,1.15),(.1,11.44,1.15),.08,ink)
def flags(f,x=0,y=5,z=-1):
 pts=[(x+j*.48,y+.021*j*j,z) for j in range(-13,14)]
 f.curve(pts,.028,ink)
 for j,p in enumerate(pts):
  c=[coral,gold,'329CBB',iv][j%4]
  for k in range(3):box(f,(p[0],p[1]-.076-k*.129,z),(.39-.115*k,.13,.048),c)
def plaza(f,stage=False,night=False):
 for i in range(-10,11):
  for j in range(-10,11):box(f,(i*1.21,-.135,j*1.21),(1.2,.26,1.20),['D6AC84','E2B991','DEB08A','D8A882','E0B68A'][(3*i+j*j)%5])
 for i in range(-10,11):
  box(f,(i*1.21,-.022,0),(.018,.021,25),'926457')
  box(f,(0,-.022,i*1.21),(25,.021,.017),'926457')
 for s in [-1,1]:
  for j in range(3):maison(f.child((s*9,0,-6+j*6.06),y=-s*1.57),j+3+(s>0),night)
  for z in (-5.9,3,9):arbre(f.child((s*6,0,z),scale=1.21))
  for z in [-2,6]:
   b=f.child((s*5,0,z));box(b,(0,1.95,0),(.111,3.9,.111),ink)
   for y,w,c in [(.21,.36,ink),(3.68,.564,ink),(4,.461,'FFDE86'),(4.41,.65,ink),(4.55,.29,ink)]:box(b,(0,y,0),(w,.63 if y==4 else .18,w),c,1.3 if y==4 else 0)
 if stage:
  hall(f.child((0,0,-5.4)))
  for s in [-1,1]:
   for k in range(3):box(f,(s*(3.28+.3*k),.33-.171*k,-.8),(.42,.685-.165*k,3.59),'A04C34')
   arbre(f.child((s*4.68,0,-3.3)))
  box(f,(0,.287,-.94),(6.43,.576,4.62),'A3313C')
  box(f,(0,.635,-.94),(6.71,.13,4.68),'F2A348')
  for k in range(13):box(f,(-3+k*.5,.271,1.38),(.23,.52,.056),iv)
  flags(f,0,5.94,-2.5)
 else:
  for i in [-1,0,1]:maison(f.child((6*i,0,-8)),i+2,night)
  flags(f,0,5,-4)
def clouds(f):
 for i in range(18):
  b=f.child(((i%6-2.5)*9,5+8*(i//6)+3*sin(i*7),-19-i%3*3))
  for j in range(3):b.o((j*2,0,0),(4,1.52+(j==1)*1.61,2.2),'FFF6ED',1)
def extras(f,mode):
 if mode=='mer':
  for j in range(-2,8):box(f,(0,-.3,j),(55,.57,1.001),'FFD786')
  box(f,(0,-.02,-22),(105,.145,40.5),'22CBDC')
  for i in range(24):box(f,(5*sin(i*37),.061,-1.62-i*.25),(.74,.016,.082),iv)
  for s in [-1,1]:
   a=f.child((s*2.6,0,-2.22),z=-s*.18)
   box(a,(0,1.68,0),(.12,3.38,.13),'91412C')
   for j in range(10):
    r=a.child((0,3.41,0),y=j*.628);r.child((0,0,0),x=.45).o((0,0,1),(.95,.11,2.39),'499E60' if j%2 else '84C341')
   for j in range(3):a.o((.28*cos(2*j),3.29,.29*sin(2*j)),(.39,)*3,'A35B2A')
 if mode=='piscine':
  for j in range(14):
   box(f,(0,-.41,j-7),(16,.77,.99),'FFF1CD');box(f,(0,-.002,j-7),(7.81,.062,1.0),'109CDD')
  box(f,(0,.07,0),(2.21,.154,2.1),'FFD658')
  for j in [-1,1]:box(f,(j*.85,.15,0),(.18,.023,2.09),coral)
  for j in range(43):box(f,(3.56*sin(17*j),.035,-6+.28*j),(.69,.009,.05),'76F5FF')
  for s in [-1,1]:
   for j in range(29):box(f,(s*1.6,.062,-5.9+j*.42),(.18,.132,.401),coral if j%2 else iv)
   arbre(f.child((s*4,0,-6)))
  maison(f.child((0,0,-8)),3)
 if mode=='parc':
  for j in range(-7,6):box(f,(0,-.2,2*j),(40,.4,2.01),'6FB357')
  for s in [-1,1]:
   for i in range(4):arbre(f.child((s*(3+i),0,-2*i),scale=1.38))
def roue(f,t):
 for s in [-1,1]:f.bar((0,4,-.49),(s*2,.03,-.52),.31,coral)
 f.o((0,4,0),(.82,.83,.5),gold)
 for j in range(10):
  a=j*pi/5+t*.32;p=(3.15*cos(a),4+3.15*sin(a),0)
  f.bar((0,4,0),p,.081,iv);f.bar(p,(3.15*cos(a+pi/5),4+3.15*sin(a+pi/5),0),.128,'D24231')
  box(f,(p[0],p[1]-.36,.33),(.86,.61,.8),[gold,'00BBB2',coral,'AE5CBA',teal][j%5])
  box(f,(p[0],p[1]-.205,.33),(.89,.18,.816),iv)
@functools.lru_cache(maxsize=6)
def decor(loc,hour,seed=12):
 f=Frame([]);clouds(f)
 if loc in ('place','rue','ville'):
  plaza(f,loc!='rue',hour=='nuit')
  if loc=='ville':
   for i in [-1,0,1]:
    for j in [0,1]:maison(f.child((i*6.2,0,-15-6.25*j)),i+j+3)
   for s in (-1,1):
    for i in range(5):arbre(f.child((s*(7+i),0,-11-i*2),scale=1.56))
 elif loc in ('salon','chambre','foret'):
  from decors import newset
  newset(f,loc,hour=='nuit',seed)
 elif loc!='ciel':extras(f,loc)
 if loc=='salon':
  for sign in (-1,1):
   q=f.child((sign*1.52,1.14,-2.05),z=.19*sign)
   q.b((0,0,0),(.71,.7,.283),'1C7275',.65)
   for k in (-1,0,1):q.child((k*.159,0,.148),z=.4).b((0,0,0),(.05,.4,.018),'84DFBF',.3)
   plant(f,sign*2.83,0,-1.67,1.35)
 return f.out
def grappe(f,n,b,u,t):
 for j in range(max(n,b)):
  k=1 if j<min(n,b) else (ease(u*8)*(1+.23*sin(pi*clamp(u*3))) if n>b else 1-ease(u*4))
  if k<.01:continue
  if max(n,b)==1:x,y=0,3.8
  elif j<3:x,y=(j-1)*.69,3.55+.1*(j%2)
  elif j<7:x,y=(j-4.5)*.695,4.35+.115*sin(j)
  elif j<10:x,y=(j-8)*.70,5.117+.081*(j%2)
  else:x,y=0,5.91
  if j==9:x,y=.04,5.194
  if j==6 and max(n,b)==7:x,y=0,5.18
  if j==7 and max(n,b)==8:x,y=0,5.14
  if j in [7,8] and max(n,b)>=9:x=(-.79 if j==7 else .79)
  x+=.087*sin(t*3+j*.24);y+=.052*cos(j+4*t)
  P=vec(x,y,-.28+.07*cos(2*j));f.bar((0,2.52,-.33),P,.016,'593745')
  a=f.child(P,z=-x*.22,scale=k)
  a.o((0,0,0),(.719,.874,.633),['FF1535','E4012D','FE2827'][j%3])
  a.o((-.135,.164,.258),(.113,.173,.051),'FFDCCC',1.17);a.o((-.207,.037,.254),(.046,)*3,'FFCFBA',1.15)
  a.b((0,-.441,0),(.109,.096,.095),'B21B2C')
  if j>=min(n,b) and 0<u<.46:
   for l in range(9):a.child((0,0,0),z=l*.698).b((0,.48+u,.2),(.051,(.46-u)*.74,.06),iv,.12,1.4)
def fig(f,s,a,t,u,event,say):
 c={'style':'pull',**s['roles'][a['id']]};c.setdefault('taille',1);c['_start']=event
 c['taille']*=a.get('echelle',1)+(a.get('echelle_fin',a.get('echelle',1))-a.get('echelle',1))*ease(u)
 act=a.get('action','');d=max(0,u-event)/max(.001,1-event)
 p=vec(a['x'],a.get('y0',a.get('y',0)),a.get('z',0))
 p=p+(np.array(a.get('fin',p))-p)*(u if act in ('course','marche') else ease(u))
 if 'fin' in a:c['_traj']=u*np.linalg.norm(np.array(a['fin'])-vec(a['x'],a.get('y',0),a.get('z',0)))
 if a.get('apparition'):c['taille']*=max(.0001,ease(d*3))
 p[1]+=a.get('monte',0)*d**1.83
 if act=='saut':p[1]+=1.31*sin(pi*u)
 if act=='envol':p[0]+=.16*sin(t*4)*ease(u*4);p[1]+=.083*sin(t*5)*ease(u*4)
 if act=='disparition':c['taille']*=max(.001,1-ease(d*3))
 phase=sum(map(ord,a['id']))*.241
 e=np.array(EM[a['emotion']]);h=ease((u-event+.03)*6)
 e=e*h+np.array(EM[a.get('de','neutre')])*(1-h)
 down=a.get('regard',0)*(.66+.34*ease(u*8))
 track=a.get('yeux',.41*sin(t*3+phase));talk=say if a.get('parle') else 0
 track+=.116*sin(6*t+phase)+.08*sin(10*t)
 if a.get('objet')=='appel':down=1;track=a.get('main',1)*.52
 if a['emotion']=='pleurs':c['_larme']=h;c['_jeu']=h*(-.086+.024*sin(t*19));e[5]+=.057*sin(t*11)
 if a['emotion']=='rire':c['_jeu']=.061*sin(t*15);e[7]=.69+.29*sin(15*t);e[5]+=.124*sin(t*16);e[6]+=.086*cos(16*t)
 if False:e[5]+=.124*sin(t*16);e[6]+=.086*cos(16*t)
 if act=='envol':e[5]+=.101*sin(t*7);e[4]+=.116*sin(t*6)
 acting.pose(c,a,e,u,t,h,talk)
 if '_grip' in a:c['_grip']=a['_grip']
 if '_palms' in a:c['_palms']=a['_palms']
 if '_hand' in a:c['_hand']=a['_hand']
 a0=a.get('angle',0)+a.get('tourne',0)*ease(u)
 actor(f,c,*p,a0,t,e,bool(talk),talk,0,track,phase,a.get("geste",act),a.get('objet'),{'course':1.4,'marche':1,'envol':.42}.get(act,0),int(act=='assis'),a.get('main',1),down,0)
 n=a.get('ballons',0)
 if n or a.get('avant'):grappe(f.child(p,scale=c['taille']),n,a.get('avant',n),d,t)
def access(f,o,u,t):
 d=ease((u-o.get('debut',0))/max(.001,o.get('fin',1)-o.get('debut',0)))
 pos=vec(*o['p']);pos+=(vec(*o.get('vers',pos))-pos)*d
 if o.get('flotte'):pos[1]+=sin(t*3)*.14
 b=f.child(pos,y=o.get('rotation',0)*d,scale=max(.0001,o.get('taille',1)*(1-d)+o.get('taille2',o.get('taille',1))*d))
 for m in o['pieces']:b.b(m[0],m[1],m[2],*m[3:])
styles={'jour':('228FEA','FFECC3',(1.13,1.02,.86),1,.018),'aube':('6C83E6','FFBE84',(1.42,.84,.57),.88,.032),'nuit':('111843','52509F',(.46,.44,.73),.787,.027)}
@functools.lru_cache(None)
def font(size):return ImageFont.truetype(str(R/'fonts/DMSans_700Bold.ttf'),max(8,size))
def title(im,msg,y,size,fill='#FFED30',x=.5):
 w,h=im.size;D=ImageDraw.Draw(im);sz=round(w*size);sw=max(1,round(sz*.081))
 ft=font(sz)
 if D.textlength(msg,font=ft)>w*.84:ft=font(int(sz*w*.84/D.textlength(msg,font=ft)))
 D.text((x*w,y*h+sw*.59),msg,font=ft,anchor='mm',fill=fill,stroke_width=sw+1,stroke_fill='#190F26')
 D.text((x*w,y*h),msg,font=ft,anchor='mm',fill=fill,stroke_width=sw,stroke_fill='#110A19')
styles.update(soir=('7640AE','FF9C65',(1.66,.77,.45),.86,.043))
def render(s,p,u,W,caption=True):
 global lib
 if 'lib' not in globals():lib=C.CDLL(str(I/'jour.so'))
 loc=p['lieu'];hour=p.get('heure','jour');t=u*p.get('frames',60)/30;event=p.get('instant',0)
 out=decor(loc,hour,p.get('graine',12)).copy();f=Frame(out)
 if p.get('vie'):cine.vie(f,p,t,u)
 if 'chien' in p:
  o=p['chien'];q=vec(*o['p']);q+=(vec(*o.get('vers',q))-q)*ease(u)
  cine.chien(f.child(q,y=o.get('angle',0),scale=o.get('taille',1)),t,u,o.get('mode','repos'))
 cine.special(f,p,u,t)
 if loc=='parc':roue(f.child((0,0,-1)),t)
 amp=p.get('amp',[.16]);say=amp[min(len(amp)-1,int(t*30))]
 palms=[];hand=[];j=round(u*(p.get('frames',60)-1))
 grips={}
 if 'transfert' in p:
  gift,grips=acting.passgift(p,u);acting.package(f,gift,p['transfert'])
 for src in p['acteurs']:
  a=src.copy();a['_palms']=[]
  if a['id'] in grips:
   a['main'],point,weight=grips[a['id']]
   a['_grip']=point,weight
  if 'levres' in p and a.get('parle'):a['_lip']=[ch[j] for ch in p['levres']]
  if 'ha' in p:a['_ha']=p['ha'][j]
  if a.get('jeu')=='caresse' and 'chat' in p:
   a['_hand']=hand;pet=p['chat']
   a['_cible']=vec(*pet.get('p',[.33,.051,.48]))+pet.get('taille',1)*vec(.081*sin(6*t),.934+.028*sin(12*t),.045)
  if a.get('jeu')=='chute' and u>.68:
   v=clamp((u-.68)*3.125)
   for k in range(5):
    an=t*6+tau*k/5
    star=f.child((a['x']-1.42+.47*cos(an),1.37+.11*sin(2*an),.21*sin(an)),z=an,scale=.35+.64*ease(v*7))
    for j in range(5):star.child((0,0,0),z=j*tau/5).o((0,.055,0),(.07,.17,.055),'FFCA28',1.45)
  fig(f,s,a,t,u,event,say)
  palms.append(a['_palms'])
  if '_grip' in a and weight>=.999 and np.linalg.norm(point-a['_palms'][int(a['main']>0)])>.063:raise ValueError(f'Cadeau hors de portée, image {j}')
 if p.get('verifier_mains'):
  for n,ls in enumerate(palms):
   for rs in palms[:n]:
    if min(np.linalg.norm(x-y) for x in ls for y in rs)<.2:raise ValueError(f'Paumes trop proches, image {j}')
 if 'chat' in p:
  o=p['chat'];b=vec(*o.get('p',[.33,.051,.48]));size=o.get('taille',1)
  if hand and o.get('controle'):
   err=np.linalg.norm(hand[0]-b-size*vec(.081*sin(6*t),.934+.028*sin(12*t),.045))
   if err>.105:raise ValueError(f'Caresse hors de portée {err:.3f} à {t:.2f} s')
  acting.cat(f.child(b,scale=size),o,t,u,hand)
 for o in p.get('objets',[]):access(f,s.get('objets',{}).get(o.get('id'),{})|o,u,t)
 cam=np.array(p['camera']);cam=cam+(np.array(p.get('vers',cam))-cam)*ease(u)
 eye,target,lens=cam[:3],cam[3:6],cam[6];sky,horizon,tint,amb,fog=styles[hour]
 H=round(W*16/9);pic=np.empty((H,W,4),np.uint8)
 arr=np.array(out,np.float32);params=np.array([eye,target,p.get('soleil',[-.56,.82,.59]),tint,rgb(sky),(lens,np.linalg.norm(eye-target),0),(33 if loc=='ville' else 16,amb,p.get('brume',fog)),rgb(horizon)],np.float32)
 ptr=lambda a:C.c_void_p(a.ctypes.data)
 lib.draw(W,H,ptr(pic),ptr(arr),len(arr),ptr(params))
 im=Image.fromarray(pic);im=Image.composite(im.filter(ImageFilter.GaussianBlur(W/415)),im,im.getchannel(3)).convert('RGB')
 im=ImageEnhance.Contrast(im).enhance(1.055)
 if hour=='nuit':
  grad=Image.linear_gradient('L').resize((W,H)).point(lambda x:int(132*abs(x/128-1)**1.4))
  im=Image.composite(ImageChops.multiply(im,Image.new('RGB',im.size,(45,55,121))),im,grad)
 if hour!='jour' or p.get('effets'):
  mini=im.resize((W//5,H//5));b=mini.convert('L').point([min(190,max(0,2*(j-149))) for j in range(256)])
  halo=Image.composite(mini,Image.new('RGB',mini.size),b).filter(ImageFilter.GaussianBlur(W/189))
  im=ImageChops.screen(im,halo.resize(im.size))
 if hour=='soir' or loc in ('chambre','salon'):im=ImageChops.multiply(im,Image.new('RGB',im.size,(255,245,230)))
 if p.get('meteo') in ('pluie','neige'):
  r=random.Random(222);draw=ImageDraw.Draw(im,'RGBA')
  for j in range(180):
   x=r.random()*W;y=(r.random()+t*(.28 if p['meteo']=='neige' else 1.77))%1*H
   draw.line((x,y,x+W*.006,y+(W*.005 if p['meteo']=='neige' else W*.048)),(238,247,255,162),max(1,W//238))
 for m in p.get('etiquettes',[]):
  if not m.get('de',0)<=u<m.get('a',1):continue
  start=vec(*m['p']);pt=start+(vec(*m.get('vers',start))-start)*ease(u)
  front=unit(target-eye);right=unit(np.cross(front,[0,1,0]));up=np.cross(right,front);z=front.dot(pt-eye)
  if z<=0:continue
  xx=.5+right.dot(pt-eye)*lens*H/(W*z);yy=.5-up.dot(pt-eye)*lens/z
  val=round(m.get('valeur',0)+(m.get('fin',0)-m.get('valeur',0))*ease(u))
  title(im,m['texte'].replace('{n}',str(val)),yy,m.get('taille',.076),m.get('couleur','white'),xx)
 if caption:legende(im,p,u)
 return im
def legende(im,p,u):
 if 'compte' in p:
  a,b=p['compte'];val=a+round((b-a)*ease((u-p.get('instant',.1))*(7 if b-a==1 else 1.56)))
  title(im,str(val),p.get('cy',.19),.151,'#FFF5CF',p.get('cx',.5))
 for m in p.get('titres',[]):
  if m.get('de',0)<=u<m.get('a',1):title(im,m['texte'],m.get('y',.22),m.get('taille',.076),m.get('couleur','white'),m.get('x',.5))
 for a,b,w in p.get('cues',[]):
  if a<=u<b:title(im,w,p.get('sy',.702),.095*(1+.073*max(0,1-(u-a)*p['frames']/3)),('#72FFFF' if w.lower().strip('.,!?') in p.get('accent',[]) else p.get('couleur','#FFEF37')));break
