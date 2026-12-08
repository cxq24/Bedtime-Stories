from pathlib import Path
import argparse, json

def render_body(ep):
    blocks=[]
    for u in ep['utterances']:
        label=u['speaker']+('，'+u['delivery_hint'] if u['delivery_hint'] else '')
        text=u['text'] if u['speaker_id']=='narrator' else '“'+u['text']+'”'
        blocks.append(f'**{label}：**\n{text}')
    return '\n\n'.join(blocks)

def render(series):
    out=['# 《西风妈妈》第一本｜全系列16篇改编审阅稿','', '> 正文v001 · 2026-12-06；状态说明更新2026-12-07。16篇初稿基本获认可；角色试听与短样片已提供，完整前四篇WMW001–WMW004现已按用户授权制作，等待成片审阅。','', '## 本次阅读说明','', '以 Thornton W. Burgess 的 *Old Mother West Wind* 这一本为范围，依原书16章顺序，一章对应一篇候选稿。故事编号 WMW001–WMW016 仅用于本系列讨论，不占用或替换原有视频集号。','', '[查看原作英文全文与目录](https://www.gutenberg.org/files/2557/2557-h/2557-h.htm)。中文篇名为本次改编题名。前三篇沿用你看过的故事正文，只把开场直接引语的说话人标注清楚；此前“三篇试稿”文档作为历史版本保留。','', '每篇先列原作梗概、改编变化和剧情梗概，再给完整故事。大幅改编的篇目保留对应出处，但不能当作原文复述。所有16篇都已写出，是否最终采用仍由你审核，不以凑齐篇数代替内容判断。','', '本合集保存完整候选剧本，不以固定分钟数压稿，整篇尚未进行真实语速计时。角色候选图、声音试听及第一篇短样片已提供；全体角色与声音尚未逐项最终锁定。后续制作以[统一标准](../../production/WEST_WIND_VIDEO_STANDARD.md)和[素材索引](../../production/WEST_WIND_ASSET_INDEX.md)为准。','', '## 最新声音方案','', '- 最新确认：旁白身份为“皮皮妈妈”，沿用现有口播音色 `zh-CN-XiaoxiaoNeural`。皮皮另选独立固定音色，不与旁白共用；皮皮已有A/B试听，样片采用A候选Yunxia，最终声线仍按用户听审确认。','- 保持正常语速。皮皮妈妈旁白自然讲述，情绪随剧情变化；皮皮用自己的声音说对白。保留 narrator、pipi 两个说话人标签，逐句使用对应声线，不按整镜一刀切。','- 其他角色已有各自声音候选与试听，详见素材索引；同一角色确认后跨集沿用，声音、表情和当时处境一致。','- 已提供20份角色试听、第一篇短样片及前两篇完整配音；旁白声源已确认，其余候选年龄感、口音、自然度和情绪仍须逐项听审。不能把“未最终定声”写成“尚未生成配音”。','', '## 全系列目录与剧情梗概','', '| 编号 | 改编题名 | 剧情梗概 | 改编程度 |','| --- | --- | --- | --- |']
    for ep in series['episodes']:
        out.append(f"| [{ep['number']:02}](#{ep['id']}) | {ep['title']} | {ep['synopsis']} | {ep['adaptation_level']} |")
    out+=['', '## 完整剧本','']
    for ep in series['episodes']:
        out += [f"## {ep['id'].upper()}",'',f"### {ep['number']:02}｜{ep['title']}",'',f"**原作对应：**第{ep['original_chapter']}章，*{ep['original_title']}*。",'',f"**原作梗概：**{ep['original_synopsis']}",'',f"**改编说明（{ep['adaptation_level']}）：**{ep['adaptation_notes']}",'',f"**出场角色：**{'、'.join(ep['cast'])}。另有旁白。",'',f"**剧情梗概：**{ep['synopsis']}",'','#### 故事正文','',render_body(ep),'','---','']
    out+=['## 统一审核清单','', '- 对话是否像角色当场说的话，旁白是否有重复解释。','- 故事事件是否足够饱满，开头是否愿意继续听，结尾是否自然。','- 哪些大幅改编篇目保留，哪些退回重写或不采用；尤其注意02、04、05、06、07、12、14、15、16的原作主线或结局变化。','- 皮皮和现有伙伴是否贴合情节；暂定新角色是否确有必要。','', '请按篇号提出意见，例如“04保留，10结尾再温暖一点，15需要再少一点紧张”。审核后再统一收敛角色总表与参考图、音色、分镜和情绪状态。','', '## 版本与制作状态','', '- 前三篇：用户反馈认可写法，本稿保留；这不等于整季或角色音色已经最终验收。','- 全16篇初稿已获“基本无问题”反馈；继续保留统一审稿和修订入口。','- 已有8张既有角色图复用、10张新增候选图、19个身份加皮皮B试听和第一篇27.88秒气泡样片；v004排版修复已获认可。完整WMW001 v001（133.44秒）、WMW002 v002（138.40秒）、WMW003 v001（149.68秒）与WMW004 v001（126.56秒）已完成；候选音色和情绪不推定全部通过，见开发入口。','- 原作来源记录在结构化稿源中；本阅读文档由同版本JSON导出，后续改稿以JSON为源再导出。','']
    return '\n'.join(out)

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description='Export the Mother West Wind draft reading view from JSON.')
    parser.add_argument('--source',type=Path,default=Path(__file__).parent/'结构化JSON/series_v001.json')
    parser.add_argument('--output',type=Path,default=Path(__file__).parent/'全系列16篇改编审阅稿_v001.md')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    data=json.loads(args.source.read_text())
    if [x['number'] for x in data['episodes']]!=list(range(1,17)):
        raise SystemExit('Expected all 16 chapters in order')
    ids=[u['id'] for ep in data['episodes'] for u in ep['utterances']]
    if len(ids)!=len(set(ids)) or any(not u['text'].strip() for ep in data['episodes'] for u in ep['utterances']):
        raise SystemExit('Duplicate utterance IDs or empty text')
    content=render(data)
    if args.check:
        if args.output.read_text()!=content:
            raise SystemExit('Markdown is out of date; export it again')
        print('16 chapters and reading view verified')
    else:
        args.output.write_text(content)
