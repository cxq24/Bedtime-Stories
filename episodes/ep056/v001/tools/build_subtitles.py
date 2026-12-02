"""Apply episode-specific contextual readings to the standard subtitle builder."""
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OUT.parents[2] / 'local'))
from build_long_subtitles import FIX, main

FIX.update({
    '故事': ['gù', 'shi'],
    '事情': ['shì', 'qing'],
    '昨天夜里': ['zuó', 'tiān', 'yè', 'li'],
    '学堂后面': ['xué', 'táng', 'hòu', 'mian'],
    '豆角': ['dòu', 'jiǎo'],
    '小鼹鼠点点': ['xiǎo', 'yǎn', 'shǔ', 'diǎn', 'diǎn'],
    '哇，': ['wā', '，'],
    '耐心地': ['nài', 'xīn', 'de'],
    '一点一点地': ['yì', 'diǎn', 'yì', 'diǎn', 'de'],
    '比较干的泥巴': ['bǐ', 'jiào', 'gān', 'de', 'ní', 'ba'],
    '亮堂': ['liàng', 'tang'],
    '那儿': ['nàr', 'r'],
    '要不要': ['yào', 'bu', 'yào'],
    '刷得像': ['shuā', 'de', 'xiàng'],
    '稳稳当当地': ['wěn', 'wěn', 'dàng', 'dàng', 'de'],
    '开心地': ['kāi', 'xīn', 'de'],
    '平平地': ['píng', 'píng', 'de'],
    '变得轻盈': ['biàn', 'de', 'qīng', 'yíng'],
    '小肩膀': ['xiǎo', 'jiān', 'bǎng'],
    '松快': ['sōng', 'kuai'],
    '稳稳地': ['wěn', 'wěn', 'de'],
    '闭上眼睛': ['bì', 'shàng', 'yǎn', 'jing'],
    '每一件东西': ['měi', 'yí', 'jiàn', 'dōng', 'xi'],
    '擦得毫无': ['cā', 'de', 'háo', 'wú'],
    '做得足够': ['zuò', 'de', 'zú', 'gòu'],
})

def refine_caption_boundaries():
    path = OUT / 'character-alignment.json'
    units = json.loads(path.read_text())
    for unit in units.values():
        atoms = unit['word_atoms']
        text = unit['text']
        for current, following in zip(atoms, atoms[1:]):
            boundary = current['end_char']
            if text[boundary - 1:boundary] in {'《', '“', '（'}:
                current['end_char'] = boundary - 1
                following['start_char'] = boundary - 1
        merged = []
        for atom in atoms:
            atom['text'] = text[atom['start_char']:atom['end_char']]
            if merged and merged[-1]['text'] == '一' and atom['text'][:1] in set('场双盆块段道丁件百点枚下'):
                previous = merged[-1]
                previous.update(end_char=atom['end_char'], last_hanzi_char=atom['last_hanzi_char'],
                                end_s=atom['end_s'], hanzi=1 + atom['hanzi'],
                                text='一' + atom['text'])
            else:
                merged.append(atom)
        assert ''.join(atom['text'] for atom in merged) == text
        unit['word_atoms'] = merged
    path.write_text(json.dumps(units, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    assert all(len(word) == len(readings) for word, readings in FIX.items())
    refine_caption_boundaries()
    main()
