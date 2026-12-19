"""FR005 full episode. Use the original mixed reading, no synthesis or retiming."""
from pathlib import Path
from functools import lru_cache
import sys,math,bisect,re,json,subprocess as sp,wave
import numpy as np,cv2 as cv
from scipy.signal import butter,sosfilt
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parents[1];R=D.parents[1]
sys.path.insert(0,str(D/'FR004/legacy/page-tests'))
import sample as b,book
from paint import font
cv.setNumThreads(1)
ep=5;name='FR005';P=R/'episodes/fr005/v001'
def read(p):return json.loads(p.read_text())
series=read(R/'docs/story-development/forest-residents/结构化JSON/series_v001.json')['episodes'][4]
assert series['id']==name and [x['text'] for x in series['utterances']]==[x['text'] for x in read(P/'script.snapshot.json')['utterances']]
title=series['title']
timeline=read(P/'audio/timeline.json')
voice=P/'audio/dialogue.mp3'
duration=math.ceil(timeline['duration_s']*25);lead=51;nframes=duration+lead
files=[P/'images'/s['image'] for s in read(P/'storyboard.json')['shots']]
marks=[round(s['start_s']*25) for s in read(P/'storyboard.json')['shots']]
# Pipi is on page six. Keep the "开了" bubble on that page until it curls.
marks[6]=round(timeline['units'][20]['end_s']*25)+10
turns=[(t-14,t+12) for t in marks[1:]]
b.SHEETS=list(range(len(files)))
raw=read(P/'subtitles.ruby.json')['cues']
parts={1:'你的触角，/是刚才碰弯的吗？',3:'一直这样。',4:'我可以帮你/掰回来。',5:'别掰。/它不是树枝。',
8:'我们要不要/站到一边去？|这样看着/比较齐。',9:'我想站这里。/能看见花。',11:'我不是/想挤你。',12:'可我刚才/站得好好的。',
14:'要不要各找一个/舒服的位置？|花开在哪儿，/都看得到。',16:'我刚才总看着/你的触角。',17:'我知道。/你还想掰它。',
18:'现在不想了。|那……你愿意/坐我旁边吗？|这次不挤。',21:'开了。',24:'你又在/看什么？',
25:'你的翅膀/挡住一点。|我能往前/挪半步吗？',26:'能。/我也挪一下。',29:'下次换你/挑花。',30:'好。我去看看/那边的花苞。'}
cues=[];speech=cues
for n,lines in parts.items():
    u=timeline['units'][n-1];uid=u['unit_id']
    tok=sum([c['tokens'] for c in raw if c['unit_id']==uid],[])
    assert ''.join(t['hanzi'] for t in tok)==lines.replace('/','').replace('|','')==u['text']
    # Contextual readings for the on-screen text; keep the recorded audio intact.
    for j,t in enumerate(tok):
        if (n,t['hanzi']) in [(12,'得'),(14,'得')]:t['pinyin']='de'
        if n==29 and t['hanzi']=='挑':t['pinyin']='tiāo'
        if n in (5,11) and t['hanzi']=='不':t['pinyin']='bú'
        if n==14 and t['hanzi']=='服':t['pinyin']='fu'
        if n==25 and t['hanzi']=='膀':t['pinyin']='bǎng'
    index=0;starts={};k=0
    for w in u['boundaries']:
        starts[k]=round(25*(u['start_s']+w['offset']/1e7-u['trim_start_s']));k+=len(w['text'])
    for part in lines.split('|'):
        if index:
            start=starts[sum(bool(t['pinyin']) for t in tok[:index])]
            cues[-1]['end']=start
        else:start=round(u['start_s']*25)
        rows=[]
        for row in part.split('/'):
            rows.append(tok[index:index+len(row)]);index+=len(row)
        cues.append(dict(start=start,end=round(25*u['end_s']),text=part.replace('/',''),speaker_id=u['speaker_id'],unit_id=uid,lines=rows,tokens=sum(rows,[]),page=bisect.bisect_right(marks,start)-1))
def cue_at(f,p):
    for c in speech:
        if c['page']!=p:continue
        if c['start']<=f<c['end']:return c
        if p<len(turns):
            a,end=turns[p]
            if c['start']<=a<c['end']<=f<end:return c
    return None

@lru_cache(None)
def source(i):return cv.imread(str(files[i]))
@lru_cache(None)
def case():
    pic=b.foil().copy()
    rng=np.random.default_rng(29)
    pic[1093:1198,254:706]=np.clip([39,52,128]+rng.normal(0,3,(105,452,1)),0,255).astype('uint8')
    im=Image.fromarray(pic[:,:,::-1]);d=ImageDraw.Draw(im)
    d.text((480,1138),title,font=font(55,True),anchor='mm',fill='#ffe29b')
    pic=np.asarray(im)[:,:,::-1].copy()
    panel=cv.resize(source(0)[342:1189],(640,576),interpolation=3)
    mask=np.zeros((576,640),np.uint8);cv.ellipse(mask,(320,288),(290,274),0,0,360,255,-1,cv.LINE_AA)
    cv.copyTo(panel,mask,pic[469:1045,161:801])
    return pic
oldDesk=book.desk;oldTree=book.tree
@lru_cache(None)
def night():
    return np.clip(oldDesk()*[1.11,.48,.29]+[29,8,5],0,255).astype('uint8')
@lru_cache(None)
def trees(i):
    pic,mask=oldTree(i)
    return np.clip(pic*[1.31,.82,.57]+[32,4,0],0,255).astype('uint8'),mask
@lru_cache(None)
def paper(name):return cv.resize(b.page(0),(941,1672),interpolation=3)
def opening(f,clean):
    sec=(f+51)/25
    book.desk=night;book.tree=trees;book.art=paper;book.paper=b.reverse
    def foil():
        pic=case().copy()
        # Draw the two embossed antennae in book coordinates, following the night moth.
        for j,points in enumerate([[(668,701),(689,663),(712,613),(726,590)],[(632,692),(631,620),(548,602),(524,663)]]):
            t=np.linspace(0,b.smooth(.01+.12*j,.44+.13*j,sec),65)[:,None]
            a,c,d,e=np.array(points)
            path=(1-t)**3*a+3*t*(1-t)**2*c+3*t*t*(1-t)*d+t**3*e
            pts=np.rint(path).astype('int32')
            cv.polylines(pic,[pts],False,(27,67,109),9,cv.LINE_AA)
            cv.polylines(pic,[pts],False,(132,212,255),5,cv.LINE_AA)
            book.star(pic,*pts[-1],10+5*math.sin(7*sec),book.gold)
        return pic
    book.cover=foil
    clock=np.interp(sec,[0,.72,1.43,2.21,2.84],[0,.66,2.62,3.66,4.4])
    return book.openbook(clock)
from math import pi
def audio():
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
    for at,f,db in [(.06,392,-36),(.64,493.883,-37),(1.47,587.33,-38)]:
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
