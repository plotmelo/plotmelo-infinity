from pathlib import Path
import math,sys,os,json,re,hashlib,subprocess,tempfile
D=Path(__file__).resolve().parent
def read(src):
 if src.suffix.lower()=='.json':return json.loads(src.read_text(encoding='utf-8-sig'))
 plans=[]
 for line in src.read_text(encoding='utf-8-sig').splitlines():
  if not line.strip():continue
  name,sep,txt=line.partition(':')
  who=name.strip() if sep and len(name)<28 else 'narrateur'
  for t in re.split(r'(?<=[.!?…])\s+',txt.strip() if who!='narrateur' or (sep and name=='narrateur') else line.strip()):
   if t:plans.append(dict(texte=t,role=who))
 return dict(plans=plans)
def infer(t,rules,default):
 for opt,pattern in rules.items():
  if re.search(pattern,t,re.I):return opt
 return default
def compile_story(s,root):
 if not isinstance(s.get('plans'),list) or not s['plans']:raise ValueError('Prévoir au moins un plan.')
 if s.get('duree') is not None and not 0<float(s['duree'])<=1800:raise ValueError('Durée demandée hors plage.')
 roles=s.setdefault('roles',{});base=list(json.loads((root/'Max.json').read_text())['roles'].values())[::-1]
 actors=[]
 s.setdefault('direction',True);s.setdefault('vivant',True);s.setdefault('gain_musique',-4)
 for p in s['plans']:
  if isinstance(p,str):raise ValueError('Chaque plan JSON doit être un objet avec texte.')
  r=p.setdefault('role','narrateur')
  if r!='narrateur' and r not in actors:actors.append(r)
 if not actors:actors=[next((k for k in roles if k!='narrateur'),'Alex')]
 roles.setdefault('narrateur',{}).setdefault('voix',s.get('voix_off','pierre'))
 for i,r in enumerate(dict.fromkeys(actors+list(roles)+[a['id'] for p in s['plans'] for a in p.get('acteurs',[])])):
  d=dict(base[i%2],voix=['pierre','jessica'][i%2])
  if i>=2:d.update(coupe=['frise','chignon','court'][i%3],haut=['F18D25','278574','7C42BD'][i%3])
  if all(k in roles.get(r,{}) for k in ('haut','peau','coupe','cheveux')):roles[r].setdefault('voix',d['voix'])
  else:roles[r]=d|roles.get(r,{})
 tel=any(re.search(r'téléphone|raccroche|allô',p.get('texte',''),re.I) for p in s['plans']) and len(actors)==2
 loc=s.get('lieu','salon' if tel else 'rue')
 for i,p in enumerate(s['plans']):
  t=p.setdefault('texte','');r=p['role'];off=r=='narrateur'
  loc=p.setdefault('lieu',infer(t,dict(ville='dans cette ville',parc='parc|manège',foret='forêt|bois',chambre='chambre|réveil|dormir|mon lit',salon='salon|canapé|chez moi|maison|cuisine',mer='plage|océan|la mer',rue='rue|voiture|dehors|trottoir',place='place|mairie'),loc))
  p.setdefault('heure',infer(t,{'nuit':'cette nuit|minuit|noir','soir':'ce soir|crépuscule'},s.get('heure','jour')))
  emo=p.setdefault('emotion',infer(t,{'peur':'peur|terreur|fantôme','triste':'pleur|triste|perdu|chagrin','colere':'furieux|tais.toi|colère','choc':'impossible|incroyable|jamais|surprise','joie':'bravo|gagné|génial|merci|heureux','doute':'[?]|pourquoi','tendre':'maman|aime|amour','excitation':'!'},'neutre'))
  if 'acteurs' not in p:
   star=actors[0] if off else r
   duo=not tel and not off and len(actors)>1 and i%3==0
   if duo:
    pair=actors[:2] if star in actors[:2] else [actors[0],star]
    p['acteurs']=[dict(id=k,x=x,emotion=emo if star==k else 'reflexion') for k,x in zip(pair,[-.84,.84])]
   elif off and loc=='ville' and i==0:p.update(acteurs=[],cadre=p.get('cadre','aerien'))
   else:
    action=p.get('action',infer(t,dict(course='couru|courais|foncé|courir',marche='march|rentr|promen',pointer='regarde|là.bas',salut='bonjour|salut',demande='[?]'),''))
    a=dict(id=star,emotion=emo,action=action)
    if tel and not off:
     a.update(objet='appel',main=1 if star==actors[0] else -1)
     if 'cadre' not in p:p.setdefault('camera',[.15,1.94,4.52 if i%2 else 5.38,0,1.65,0,1.19])
     if 'lieu' not in s:p['lieu']='salon' if star==actors[0] else 'chambre'
    if action in ('marche','course'):
     a.update(x=-1.24,fin=[1.24,0,0],angle=1.22);p.setdefault('cadre','large');p.setdefault('son','pas')
    elif i%3==2 or emo in ('choc','peur','triste'):p.setdefault('cadre','reaction')
    if not off and len(actors)>1:
     side=1 if star==actors[0] else -1
     a.setdefault('angle',side*.28);a.setdefault('yeux',side*.59)
    p['acteurs']=[a]
 return s
def voix(s):
 other=[]
 for p in s['plans']:
  if not p['texte']:continue
  v=s['roles'][p['role']]['voix'].lower().replace(' upmc','')
  if v in ('pierre','jessica'):
   import upmc
   p['audio']=str(upmc.speak(v,p['texte'],float(p.get('debit',s.get('debit',1.045)))))
  else:other.append(p)
 if other:raise ValueError('Public edition supports Pierre and Jessica. Other voices require the original private full runtime.')
 if s.get('duree'):
  import bande
  # Durées minimales exactes en images, sans couper les phrases.
  weights=[];frames=[]
  for p in s['plans']:
   ny=len(bande.trim(bande.read(p['audio']))) if p['texte'] else 0
   if p.get('rire') and not p.get('duree'):raise ValueError('Préciser la durée du rire.')
   dur=round(p.get('attente',.035)*48000)+ny+int(48000*p.get('pause',.102))
   frames.append(max(6,math.ceil(dur/1600),math.ceil(p.get('duree',0)*30)))
   weights.append(0 if p.get('duree') else 1)
  diff=round(s['duree']*30)-sum(frames)
  if diff<0:print('Durée dépassée de',round(-diff/30,2),'s. Voix conservées.')
  if diff>0:
   if not sum(weights):weights[-1]=1
   for i,n in enumerate(frames):
    n+=round(diff*sum(weights[:i+1])/sum(weights))-round(diff*sum(weights[:i])/sum(weights))
    s['plans'][i]['duree']=(n-.01)/30
def main():
 global old
 root=Path(os.environ['PM_STUDIO'])
 if '--diagnostic' in sys.argv:
  import upmc,world
  q=upmc.speak('pierre','Le studio est prêt pour une nouvelle histoire.',1.04)
  import ctypes
  ctypes.CDLL(str(root/'jour.so'))
  subprocess.run([os.getenv('RHUBARB',str(root/'rhubarb/rhubarb')),'--version'],check=True)
  print('Python',sys.version.split()[0],'ONNX',upmc.ort.__version__,'Pierre',q.stat().st_size,'octets. 3D CPU chargée.');return
 src=Path(sys.argv[sys.argv.index('--scenario')+1]).resolve()
 s=compile_story(read(src),root)
 if os.getenv('PM_HORIZONTAL'):s['format']='horizontal'
 if os.getenv('PM_DUREE'):s['duree']=float(os.environ['PM_DUREE'])
 if os.getenv('TOWN'):s['piste']=os.environ['TOWN']
 if 'piste' in s:s['piste']=str((src.parent/s['piste']).resolve())
 out=Path(sys.argv[sys.argv.index('--out')+1]).resolve();out.mkdir(parents=True,exist_ok=True)
 spec=out/'source'/(src.stem+'.json');spec.parent.mkdir(exist_ok=True)
 spec.write_text(json.dumps(s,ensure_ascii=False,indent=1))
 sys.argv[sys.argv.index('--scenario')+1]=str(spec)
 if s.get('format')=='horizontal':
  # Même moteur C++, projection paysage. Aucun fichier du socle réécrit.
  ctx=tempfile.TemporaryDirectory(dir=out);d=Path(ctx.name)
  for f in root.iterdir():
   if f.name not in ['world.py','ville.py']:(d/f.name).symlink_to(f);continue
   code=f.read_text().replace('H=round(W*16/9)','W=round(W*16/9);H=round(W*9/16)' if f.name=='world.py' else 'H=round(W*9/16)').replace('round(w*size)','round(h*.77*size)').replace('w=216;h=384','w=384;h=216').replace('W/415','H/415')
   code=code.replace('min(iw\\\\,1080)','min(iw\\\\,1920)')
   (d/f.name).write_text(code)
  sys.path.insert(0,str(d))
 import bande
 old=bande.voices;bande.voices=voix
 import world
 world.main()
 print('Contrôles ·',len(json.loads((out/'controle.json').read_text())),'alertes de cadre,',len(json.loads((out/'contacts.json').read_text())),'alertes de trajectoire. Voir',out)
if __name__=='__main__':main()
