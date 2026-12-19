"""Shared paper sounds. Place the locked performance at its exact sample offset."""
import subprocess as sp,wave
import numpy as np
from scipy.signal import butter,sosfilt
from math import pi
def mix(voice,nframes,lead,duration,turns,name,notes):
    hz=48000
    pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(voice),'-ar','48000','-ac','1','-f','f32le','-']),np.float32)
    track=np.zeros(nframes*1920,dtype='f')
    track[lead*1920:]=np.pad(pcm,(0,4096))[:duration*1920]
    fx=np.zeros_like(track)
    rng=np.random.default_rng(7)
    def sound(start,v,db):
        k=round(start*hz)
        fx[k:k+len(v)]+=v*(10**(db/20)/max(1e-7,np.sqrt((v*v).mean())))
    def noise(at,dur,db,lo,hi):
        t=np.arange(round(hz*dur))/hz
        n=sosfilt(butter(2,[lo,hi],fs=hz,btype='bandpass',output='sos'),rng.normal(size=len(t)))
        flutter=np.interp(t,np.linspace(0,dur,round(dur*47)+2),rng.uniform(.48,1.2,round(dur*47)+2))
        sound(at,n*np.sin(t*pi/dur)**1.65*flutter,db)
    def tap(at,f,db):
        t=np.arange(7200)/hz
        sound(at,(np.sin(t*2*pi*f)+.39*np.sin(t*2*pi*f*1.47))*np.exp(-53*t)*(1-np.exp(-1200*t)),db)
    # Three original, muted music-box notes lead into the first question.
    for at,f,db in notes:
        t=np.arange(82944)/hz
        env=(1-np.exp(-80*t))*np.exp(-3.5*t)
        tone=np.sin(2*pi*f*t)+.31*np.sin(2*pi*f*2.002*t)*np.exp(-1.8*t)+.14*np.sin(2*pi*f*3.94*t)*np.exp(-5*t)
        sound(at,env*tone,db)
    noise(.02,.62,-50,490,3620)
    for k in range(5):
        noise(.54+.134*k,.37,-44-k*.75,250,2690)
        noise(.59+.145*k,.32,-45,120,720)
    noise(1.38,1.13,-48,500,3100)
    for k in range(3):tap(1.5+.12*k,157+11*k,-43)
    t=np.arange(9800)/hz
    for start,end in turns:
        a=(start+lead)/25;d=(end-start)/25
        noise(a,.39*d,-45,580,3790)
        noise(a+.16*d,.73*d,-42+rng.random(),222,1550)
        noise(a+.27*d,.54*d,-47,1100,3920)
        noise(a+.68*d,.31*d,-45,120,930)
        tap(a+.85*d,120+22*rng.random(),-44)
    # Keep the source voice uncompressed and at unity gain.
    track+=fx
    track/=max(1,np.max(abs(track))/.978)
    track[-9600:]*=np.linspace(1,0,9600)
    with wave.open(f'tmp/{name}.wav','wb') as w:
        w.setparams((1,2,hz,len(track),'NONE',''))
        w.writeframes(np.rint(track*32767).astype('<i2').tobytes())
