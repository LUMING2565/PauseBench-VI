import ctypes as c, espeakng_loader as loader, numpy as np, os
class Event(c.Structure):
    _fields_=[(k,c.c_int) for k in 'kind uid pos length ms sample'.split()]+[('user',c.c_void_p),('id',c.c_int64)]
lib=c.CDLL(loader.get_library_path())
path=os.path.relpath(loader.get_data_path())
rate=lib.espeak_Initialize(2,0,os.fsencode(path),0x8000)
if rate<=0 or lib.espeak_SetVoiceByName(b'vi')!=0: raise RuntimeError(path)
audio,events=[],[]
@c.CFUNCTYPE(c.c_int,c.c_void_p,c.c_int,c.POINTER(Event))
def collect(p,n,e):
    if p and n: audio.append(c.string_at(p,n*2))
    i=0
    while e[i].kind:
        if e[i].kind==1: events.append((e[i].pos-1,e[i].ms))
        i+=1
    return 0
lib.espeak_SetSynthCallback(collect)
def speak(text):
    audio.clear()
    events.clear()
    b=text.encode()
    if lib.espeak_Synth(b,len(b)+1,0,1,0,1,None,None): raise RuntimeError(text)
    return np.frombuffer(b''.join(audio),'<i2'),events.copy()
if __name__=='__main__': print(rate,speak('Xin chào, tôi có thể giúp gì cho bạn?'))
