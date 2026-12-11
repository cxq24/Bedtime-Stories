"""Generate all human-readable role views from the central manifest."""
from pathlib import Path
import json,html,os
from urllib.parse import quote
LIB=Path(__file__).resolve().parents[1];ROOT=LIB.parents[1]
def rel(file,base=LIB):return quote(os.path.relpath(ROOT/file['path'],base),safe='/')
def esc(t):return html.escape(str(t),quote=True)
def voice_text(r):
 v=r.get('voice') or {}
 return f"{v['id']}；语速 {v['rate']}，音高 {v['pitch']}，音量 {v['volume']}" if v.get('id') else '本稿无独立对白，不合成角色朗读'
def status(r):return '声音已确认，原设置保留' if r.get('voice',{}).get('user_approved') else '无对白群体' if r.get('voice',{}).get('id') is None else '本轮默认方案，待看图听审'
def main():
 d=json.loads((LIB/'manifest.json').read_text());roles=d['characters'];cards=[]
 md=['# 统一角色库｜形象、服装与声音','', '2026-12-11 · v001','',
 '本页把既有角色与《森林居民》新增角色放在一起：角色身份图、可变服装、固定声线、试听和断句参数都从同一份总清单读取。','',
 '**先看总表，再按角色看图试听。** 下载离线包[第1部分](统一角色库_v001_1of2.zip)和[第2部分](统一角色库_v001_2of2.zip)，两个都解压到同一个位置后，打开 `角色总览与试听.html`，即可在同一页面查看图片、播放音色与断句试听；也可[单独下载页面](角色总览与试听.html)，但须与本目录中的“角色”文件夹一起保留。','',
 f"当前共 **{len(roles)}项角色身份**：21项既有身份、22项新增身份（含两组无对白幼鸟）。19套已确认声音原样保留；本轮为19名新增说话角色、无对白小兔妹妹的预留声线，以及圆圆和芽芽补齐了22套音色与断句试听。",'',
 '## 使用约定','',
 '- **本体固定，服装可变。** 脸型、毛色/羽色、耳朵、尾巴、斑纹和身体比例是身份；衣服按故事、季节与活动选择，同一篇和连续场景保持一致。出图同时加载身份图与该套服装参考。',
 '- 新角色以自然身体为身份基准。鸟、虫、鱼不强行套人类衣服。兔妈妈、土拨鼠伯伯另有日常与冬日换装参考；更多服装先登记设计，生成真实图后再标为有图可用。',
 '- 皮皮妈妈是画外旁白；FR011的兔妈妈是另一位剧情角色。圆圆、猫头鹰爸爸、猫头鹰妈妈也各自独立。',
 '- 既有已确认声音不重选。新声线是助手设定的当前默认方案，已生成真实试听；生成与解码成功不等于用户已听审确认。部分不同角色共享底层声源，已分开保存语速/音高，并检查同篇声源区分；最终可辨识度仍以听审为准。',
 '- 语速以自然口语为基准，按短语和回应留白，不统一拉慢整条录音。Edge-TTS没有专用情绪指令接口，文字表演意图不能充当情绪已实现的证据。','',
 '## 全体角色总表','',
 '| 角色 | 身份图与服装 | 声音试听 | 声线设置 | 当前状态 |','| --- | --- | --- | --- | --- |']
 for r in roles:
  ref=r['identity'].get('reference');profile=quote('角色/'+r['id']+'/角色说明.md',safe='/');name=r['name'];audio_links=[]
  for a in r['auditions']:audio_links.append(f"[{a['kind']}]({rel(a['file'])})")
  pic=f"[身份图]({rel(ref)}) · [完整档案]({profile})" if ref else f"画外讲述 · [档案]({profile})"
  md.append(f"| {name} | {pic} | {' · '.join(audio_links) or '无独立对白'} | {voice_text(r)} | {status(r)} |")
  # Per-role Markdown is generated, never a second editable configuration.
  folder=LIB/'角色'/r['id'];folder.mkdir(parents=True,exist_ok=True)
  rm=[f"# {name}",'',f"角色ID：`{r['id']}` · {status(r)}",'', '[返回全体角色总表](../../README.md)','', '## 固定身份','',r['identity']['anchors'],'']
  if ref:rm += [f"![{name}身份图]({rel(ref,folder)})",'']
  rm += ['## 服装与配饰','',r['wardrobe']['policy'],'']
  for v in r['wardrobe']['variants']:
   rm += [f"### {v['id']}",'',v['description'],'', '状态：'+('有实际参考图' if v.get('references') else '设计说明，尚无实际换装图'),'']
   if v.get('panel'):rm += ['图中位置：'+v['panel'],'']
   for f in v.get('references',[]):rm += [f"[查看参考图]({rel(f,folder)})",'']
  rm += ['## 声音与断句','',voice_text(r),'',r.get('voice',{}).get('trait',''),'','表演方向：'+r['prosody'].get('direction','沿用已确认角色声线；逐句按剧本安排情绪、重音和停顿。'),'','停顿起点：意群内0.18—0.32秒；句间0.30—0.50秒；换人回应0.45—0.70秒；犹豫0.35—0.65秒。实际按语义与合成音频调整。','']
  for a in r['auditions']:
   rm += [f"### {a['kind']}",'',f"[播放或下载MP3]({rel(a['file'],folder)}) · {a['duration_s']:.2f}秒",'']
   for u in a.get('timeline',[]):rm += [f"- {u['text']}（{u['start_s']:.2f}—{u['end_s']:.2f}秒；句后留白{u['pause_after_s']:.2f}秒）"]
   rm += ['']
  rm += ['## 出场记录','']
  for series,nums in r['series_usage'].items():rm += [f"- {'森林居民' if series=='forest_residents' else '西风妈妈'}："+'、'.join(f'{n:02d}' for n in nums)]
  rm += ['', '本说明由统一 `manifest.json` 导出；修改时只改总清单，不手工维护第二套设置。','']
  (folder/'角色说明.md').write_text('\n'.join(rm))
  (folder/'角色档案.json').write_text(json.dumps({'generated_from':'03_素材与参数/角色库/manifest.json','role':r},ensure_ascii=False,indent=2)+'\n')
  # Offline gallery.
  image_html=f'<a href="{rel(ref)}" target="_blank"><img loading="lazy" src="{rel(ref)}" alt="{esc(name)}四视角身份图"></a>' if ref else '<div class="offscreen">画外旁白<br>无需出镜身份图</div>'
  audio_html=''
  for a in r['auditions']:
   src=rel(a['file']);audio_html+=f'<div class="sound"><strong>{esc(a["kind"])}</strong><span>{a["duration_s"]:.1f}秒</span><audio controls preload="none" src="{src}"></audio></div>'
  if not audio_html:audio_html='<p class="muted">本稿无独立台词，保留群体形象。</p>'
  outfits=''.join(f'<li><b>{esc(v["id"])}</b> — {esc(v["description"])}'+(' <em>有图</em>' if v.get('references') else ' <em>设计待出图</em>')+''.join(f'<a class="asset" target="_blank" href="{rel(f)}">查看服装参考</a>' for f in v.get('references',[]) if not ref or f['path']!=ref['path'])+'</li>' for v in r['wardrobe']['variants'])
  timings=''.join('<p><b>'+esc(a['kind'])+'</b><br>'+''.join(esc(u['text'])+f' <small>→ 留白 {u["pause_after_s"]:.2f}秒</small><br>' for u in a.get('timeline',[]))+'</p>' for a in r['auditions'] if a.get('timeline'))
  searchable=esc(name+' '+r['id']+' '+voice_text(r)+' '+json.dumps(r['series_usage'],ensure_ascii=False))
  cards.append(f'<article class="card" data-search="{searchable}" data-forest="{str(bool(r["series_usage"].get("forest_residents"))).lower()}" data-new="{str("森林居民" in r["origin"]).lower()}" data-approved="{str(bool(r.get("voice",{}).get("user_approved"))).lower()}"><header><h2>{esc(name)}</h2><span class="tag">{esc(status(r))}</span></header>{image_html}<div class="inside">{audio_html}<details><summary>身份与服装</summary><p>{esc(r["identity"]["anchors"])}</p><ul>{outfits}</ul></details><details><summary>音色、断句与停顿</summary><p>{esc(voice_text(r))}</p><p>{esc(r["prosody"].get("direction","沿用已确认声音。"))}</p>{timings}</details><a class="asset" href="{profile}">完整角色档案</a></div></article>')
 md += ['', '## 森林居民逐篇角色对应','', '| 篇号 | 角色身份ID |','| --- | --- |']
 for n in range(1,21):md.append(f"| {n:02d} | "+'、'.join(r['name']+' `'+r['id']+'`' for r in roles if n in r['series_usage'].get('forest_residents',[]))+' |')
 md += ['', '## 历史占位配角','', '以下称谓曾在原100集登记，但尚未建立正式图声；也统一登记在总清单内。它们不自动替代本次森林居民的新角色。','', '| ID | 称谓 | 状态 |','| --- | --- | --- |']
 for r in d.get('historical_pending_roles',[]):md.append(f"| {r['id']} | {r['name']} | {r['status']} |")
 md += ['', '## 制作调用','', '唯一配置源：[manifest.json](manifest.json)。各角色说明、网页和角色档案JSON均从它导出。原图、原音及历史工程不删除；新制作统一查这里。','', '```bash','python3 local/role_library.py --characters pipi young_crow','python3 local/role_library.py --voice owl_father','python3 local/role_library.py --characters rabbit_mother --outfits rabbit_mother=day_v001','python3 local/role_library.py --validate','python3 03_素材与参数/角色库/tools/export_library.py','```','', '角色声线只保证使用固定参数，不把试听当作新故事的正式台词。实际视频还需按定稿重新生成原音、校音、拼音和音画对应。','']
 (LIB/'README.md').write_text('\n'.join(md))
 css='''*{box-sizing:border-box}body{margin:0;background:#f5f1e8;color:#343b35;font:16px/1.65 system-ui,"Noto Sans CJK SC",sans-serif}main{max-width:1320px;margin:auto;padding:34px 22px 70px}h1{margin:0;font-size:34px}p{margin:10px 0}a{color:#486d56}.intro{max-width:840px;color:#617063}.toolbar{position:sticky;top:0;background:#f5f1e8f5;padding:16px 0;z-index:2;display:flex;gap:8px;flex-wrap:wrap}input{min-width:250px;flex:1;padding:11px 14px;border:1px solid #c5cbbb;border-radius:8px;font:inherit}button{padding:10px 14px;border:1px solid #c5cbbb;border-radius:8px;background:#fffdf7;color:#405344;font:inherit;cursor:pointer}button.active{background:#486d56;color:white}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px}.card{background:#fffdf8;border:1px solid #deded1;border-radius:14px;overflow:hidden;min-width:0}.card header{padding:17px 18px 10px}h2{font-size:22px;margin:0 0 5px}.tag{font-size:12px;color:#63715b}.card img{width:100%;height:310px;object-fit:contain;background:#fbf4e5}.offscreen{height:310px;display:grid;place-content:center;text-align:center;background:#edf0e5;color:#6e7a67;font-size:24px}.inside{padding:15px 18px}.sound{margin-bottom:16px}.sound span{font-size:13px;color:#7d8175;margin-left:8px}audio{display:block;width:100%;height:36px;margin-top:7px}details{border-top:1px solid #e6e6db;padding:10px 0;font-size:14px}summary{cursor:pointer;font-weight:600}li{margin:8px 0}ul{padding-left:20px}.asset{display:block;font-size:13px;margin-top:5px}.muted,small{color:#727b6a}em{font-size:12px;color:#7c7253;font-style:normal}.footer{margin-top:28px;font-size:14px;color:#697360}.hidden{display:none}@media(max-width:650px){main{padding:24px 13px}h1{font-size:28px}.toolbar{gap:6px}button{font-size:13px;padding:8px}input{width:100%}.grid{grid-template-columns:1fr}.card img{height:340px}}'''
 js='''let mode="all";const q=document.querySelector("input");function filter(){const t=q.value.toLowerCase();document.querySelectorAll(".card").forEach(c=>c.classList.toggle("hidden",!(c.dataset.search.toLowerCase().includes(t)&&(mode==="all"||c.dataset[mode]==="true"))));document.querySelector("#count").textContent=document.querySelectorAll(".card:not(.hidden)").length}q.addEventListener("input",filter);document.querySelectorAll("button[data-mode]").forEach(b=>b.onclick=()=>{mode=b.dataset.mode;document.querySelectorAll("button").forEach(x=>x.classList.toggle("active",x===b));filter()});document.addEventListener("play",e=>{if(e.target.tagName==="AUDIO")document.querySelectorAll("audio").forEach(a=>{if(a!==e.target)a.pause()})},true);filter();'''
 page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>统一角色库｜形象与声音</title><style>'+css+'</style><main><h1>统一角色库</h1><p class="intro">把角色本体、可变服装和声音放在一处。点击图片看原图；同一张卡片中比较音色与断句。既有已确认声音保留，新方案待看图听审。</p><p class="muted">共43项身份 · 22张新增身份图 · 22套新增或补齐声音试听</p><div class="toolbar"><input aria-label="搜索角色" placeholder="找角色、篇号或声线"><button data-mode="all" class="active">全部</button><button data-mode="forest">森林居民</button><button data-mode="new">新增形象</button><button data-mode="approved">已确认声音</button></div><p class="muted">当前显示 <span id="count">43</span> 个角色</p><section class="grid">'+''.join(cards)+'</section><p class="footer">衣服可以换，身份特征保持。部分服装只有设计说明，只有标明“有图”的版本可直接加载。断句以真实音轨和语义调整；技术解码不代表完整人工听审。此页面与角色说明均由统一manifest导出。</p></main><script>'+js+'</script></html>'
 (LIB/'角色总览与试听.html').write_text(page)
 print('Exported',len(roles),'role cards, Markdown index and offline audio gallery')
if __name__=='__main__':main()
