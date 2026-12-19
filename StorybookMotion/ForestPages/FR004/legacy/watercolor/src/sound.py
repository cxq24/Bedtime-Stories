from paint import *
import wave
from scipy.signal import butter,sosfilt
R=48000
def make():
 rng=np.random.default_rng(4)
 pcm=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(A/'dialogue-aac.m4a'),'-ar','48000','-ac','1','-f','f32le','-']),np.float32)
 length=4209*1920
 track=np.zeros(length,dtype='f')
 off=53*1920
 track[off:]=pcm[:length-off]
 fx=track*0
 def lay(at,v,db):
  j=round((at+2.12)*R)
  v=v*(10**(db/20)/max(.0001,np.sqrt(np.mean(v**2))))
  fx[j:j+len(v)]+=v[:len(fx)-j]
 def rustle(at,l,db,lo,hi,flutter=0):
  t=np.arange(round(l*R))/R
  a=sosfilt(butter(2,[lo,hi],fs=R,btype='bandpass',output='sos'),rng.standard_normal(len(t)))
  env=np.sin(pi*t/l)**1.75
  if flutter:env*=.81+.19*np.sin(2*pi*flutter*t+.7*np.sin(34*t))
  lay(at,a*env,db)
 def tap(at,f,db):
  t=np.arange(14400)/R
  lay(at,np.exp(-29*t)*(1-np.exp(-490*t))*(np.sin(t*2*pi*f)+.36*np.sin(t*2*pi*f*2.31)),db)
 for tt in np.arange(-1.4,162,6.5):
  rustle(tt,8.8 if tt<154 else 5.8,-56,224,1310,.63)
 for center in (-1.93,162.91):
  for i,tt in enumerate([0,.26,.41,.54,.69,.81,.93,1.15,1.32]):
   rustle(center+tt,.53 if not i else .23,-40-(i%4)-2*(center>0),216,2570+i*177,9)
   rustle(center+tt,.47 if not i else .25,-44,121,712)
 for k in range(4):tap(-.8+k*.133,126+12*k,-44)
 tap(164.39,96,-41)
 rustle(-.59,1.74,-42,306,3220,5)
 for tt in [29.27,37.32,39.42,41.74,43.1,94.61,103.54,119.46,145.15,146.95,150.7,152.69,153.86]:
  rustle(tt,.75 if tt<140 else 1.2,-46,538,4650,8)
 for k in range(4):rustle(29.49+k*.204,.19,-40-k,118,975)
 for tt in [85.56,89.83,91.5,122.68]:
  for k in range(5):rustle(tt+k*.236,.19+.055*rng.random(),-44-k%2,1206,6460,31)
 for tt in [2.29,8.14,32.77,141.59,155.4]:
  t=np.arange(12000)/R
  lay(tt,np.sin(2*pi*(523*t+1846*t*t))*np.exp(-36*t)*(1-np.exp(-550*t)),-51)
  rustle(tt,.88,-52,370,2320,9)
 track+=fx
 assert np.max(np.abs(track))<.98
 for n,a in [('mix',track),('foley',fx)]:
  with wave.open(str(D/'review'/(n+'.wav')),'wb') as w:
   w.setparams((1,2,R,length,'NONE',''))
   w.writeframes(np.rint(a*32767).astype('<i2').tobytes())
if __name__=='__main__':make()
