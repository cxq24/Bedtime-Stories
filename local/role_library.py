"""Single cross-series character identity, wardrobe and voice resolver."""
from pathlib import Path
import json,hashlib,argparse
ROOT=Path(__file__).resolve().parents[1]
REGISTRY=ROOT/'03_素材与参数/角色库/manifest.json'
def registry():return json.loads(REGISTRY.read_text(encoding='utf-8'))
def lookup(value):
 matches=[r for r in registry()['characters'] if value in [r['id'],r['name'],*r.get('aliases',[])]]
 if len(matches)!=1:raise ValueError(f'角色未登记或称呼有歧义：{value}')
 return matches[0]
def verified(file):
 p=(ROOT/file['path']).resolve()
 if not p.is_relative_to(ROOT) or not p.is_file():raise ValueError('缺少角色资产：'+file['path'])
 if hashlib.sha256(p.read_bytes()).hexdigest()!=file['sha256']:raise ValueError('角色资产摘要变化：'+file['path'])
 return str(p)
def resolve_images(ids,outfits=None):
 outfits=outfits or {};paths=[];roles=[]
 if len(ids)!=len(set(ids)):raise ValueError('入镜角色重复')
 if set(outfits)-set(ids):raise ValueError('服装只可指定给本镜角色')
 for cid in ids:
  r=lookup(cid);identity=r['identity']
  if not identity.get('reference'):raise ValueError(r['name']+'没有身份图，或是画外角色')
  ip=[verified(identity['reference'])];outfit=None;extra=[]
  if outfits.get(cid):
   outfit=next((v for v in r['wardrobe']['variants'] if v['id']==outfits[cid]),None)
   if not outfit:raise ValueError('未登记服装：'+cid+'='+outfits[cid])
   refs=outfit.get('references',[])
   if not refs and outfit['id']!='natural_v001':raise ValueError('此服装只有设计说明，尚无实际参考图：'+outfit['id'])
   extra=[verified(f) for f in refs]
  for p in ip+extra:
   if p not in paths:paths.append(p)
  roles.append({'id':r['id'],'name':r['name'],'identity_version':identity['version'],'identity_paths':ip,'identity_anchors':identity['anchors'],'outfit':outfit})
 if len(paths)>5:raise ValueError('参考图超过单次5张；请先准备明确覆盖入镜角色的组合参考，不可省略身份图')
 return {'registry':str(REGISTRY),'referenced_image_paths':paths,'characters':roles,'instructions':'实际加载每名角色的身份图；有换装时同时加载对应服装图。只画本镜角色，姿态与表情按剧情变化。','user_visual_acceptance':'按manifest逐角色记录，不把生成成功当作用户验收'}
def resolve_voice(value):
 r=lookup(value);v=r.get('voice') or {}
 if not v.get('id'):raise ValueError(r['name']+'当前无独立对白声线，不可用旁白冒充')
 return {'id':r['id'],'name':r['name'],'voice':v,'prosody':r['prosody'],'auditions':r['auditions']}
def validate():
 d=registry();files={}
 for r in d['characters']:
  refs=[]
  if r['identity'].get('reference'):refs.append(r['identity']['reference'])
  for v in r['wardrobe']['variants']:refs.extend(v.get('references',[]))
  for a in r['auditions']:refs.append(a['file'])
  for f in refs:files[f['path']]=f
 for f in files.values():verified(f)
 return {'characters':len(d['characters']),'asset_files_verified':len(files)}
def main():
 a=argparse.ArgumentParser();a.add_argument('--characters',nargs='+');a.add_argument('--outfits',nargs='*',default=[]);a.add_argument('--voice');a.add_argument('--validate',action='store_true');x=a.parse_args()
 result=validate() if x.validate else resolve_voice(x.voice) if x.voice else resolve_images(x.characters or [],dict(p.split('=',1) for p in x.outfits))
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
