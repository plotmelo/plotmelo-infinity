from ville import *
from bande import *
import multiprocessing as mp,hashlib,time,argparse,sys,shutil
FF=os.getenv("FFMPEG","ffmpeg")
def check(s):
 for i,p in enumerate(s['plans']):
  try:
   if p['lieu'] not in ['mer','piscine','rue','place','ville','ciel','parc','salon','chambre','foret']:raise ValueError('décor')
   if len(p['camera'])!=7 or p['camera'][6]<=0:raise ValueError('caméra')
   p.setdefault('emotion','neutre');p.setdefault('texte','')
   if p['texte']:s['roles'][p['role']]['voix']
   for a in p['acteurs']:
    a.setdefault('emotion','neutre');a.setdefault('x',0)
    if a.get('action','') not in ('','marche','course','salut','demande','envol','pointer','saut','assis','disparition','accueil','essuie','caresse'):raise ValueError('action')
    EM[a['emotion']]
    c=s['roles'][a['id']]
    for k in ['haut','coupe','peau','cheveux']:c[k]
    if not 0<=a.get('ballons',0)<=11:raise ValueError('ballons')
  except Exception as exc:raise ValueError('Plan %d invalide — %s'%(i+1,exc))
def frame(job):
 i,j=job
 p=S['plans'][i];f=keys[i]/(str(j)+'.jpg')
 if f.is_file() and f.stat().st_size>1000:
  try:
   with Image.open(f) as im:
    im.load()
    if im.size==(W,H):return f
  except OSError:pass
 x=render(S,p,j/(p['frames']-1),W)
 tmp=f.with_suffix('.'+str(os.getpid())+'.tmp');x.save(tmp,'JPEG',quality=96,subsampling=0);tmp.replace(f)
 return f
def board(jobs,n,out):
 w=216;h=384;im=Image.new('RGB',(n*w,math.ceil(len(jobs)/n)*h),'#17132B')
 for k,job in enumerate(jobs):
  with Image.open(frame(job)) as f:im.paste(f.resize((w,h),Image.Resampling.LANCZOS),(k%n*w,k//n*h))
 im.save(out,quality=95)
def quality(file,vo,starts):
 args=[FF,'-v','error','-xerror','-i',str(file)]
 meta=subprocess.run([FF,'-hide_banner','-i',str(file)],capture_output=True,text=True).stderr
 if 'Audio: aac' not in meta or 'stereo' not in meta or 'Video: h264' not in meta:raise ValueError(meta)
 y=np.frombuffer(subprocess.check_output(args+['-vn','-ar','48000','-f','f32le','-']),'<f4').reshape(-1,2)
 if not len(vo)<=len(y)+1024 or abs(len(y)-len(vo))>2048:raise ValueError('Durées décalées')
 v=np.frombuffer(subprocess.check_output(args+['-map','0:v:0','-vf','scale=36:64','-pix_fmt','gray','-vsync','0','-f','rawvideo','-']),np.uint8).reshape(-1,64,36)
 if len(v)!=len(vo)//F:raise ValueError('Images manquantes')
 db=lambda a:round(float(20*np.log10(1.e-9+np.mean(a*a)**.5)),2)
 corr=[];anomalies=[]
 for i,(l,r) in enumerate(zip(starts,starts[1:])):
  x=vo[l:r];z=y[l:r]
  if not np.any(x):continue
  if len(z)<len(x):x=x[:len(z)]
  coeff=[round(float(np.dot(x,ch)/(1e-8+np.linalg.norm(x)*np.linalg.norm(ch))),3) for ch in z.T]
  corr.append([i+1,coeff,db(z)])
  if min(coeff)<.54 or db(z)<-35:anomalies.append(i+1)
 rms=np.sqrt(np.mean(y[:len(y)//4800*4800].reshape(-1,9600)**2,axis=1));silent=np.diff(np.r_[-1,np.flatnonzero(rms>.003),len(rms)])-1
 rep=dict(video=[k.strip() for k in meta.splitlines() if 'Stream #' in k],images=len(v),distinctes_reduites=len(set(x.tobytes() for x in v)),secondes_video=len(v)/30,secondes_aac_decode=len(y)/SR,rms_dbfs=db(y),pic=float(abs(y).max()),silence_max_s=float(max(silent)/10),voix_par_plan_correlation_GD_et_dbfs=corr,alertes_voix=anomalies)
 print(json.dumps({k:v for k,v in rep.items() if k not in ('voix_par_plan_correlation_GD_et_dbfs','video')}))
 file.with_suffix('.qc.json').write_text(json.dumps(rep,indent=2))
 if anomalies or not corr or (max(silent)>18 and not S.get('silence_voulu')) or db(y)<-32 or abs(y).max()>1.02:raise ValueError('Son à contrôler, consulter le rapport.')
def main():
 global S,W,H,D,keys
 parser=argparse.ArgumentParser()
 parser.add_argument('--scenario',type=Path,default=I/'Retour.json');parser.add_argument('--out',type=Path,default=Path('SortieWorld'))
 parser.add_argument('--mode',choices=['apercu','standard','cinema','ultra'],default='standard')
 parser.add_argument('--jobs',type=int,default=3)
 parser.add_argument('--test',action='store_true');parser.add_argument('--diagnostic',action='store_true')
 args=parser.parse_args();start=time.time()
 if args.test or args.diagnostic:
  args.scenario=I/'Test.json'
  from importlib.metadata import version
  print(sys.version,[(m,version(m)) for m in ['numpy','Pillow','torch','pocket-tts']])
  print(subprocess.check_output([FF,'-version']).decode().splitlines()[0])
 S=json.loads(args.scenario.read_text());acting.direct(S);cine.auto(S);check(S);out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
 W=270 if args.test or args.diagnostic else dict(apercu=270,standard=720,cinema=1080,ultra=1440)[args.mode];H=round(W*16/9)
 vo,starts=mix(S,out)
 (out/'controle.json').write_text(json.dumps(cine.audit(S),ensure_ascii=False))
 print('Durée mesurée',round(len(vo)/SR,3),'secondes',flush=True)
 h=hashlib.sha256(str(W).encode())
 for f in ('acting.py','smoothing.py','ville.py','jour.so','rig.py','decors.py','cine.py','world.py'):h.update((I/f).read_bytes())
 D=out/('cache-'+h.hexdigest()[:16]);D.mkdir(exist_ok=True)
 keys=[]
 for p in S['plans']:
  roles={a['id']:S['roles'][a['id']] for a in p['acteurs']}
  key=hashlib.sha256(json.dumps([roles,S.get('objets',{}),{k:v for k,v in p.items() if k!='audio'}],sort_keys=True).encode()).hexdigest()[:20]
  keys.append(D/key);keys[-1].mkdir(exist_ok=True)
 plans=S['plans'];mid=[(i,int(p['frames']*.58)) for i,p in enumerate(plans)]
 preview=args.mode=='apercu' and not(args.test or args.diagnostic)
 jobs=[(i,round((p['frames']-1)*u)) for i,p in enumerate(plans) for u in [.12,.42,.67,.87]] if preview else [(i,j) for i,p in enumerate(plans) for j in range(p['frames'])]
 print('Calcul',len(jobs),W,H,flush=True)
 with mp.get_context('fork').Pool(max(1,min(8,args.jobs))) as pool:
  files=[]
  for j,f in enumerate(pool.imap(frame,jobs,chunksize=3)):
   files.append(f)
   if j%90==0:print(j+1,'/',len(jobs),round(time.time()-start,1),'s',flush=True)
 board(mid,min(5,len(mid)),out/'Planche.jpg')
 import sheets
 (out/'contacts.json').write_text(json.dumps(acting.checkpaths(S),ensure_ascii=False))
 sheets.contact_sheet([(int(starts[i]//F+j),frame((i,j))) for i,j in mid],out/'Storyboard.png',fps=30,label='Plotmelo')
 if preview:
  board(jobs,4,out/'Poses.jpg')
  return
 file=out/(args.scenario.stem+'.mp4')
 tmp=out/'montage.tmp.mp4'
 with subprocess.Popen([FF,'-v','error','-y','-threads','3','-framerate','30','-f','image2pipe','-c:v','mjpeg','-i','-','-i',str(out/'mix.wav'),'-vf','scale=min(iw\\,1080):-2:in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-threads','4','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart','-c:a','aac','-b:a','192k','-ac','2',str(tmp)],stdin=subprocess.PIPE) as pr:
  for f in files:pr.stdin.write(f.read_bytes())
  pr.stdin.close()
  if pr.wait():raise ValueError('Échec FFmpeg')
 quality(tmp,vo,starts)
 tmp.replace(file);tmp.with_suffix('.qc.json').replace(file.with_suffix('.qc.json'))
 print(file,round(time.time()-start,1),'s')
if __name__=='__main__':main()
