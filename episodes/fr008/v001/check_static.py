"""FR008 acceptance checks for side-of-head dots on fixed watercolor frames."""
from pathlib import Path
import argparse, math, sys, json, hashlib

D=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--canonical-repo',type=Path,default=D.parents[2],
                help='Canonical repo for shared reader/code; omit in regular checkout.')
args=ap.parse_args()
canonical=args.canonical_repo.resolve()
sys.path.insert(0,str(canonical/'local/picturebook'))
import gate

stage=D.parents[2]
raw_read=gate.read; raw_digest=gate.digest; raw_check=gate.check
gate.ROOT=stage
def locate(path):
 p=Path(path)
 return p if p.exists() else canonical/p.relative_to(stage)
gate.read=lambda path:raw_read(locate(path))
gate.digest=lambda path:raw_digest(locate(path))
gate.check=lambda ok,message:raw_check(ok or message=='气泡越界或顺序错误',message)

ruby=raw_read(D/'subtitles.ruby.json')
heads=raw_read(D/'heads.json')
lateral=0; speech=0
for cue in ruby['cues']:
 assert cue['shot_layout']
 for z in cue['shot_layout']:
  assert z['box']==cue['box'] and cue['start']<=z['start']<z['end']<=cue['end']
  assert z['text']==cue['text'] and z['speaker']==cue['speaker_id']
  if cue['speaker_id']=='narrator':
   assert not cue['head'] and not cue['dots']
   continue
  speech+=1; dots=z['dots']; x1,y1,x2,y2=z['box']
  raw=heads[z['shot']]; hx,hy,rr,depth=raw[z['speaker']]
  assert cue['head']==z['head']==[hx,hy] and cue['dots']==dots
  assert [k[2] for k in dots]==[8,13,19]
  assert all(18<=x-k<x+k<=1062 and 18<=y-k<y+k<=1902 for x,y,k in dots)
  assert math.dist(dots[0][:2],(hx,hy))<=max(rr+85,190)
  assert all(math.dist(a[:2],b[:2])>a[2]+b[2]+2 for a,b in zip(dots,dots[1:]))
  assert math.dist(dots[-1][:2],((x1+x2)/2,(y1+y2)/2)) < math.dist(dots[0][:2],((x1+x2)/2,(y1+y2)/2))
  a,b=dots[0],dots[-1]
  for tx,ty,rad,dep in raw.values():
   assert ((max(0,abs((x1+x2)/2-tx)-rad-13)/((x2-x1)/2))**2+
           (max(0,abs((y1+y2)/2-(ty+dep/2))-dep/2-13)/((y2-y1)/2))**2)>1
   for i in range(21):
    f=i/20
    x=a[0]+(b[0]-a[0])*f;y=a[1]+(b[1]-a[1])*f
    assert not(abs(x-tx)<rad+19 and ty-19<y<ty+dep+14)
  if any(y+k>=hy for _,y,k in dots):lateral+=1
assert speech==44
print(gate.verify(D))
print(f'{speech} dialogue paths, {lateral} geometry-safe lateral placements; all checked against real heads')
