"""Rebuild transparent editorial layers from locked character cards and tracked source paintings."""
from PIL import Image, ImageOps, ImageDraw, ImageFilter
import cv2,numpy as np
from pathlib import Path
import json,sys
P=Path(__file__).resolve().parent
ROOT=P.parents[2]
OLD=P.parent/'v001/images'; LIB=ROOT/'03_素材与参数/角色库/角色'
A=P/'assets'; A.mkdir(exist_ok=True)
db={}
def normalized(file,width):
 im=Image.open(file).convert('RGB')
 return im.resize((width,round(im.height*width/im.width)),Image.Resampling.LANCZOS)
def extract(label,file,width,pts,exact=False):
 im=normalized(file,width)
 arr=np.array(im); width,height=im.size
 poly=np.array(pts,'int32')
 m=np.zeros((height,width),np.uint8);cv2.fillPoly(m,[poly],255)
 if not exact:
  mask=np.zeros(m.shape,np.uint8)
  mask[cv2.dilate(m,np.ones((11,11),np.uint8))>0]=2
  mask[m>0]=3
  mask[cv2.erode(m,np.ones((11,11),np.uint8))>0]=1
  try: cv2.grabCut(arr,mask,None,np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),3,cv2.GC_INIT_WITH_MASK); m=np.uint8(np.isin(mask,[1,3]))*255
  except cv2.error: pass
  n,lab,stats,_=cv2.connectedComponentsWithStats(m)
  if n>1:
   ok=[i for i in range(1,n) if stats[i,cv2.CC_STAT_AREA]>=25]; m=np.uint8(np.isin(lab,ok))*255
 alpha=Image.fromarray(m).filter(ImageFilter.GaussianBlur(.48))
 im.putalpha(alpha); box=alpha.getbbox()
 im.crop(box).save(A/(label+'.png'),optimize=True)
 db[label]={'source':str(file.relative_to(ROOT)),'normalized_size':[width,height],'crop':box,'trace':pts}
 return im.crop(box)
def role(label,key,pts): return extract(label,LIB/key/'身份图/v001.png',400,pts)
def prop(label,key,pts,exact=False):return extract(label,OLD/(key+'.png'),360,pts,exact)
role('pipi','pipi',[(22,122),(31,92),(41,77),(50,48),(66,27),(93,15),(120,16),(145,36),(154,58),(160,89),(175,115),(177,137),(169,145),(152,134),(143,118),(145,160),(132,181),(108,188),(78,188),(58,178),(50,159),(52,119),(38,140),(27,143)])
role('lili','lili',[(36,64),(40,46),(58,26),(84,15),(107,15),(133,25),(152,45),(160,79),(164,103),(163,129),(153,158),(140,174),(119,186),(78,187),(56,176),(42,153),(34,122),(32,90)])
role('huihui','huihui',[(40,62),(47,39),(54,22),(67,22),(81,15),(108,15),(132,22),(144,21),(153,36),(150,57),(160,82),(158,106),(149,119),(153,145),(147,165),(133,183),(114,190),(84,190),(61,182),(47,165),(45,141),(50,113),(38,102),(33,82)])
role('crow','young_crow',[(206,137),(216,129),(229,107),(242,88),(257,75),(261,59),(260,43),(269,24),(291,8),(310,10),(328,20),(342,41),(350,56),(342,65),(337,83),(345,108),(336,132),(325,151),(316,159),(317,175),(348,184),(340,194),(306,187),(287,190),(274,187),(275,180),(267,166),(251,164),(231,157),(218,168),(205,157)])
role('crow_front','young_crow',[(50,99),(63,79),(61,57),(67,30),(84,12),(112,9),(131,25),(142,51),(142,72),(138,81),(155,100),(161,127),(149,157),(138,166),(127,165),(127,179),(140,184),(132,192),(107,190),(99,180),(91,190),(77,192),(72,184),(82,180),(84,161),(69,157),(57,145),(47,119)])
prop('wing','S04',[(62,170),(64,149),(73,145),(71,133),(78,128),(87,133),(89,118),(97,120),(104,162),(105,122),(113,117),(119,132),(119,167),(133,184),(136,195),(127,210),(110,202),(99,190),(83,188),(69,180)])
prop('bucket_closed','S03',[(188,149),(197,145),(228,143),(261,143),(282,149),(290,157),(299,212),(310,258),(317,279),(314,288),(298,296),(255,299),(208,298),(169,289),(155,279),(160,260),(174,209),(181,176)])
prop('bucket_open','S07',[(136,469),(149,460),(191,455),(205,453),(216,459),(225,474),(226,501),(217,524),(206,534),(183,530),(153,526),(139,518),(131,506),(132,483)])
prop('basket','S01',[(266,318),(268,305),(278,288),(297,277),(312,271),(324,272),(333,280),(336,297),(350,307),(354,325),(345,345),(328,355),(299,354),(273,346),(267,336)])
prop('sieve','S07',[(242,313),(249,302),(262,296),(282,294),(300,295),(321,301),(334,309),(339,322),(332,332),(313,340),(287,343),(263,338),(247,333),(241,324)])
prop('dish','S10',[(101,365),(107,357),(121,354),(141,355),(149,359),(151,367),(147,375),(135,379),(117,378),(105,374)],True)
prop('leaf','S07',[(122,250),(134,243),(157,239),(171,242),(184,252),(179,268),(165,269),(152,261),(139,272),(124,273),(114,262)],True)
prop('rock','S07',[(145,408),(154,402),(168,402),(179,408),(190,422),(183,430),(147,431),(139,422)],True)
prop('stump','S04',[(24,298),(45,286),(77,281),(105,280),(131,285),(145,295),(149,312),(156,335),(171,343),(197,348),(214,368),(194,365),(166,360),(140,361),(116,351),(94,355),(64,354),(45,361),(26,358),(19,346),(27,324)],True)
prop('bough','S07',[(35,145),(64,127),(90,121),(117,124),(165,128),(185,127),(223,138),(259,138),(283,134),(295,128),(307,128),(295,140),(269,149),(239,154),(204,152),(171,149),(142,142),(120,139),(88,143),(61,150),(42,161)],True)
# Cut independent foreground limb textures directly from official reference; never mix in another identity.
for label,key,pts in [
 ('pipi_paw','pipi',[(66,118),(86,115),(99,129),(97,138),(87,142),(75,139),(65,132)]),
 ('pipi_ear','pipi',[(47,52),(55,56),(58,71),(54,87),(49,106),(39,124),(30,132),(24,130),(24,113),(32,89),(39,69)]),
 ('lili_paw','lili',[(63,112),(76,109),(91,121),(94,130),(88,139),(76,136),(67,127)]),
 ('huihui_paw','huihui',[(53,109),(64,107),(79,120),(83,127),(78,136),(66,137),(57,131),(51,121)]),
]:
 extract(label,LIB/key/'身份图/v001.png',400,pts,True)
(A/'sources.json').write_text(json.dumps(db,indent=2,ensure_ascii=False)+'\n')
# Emergency no-generated-plate reconstruction. Use intact regions of the original
# forest twice, never leave an animal or the bucket in the background layer.
im=normalized(OLD/'S04.png',540).resize((540,960),Image.Resampling.LANCZOS).convert('RGB')
arr=np.array(im); clean=arr.copy()
def patch(dst,src,outline,flip=False,soft=14):
 x,y,x1,y1=dst; a,b,c,d=src
 piece=Image.fromarray(arr[b:d,a:c]).resize((x1-x,y1-y),Image.Resampling.BICUBIC)
 if flip: piece=ImageOps.mirror(piece)
 alpha=Image.new('L',piece.size,0)
 draw=ImageDraw.Draw(alpha)
 draw.polygon([(px-x,py-y) for px,py in outline],fill=255)
 alpha=alpha.filter(ImageFilter.GaussianBlur(soft))
 # Keep only the deep core fully opaque; feather uneven silhouette edges in the painted foliage.
 alpha=alpha.point(lambda v: max(0,min(255,round((v-14)*255/205))))
 im.paste(piece,(x,y),alpha)
patch((60,145,415,467),(354,150,539,470),[(95,209),(139,173),(239,171),(325,183),(369,235),(361,314),(298,378),(249,430),(189,449),(126,403),(72,359),(74,290)],True,15)
patch((257,439,492,725),(256,667,513,923),[(285,552),(319,514),(347,482),(391,493),(430,517),(463,580),(467,632),(431,688),(381,707),(321,685),(284,642)],False,18)
arr2=np.array(im); residual=np.zeros(arr2.shape[:2],np.uint8)
cv2.ellipse(residual,(107,402),(28,17),17,0,360,255,-1)
cv2.ellipse(residual,(235,430),(19,15),12,0,360,255,-1)
im=Image.fromarray(cv2.inpaint(arr2,residual,6,cv2.INPAINT_TELEA))
im.save(A/'forest_fallback.jpg',quality=94,subsampling=0)
# Contact sheet of every exact derived layer for comparison.
names=list(db); out=Image.new('RGB',(5*190,((len(names)+4)//5)*187),'#bccc9f'); draw=ImageDraw.Draw(out)
for i,k in enumerate(names):
 t=Image.open(A/(k+'.png')).convert('RGBA');t.thumbnail((180,157))
 x,y=i%5*190,i//5*187
 draw.text((x+8,y+4),k,fill='#453529');out.paste(t,(x+(190-t.width)//2,y+22),t)
out.save(P/'checks/layers.jpg',quality=90)
