from paint import *
R=D/'review'
F=D/'films'
def publish():
 F.mkdir(exist_ok=True)
 ff=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-i',str(R/'clean.mp4')]
 audio=['-c:a','aac','-b:a','144k','-ar','48000','-movflags','+faststart']
 sp.run(ff+['-i',str(R/'mix.wav'),'-map','0:v','-map','1:a','-c:v','copy',*audio,str(F/'FR004-art.mp4')],check=True)
 def encode(n,name,crf,rate,speed,threads):
  return ['-map','['+n+']','-map','2:a','-c:v','libx264','-threads',str(threads),'-crf',str(crf),'-maxrate',str(rate)+'k','-bufsize',str(rate*2)+'k','-g','75','-preset',speed,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',*audio,str(F/('FR004-'+name+'.mp4'))]
 cmd=ff+['-threads','1','-f','concat','-safe','0','-i',str(R/'cues.ffconcat'),'-i',str(R/'mix.wav'),'-filter_complex_threads','1','-filter_complex','[0:v][1:v]overlay=0:0:shortest=1,split[main][small];[small]scale=540:960:flags=lanczos[mobile]','-progress',str(R/'encode.log')]
 sp.run(cmd+encode('main','read',16,4060,'veryfast',3)+encode('mobile','phone',21,815,'veryfast',2),check=True)
if __name__=='__main__':publish()
