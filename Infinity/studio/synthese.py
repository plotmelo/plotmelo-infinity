"""One local French model per batch, no network during inference."""
from pathlib import Path
import json,sys,time,os,tempfile,wave,subprocess,hashlib
ROOT=Path(__file__).resolve().parents[1]
MODEL=Path(os.environ.get('PM_MODEL',ROOT/'modeles/french')).resolve()
VERSION='4.0.1'
def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def worker(rows):
    import faulthandler
    faulthandler.enable()
    faulthandler.dump_traceback_later(20,repeat=True)
    begin=time.perf_counter()
    def local_only(event,args):
        if event in ('socket.connect','socket.getaddrinfo'):
            raise RuntimeError('Connexion réseau interdite pendant la synthèse')
    sys.addaudithook(local_only)
    os.environ['HF_HUB_OFFLINE']='1'
    os.environ['TRANSFORMERS_OFFLINE']='1'
    def stage(name):
        print(json.dumps(dict(etape=name,secondes=round(time.perf_counter()-begin,3))),flush=True)
    stage('python '+sys.version.split()[0])
    import importlib.metadata
    for name in ['torch','numpy','pocket-tts','safetensors','PyYAML']:
        stage(name+' '+importlib.metadata.version(name))
    manifest=json.loads((ROOT/'POIDS_FR.json').read_text())
    for item in ['model.safetensors','tokenizer.json']+sorted({'embeddings/'+r['voix']+'.safetensors' for r in rows}):
        stage('SHA256 '+item)
        with (MODEL/item).open('rb') as handle:
            h=hashlib.sha256()
            for chunk in iter(lambda:handle.read(1048576),b''):h.update(chunk)
            if h.hexdigest()!=manifest[item]['sha256']:raise ValueError('Vérifier '+item)
    stage('import torch')
    import torch
    stage('configuration CPU')
    torch.set_num_interop_threads(1)
    torch.set_num_threads(int(os.environ.get('PM_THREADS','1')))
    stage('import pocket_tts')
    import pocket_tts,yaml
    if importlib.metadata.version('pocket-tts')!=VERSION:
        raise RuntimeError('Installer pocket-tts=='+VERSION)
    stage('configuration française')
    cfg=yaml.safe_load((Path(pocket_tts.__file__).parent/'config/french.yaml').read_text())
    cfg['weights_path']=str(MODEL/'model.safetensors')
    cfg['weights_path_without_voice_cloning']=None
    cfg['flow_lm']['lookup_table']['tokenizer_path']=str(MODEL/'tokenizer.json')
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'french.yaml'
        path.write_text(yaml.safe_dump(cfg))
        stage("chargement des poids")
        model=pocket_tts.TTSModel.load_model(config=str(path),temp=.62)
    faulthandler.cancel_dump_traceback_later()
    print(json.dumps({'initialisation':time.perf_counter()-begin,'torch':torch.__version__}),flush=True)
    for row in rows:
        start=time.perf_counter()
        voice=row['voix']
        torch.manual_seed(row.get('graine',507))
        stage("profil "+voice)
        state=model.get_state_for_audio_prompt(MODEL/'embeddings'/(voice+'.safetensors'))
        stage("inférence")
        samples=model.generate_audio(state,row['texte']).detach().cpu().reshape(-1).clamp(-1,1)
        dest=Path(row['sortie'])
        dest.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            src=Path(tmp)/'source.wav'
            with wave.open(str(src),'wb') as out:
                out.setparams((1,2,model.sample_rate,0,'NONE',''))
                out.writeframes((samples.numpy()*32760).astype('<i2').tobytes())
            ready=Path(tmp)/'ready.wav'
            speed=float(row.get('debit',1))
            gain=float(row.get('gain',1))
            if not .65<=speed<=1.45 or not .1<=gain<=2:
                raise ValueError('Débit ou gain hors limites')
            filt=f'highpass=f=65,acompressor=threshold=0.1:ratio=2:attack=10:release=100,atempo={speed},volume={gain},alimiter=limit=0.94'
            stage("mixage ffmpeg")
            subprocess.run([os.environ.get('FFMPEG','ffmpeg'),'-v','error','-i',str(src),'-af',filt,'-ar','48000','-ac','1','-c:a','pcm_s16le',str(ready)],check=True)
            with wave.open(str(ready)) as take:
                duration=take.getnframes()/48000
            ready.replace(dest)
            dest.with_suffix(".sha256").write_text(checksum(dest))
        print(json.dumps(dict(voix=voice,secondes=duration,calcul=time.perf_counter()-start)),flush=True)
    if sys.platform.startswith('linux'):
        import resource
        print(json.dumps(dict(pic_Kio=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)),flush=True)

if __name__=='__main__':
    worker(json.loads(sys.stdin.read()))
