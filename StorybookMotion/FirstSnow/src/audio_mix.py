"""Original recording at unity gain with quiet, time-locked handmade sound effects."""
from actors import *
import wave
from scipy.signal import butter,sosfilt,resample_poly
R=48000
def read(path):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(path),'-ac','1','-ar','48000','-f','f32le','-']),np.float32)
def save(path,a):
 with wave.open(str(path),'wb') as o:
  o.setparams((1,2,R,len(a),'NONE',''));o.writeframes((np.clip(a,-.999,.999)*32767).astype('<i2').tobytes())
def soundtrack():
 n=1465*1920; rng=np.random.default_rng(792)
 voice=np.zeros(n);orig=read(A/'orig19.m4a')
 # End within the inter-utterance pause. Keep 0.27 s of quiet afterwards.
 voice[2*R:2*R+int(56.32*R)]=orig[:int(56.32*R)]
 fx=np.zeros(n)
 def noise(l,lo,hi):
  z=sosfilt(butter(2,[lo,hi],fs=R,btype='bandpass',output='sos'),rng.standard_normal(l))
  return z/max(1e-6,np.std(z))
 def lay(t,a):
  j=int((2+t)*R)
  if j>=n:return
  fx[j:j+len(a)]+=a[:n-j]
 def brush(t,dur,lo,hi,level,rise=.21):
  length=round(dur*R);x=np.arange(length)/length
  u=np.minimum(1,x/rise)
  v=np.maximum(0,(x-rise)/(1-rise))
  env=np.sin(u*pi/2)**2*np.cos(v*pi/2)**3
  lay(t,level*noise(length,lo,hi)*env)
 # The book sound is the short edition's original handmade paper recording.
 swish=resample_poly(read(A/'paper.wav'),10,19)
 lay(-2,swish*.82)
 t=np.arange(n)/R
 bed=(.00125*noise(n,145,620)+.00047*noise(n,1000,3500))
 fx+=bed*(.72+.12*np.sin(t*1.4)+.19*np.sin(t*.31))*np.clip((t-1.2)/2,0,1)*np.clip((54-t)/6,.4,1)
 # Powder against a blade of grass. No music, bell or replacement vocal.
 brush(9.43,.31,2700,6800,.0032)
 brush(9.49,.37,480,2100,.0023)
 def step(t,weight):
  brush(t-.016,.165,95,335,weight*.006,.135)
  brush(t,.225,590,2450,weight*.0048,.18)
  for k in range(6):brush(t+rng.uniform(.008,.115),rng.uniform(.017,.056),2050,6500,weight*.0015)
 for i in range(1,6):step(19.29+i/2.46,1.18)
 for i in range(1,7):step(28.89+i/2.76,.86)
 step(39.79,1.28);step(42.54,1.07)
 for t0 in [41.73,42.11,42.31,42.55]:brush(t0,.33,340,1560,.0049,.39)
 for t0 in [46.72,48.31,50.43,51.77]:brush(t0,1.31,850,4100,.00147,.5)
 for i in range(5):
  brush(52.04+.294*i,.22,250,1300,.0031)
  brush(52.065+.294*i,.16,2200,6500,.0024)
 for t0 in rng.uniform(53.49,56.29,64):
  brush(t0,rng.uniform(.021,.124),1550,rng.uniform(3600,7700),rng.uniform(.00038,.00253))
 brush(54.06,2.61,1150,4600,.00198,.53)
 fx*=np.clip((n/R-t)/.33,0,1)
 mix=voice+fx
 print('Voice peak',abs(voice).max(),'FX peak',abs(fx).max(),'mix peak',abs(mix).max(),'correlation',np.corrcoef(voice,mix)[0,1])
 save(ROOT/'art'/'effects.wav',fx)
 save(ROOT/'review'/'sound.wav',mix)
if __name__=='__main__':soundtrack()
