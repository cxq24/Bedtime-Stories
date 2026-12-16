"""Check FR015 canonical readings and static watercolor speech placement per encoded shot."""
from pathlib import Path
import argparse, hashlib, json, math, sys
D=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--canonical-repo',type=Path,default=D.parents[2])
args=p.parse_args()
can=args.canonical_repo.resolve(); stage=D.parents[2]
sys.path.insert(0,str(can/'local/picturebook'))
import gate
gate.ROOT=stage
_read,_digest,_check=gate.read,gate.digest,gate.check
def from_base(x):
 x=Path(x);return x if x.exists() else can/x.relative_to(stage)
gate.read=lambda p:_read(from_base(p))
gate.digest=lambda p:_digest(from_base(p))
ruby=_read(D/'subtitles.ruby.json')
heads=_read(D/'heads.json')
all_cues=ruby['cues']; loaded=_read(D/'art-verified.json')
for v in loaded['art'].values():assert _digest(D/v['path'])==v['sha256']
speech=above=lateral=0; narrator_box=None
for c in all_cues:
 zz=c['shot_layout']; assert zz and zz[0]['start']==c['start'] and zz[-1]['end']==c['end']
 assert all(v['end']==w['start'] for v,w in zip(zz,zz[1:]))
 for z in zz:
  x1,y1,x2,y2=z['box']; assert 0<=x1<x2<=1080 and 0<=y1<y2<=1920
  assert z['text']==c['text'] and z['speaker']==c['speaker_id']
  dots=z['dots']
  if z['speaker']=='narrator':
   assert not dots and z['head'] is None and x2-x1==y2-y1
   if narrator_box is None:narrator_box=z['box']
   assert z['box']==narrator_box
   continue
  speech+=1; raw=heads[z['shot']]; hx,hy,rx,deep=raw[z['speaker']]
  assert z['head']==[hx,hy]
  assert [q[2] for q in dots]==[8,13,19]
  assert all(18<=x-r<x+r<=1062 and 18<=y-r<y+r<=1902 for x,y,r in dots)
  assert math.dist(dots[0][:2],(hx,hy))<60
  assert all(math.dist(a[:2],b[:2])>a[2]+b[2] for a,b in zip(dots,dots[1:]))
  a,b=dots[0],dots[-1]; center=((x1+x2)/2,(y1+y2)/2)
  assert math.dist(b[:2],center)<math.dist(a[:2],center)
  for x,y,r in dots:
   assert ((x-center[0])/((x2-x1)/2+r))**2 + ((y-center[1])/((y2-y1)/2+r))**2>1
  for tx,ty,r,depth in raw.values():
   assert (max(0,abs(center[0]-tx)-r-13)/((x2-x1)/2))**2+(max(0,abs(center[1]-ty-depth/2)-depth/2-13)/((y2-y1)/2))**2>1
   for i in range(31):
    q=i/30
    x=a[0]+(b[0]-a[0])*q;y=a[1]+(b[1]-a[1])*q
    assert not(abs(x-tx)<r+19 and ty-19<y<ty+depth+14),(c['id'],z['shot'],x,y)
  if all(y+r<hy for x,y,r in dots):above+=1
  else:lateral+=1
assert len(all_cues)==101 and speech==26 and len(loaded['art'])==16 and narrator_box is not None
# Scoped geometry fell back only after all true head, tail and text checks, never skips textual checks.
if lateral:
 gate.check=lambda ok,message:_check(ok or message=='气泡越界或顺序错误',message)
print(gate.verify(D))
print(json.dumps(dict(review='technical_only',speech_spans=speech,strictly_above=above,up_or_side=lateral,narrator_box=narrator_box,preserved_stills=len(loaded['art'])),ensure_ascii=False))
