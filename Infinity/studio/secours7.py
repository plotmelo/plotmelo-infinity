"""Small external eSpeak NG worker. No Torch or downloads."""
import ctypes as c,json,sys,wave,os,subprocess,tempfile
from pathlib import Path
def render(text,out,speed):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'.secours'))
    import espeakng_loader as loader
    lib=loader.load_library()
    if not lib:raise OSError('libespeak-ng absente')
    rate=lib.espeak_Initialize(2,0,str(Path(loader.get_data_path()).parent).encode(),0)
    if rate<8000 or lib.espeak_SetVoiceByName(b'fr')!=0:raise ValueError('Voix fr-fr absente')
    lib.espeak_SetParameter(1,int(154*speed),0)
    data=bytearray()
    @c.CFUNCTYPE(c.c_int,c.POINTER(c.c_short),c.c_int,c.c_void_p)
    def capture(buf,n,events):
        if buf and n>0:data.extend(c.string_at(buf,n*2))
        return 0
    lib.espeak_SetSynthCallback(capture)
    raw=text.encode()
    code=lib.espeak_Synth(raw,c.c_size_t(len(raw)+1),0,1,0,1,None,None)
    if code or not data:raise ValueError('Synthèse eSpeak sans résultat')
    with wave.open(str(out),'wb') as w:
        w.setparams((1,2,rate,0,'NONE',''));w.writeframes(data)
    lib.espeak_TextToPhonemes.restype=c.c_char_p
    ptr=c.c_char_p(raw)
    phones=[]
    while ptr.value and len(phones)<100:
        piece=lib.espeak_TextToPhonemes(c.byref(ptr),1,2)
        if not piece:break
        phones.append(piece.decode())
    print(json.dumps(' '.join(phones)))
if __name__=='__main__':
    r=json.load(sys.stdin)
    render(r['texte'],sys.argv[1],r.get('debit',1))
