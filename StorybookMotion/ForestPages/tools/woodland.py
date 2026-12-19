"""Forest residents 6–10. One process per cut. Reuse v001 performances and reading cards."""
import ast,bisect,hashlib,json,math,sys
from functools import lru_cache
from pathlib import Path
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageOps
D=Path(__file__).resolve().parents[1];R=D.parents[1]
sys.path.insert(0,str(D/'FR004/legacy/page-tests'))
import sample as b,book
from paint import font
from leaf_sound import mix
ep=int(sys.argv[1]);name=f'FR{ep:03}';P=R/'episodes'/name.lower()/'v001'
def read(p):return json.loads(p.read_text())
series=read(R/'docs/story-development/forest-residents/结构化JSON/series_v001.json')['episodes'][ep-1]
title=series['title']
assert name==series['id'] and series['utterances']==read(P/'script.snapshot.json')['utterances']
timeline=read(P/'audio/timeline.json');voice=P/'audio/dialogue.flac'
for key,p in [('mix_sha256',voice),('reading_sha256',P/'reading.json')]:
    assert hashlib.sha256(p.read_bytes()).hexdigest()==timeline[key]
duration=round(timeline['duration_s']*25);lead=51
assert timeline['tail_s']>3
raw=read(P/'subtitles.ruby.json')['cues']
vis=read(P/'visual-timing.json') if ep==7 else {}
if ep==7:beats=vis['beats']
elif ep in (8,10):beats=read(P/'beat-map.json')
else:
    # The remaining two archived shot lists are Python literals, not executable inputs.
    beats=ast.literal_eval(next(n.value for n in ast.parse((P/'render.py').read_text()).body
        if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='BEATS'))
# One flight across the two branches reads best as a single spread.
if ep==9:beats=[t for t in beats if t[0] not in ('06r','12a')]
files=[P/'art'/vis.get('assets',{}).get(key,key+'.jpg') for key,_,_ in beats]
b.SHEETS=list(range(len(files)))
def raw_crop(key):
    return [.04,.205,.835,.999] if key=='03b' else [0,0,1,1]
@lru_cache(None)
def source(p):
    key=beats[p][0];im=Image.open(files[p]).convert('RGB')
    if key=='03b':
        im=im.crop(tuple(round(q*r) for q,r in zip(raw_crop(key),im.size*2)))
    im=ImageOps.fit(im,(1080,1920),Image.Resampling.LANCZOS,centering=(vis.get('centers',{}).get(key,.5),.5))
    return cv.cvtColor(np.asarray(im),cv.COLOR_RGB2BGR)

def break_clauses(parts):
    extra=['她还说自己今天','没有再去收拾','鸟妈妈低头看看','抬头看见那颗橡果','栗栗正在小路旁','皮皮和伙伴们','他和圆圆原本只想']
    for s in extra:
        parts=[p for a in parts for p in ([a[:len(s)],a[len(s):]] if a.startswith(s) and len(a)>14 else [a])]
    return parts

# Preserve ruby per character. Choose card boundaries at recorded word starts only.
def han(txt):return ''.join(t for t in txt if '一'<=t<='鿿')
stamp={}
for u,script in zip(timeline['units'],series['utterances'],strict=True):
    assert script['text']==u['source_text']
    group=[r for r in raw if r['unit_id']==u['unit_id']]
    assert ''.join(r['text'] for r in group)==u['display']
    offsets={};k=0
    for w in u['boundaries']:
        offsets[k]=round(25*(u['start_s']-u['trim_start_s']+w['offset']/1e7))
        k+=len(han(w['text']))
    assert k==len(han(u['display']))
    k=0
    for c in group:
        stamp[c['id']]=offsets[max(v for v in offsets if v<=k)]
        k+=len(han(c['text']))
# Rejoin stranded particles, and reflow long lines per page.
pairs={6:{'是那两根。'},7:{'再垫一层，','可能是我衔这团草的'},8:{'漏了，','这个今天不用','我以为，'},9:{'刚才风','不是。','我知道要落在哪里了。'},10:{'找到了。','你刚才把小篮子','松鸦！','我知道。'}}[ep]
reflow={'你们在造第二层楼吗？':4,'可能是我衔这团草的时候，':5,'它怎么进去了？':3,
        '我早上从下面走，':3,'这个今天不用去接鸟巢了。':6,'你刚才把小篮子翻过来，':4,
        '刚才风还没那么大。':3,'怎么又浅了一点？':3,'刚才查看了附近，':2,'我想等你吃完再下来。':5}
cues=[];speech=cues
for c in raw:
    if c['speaker_id']=='narrator':continue
    c=dict(c)
    c['start']=stamp[c['id']]
    if cues and cues[-1]['unit_id']==c['unit_id']:
        cues[-1]['end']=c['start']
        if cues[-1]['text'] in pairs or (cues[-1]['text']=='不过，' and ep==9):
            a=cues.pop()
            c.update(start=a['start'],id=a['id'],text=a['text']+c['text'],lines=a['lines']+c['lines'])
    tok=sum(c['lines'],[])
    if ep==8 and c['speaker_id']=='dove_mother' and len(c['text'])>5:
        cuts={'你们找我吗？':3,'你们是想接什么吗？':4,'那是从枝条缝里':3,'我们的巢本来':3,
              '就是这个样子。':4,'我每天都检查，':3,'现在稳着呢。':2,'刚出来不久。':3,'你们等我一下，':4,
              '它们又想吃东西了。':4,'看见的蛋壳。':3}
        reflow.update(cuts)
    if c['text'] in reflow:
        k=reflow[c['text']];c['lines']=[tok[:k],tok[k:]]
    if c['text']=='不过，我知道要落在哪里了。':c['lines']=[tok[:6],tok[6:]]
    assert len(c['lines'])<=2 and c['end']>c['start'],c['text']
    cues.append(c)
# Advance the turn in a pause for dialogue entrances. Keep the old bubble attached until occluded.
marks=[stamp[cue] if cue else 0 for _,cue,_ in beats]
if ep==9:
    marks[-2]=stamp['fr009_u025_1']
    marks[3]-=11
if ep==7:marks[8]-=9
if ep==10:marks[9]-=9
for c in cues:c['page']=bisect.bisect_right(marks,c['start'])-1
turns=[]
for p,mark in enumerate(marks[1:]):
    last=max([c['end'] for c in cues if c['page']==p]+[0])
    first=min([c['start'] for c in cues if c['page']==p+1]+[duration])
    s=max(mark-24,min(mark-13,first-26),last-8)
    s=min(s,mark-5)
    turns.append((s,s+26))
assert all(z[0]>a[1]+5 for a,z in zip(turns,turns[1:]))
def cue_at(f,p):
    for c in cues:
        if p!=c['page']:continue
        if c['start']<=f<c['end']:return c
        if p<len(turns) and c['start']<=turns[p][0]<c['end']<=f<turns[p][1]:return c
    return None

crops={6:{p:.68 for p in range(1,13)},7:{4:.75,11:.7,13:.62},
       8:{1:.25,4:.36,5:0,6:.44,7:.46,8:.64,9:.63,10:.72},
       9:{4:.24,7:.18},10:{1:.68,2:.66,3:.68,4:.13,5:.11,6:.59,7:.68,8:.25,9:.19,10:.19,11:.2}}[ep]
positions={}
for c in cues:
    p=c['page']+1;role=c['speaker_id']
    x,y=(round(n*136/1080) for n in c['head'])
    cx=max(34,min(102,x));cy=y-53;w=830
    if ep==6:cy=y-59
    if ep==7 and role=='pipi':cx,cy,w=(96,169,479) if p!=13 else (34,165,420)
    if ep==8:
        if role=='dove_mother':
            cx,cy,w=41,58 if p==4 else 61,399
            if p==5:cx,cy,w=32,41,337
        if p==10:cx,cy,x,y,w=39,81,19,156,514
        if role=='tuantuan' and p==1:cx,cy,w=47,72,514
        if p in (4,6) and role!='dove_mother':cy=119
    if ep==9 and role=='pipi' and p!=4:cx,cy,w=45,174,510
    if ep==10 and role=='jay' and p==5:cx,cy,w=35,47,421
    if ep==10 and p in (4,5) and role=='tuantuan':cx,cy,w=40,86,472
    positions[p,role]=(cx,cy,x,y,w)

hook={6:'洞口两圈金纹回应树外的啾声',7:'一根弯草轻落在巢沿',8:'细光从树枝缝隙里透出',9:'风拂枝头，金线随风折返',10:'榛子顺着弧线落下弹起'}[ep]
@lru_cache(None)
def case():
    pic=b.foil().copy()
    rng=np.random.default_rng(150+ep)
    pic[1090:1195,250:710]=np.clip([39,52,128]+rng.normal(0,4,(105,460,1)),0,255).astype('uint8')
    pil=Image.fromarray(pic[:,:,::-1]);draw=ImageDraw.Draw(pil)
    draw.text((480,1138),title,font=font(min(55,437//len(title)),True),anchor='mm',fill='#ffe29b')
    pic=np.asarray(pil)[:,:,::-1].copy()
    y={6:734,7:553,8:466,9:491,10:770}[ep]
    panel=cv.resize(source(0)[y:y+972],(640,576),interpolation=3)
    mask=np.zeros((576,640),np.uint8);cv.ellipse(mask,(320,288),(290,274),0,0,360,255,-1,cv.LINE_AA)
    cv.copyTo(panel,mask,pic[469:1045,161:801])
    return pic
@lru_cache(None)
def paper(k):return cv.resize(b.page(0),(941,1672),interpolation=3)
def gild(im,path):
    pts=np.rint(path).astype('int32')
    for color,w in [((27,56,107),9),((135,215,255),5)]:
        cv.polylines(im,[pts],False,color,w,cv.LINE_AA)
    return pts[-1]
def motif(sec):
    im=case().copy()
    if ep==6:
        for i in range(2):
            u=b.smooth(-.15+i*.28,.55+i*.28,sec)
            if 0<u<1:
                lay=im.copy()
                for k in range(3):
                    r=24+102*u+21*k
                    cv.ellipse(lay,(333,642),(int(r),int(r)),15,-44,39,(29,75,128),10,cv.LINE_AA)
                    cv.ellipse(lay,(333,642),(int(r),int(r)),15,-44,39,book.gold,6,cv.LINE_AA)
                cv.addWeighted(im,1-math.sin(math.pi*u),lay,math.sin(math.pi*u),0,im)
    elif ep==7:
        u=b.smooth(-.14,.79,sec)
        t=np.linspace(0,1,50)
        x=575+90*math.sin(u*5)+t*140
        y=559+u*248+35*t*t+55*(1-u)*t
        gild(im,np.c_[x,y])
        for j in (12,21,30,39):
            for s in (1,-1):
                cv.ellipse(im,(int(x[j]+12),int(y[j]-s*9)),(18,6),-s*35,0,360,book.gold,-1,cv.LINE_AA)
    elif ep==8:
        for k,(x,y) in enumerate([(483,678),(549,633),(600,686),(521,724)]):
            u=b.smooth(-.27+.12*k,.57+.12*k,sec)
            if 0<u<1:
                book.star(im,x,y,5+25*math.sin(math.pi*u),(203,247,255))
    elif ep==9:
        t=np.linspace(0,b.smooth(-.23,.65,sec),100)
        for j in [0,1]:
            x=290+282*t+39*np.sin(t*math.pi*2.5)
            y=610+44*j+35*np.sin(t*math.pi*2)+31*t
            tip=gild(im,np.c_[x,y])
            if not j:book.star(im,*tip,14,book.gold)
    else:
        u=min(1,(sec+.06)/.84)
        x=round(407-66*u);y=round(549+320*u*u if u<.74 else 724-50*math.sin((u-.74)/.26*math.pi))
        cv.ellipse(im,(x,y),(29,34),-38+70*u,0,360,(28,70,149),-1,cv.LINE_AA)
        cv.ellipse(im,(x,y),(29,34),-38+70*u,0,360,book.gold,4,cv.LINE_AA)
        cv.ellipse(im,(x,y-16),(18,7),0,0,360,(92,168,222),-1,cv.LINE_AA)
        book.star(im,x-12,y-8,9,(186,234,255))
    return im
def opening(f,clean):
    sec=(f+lead)/25
    book.cover=lambda:motif(sec)
    book.art=paper;book.paper=b.reverse
    onset={6:.66,7:.78,8:.57,9:.55,10:.83}[ep]
    clock=np.interp(sec,[0,onset,1.49,2.20,2.84],[0,.66,2.62,3.66,4.4])
    return book.openbook(clock)
def audio():
    notes={6:[659,784,523],7:[440,392,523],8:[523,659,587],9:[392,523,440],10:[784,587,392]}[ep]
    mix(voice,duration+lead,lead,duration,turns,name,[(a,f,-37) for a,f in zip((.05,.63,1.38),notes)])
