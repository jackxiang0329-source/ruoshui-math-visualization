"""Original synthesized score, no external samples."""
import wave
from pathlib import Path
import numpy as np
from engine.timeline import DURATION,SHOTS

def make_score(path,rate=48000):
    t=np.arange(DURATION*rate)/rate
    pad=sum(np.sin(2*np.pi*f*t+.12*np.sin(2*np.pi*.11*t)) for f in (55,82.4069,110,164.8138,220))/5
    signal=.17*pad*(.6+.4*np.sin(2*np.pi*.12*t)**2)
    beat=t%.75
    signal+=.12*np.sin(2*np.pi*(48*beat+11*(1-np.exp(-beat*15))/15))*np.exp(-beat*13)
    for shot in SHOTS:
        dt=t-shot[0]
        signal+=.045*np.sin(2*np.pi*(330*dt+38*dt*dt))*np.exp(-((dt-.25)/.26)**2)
    signal*=np.minimum(1,np.minimum(t/.4,(DURATION-t)/.6))
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(path),'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(rate)
        f.writeframes(np.round(np.clip(np.column_stack([signal,signal]),-1,1)*32767).astype('<i2').tobytes())
    return path
