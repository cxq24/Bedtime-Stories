"""Package FR002 through FR005 after verification. The first release is read only."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageCms
import hashlib,shutil,zipfile,json,sys
D=Path(__file__).resolve().parents[1]
R=D.parents[1]
def extra():
    dest=D/'FR005/header-v1'
    im=Image.open(R/'episodes/fr005/v001/images/S01.png').convert('RGB').resize((1080,1920),Image.Resampling.LANCZOS)
    panel=Image.new('RGBA',im.size);d=ImageDraw.Draw(panel)
    d.rounded_rectangle((108,1206,972,1612),48,fill=(255,244,220,241))
    font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',112,index=2)
    for txt,y in [('那根弯弯',1340),('的触角',1475)]:
        a,b,x,z=d.textbbox((0,0),txt,font=font);d.text((540-(a+x)/2,y-(b+z)/2),txt,font=font,fill='#182232')
    im.paste(panel,mask=panel.getchannel('A'))
    im.save(dest/'cover.png',icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
    shutil.copyfile(R/'Outputs/2026-12-13/fr005-v001/发布文案.md',dest/'发布文案.md')
def package(out):
    out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out/'Forest-02-05.zip','w') as z:
        for i in range(2,6):
            name=f'FR00{i}'
            active=json.loads((R/'workbench/video_catalog.json').read_text())[name][0]
            p=(R/active).parent
            check=json.loads((p/'checks.json').read_text())
            for source,target in [('phone','-mobile'),('video','-HD')]:
                dest=out/(name+target+'.mp4')
                shutil.copyfile(p/(source+'.mp4'),dest)
                assert hashlib.sha256(dest.read_bytes()).hexdigest()==check['videos'][source]['sha256']
            for f in ['video.mp4','cover.png','发布文案.md']:
                file=p/f if f=='video.mp4' else p.parent/'publish-v1'/f
                z.write(file,name+'/'+f)
    with zipfile.ZipFile(out/'Forest-02-05.zip') as z:assert z.testzip()==None and len(z.namelist())==12
if __name__=='__main__':
    if sys.argv[1]=='cover':extra()
    else:package(Path(sys.argv[1]))
