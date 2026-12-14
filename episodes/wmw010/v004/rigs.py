"""Measured 2D joints for this story. Keyframe times are absolute mix seconds."""
from pathlib import Path
import json,math
import numpy as np,cv2 as cv
from PIL import Image,ImageOps
P=Path(__file__).resolve().parent;W,H=1080,1920

SPECS={
 'A': [('jay_landing','jay',(213,397),[(170,346),(170,329),(181,317),(198,310),(217,315),(228,329),(232,348),(242,357),(252,371),(262,386),(270,399),(277,410),(276,418),(263,416),(253,408),(239,395),(231,397),(229,404),(221,408),(218,413),(208,416),(207,410),(202,414),(197,415),(194,411),(192,414),(185,414),(184,410),(189,404),(196,400),(186,393),(179,382),(176,367),(169,364)],[(11.56,-100,-100,-8),(12.02,-22,-40,-4),(12.40,0,0,0),(12.52,0,2,1),(12.76,0,0,0)])],
 'A1':[('probing_paw','tuantuan',(269,517),[(269,514),(280,513),(286,517),(288,522),(284,527),(276,528),(269,525)],[(4.7,0,0,0),(5.2,3,-1,-5),(5.65,0,0,0),(6.2,3,-1,-5),(6.6,0,0,0),(7.1,0,0,0)])],
 'B':[
  ('tuantuan_head','tuantuan',(111,556),[(82,507),(104,501),(124,506),(139,520),(142,542),(132,558),(110,562),(95,551),(85,532)],[(23.32,0,0,0),(24.2,0,0,3),(25.1,1,0,-2),(26.1,0,0,2),(27.6,0,0,0)]),
  ('pipi_head','pipi',(196,564),[(153,501),(174,487),(196,486),(213,491),(226,505),(232,519),(242,541),(240,561),(226,573),(206,575),(185,572),(169,578),(153,569),(150,552),(157,531),(151,515)],[(23.32,0,0,0),(24.5,0,0,-2),(25.6,1,0,2),(27.8,0,0,0)])],
 'C':[
  ('pipi_pointing_arm','pipi',(76,523),[(78,512),(91,501),(104,493),(111,494),(113,499),(109,504),(98,512),(91,523),(80,529)],[(28.44,0,0,-3),(29.1,0,0,0),(33.25,0,0,0),(33.7,0,0,-4),(34.7,0,0,0),(35.6,0,0,0)]),
  ('jay_guard_wing','jay',(215,349),[(210,344),(228,347),(244,355),(257,364),(264,378),(255,380),(244,376),(231,373),(218,368)],[(28.44,0,0,0),(36.25,0,0,0),(36.7,0,0,-7),(37.55,0,0,-3),(38.1,0,0,0),(45.6,0,0,0)])],
 'E':[
  ('jay_bowed_head','jay',(202,517),[(165,492),(169,478),(185,468),(201,470),(217,480),(223,497),(216,512),(206,523),(193,527),(177,532),(171,524),(162,515)],[(59.2,0,0,0),(60.1,0,0,-3),(61.6,0,0,-2),(62.6,0,0,0),(75.56,0,0,0),(76.4,0,1,-5),(77.6,0,1,-4),(78.46,0,0,-2),(81.5,0,0,0)]),
  ('tuantuan_hurt_head','tuantuan',(129,500),[(88,451),(99,435),(111,432),(120,440),(134,438),(148,451),(155,471),(157,485),(146,497),(126,502),(108,499),(95,487)],[(59.2,0,0,0),(71.55,0,0,0),(72.3,0,0,2),(73.4,0,0,1),(74.6,0,0,0),(81.5,0,0,0)])],
 'F':[
  ('jay_far_wing','jay',(229,467),[(228,464),(216,456),(202,452),(187,444),(168,431),(162,432),(167,444),(174,451),(182,460),(195,469),(214,478),(229,482)],'far_wing'),
  ('jay_near_wing','jay',(244,467),[(241,463),(252,460),(267,452),(289,438),(297,438),(293,450),(279,462),(262,472),(245,478)],'near_wing')],
 'H1':[('hand_and_last_nut','tuantuan',(211,503),[(218,489),(229,482),(244,478),(259,484),(258,493),(247,500),(236,505),(222,505)],[(107.8,-1,0,-4),(108.4,0,0,-2),(109.20,0,0,0)])],
 'H2':[('final_nod','tuantuan',(128,516),[(90,462),(102,450),(119,455),(132,454),(150,465),(161,480),(164,499),(155,514),(137,521),(117,518),(99,508),(90,489)],[(109.32,0,0,0),(109.88,0,0,3),(110.30,0,0,1),(110.84,0,0,0)])]
}
def pose(name,keys,t):
 if isinstance(keys,str):
  d=t-82.12
  return 0,0,(1 if keys=='far_wing' else -1)*6*math.sin(d*math.pi*4.2)
 # The landing happens once, not each time the same illustration returns.
 if name=='jay_landing' and t>=12.76:return 0,0,0
 if t<=keys[0][0]:return keys[0][1:]
 for a,b in zip(keys,keys[1:]):
  if t<=b[0]:
   q=max(0,(t-a[0])/(b[0]-a[0]));q=q*q*(3-2*q)
   return tuple(a[j]+(b[j]-a[j])*q for j in range(1,4))
 return keys[-1][1:]

def prepare():
 dst=P/'images/rig';dst.mkdir(exist_ok=True)
 manifest=[]
 for scene,specs in SPECS.items():
  source=np.array(ImageOps.fit(Image.open(P/f'images/{scene}.png').convert('RGB'),(W,H),method=Image.Resampling.LANCZOS))
  mask=np.zeros((H,W),np.uint8)
  for name,actor,pivot,poly,keys in specs:
   a=np.zeros((H,W),np.uint8);cv.fillPoly(a,[np.rint(np.array(poly)*3).astype('int32')],255,lineType=cv.LINE_AA)
   a=cv.GaussianBlur(a,(0,0),.8)
   mask=np.maximum(mask,a)
   x,y,w,h=cv.boundingRect(a);rgba=np.dstack([source[y:y+h,x:x+w],a[y:y+h,x:x+w]])
   Image.fromarray(rgba).save(dst/(name+'.png'))
   manifest.append(dict(scene=scene,name=name,actor_id=actor,pivot=[v*3 for v in pivot],crop=[x,y,w,h],mask_path='images/rig/'+name+'.png',parent='body_fixed_to_scene',child='held_nut' if name=='hand_and_last_nut' else None,keyframes=keys,polygon_phone=poly))
  if scene=='A':
   # A separately generated same-view empty branch; no old feet remain behind.
   empty=np.array(ImageOps.fit(Image.open(P/'images/A0.png').convert('RGB'),(W,H),method=Image.Resampling.LANCZOS))
   area=np.zeros((H,W),np.uint8);cv.rectangle(area,(165*3,306*3),(283*3,429*3),255,-1)
   a=cv.GaussianBlur(area,(0,0),6)[:,:,None]/255
   hold=np.uint8(source*(1-a)+empty*a)
  else:
   hold=cv.inpaint(source,cv.dilate(mask,np.ones((3,3),np.uint8)),5,cv.INPAINT_TELEA)
  Image.fromarray(hold).save(dst/(scene+'_holdout.png'))
 (P/'rig.json').write_text(json.dumps(dict(canvas=[W,H],coordinates='1080x1920 fitted source; mix absolute seconds; exclusive end frames',parts=manifest,limits=['2D cutout joint animation; key poses handle turns and large stance changes.','No phoneme-level mouth animation or fully articulated walk cycle is claimed.']),ensure_ascii=False,indent=2)+'\n')
 print('RIGGED',len(manifest),'parts',flush=True)

class Rig:
 def __init__(self):self.data=json.loads((P/'rig.json').read_text())['parts'];self.cache={}
 def scene(self,id,original,t):
  entries=[x for x in self.data if x['scene']==id]
  if not entries:return original.copy()
  poses=[pose(e['name'],e['keyframes'],t) for e in entries]
  if all(max(map(abs,v))<.001 for v in poses):return original.copy()
  if id not in self.cache:
   hold=np.array(Image.open(P/'images/rig'/f'{id}_holdout.png').convert('RGB'))
   self.cache[id]=(hold,[np.array(Image.open(P/e['mask_path']).convert('RGBA')) for e in entries])
  hold,parts=self.cache[id];out=hold.copy()
  for e,pic,(dx,dy,deg) in zip(entries,parts,poses):
   x,y,w,h=e['crop'];px,py=e['pivot'];c=math.cos(math.radians(deg));s=math.sin(math.radians(deg))
   matrix=np.array([[c,-s,px+3*dx-c*(px-x)+s*(py-y)],[s,c,py+3*dy-s*(px-x)-c*(py-y)]])
   corners=matrix@np.array([[0,w,w,0],[0,0,h,h],[1,1,1,1]])
   a,b=np.maximum(0,np.floor(corners.min(axis=1)).astype(int)-2);r,d=np.minimum([W,H],np.ceil(corners.max(axis=1)).astype(int)+2)
   if r<=a or d<=b:continue
   matrix[:,2]-=[a,b]
   transformed=cv.warpAffine(pic,matrix,(r-a,d-b),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)
   al=transformed[:,:,3].astype('float32')/255
   view=out[b:d,a:r];view[:]=cv.blendLinear(view,np.ascontiguousarray(transformed[:,:,:3]),1-al,al)
  return out
if __name__=='__main__':prepare()
