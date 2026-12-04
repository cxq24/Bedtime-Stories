#!/usr/bin/env python3
"""Build short phrase ruby subtitles using actual TTS word times."""
import argparse
import json
from pathlib import Path
import re
import unicodedata

from PIL import ImageFont
from pypinyin import Style, pinyin

ROOT = Path(__file__).resolve().parents[1]
FIX = {
    '教大家': ['jiāo', 'dà', 'jiā'],
    '闭着眼睛': ['bì', 'zhe', 'yǎn', 'jing'],
    '蒲公英': ['pú', 'gōng', 'yīng'], '榕树': ['róng', 'shù'],
    '拖鞋': ['tuō', 'xié'], '小窝': ['xiǎo', 'wō'],
    '掉队': ['diào', 'duì'], '鞋尖': ['xié', 'jiān'],
    '毛绒绒': ['máo', 'róng', 'róng'], '并排': ['bìng', 'pái'],
    '画册': ['huà', 'cè'], '鞋子': ['xié', 'zi'],
    '脚步声': ['jiǎo', 'bù', 'shēng'], '腾出': ['téng', 'chū'],
    '东倒西歪': ['dōng', 'dǎo', 'xī', 'wāi'],
    '白桦': ['bái', 'huà'], '吊床': ['diào', 'chuáng'],
    '绒绒': ['róng', 'róng'], '窗框': ['chuāng', 'kuàng'],
    '晃得': ['huàng', 'de'], '晃了': ['huàng', 'le'],
    '晃动': ['huàng', 'dòng'], '晃。': ['huàng', '。'],
    '落了': ['luò', 'le'], '落下来': ['luò', 'xià', 'lái'],
    '落回来': ['luò', 'huí', 'lái'],
    '摇晃': ['yáo', 'huàng'], '窗帘': ['chuāng', 'lián'],
    '长耳朵': ['cháng', 'ěr', 'duo'], '长满': ['zhǎng', 'mǎn'],
    '背着': ['bēi', 'zhe'], '挨着': ['āi', 'zhe'], '得最快': ['de', 'zuì', 'kuài'],
    '懂得': ['dǒng', 'de'], '燕麦': ['yàn', 'mài'], '爪子': ['zhuǎ', 'zi'],
    '兔子': ['tù', 'zi'], '尾巴': ['wěi', 'ba'], '胡萝卜': ['hú', 'luó', 'bo'],
    '舒服': ['shū', 'fu'], '舒舒服服': ['shū', 'shū', 'fu', 'fu'],
    '一小会儿': ['yì', 'xiǎo', 'huìr', 'r'],
    '朋友': ['péng', 'you'], '孩子': ['hái', 'zi'], '星期一': ['xīng', 'qī', 'yī'], '不用': ['bú', 'yòng'],
    '漂亮': ['piào', 'liang'], '地方': ['dì', 'fang'],
    '一会儿': ['yí', 'huìr', 'r'], '这儿': ['zhèr', 'r'],
    '哪儿': ['nǎr', 'r'], '点儿': ['diǎnr', 'r'], '歇一歇': ['xiē', 'yi', 'xiē'],
    '第一次': ['dì', 'yī', 'cì'], '皮皮': ['pí', 'pí'],
    '栗栗': ['lì', 'lì'], '团团': ['tuán', 'tuán'],
    '铺在': ['pū', 'zài'], '散发': ['sàn', 'fā'], '落了下去': ['luò', 'le', 'xià', 'qù'],
    '歪倒': ['wāi', 'dǎo'], '骨碌': ['gū', 'lu'], '葫芦': ['hú', 'lu'], '调暗': ['tiáo', 'àn'],
    '认真地': ['rèn', 'zhēn', 'de'], '一闪一闪地': ['yì', 'shǎn', 'yì', 'shǎn', 'de'],
    '温柔地': ['wēn', 'róu', 'de'], '深深地': ['shēn', 'shēn', 'de'],
    '轻轻地': ['qīng', 'qīng', 'de'], '刺猬': ['cì', 'wei'], '个': ['ge'], '扇它': ['shān', 'tā'],
    '旋儿': ['xuánr', 'r'],
    '板栗林': ['bǎn', 'lì', 'lín'], '板栗': ['bǎn', 'lì'],
    '栗子': ['lì', 'zi'], '栗栗': ['lì', 'lì'], '刺球壳': ['cì', 'qiú', 'ké'],
    '沉甸甸': ['chén', 'diàn', 'diàn'], '果木香气': ['guǒ', 'mù', 'xiāng', 'qì'],
    '数一数': ['shǔ', 'yi', 'shǔ'], '摸一摸': ['mō', 'yi', 'mō'],
    '粗棉': ['cū', 'mián'], '抽绳': ['chōu', 'shéng'], '手腕': ['shǒu', 'wàn'],
    '一枚': ['yì', 'méi'], '一颗颗': ['yì', 'kē', 'kē'],
    '羽毛球拍': ['yǔ', 'máo', 'qiú', 'pāi'],
    '羽毛': ['yǔ', 'máo'],
    '气球': ['qì', 'qiú'],
    '转来转去': ['zhuàn', 'lái', 'zhuàn', 'qù'],
    '飘飘悠悠': ['piāo', 'piāo', 'yōu', 'yōu'],
    '洁白干净': ['jié', 'bái', 'gān', 'jìng'],
    '窗台': ['chuāng', 'tái'],
    '绒毛': ['róng', 'máo'],
    '浅浅': ['qiǎn', 'qiǎn'],
    '木碟': ['mù', 'dié'],
    '粗糙': ['cū', 'cāo'],
    '纯棉': ['chún', 'mián'],
    '屏住呼吸': ['bǐng', 'zhù', 'hū', 'xī'],
    '捏起': ['niē', 'qǐ'],
    '摩擦力': ['mó', 'cā', 'lì'],
    '依靠': ['yī', 'kào'],
    '舒展开来': ['shū', 'zhǎn', 'kāi', 'lái'],
    '不挡风': ['bù', 'dǎng', 'fēng'],
    '渐渐暗透': ['jiàn', 'jiàn', 'àn', 'tòu'],
    '安安稳稳': ['ān', 'ān', 'wěn', 'wěn'],
    '软软地': ['ruǎn', 'ruǎn', 'de'],
    '绷着': ['bēng', 'zhe'],
    '小拳头': ['xiǎo', 'quán', 'tou'],
    '小肩膀': ['xiǎo', 'jiān', 'bǎng'],
    '银杏树叶': ['yín', 'xìng', 'shù', 'yè'], '银杏叶': ['yín', 'xìng', 'yè'],
    '银杏树': ['yín', 'xìng', 'shù'], '银杏': ['yín', 'xìng'], '扇形': ['shàn', 'xíng'],
    '鼹鼠': ['yǎn', 'shǔ'], '点点': ['diǎn', 'diǎn'], '木屋': ['mù', 'wū'],
    '木椅': ['mù', 'yǐ'], '收集篮': ['shōu', 'jí', 'lán'], '床头柜': ['chuáng', 'tóu', 'guì'],
    '托着腮帮子': ['tuō', 'zhe', 'sāi', 'bāng', 'zi'], '腮帮子': ['sāi', 'bāng', 'zi'],
    '哈欠': ['hā', 'qian'], '从容': ['cóng', 'róng'], '灰云': ['huī', 'yún'],
    '稳稳当当': ['wěn', 'wěn', 'dāng', 'dāng'], '明天': ['míng', 'tiān'],
    '小事情': ['xiǎo', 'shì', 'qing'], '好好休息': ['hǎo', 'hǎo', 'xiū', 'xi'],
    '雪花落在窗边': ['xuě', 'huā', 'luò', 'zài', 'chuāng', 'biān'],
    '六角形': ['liù', 'jiǎo', 'xíng'], '山羊老师': ['shān', 'yáng', 'lǎo', 'shī'],
    '学堂': ['xué', 'táng'], '提醒': ['tí', 'xǐng'], '萝卜汤': ['luó', 'bo', 'tāng'],
    '床头灯': ['chuáng', 'tóu', 'dēng'], '雪花宝宝': ['xuě', 'huā', 'bǎo', 'bao'],
    '暖烘烘': ['nuǎn', 'hōng', 'hōng'], '科学课': ['kē', 'xué', 'kè'],
    '窗栓': ['chuāng', 'shuān'], '窗户': ['chuāng', 'hù'], '窗外': ['chuāng', 'wài'],
    '小白花': ['xiǎo', 'bái', 'huā'], '雪晶': ['xuě', 'jīng'], '毛毯': ['máo', 'tǎn'],
    '轻盈': ['qīng', 'yíng'], '手心里': ['shǒu', 'xīn', 'lǐ'], '消失不见': ['xiāo', 'shī', 'bú', 'jiàn'],
    '打了个哈欠': ['dǎ', 'le', 'ge', 'hā', 'qian'], '慢慢闭上': ['màn', 'màn', 'bì', 'shàng'],
    '下着雪': ['xià', 'zhe', 'xuě'], '雪白云朵': ['xuě', 'bái', 'yún', 'duǒ'],
    '冰窗花': ['bīng', 'chuāng', 'huā'], '冰晶': ['bīng', 'jīng'],
    '袖珍': ['xiù', 'zhēn'], '消融': ['xiāo', 'róng'], '融化': ['róng', 'huà'],
    '结出': ['jié', 'chū'], '温差': ['wēn', 'chā'], '惋惜': ['wǎn', 'xī'],
    '夹进': ['jiā', 'jìn'], '绘本': ['huì', 'běn'], '彩铅': ['cǎi', 'qiān'],
    '弯弯曲曲': ['wān', 'wān', 'qū', 'qū'], '冰挂': ['bīng', 'guà'],
    '冰花': ['bīng', 'huā'], '小花园': ['xiǎo', 'huā', 'yuán'],
    '安安静静': ['ān', 'ān', 'jìng', 'jìng'], '漂亮': ['piào', 'liang'],

    '围巾': ['wéi', 'jīn'], '北风': ['běi', 'fēng'], '晚报': ['wǎn', 'bào'], '一模一样': ['yì', 'mú', 'yí', 'yàng'],
    '整整齐齐': ['zhěng', 'zhěng', 'qí', 'qí'], '精精神神': ['jīng', 'jīng', 'shén', 'shén'], '拉齐': ['lā', 'qí'],
    '紧绷绷': ['jǐn', 'bēng', 'bēng'], '箍住': ['gū', 'zhù'], '呼吸': ['hū', 'xī'], '闷闷': ['mēn', 'mēn'],
    '追求': ['zhuī', 'qiú'], '两边': ['liǎng', 'biān'], '绝对': ['jué', 'duì'], '划不来': ['huá', 'bú', 'lái'],
    '往外': ['wǎng', 'wài'], '松开': ['sōng', 'kāi'], '衣帽架': ['yī', 'mào', 'jià'], '横杆': ['héng', 'gān'],
    '用尺子量': ['yòng', 'chǐ', 'zi', 'liáng'], '对齐': ['duì', 'qí'], '自然地垂下': ['zì', 'rán', 'de', 'chuí', 'xià'],
    '左边': ['zuǒ', 'biān'], '右边': ['yòu', 'biān'], '冬青': ['dōng', 'qīng'], '树枝': ['shù', 'zhī'],
    '空隙': ['kòng', 'xì'], '填得严严实实': ['tián', 'de', 'yán', 'yán', 'shí', 'shí'], '透气': ['tòu', 'qì'],
    '安安稳稳': ['ān', 'ān', 'wěn', 'wěn'], '洗漱': ['xǐ', 'shù'], '床沿': ['chuáng', 'yán'], '帽口': ['mào', 'kǒu'],
    '两只长耳朵': ['liǎng', 'zhī', 'cháng', 'ěr', 'duo'], '肩膀': ['jiān', 'bǎng'], '余地': ['yú', 'dì'],
    '动弹不得': ['dòng', 'tan', 'bù', 'dé'], '木头桩子': ['mù', 'tou', 'zhuāng', 'zi'], '顺顺当当': ['shùn', 'shùn', 'dàng', 'dàng'],
    '床垫': ['chuáng', 'diàn'], '臂弯': ['bì', 'wān'], '压迫感': ['yā', 'pò', 'gǎn'], '严丝合缝': ['yán', 'sī', 'hé', 'fèng'],
    '不绷紧': ['bù', 'bēng', 'jǐn'], '睡觉的时候': ['shuì', 'jiào', 'de', 'shí', 'hou'], '围巾尾巴': ['wéi', 'jīn', 'wěi', 'ba'],

    '法兰绒': ['fǎ', 'lán', 'róng'], '绒毯': ['róng', 'tǎn'], '绒绒': ['róng', 'róng'],
    '绒绒来': ['róng', 'róng', 'lái'], '冬青叶': ['dōng', 'qīng', 'yè'], '冬青': ['dōng', 'qīng'],
    '小碟子': ['xiǎo', 'dié', 'zi'], '皂角': ['zào', 'jiǎo'], '蓬松': ['péng', 'sōng'],
    '憨厚': ['hān', 'hòu'], '藤编篮子': ['téng', 'biān', 'lán', 'zi'], '藤编': ['téng', 'biān'],
    '床尾': ['chuáng', 'wěi'], '棉被': ['mián', 'bèi'], '方方正正': ['fāng', 'fāng', 'zhèng', 'zhèng'],
    '绒绒伸出': ['róng', 'róng', 'shēn', 'chū'], '零星': ['líng', 'xīng'], '长椅': ['cháng', 'yǐ'],
    '绒毯最上面': ['róng', 'tǎn', 'zuì', 'shàng', 'miàn'], '烘干': ['hōng', 'gān'],
    '绒绒回': ['róng', 'róng', 'huí'], '绒绒说': ['róng', 'róng', 'shuō'], '抱近': ['bào', 'jìn'],


}


FIX.update({
    '桦木柴': ['huà', 'mù', 'chái'],
    '桦木': ['huà', 'mù'],
    '木柴': ['mù', 'chái'],
    '木屑': ['mù', 'xiè'],
    '地基': ['dì', 'jī'],
    '木工坊': ['mù', 'gōng', 'fāng'],
    '壁炉': ['bì', 'lú'],
    '暖炉': ['nuǎn', 'lú'],
    '整整齐齐': ['zhěng', 'zhěng', 'qí', 'qí'],
    '小熊绒绒': ['xiǎo', 'xióng', 'róng', 'róng'],
    '薰衣草': ['xūn', 'yī', 'cǎo'],
    '棉花团': ['mián', 'huā', 'tuán'],
    '棉绒': ['mián', 'róng'],
    '干花草香': ['gān', 'huā', 'cǎo', 'xiāng'],
    '软糯': ['ruǎn', 'nuò'],
    '蓬松': ['péng', 'sōng'],
    '向阳': ['xiàng', 'yáng'],
    '日光浴': ['rì', 'guāng', 'yù'],
    '窗台木板': ['chuāng', 'tái', 'mù', 'bǎn'],
    '棉布': ['mián', 'bù'],
    '揉匀': ['róu', 'yún'],
    '鹅黄色': ['é', 'huáng', 'sè'],
    '脸颊': ['liǎn', 'jiá'],
    '裹着': ['guǒ', 'zhe'],
    '薰衣草和棉花': ['xūn', 'yī', 'cǎo', 'hé', 'mián', 'huā'],
    '小雪人': ['xiǎo', 'xuě', 'rén'],
    '胖乎乎': ['pàng', 'hū', 'hū'], '圆滚滚': ['yuán', 'gǔn', 'gǔn'],
    '小松鼠': ['xiǎo', 'sōng', 'shǔ'], '松子': ['sōng', 'zǐ'],
    '法兰绒布帽': ['fǎ', 'lán', 'róng', 'bù', 'mào'],
    '法兰绒': ['fǎ', 'lán', 'róng'], '木头纽扣': ['mù', 'tou', 'niǔ', 'kòu'],
    '纽扣': ['niǔ', 'kòu'], '帽檐': ['mào', 'yán'], '小棉鞋': ['xiǎo', 'mián', 'xié'],
    '忍俊不禁': ['rěn', 'jùn', 'bù', 'jīn'], '热乎乎': ['rè', 'hū', 'hū'],
    '一滩水': ['yì', 'tān', 'shuǐ'], '清爽': ['qīng', 'shuǎng'], '干燥': ['gān', 'zào'],
    '小兔子': ['xiǎo', 'tù', 'zi'], '端正': ['duān', 'zhèng'], '照顾': ['zhào', 'gù'],
    '退回': ['tuì', 'huí'], '夜风': ['yè', 'fēng'], '翻起来': ['fān', 'qǐ', 'lái'],
    '脱下': ['tuō', 'xià'], '钻进': ['zuān', 'jìn'], '睡帽': ['shuì', 'mào'],
    '帽尖': ['mào', 'jiān'], '枕头': ['zhěn', 'tou'], '耳朵': ['ěr', 'duo'],
    '彻底': ['chè', 'dǐ'], '关心': ['guān', 'xīn'], '心意': ['xīn', 'yì'],
    '安心': ['ān', 'xīn'], '陪着': ['péi', 'zhe'], '圆圆': ['yuán', 'yuán'],
})



FIX.update({
    '雪地脚印': ['xuě', 'dì', 'jiǎo', 'yìn'],
    '脚印': ['jiǎo', 'yìn'],
    '雪地': ['xuě', 'dì'],
    '森林学堂': ['sēn', 'lín', 'xué', 'táng'],
    '岔路口': ['chà', 'lù', 'kǒu'],
    '松鼠': ['sōng', 'shǔ'],
    '糖霜': ['táng', 'shuāng'],
    '一行行': ['yì', 'háng', 'háng'],
    '雪地靴': ['xuě', 'dì', 'xuē'],
    '腊梅': ['là', 'méi'],
    '小花盆': ['xiǎo', 'huā', 'pén'],
    '门槛': ['mén', 'kǎn'],
    '暖和': ['nuǎn', 'huo'],
    '暖黄色': ['nuǎn', 'huáng', 'sè'],
    '胡萝卜玩偶': ['hú', 'luó', 'bo', 'wán', 'ǒu'],
    '脚尖': ['jiǎo', 'jiān'],
    '软袜子': ['ruǎn', 'wà', 'zi'],
    '袜子': ['wà', 'zi'],
    '笔直笔直': ['bǐ', 'zhí', 'bǐ', 'zhí'],
    '弯弯曲曲': ['wān', 'wān', 'qū', 'qū'],
})

FIX.update({
    '向日葵': ['xiàng', 'rì', 'kuí'],
    '红陶花盆': ['hóng', 'táo', 'huā', 'pén'],
    '红陶': ['hóng', 'táo'],
    '子叶': ['zǐ', 'yè'],
    '嫩绿色': ['nèn', 'lǜ', 'sè'],
    '嫩茎': ['nèn', 'jīng'],
    '嫩芽': ['nèn', 'yá'],
    '叶片': ['yè', 'piàn'],
    '叶尖': ['yè', 'jiān'],
    '根部': ['gēn', 'bù'],
    '小指甲盖': ['xiǎo', 'zhǐ', 'jiǎ', 'gài'],
    '自然观察日记本': ['zì', 'rán', 'guān', 'chá', 'rì', 'jì', 'běn'],
    '自然观察': ['zì', 'rán', 'guān', 'chá'],
    '日记本': ['rì', 'jì', 'běn'],
    '浅绿色': ['qiǎn', 'lǜ', 'sè'],
    '彩铅': ['cǎi', 'qiān'],
    '胡萝卜玩偶': ['hú', 'luó', 'bo', 'wán', 'ǒu'],
    '小嫩叶': ['xiǎo', 'nèn', 'yè'],
    '小手掌': ['xiǎo', 'shǒu', 'zhǎng'],
    '平平整整': ['píng', 'píng', 'zhěng', 'zhěng'],
    '稍微': ['shāo', 'wēi'],
})

FIX.update({
    '向日葵小苗': ['xiàng', 'rì', 'kuí', 'xiǎo', 'miáo'],
    '向日葵': ['xiàng', 'rì', 'kuí'],
    '真叶': ['zhēn', 'yè'],
    '四片': ['sì', 'piàn'],
    '半开': ['bàn', 'kāi'],
    '极其': ['jí', 'qí'],
    '叶子花': ['yè', 'zi', 'huā'],
    '窗帘': ['chuāng', 'lián'],
    '帘角': ['lián', 'jiǎo'],
    '扫到': ['sǎo', 'dào'],
    '叶尖': ['yè', 'jiān'],
    '晃来晃去': ['huàng', 'lái', 'huàng', 'qù'],
    '嫩茎': ['nèn', 'jīng'],
    '站不稳': ['zhàn', 'bù', 'wěn'],
    '挤到': ['jǐ', 'dào'],
    '委屈': ['wěi', 'qu'],
    '客厅': ['kè', 'tīng'],
    '打量': ['dǎ', 'liang'],
    '腾地方': ['téng', 'dì', 'fang'],
    '窗台': ['chuāng', 'tái'],
    '平平整整': ['píng', 'píng', 'zhěng', 'zhěng'],
    '水壶': ['shuǐ', 'hú'],
    '托起': ['tuō', 'qǐ'],
    '底座': ['dǐ', 'zuò'],
    '平移': ['píng', 'yí'],
    '水渍': ['shuǐ', 'zì'],
    '四个底角': ['sì', 'ge', 'dǐ', 'jiǎo'],
    '稳稳当当': ['wěn', 'wěn', 'dàng', 'dàng'],
    '顺手': ['shùn', 'shǒu'],
    '挤着': ['jǐ', 'zhe'],
    '鼓起来': ['gǔ', 'qǐ', 'lái'],
    '舒舒服服': ['shū', 'shū', 'fu', 'fu'],
    '挪动': ['nuó', 'dòng'],
    '长耳朵': ['cháng', 'ěr', 'duo'],
    '顺顺当当': ['shùn', 'shùn', 'dàng', 'dàng'],
    '暖黄色': ['nuǎn', 'huáng', 'sè'],
    '毛毯': ['máo', 'tǎn'],
    '胡萝卜玩偶': ['hú', 'luó', 'bo', 'wán', 'ǒu'],
    '别扭': ['biè', 'niu'],
    '脚丫': ['jiǎo', 'yā'],
    '枕头': ['zhěn', 'tou'],
    '歇着': ['xiē', 'zhe'],
})

def is_hanzi(ch):
    return bool(re.fullmatch(r'[\u3400-\u9fff]', ch))


def context_tokens(text, reviews):
    values = [v[0] for v in pinyin(text, style=Style.TONE, errors=lambda s: list(s))]
    numbers = [v[0] for v in pinyin(text, style=Style.TONE3, errors=lambda s: list(s))]
    assert len(values) == len(numbers) == len(text)
    for i, ch in enumerate(text):
        if ch == '一' and (i == 0 or text[i - 1] != '第'):
            next_tone = numbers[i + 1][-1:] if i + 1 < len(text) else ''
            values[i] = 'yí' if next_tone == '4' else 'yì'
        elif ch == '不':
            values[i] = 'bú' if i + 1 < len(text) and numbers[i + 1].endswith('4') else 'bù'
    for word, reading in FIX.items():
        for match in re.finditer(re.escape(word), text):
            values[match.start():match.end()] = reading
            reviews.append({'phrase': word, 'pinyin': reading, 'context': text, 'review': 'context_checked_not_audio_listen_certification'})
    tokens = []
    for i, (ch, reading) in enumerate(zip(text, values)):
        # For an erhua 儿 the preceding syllable already carries the r-coloring
        # (for example 会儿 -> huìr). Keep 儿 as a linked Hanzi cell, but do not
        # print a second standalone "r" above it.
        display_reading = '' if ch == '儿' and reading == 'r' else reading
        token = {'hanzi': ch, 'pinyin': unicodedata.normalize('NFC', display_reading) if is_hanzi(ch) else '',
                 'review': 'context_checked' if is_hanzi(ch) else 'punctuation'}
        if ch == '儿' and reading == 'r':
            token.update(erhua=True, link_to_previous_character=i - 1)
        tokens.append(token)
    return tokens


def ass_time(seconds):
    n = round(seconds * 100)
    return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'


def srt_time(seconds):
    n = round(seconds * 1000)
    return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    out = args.output_dir
    timing = json.loads((out / 'character-alignment.json').read_text())
    voice = json.loads((out / 'voice-timeline.json').read_text())
    font = ImageFont.truetype(str(ROOT / 'local/fonts/NotoSans-Regular.ttf'), 48)
    width = lambda token: max(96, font.getlength(token['pinyin']) + 16) if token['pinyin'] else 24
    cues, reviews = [], []
    for unit in voice['units']:
        aligned = timing[unit['id']]
        tokens = context_tokens(unit['text'], reviews)
        group = []

        def flush():
            if not group:
                return
            first, last = group[0], group[-1]
            subset = tokens[first['start_char']:last['end_char']]
            cues.append({'cue_id': len(cues) + 1, 'unit_id': unit['id'], 'paragraph_id': unit['paragraph_id'],
                         'text': ''.join(t['hanzi'] for t in subset), 'tokens': subset,
                         'start_s': first['start_s'], 'end_s': last['end_s'],
                         'alignment': 'actual_tts_word_boundaries_phrase_groups',
                         'layout_width_px': sum(width(t) for t in subset), 'rows': 1})
            group.clear()

        for atom in aligned['word_atoms']:
            count = sum(a['hanzi'] for a in group)
            prospective = tokens[(group[0]['start_char'] if group else atom['start_char']):atom['end_char']]
            if group and (count + atom['hanzi'] > 7 or sum(width(t) for t in prospective) > 900):
                flush()
            group.append(atom)
            count = sum(a['hanzi'] for a in group)
            if re.search(r'[。！？：；]', atom['text']) or (re.search(r'[，]', atom['text']) and count >= 3) or count >= 7:
                flush()
        flush()
    # Avoid a one- or two-character flash when the preceding phrase can still
    # fit at full size. This preserves real timing and never covers next speech.
    merged = []
    for cue in cues:
        count = sum(is_hanzi(t['hanzi']) for t in cue['tokens'])
        if merged and count <= 2 and merged[-1]['unit_id'] == cue['unit_id']:
            previous = merged[-1]
            combined = previous['tokens'] + cue['tokens']
            combined_width = sum(width(t) for t in combined)
            if combined_width <= 900:
                previous.update(text=previous['text'] + cue['text'], tokens=combined,
                                end_s=cue['end_s'], layout_width_px=combined_width)
                continue
        merged.append(cue)
    cues = merged
    for i, cue in enumerate(cues, 1):
        cue['cue_id'] = i
    assert ''.join(c['text'] for c in cues) == ''.join(u['text'] for u in voice['units'])
    for i, cue in enumerate(cues):
        cue['start_s'] = round(cue['start_s'] * 25) / 25
        last_end = voice['units'][-1]['end_s']
        next_start = cues[i + 1]['start_s'] if i + 1 < len(cues) else last_end
        cue['end_s'] = min(round((cue['end_s'] + .08) * 25) / 25, round(next_start * 25) / 25)
        if i == len(cues) - 1:
            cue['end_s'] = min(cue['end_s'], round(last_end * 25) / 25)
        assert cue['end_s'] > cue['start_s'], cue
        assert cue['layout_width_px'] <= 900
        assert all(t['pinyin'] or (t.get('erhua') and t.get('link_to_previous_character') is not None)
                   for t in cue['tokens'] if is_hanzi(t['hanzi']))
    header = '''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hanzi,Noto Sans CJK SC,114,&H00DCF4FF,&H00DCF4FF,&H00322218,&HFF000000,0,0,0,0,100,100,0,0,1,2,0,8,0,0,0,1
Style: Pinyin,Noto Sans,66,&H00DCF4FF,&H00DCF4FF,&H00322218,&HFF000000,0,0,0,0,100,100,0,0,1,1,0,8,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    events, srt = [], []
    for cue in cues:
        a, b = ass_time(cue['start_s']), ass_time(cue['end_s'])
        plate = r'{\p1\an7\pos(0,0)\bord0\shad0\c&H322218&\alpha&H48&}m 96 1480 l 984 1480 b 997 1480 1008 1491 1008 1504 l 1008 1644 b 1008 1657 997 1668 984 1668 l 96 1668 b 83 1668 72 1657 72 1644 l 72 1504 b 72 1491 83 1480 96 1480'
        events.append(f'Dialogue: 0,{a},{b},Hanzi,,0,0,0,,{plate}')
        x = 540 - cue['layout_width_px'] / 2
        for token in cue['tokens']:
            cell = width(token)
            center = x + cell / 2
            token.update(cell_center_x=round(center, 2), cell_width_px=round(cell, 2))
            if token['pinyin']:
                events.append(f"Dialogue: 1,{a},{b},Pinyin,,0,0,0,,{{\\an8\\pos({center:.1f},1500)}}{token['pinyin']}")
            # Keep the lower glyph edge inside the subtitle plate at 360px preview size.
            events.append(f"Dialogue: 1,{a},{b},Hanzi,,0,0,0,,{{\\an8\\pos({center:.1f},1548)}}{token['hanzi']}")
            x += cell
        srt.append(f"{cue['cue_id']}\n{srt_time(cue['start_s'])} --> {srt_time(cue['end_s'])}\n{cue['text']}\n")
    (out / 'episode.ass').write_text(header + '\n'.join(events) + '\n')
    (out / 'episode.srt').write_text('\n'.join(srt))
    (out / 'subtitles.ruby.json').write_text(json.dumps(cues, ensure_ascii=False, indent=2) + '\n')
    report = {'hanzi': sum(is_hanzi(t['hanzi']) for c in cues for t in c['tokens']), 'cues': len(cues),
              'pinyin_coverage': 1.0, 'context_review': 'completed_against_episode_text',
              'target_font_px': {'hanzi': 76, 'pinyin': 48},
              'libass_fontsize_calibration': {'hanzi': 114, 'pinyin': 66,
                  'reason': 'match actual rasterized glyph scale to bundled-font 76px/48px reference; libass normalizes font metrics'},
              'audio_pronunciation_listen_review': 'not_certified', 'overrides': reviews}
    (out / 'pinyin-review.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    episode = json.loads((out / 'script.snapshot.json').read_text())['id']
    lines = [f'# 第{episode[2:]}集逐句拼音核对', '', '词语读音、轻声、变调及儿化按正文上下文核对；不以文字核对冒充完整音频听审。', '', '| 时间 | 汉字 | 拼音 |', '| --- | --- | --- |']
    for cue in cues:
        lines.append(f"| {cue['start_s']:.2f}–{cue['end_s']:.2f} | {cue['text']} | {' '.join(t['pinyin'] for t in cue['tokens'] if t['pinyin'])} |")
    (out / '拼音核对表.md').write_text('\n'.join(lines) + '\n')
    print(f"RUBY_READY {len(cues)} short cues, {report['hanzi']} hanzi, coverage=100%")


if __name__ == '__main__':
    main()
