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
def audio():
    from leaf_sound import mix
    mix(voice,nframes,lead,duration,turns,name,[(.06,392,-36),(.64,493.883,-37),(1.47,587.33,-38)])
