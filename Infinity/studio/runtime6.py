"""Standard library supervisor, no Torch import in the controlling process."""
import os,sys,subprocess,signal,time,hashlib,wave,json,shutil,platform
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def log(**fields):
    print(json.dumps(dict(heure=time.strftime('%H:%M:%S'),**fields),ensure_ascii=False),flush=True)
def diagnose():
    paths=['/sys/fs/cgroup/memory.max','/sys/fs/cgroup/memory.current','/sys/fs/cgroup/cpu.max']
    log(plateforme=platform.platform(),cpu=os.cpu_count(),affinite=len(os.sched_getaffinity(0)) if hasattr(os,'sched_getaffinity') else None,
        limites={f:Path(f).read_text().strip() for f in paths if Path(f).is_file()},
        disponible=[s for s in Path('/proc/meminfo').read_text().splitlines() if s.startswith(('MemAvailable','MemTotal'))] if Path('/proc/meminfo').exists() else [],
        espace=shutil.disk_usage(ROOT).free,ffmpeg=shutil.which(os.getenv('FFMPEG','ffmpeg')))
def valid(file):
    try:
        with wave.open(str(file)) as w:
            n=w.getnframes()
            if n<=0 or (w.getframerate(),w.getnchannels(),w.getsampwidth())!=(48000,1,2) or len(w.readframes(n))!=2*n:return False
        stamp=file.with_suffix('.sha256')
        if not stamp.exists():return False
        return hashlib.sha256(file.read_bytes()).hexdigest()==stamp.read_text().strip()
    except (OSError,wave.Error,EOFError):return False
def supervise(rows):
    timeout=float(os.getenv('PM_TIMEOUT','90'))
    if timeout<=0 or timeout>3600:raise ValueError('PM_TIMEOUT hors plage')
    exe=os.getenv('PM_TTS_PYTHON') or (str(ROOT/'.cpu/bin/python') if (ROOT/'.cpu/bin/python').exists() else sys.executable)
    for attempt in range(2):
        env=os.environ.copy()
        threads='1' if attempt else str(max(1,min(8,int(env.get('PM_THREADS','1')))))
        for k in ['PM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:env[k]=threads
        env.update(TORCHDYNAMO_DISABLE='1',TORCH_COMPILE_DISABLE='1',TOKENIZERS_PARALLELISM='false',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',OMP_WAIT_POLICY='PASSIVE',PYTHONNOUSERSITE='1')
        log(etape='démarrage isolé',essai=attempt+1,python=exe,threads=threads,limite_s=timeout)
        proc=subprocess.Popen([exe,*(['-S'] if env.get('PM_SANS_SITE')=='1' else []),'-u',str(ROOT/'studio/synthese.py')],env=env,stdin=subprocess.PIPE,text=True,start_new_session=os.name=='posix')
        try:
            proc.communicate(json.dumps(rows),timeout=timeout)
        except subprocess.TimeoutExpired:
            log(etape='délai dépassé',pid=proc.pid)
            if os.name=='posix':
                try:os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:pass
            else:proc.kill()
            proc.wait()
            if attempt:raise
            continue
        if proc.returncode:raise subprocess.CalledProcessError(proc.returncode,exe)
        if not all(valid(Path(r['sortie'])) for r in rows):raise OSError('Sortie audio invalide')
        return
