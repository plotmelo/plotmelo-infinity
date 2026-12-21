"""Public source launcher for Plotmelo Instant. No dependency downloads on execution."""
import argparse, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def main():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group()
    source.add_argument("--scenario", type=Path)
    source.add_argument("--texte")
    source.add_argument("--exemple", choices=["Duo","Panne","Ballons","Paysage"])
    p.add_argument("--out", type=Path, default=Path("Films/output"))
    p.add_argument("--mode", choices=["apercu","standard","cinema","ultra"], default="standard")
    p.add_argument("--jobs", type=int, choices=range(1,9), default=2)
    p.add_argument("--duree", type=float)
    p.add_argument("--horizontal", action="store_true")
    p.add_argument("--musique", type=Path)
    p.add_argument("--diagnostic", action="store_true")
    p.add_argument("--build", action="store_true", help="Compile CPU renderer and exit")
    args = p.parse_args()
    if sys.platform != "linux":
        p.error("Linux is the supported platform.")
    native = ROOT/"Studio/jour.so"
    src = ROOT/"Studio/jour.cpp"
    if args.build or not native.exists() or native.stat().st_mtime < src.stat().st_mtime:
        subprocess.run([os.environ.get("CXX","g++"),"-O3","-std=c++17","-shared","-fPIC",str(src),"-o",str(native)],check=True)
    if args.build: return
    ff = os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    rh = os.environ.get("RHUBARB") or shutil.which("rhubarb")
    if not ff or not rh:
        p.error("Install FFmpeg and Rhubarb Lip Sync (or set FFMPEG and RHUBARB).")
    model = Path(os.environ.get("PM_MODEL_DIR",ROOT/"models")).resolve()
    for name in ("fr_FR-upmc-medium.onnx","fr_FR-upmc-medium.onnx.json"):
        if not (model/name).is_file(): p.error("Missing user-supplied UPMC model: "+name)
    env = dict(os.environ, PM_STUDIO=str(ROOT/"Studio"), PM_MODEL_DIR=str(model),
               FFMPEG=ff, RHUBARB=rh, PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1",
               OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", HF_HUB_OFFLINE="1",
               PYTHONPATH=os.pathsep.join([str(ROOT/"Studio"),str(ROOT/"Infinity"),os.environ.get("PYTHONPATH","")]))
    if args.horizontal: env["PM_HORIZONTAL"]="1"
    if args.duree: env["PM_DUREE"]=str(args.duree)
    if args.musique: env["TOWN"]=str(args.musique.resolve())
    else: env.pop("TOWN",None)
    command=[sys.executable,str(ROOT/"production.py")]
    if args.diagnostic: subprocess.run(command+["--diagnostic"],env=env,check=True)
    src = args.scenario
    if args.exemple: src=ROOT/"examples"/(args.exemple+(".txt" if args.exemple=="Duo" else ".json"))
    if args.texte:
        import hashlib
        src=args.out/"inputs"/(hashlib.sha256(args.texte.encode()).hexdigest()[:12]+".txt")
        src.parent.mkdir(parents=True,exist_ok=True)
        src.write_text(args.texte,encoding="utf-8")
    if src:
        subprocess.run(command+["--scenario",str(src.resolve()),"--out",str(args.out.resolve()),"--mode",args.mode,"--jobs",str(args.jobs)],env=env,check=True)
    elif not args.diagnostic: p.print_help()
if __name__=="__main__": main()
