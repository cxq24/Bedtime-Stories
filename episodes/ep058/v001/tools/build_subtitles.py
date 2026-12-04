"""Episode 058 contextual pronunciation corrections for the ruby subtitle builder."""
import sys
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(OUT.parents[2]/'local'))
from build_long_subtitles import FIX, main
FIX.update({
    '叶子印的小卡片':['yè','zi','yìn','de','xiǎo','kǎ','piàn'],
    '恰到好处':['qià','dào','hǎo','chù'],
    '独一无二':['dú','yī','wú','èr'],
    '三角枫叶':['sān','jiǎo','fēng','yè'],
    '叶脉':['yè','mài'],
    '背面':['bèi','miàn'],
    '调色盘':['tiáo','sè','pán'],
    '蘸上一点水':['zhàn','shàng','yì','diǎn','shuǐ'],
    '轻轻涂在':['qīng','qīng','tú','zài'],
    '卡纸左下方':['kǎ','zhǐ','zuǒ','xià','fāng'],
    '揭起来':['jiē','qǐ','lái'],
    '第一道':['dì','yī','dào'],
    '叶脉印子':['yè','mài','yìn','zi'],
    '笼罩':['lǒng','zhào'],
    '添了一点点':['tiān','le','yì','diǎn','diǎn'],
    '挨在一起':['āi','zài','yì','qǐ'],
    '层次感':['céng','cì','gǎn'],
    '从上到下':['cóng','shàng','dào','xià'],
    '从左到右':['cóng','zuǒ','dào','yòu'],
    '密密麻麻':['mì','mì','má','má'],
    '空白':['kōng','bái'],
    '低头':['dī','tóu'],
    '右上方':['yòu','shàng','fāng'],
    '床头灯':['chuáng','tóu','dēng'],
    '宁静':['níng','jìng'],
    '阳光草地':['yáng','guāng','cǎo','dì'],
    '格外':['gé','wài'],
    '淹没':['yān','mò'],
    '乱糟糟':['luàn','zāo','zāo'],
    '举着':['jǔ','zhe'],
    '空白边缘':['kōng','bái','biān','yuán'],
    '树洞教室':['shù','dòng','jiào','shì'],
    '刚刚好':['gāng','gang','hǎo'],
    '恰到好处地':['qià','dào','hǎo','chù','de'],
    '挤挤挨挨':['jǐ','ji','āi','āi'],
    '高高兴兴':['gāo','gāo','xìng','xìng'],
    '洗净':['xǐ','jìng'],
    '小爪子':['xiǎo','zhuǎ','zi'],
    '安安静静':['ān','ān','jìng','jìng'],
    '晾干':['liàng','gān'],
    '既柔软又体面':['jì','róu','ruǎn','yòu','tǐ','miàn'],
    '脑海里':['nǎo','hǎi','lǐ'],
    '让人心里':['ràng','rén','xīn','lǐ'],
    '无比敞亮':['wú','bǐ','chǎng','liàng'],
    '做到刚刚好的程度':['zuò','dào','gāng','gang','hǎo','de','chéng','dù'],
    '留出一点':['liú','chū','yì','diǎn'],
    '安静':['ān','jìng'],
    '香甜地睡觉':['xiāng','tián','de','shuì','jiào'],
})
if __name__=='__main__':
    assert all(len(k)==len(v) for k,v in FIX.items())
    main()
