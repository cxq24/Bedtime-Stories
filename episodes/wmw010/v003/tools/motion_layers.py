from pathlib import Path
import json, cv2, numpy as np
from PIL import Image, ImageFilter

P=Path(__file__).resolve().parents[1]
W,H=1080,1920
# Rectangles are measured in the 1080x1920 fitted scene coordinate system.
# Actor masks are cut from the original art; the old position is repaired with
# local inpainting and the same identity art is transformed as one parent layer.
ACTORS={
 'A':[('jay',(425,820,790,1300)),('tuantuan',(0,1120,505,1830))],
 'B':[('jay',(0,700,450,1270)),('pipi',(0,1270,550,1880)),('tuantuan',(380,1250,1080,1880))],
 'C':[('pipi',(0,1150,350,1750)),('tuantuan',(290,1120,700,1770)),('jay',(600,1100,1080,1750))],
 'D':[('jay',(0,1280,390,1880)),('tuantuan',(220,740,700,1590)),('pipi',(600,740,1080,1590))],
 'E':[('pipi',(0,1060,430,1770)),('tuantuan',(380,1080,800,1770)),('jay',(710,1060,1080,1770))],
 'F':[('tuantuan',(0,1050,480,1840)),('jay',(545,1090,1030,1780))]
}

def prepare():
  out=P/'images'/'motion'; out.mkdir(parents=True,exist_ok=True)
  report={'method':'OpenCV GrabCut masks with feathered alpha, localized inpainted holdout, affine parent transforms', 'canvas':[W,H], 'scenes':{}}
  for scene, actors in ACTORS.items():
    im=np.asarray(Image.open(P/f'images/scene_{scene}.png').convert('RGB').resize((W,H),Image.Resampling.LANCZOS))
    scene_dir=out/scene;scene_dir.mkdir(exist_ok=True); report['scenes'][scene]=[]
    occupied=np.zeros((H,W),np.uint8)
    for actor,box in actors:
      x1,y1,x2,y2=box; x1=max(0,x1);y1=max(0,y1);x2=min(W,x2);y2=min(H,y2)
      roi=im[y1:y2,x1:x2].copy(); mask=np.zeros(roi.shape[:2],np.uint8)
      bg=np.zeros((1,65),np.float64);fg=np.zeros((1,65),np.float64)
      # Seed a conservative interior; let color and edge neighborhoods refine it.
      inset=max(5,min(18, min(roi.shape[:2])//24))
      rect=(inset,inset,max(1,roi.shape[1]-2*inset),max(1,roi.shape[0]-2*inset))
      cv2.grabCut(cv2.cvtColor(roi,cv2.COLOR_RGB2BGR),mask,rect,bg,fg,5,cv2.GC_INIT_WITH_RECT)
      alpha=np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD),255,0).astype(np.uint8)
      # Keep the actor attached to the base along the feet by feathering the matte.
      alpha=cv2.morphologyEx(alpha,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
      alpha=cv2.GaussianBlur(alpha,(0,0),1.1)
      full=np.zeros((H,W),np.uint8);full[y1:y2,x1:x2]=alpha
      # Remove only this actor from the holdout. Overlapping actor pixels remain untouched.
      repair=((full>75)&(occupied==0)).astype(np.uint8)*255
      occupied=np.maximum(occupied,((full>75).astype(np.uint8)*255))
      rgba=np.dstack([im[y1:y2,x1:x2],alpha])
      Image.fromarray(rgba,'RGBA').save(scene_dir/f'{actor}.png')
      report['scenes'][scene].append({'actor_id':actor,'rect_source_px':[x1,y1,x2,y2], 'pivot_source_px':[(x1+x2)//2,y2-18], 'mask_coverage':round(float((alpha>120).mean()),4), 'mask_path':f'images/motion/{scene}/{actor}.png'})
    # Inpaint cleared actor regions. Small displacement avoids exposing large repairs.
    hold=cv2.inpaint(cv2.cvtColor(im,cv2.COLOR_RGB2BGR),occupied,13,cv2.INPAINT_TELEA)
    hold=cv2.cvtColor(hold,cv2.COLOR_BGR2RGB)
    Image.fromarray(hold).save(scene_dir/'holdout.png')
    # Contact sheet exposes cutout and repaired background for human review.
    preview=Image.fromarray(hold).resize((360,640),Image.Resampling.LANCZOS).convert('RGBA')
    for entry in report['scenes'][scene]:
      x1,y1,x2,y2=entry['rect_source_px']; layer=Image.open(scene_dir/f"{entry['actor_id']}.png").convert('RGBA')
      layer=layer.resize((max(1,round((x2-x1)/3)),max(1,round((y2-y1)/3))),Image.Resampling.LANCZOS)
      preview.alpha_composite(layer,(round(x1/3),round(y1/3)))
    preview.convert('RGB').save(scene_dir/'layer_preview.jpg',quality=93)
  (out/'layer_manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
  sheet=Image.new('RGB',(3*360,2*660),'#f4eddf')
  for i,s in enumerate('ABCDEF'):
    layer=Image.open(out/s/'layer_preview.jpg'); x=(i%3)*360;y=(i//3)*660
    sheet.paste(layer,(x,y));
  sheet.save(P/'checks'/'motion_layer_contact.jpg',quality=93)
  print('WROTE',out/'layer_manifest.json')

if __name__=='__main__': prepare()
