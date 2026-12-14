from pathlib import Path
import json, math
import functools
import numpy as np
from PIL import Image, ImageDraw
import cv2
import render_episode as base

P=Path(__file__).resolve().parents[1]
LAYER_DIR=P/'images'/'motion'

# Each track is an actor-parent transform (translation relative to the art pose,
# rotation about its recorded foot pivot). Times are absolute mix seconds.
TRACKS={
 'A': {
  'tuantuan': [(0,0,0),(2.33,0,0),(4.30,20,-2),(6.15,36,-6),(7.30,0,0)],
  'jay': [(0,0,-18),(10.51,0,-18),(12.20,0,0),(12.89,0,0)]},
 'B': {
  'pipi': [(20.84,0,0),(22.39,-12,0),(24.56,10,0),(25.79,16,-1),(29.35,0,0)],
  'tuantuan': [(20.84,0,0),(22.39,-14,0),(24.56,16,0),(27.11,0,0)],
  'jay': [(20.84,0,0),(29.36,0,0),(30.81,0,-2)]},
 'C': {
  'jay': [(41.57,0,0),(43.56,20,1),(46.02,0,0),(49.86,0,0)],
  'pipi': [(41.57,0,0),(46.10,0,0),(47.70,10,0),(49.86,0,0)],
  'tuantuan': [(41.57,0,0),(47.70,0,0),(49.86,0,0)]},
 'D': {
  'jay': [(56.76,0,0),(67.21,6,5),(69.45,16,7),(72.49,0,0)],
  'tuantuan': [(56.76,0,0),(59.33,0,0),(67.06,0,0),(69.53,0,0)],
  'pipi': [(56.76,0,0),(69.53,0,0)]},
 'E': {
  'jay': [(69.53,0,-8),(70.60,0,0),(72.64,0,0),(75.63,0,-5),(78.43,0,0)],
  'tuantuan': [(69.53,0,0),(78.43,0,0),(82.40,0,0),(85.49,0,0)],
  'pipi': [(69.53,0,0),(85.49,0,0)]},
 'F': {
  'tuantuan': [(86.34,0,0),(95.09,0,0),(96.46,0,0),(98.25,0,0,0),(98.58,0,-8,0),(98.86,0,-4,0),(99.15,0,0,0),(99.88,0,0,0)],
  'jay': [(86.34,0,0),(95.01,0,0)]}
}

def smooth(u): return u*u*(3-2*u)
def pose(scene,actor,t):
  keys=[(k[0],k[1],0,k[2]) if len(k)==3 else k for k in TRACKS.get(scene,{}).get(actor,[])]
  if not keys:return (0,0,0)
  if t<=keys[0][0]:return keys[0][1:]
  for a,b in zip(keys,keys[1:]):
    if a[0]<=t<=b[0]:
      u=smooth((t-a[0])/max(.001,b[0]-a[0]));return tuple(a[j]+(b[j]-a[j])*u for j in range(1,4))
  return keys[-1][1:]

@functools.lru_cache(maxsize=6)
def stage_assets(scene):
  im=Image.open(LAYER_DIR/scene/'holdout.png').convert('RGBA')
  if scene=='A':
    # Repair the three visible nuts from the older art so this opening matches
    # the spoken discovery that the hollow has been emptied.
    import cv2
    bgr=cv2.cvtColor(np.asarray(im.convert('RGB')),cv2.COLOR_RGB2BGR)
    mask=np.zeros((base.H,base.W),np.uint8);cv2.ellipse(mask,(885,1535),(112,78),-5,0,360,255,-1)
    clean=cv2.inpaint(bgr,mask,17,cv2.INPAINT_TELEA);im=Image.fromarray(cv2.cvtColor(clean,cv2.COLOR_BGR2RGB)).convert('RGBA')
  actors=json.loads((LAYER_DIR/'layer_manifest.json').read_text())['scenes'][scene]
  actors=[(a['actor_id'],a['rect_source_px'],a['pivot_source_px'],Image.open(P/a['mask_path']).convert('RGBA')) for a in actors]
  return im,actors

def stage(scene,t):
  im,actors=stage_assets(scene)
  for actor,rect,pivot,sprite0 in actors:
    x1,y1,x2,y2=rect;pivot_x,pivot_y=pivot
    dx,dy,angle=pose(scene,actor,t);sprite=sprite0
    # Rotate around the foot/base pivot, then move the actor parent as one layer.
    local=(pivot_x-x1,pivot_y-y1)
    sprite=sprite.rotate(-angle,resample=Image.Resampling.BICUBIC,center=local,expand=False)
    im.alpha_composite(sprite,(round(x1+dx),round(y1+dy)))
  return im.convert('RGB')

def frame_at(t,clean=False):
  i=base.scene_index(t);s=base.SHOTS[i];scene=s['id'];idx=base.cue_at(t);frame=stage(scene,t).convert('RGBA')
  if idx is not None and not clean: frame=Image.alpha_composite(frame,base.bubble(idx,scene))
  if i and s['start_s']-.16<=t<s['start_s']:
    prev=base.SHOTS[i-1]['id'];u=(t-(s['start_s']-.16))/.16
    frame=Image.blend(stage(prev,t).convert('RGBA'),frame,smooth(u))
  if t>base.T['duration_s']-.8: frame=Image.blend(frame,Image.new('RGBA',(base.W,base.H),'#f8efdf'),min(1,(t-base.T['duration_s']+.8)/.8))
  return frame.convert('RGB')

def inpaint_initial_hazelnuts():
  # The opening line says the storage hollow is empty; the older illustration
  # visibly showed three nuts there. Clean only those nuts from the hollow.
  bgr=cv2.cvtColor(np.asarray(base.BASE['A']),cv2.COLOR_RGB2BGR)
  mask=np.zeros((base.H,base.W),np.uint8)
  cv2.ellipse(mask,(885,1535),(112,78),-5,0,360,255,-1)
  cleaned=cv2.inpaint(bgr,mask,17,cv2.INPAINT_TELEA)
  base.BASE['A']=Image.fromarray(cv2.cvtColor(cleaned,cv2.COLOR_BGR2RGB))

def write_action_record():
  continuity=json.loads((P/'continuity.json').read_text())
  entries=[]
  for shot in base.SHOTS:
    scene=shot['id'];manifest=json.loads((LAYER_DIR/'layer_manifest.json').read_text())['scenes'][scene]
    for a in manifest:
      actor=a['actor_id'];keys=TRACKS.get(scene,{}).get(actor,[])
      if not keys: continue
      entries.append({'shot_id':scene,'unit_ids':[u['unit']['id'] for u in base.T['units'] if shot['start_s']<=u['start_s']<shot['end_s']],
       'speaker_id':'narrator','actor_id':actor,'target':{'A':'tree_hollow_and_search_area','B':'tree_roots_and_nest','C':'dry_leaf_and_nest_edge','D':'friends_in_conversation','E':'basket','F':'new_hazelnuts_and_friend'}[scene],
       'fps':base.FPS,'mix_origin_s':0,'local_frames_exclusive_end':[round(shot['start_s']*base.FPS),round(shot['end_s']*base.FPS)],
       'source':f'episodes/wmw010/v002/images/scene_{scene}.png','source_size_px':[base.W,base.H],
       'pivots_source_px':{'foot_anchor':a['pivot_source_px']},'parents':{'actor': 'scene_camera','feet':'actor'},
       'keyframes_absolute_s_dx_dy_deg':keys,'occlusion':'Preserve original illustration overlap order; character art remains a single identity-locked parent layer.',
       'exit':'Return to the scene illustration pose; next scene uses its separately approved source illustration.',
       'implementation':'episodes/wmw010/v003/tools/render_motion.py','mask':a['mask_path']})
  record={'status':'motion_cut_v003','fps':25,'mix_origin_s':0,'duration_s':base.T['duration_s'],'source_mix':'episodes/wmw010/v003/audio/dialogue.mp3','coordinate_space':'1080x1920 after fit; absolute times are mix seconds; frames use floor(seconds*25), exclusive end.',
    'prop_state':{'basket':'same small basket throughout','hazelnuts':'three removed from opening hollow to match empty dialogue; original baskets and nest retained; later story stills show the return/gift states','leaves':'use source art in scene C; no newly fabricated leaf art'},'tracks':entries,
    'known_limits':['Whole-body actor parent transforms are used; no separately articulated limbs or mouth phoneme animation is claimed.','Contact events represented by source artwork and timed body lean; inspect the leaf fall, hand pickup and nut transfer manually in final review.']}
  (P/'motion_actions.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
  inpaint_initial_hazelnuts();write_action_record();base.frame_at=frame_at;base.prepare()
  import argparse
  ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--clean',action='store_true');args=ap.parse_args();base.render(args.output,args.clean)
