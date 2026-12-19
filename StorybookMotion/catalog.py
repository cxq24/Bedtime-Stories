"""Index tracked deliveries without moving or copying any video files."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT/'.agents/skills/bedtime-story-studio/scripts'))
from library import catalog, cell, read

DEST = ROOT/'剪辑素材库'
INDEX = ROOT/'workbench/video_catalog.json'


def version(movie):
    folder = movie.parent.name
    if movie.parts[0] == 'Outputs':
        return folder.rsplit('-', 1)[-1]
    if folder.startswith('header-v'):
        return '固定页眉 ' + folder.split('-')[-1]
    return '初版翻页' if movie.parent.parent.name == 'ForestPages' else folder


def pages(files, entries, series, raw):
    home = ['# 皮皮和小伙伴们 · 剪辑素材库', '',
            '选系列后可直接下载正片。点集名查看封面、配套文件和历史版本。私有仓库请先登录有权限的 GitHub 账号。', '',
            '[查看故事库](../故事库/README.md) · [剪辑工作台](../StorybookMotion/README.md)', '',
            '| 系列 | 已有正片 | 逐篇剧本 |', '|---|---:|---|']
    remaining = set(entries)
    for book, _, _, items in series:
        name = book['name']
        key = quote(name)
        present = [(uid, theme, e) for uid,theme,e in items if uid in entries]
        if not present:
            continue
        home.append(f'| [{name}]({key}/README.md) | {len(present)} | [阅读](../故事库/{key}/README.md) |')
        table = [f'# {name} · 剪辑素材库','',
                 f'[切换系列](../README.md) · [本系列故事](../../故事库/{key}/README.md)','',
                 '按集号排列。点标题看单集详情，点正片直接取视频。版本以实际登记为准，验收与发布另见记录。','',
                 '| 集数 | 标题 | 当前版本 | 视频 | 封面 | 文案 |','|---|---|---|---|---|']
        for i,(uid,theme,e) in enumerate(present):
            remaining.remove(uid)
            paths = entries[uid]
            if not isinstance(paths,list) or not paths or len(paths)!=len(set(paths)):
                raise ValueError(f'{uid} 版本清单为空或重复')
            for path in paths:
                pattern = rf'(?:Outputs/[^/]+/{uid}-v\d+/{uid}(?:[_-]v\d+)?|StorybookMotion/[^/]+/{uid}/(?:[^/]+/)?video)\.mp4'
                if path not in files or not re.fullmatch(pattern,path,re.I):
                    raise ValueError(f'{uid} 缺少已跟踪的正片或篇号不符 {path}')
            movie=Path(paths[0])
            folder=movie.parent
            story=f'故事库/{name}/{uid}.md'
            if story not in files:
                raise ValueError(f'缺少对应故事 {story}')

            def pick(*options):
                return next((folder/x for x in options if (folder/x).as_posix() in files),None)

            def link(label, target, download=False):
                if not target:
                    return '—'
                url=(raw if download else '../../') + quote(str(target))
                return f'[{label}]({url})'

            cover=pick('封面_发布版v002.png','cover.png','cover.jpg','封面.jpg')
            copy=pick('发布文案.md','平台文案.md')
            if folder.name=='header-v1' and uid in ('FR001','FR002','FR003','FR004'):
                cover=cover or folder.parent/'cover.png'
                copy=copy or folder.parent/'发布文案.md'
            record=pick('RECORD.md','README.md')
            if not record or any(str(p) not in files for p in (cover,copy) if p):
                raise ValueError(f'{uid} 缺少交付说明或沿用文件')
            phone=pick('phone.mp4','watch.mp4')
            clean=pick('clean.mp4',movie.stem+'-clean.mp4',movie.stem+'_clean.mp4')
            video=link('正片',movie,True)
            phone_link=(' · '+link('手机',phone,True)) if phone else ''
            title=cell(e['title'])
            ver=version(movie)
            table.append(f'| {e["number"]:02d} | [{title}]({uid}.md) | {ver} | {video}{phone_link} | {link("封面",cover)} | {link("文案",copy)} |')
            nav=['[全部系列](../README.md)',f'[{name}](README.md)']
            for offset,label in [(-1,'上一集'),(1,'下一集')]:
                if 0<=i+offset<len(present):
                    nav.append(f'[{label}]({present[i+offset][0]}.md)')
            page=[f'# {uid} · {e["title"]}','',' · '.join(nav),'',f'**{ver}**　{theme}','',
                  ' · '.join([link('下载正片',movie,True),link('视频文件页',movie),link('阅读故事',story),link('交付记录',record)]),'']
            if cover:
                page.extend([f'[<img src="../../{quote(str(cover))}" width="184" alt="本集封面">](../../{quote(str(cover))})',''])
            resources=[('手机预览',phone),('无字版',clean),('封面',cover),('发布文案',copy),
                       ('字幕',pick('subtitles.srt','完整字幕.srt','episode.srt')),
                       ('完整配音',pick('完整配音.mp3')),('时间线',pick('timeline.json')),
                       ('检查记录',pick('checks.json','technical.json','SHA256SUMS.txt','SHA256.json'))]
            page.append(' · '.join(link(k,v,v.suffix=='.mp4') for k,v in resources if v))
            if len(paths)>1:
                page.extend(['','## 历史正片','', ' · '.join(link(version(Path(p)),p) for p in paths[1:])])
            yield Path(name)/(uid+'.md'),'\n'.join(page).rstrip()+'\n'
        yield Path(name)/'README.md','\n'.join(table)+'\n'
    if remaining:
        raise ValueError('有成片未对应到故事 '+str(remaining))
    home+=['','表中横线表示该版没有单列对应文件。预览片段和配音试样不计作正片。']
    yield Path('README.md'),'\n'.join(home)+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('build','check'))
    args=parser.parse_args()
    files=set(subprocess.check_output(['git','ls-files','--cached','-z'],cwd=ROOT).decode().split('\0'))
    files.difference_update(subprocess.check_output(['git','ls-files','--deleted','-z'],cwd=ROOT).decode().split('\0'))
    cfg=read(ROOT/'workbench/profiles.json')
    raw=cfg['repository'].rstrip('/')+'/raw/refs/heads/'+cfg['branch']+'/'
    index=read(INDEX)
    expected=dict(pages(files,index,catalog(ROOT),raw))
    extra={p.relative_to(DEST) for p in DEST.rglob('*.md')}-set(expected)
    if extra:
        raise ValueError(f'发现未登记的索引页，未自动删除 {extra}')
    stale=[]
    for rel,body in expected.items():
        file=DEST/rel
        if any(p.is_symlink() for p in (DEST,file.parent,file)):
            raise ValueError(f'符号链接不允许写入 {rel}')
        if not file.is_file() or file.read_text(encoding='utf8')!=body:
            if args.action=='check':
                stale.append(str(rel))
            else:
                file.parent.mkdir(parents=True,exist_ok=True)
                file.write_text(body,encoding='utf8')
    if stale:
        raise ValueError(f'请更新阅读页 {stale}')
    print(f'{len(index)} 集，{sum(map(len,index.values()))} 版正片，{len(expected)} 个导航文件。仅核目录和版本，播放及验收另查。')


if __name__=='__main__':
    try:
        main()
    except (ValueError,KeyError,OSError) as ex:
        sys.exit(str(ex))
