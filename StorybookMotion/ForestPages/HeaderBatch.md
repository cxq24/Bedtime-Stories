# 《森林居民》第二至第十集固定页眉版

> 本页记录 header-v1。第 1–4 集已更新为留白版，下载请到[当前分集目录](README.md)。

用户确认第一集 header-v1 的版式，授权将规范写入仓库，并按同一标准重剪第 2、3、4、5 集。第一集保留，其他系列与原版工程不变，无平台发布授权。

[第一集确认版](FR001/header-v1/RECORD.md) · [开书与翻页规范](../TurningPages/README.md) · [第二至第五集开场连看](header-openings.mp4)

开场合辑长 57.20 秒。每段从开书到第一段旁白结束，便于比较不同引子和页眉切换。完整成片按 25 fps 输出，高清 1080 × 1920，手机 540 × 960，均为 H.264 和 AAC。

| 集名 | 时长 | 画面与原声 | 文件 |
|---|---:|---|---|
| 今晚谁来守着蛋？ | 2:46.72 | 夜幕下纸巢托起两枚蛋。气泡移到巢下的雾色区域，给猫头鹰和两枚蛋留位置。 | [正片](FR002/header-v1/video.mp4) · [手机](FR002/header-v1/phone.mp4) · [记录](FR002/header-v1/RECORD.md) |
| 谁把大家都吓跑了？ | 2:31.76 | 书封上的木桶泛起金色声纹。乌鸦飞上高枝后，说话气泡随它移到右侧空隙。 | [正片](FR003/header-v1/video.mp4) · [手机](FR003/header-v1/phone.mp4) · [记录](FR003/header-v1/RECORD.md) |
| 红羽毛照够了吗？ | 2:48.28 | 红叶掠过封面，落在秋林的积水里。涟漪随新画框重新定位。 | [正片](FR004/header-v1/video.mp4) · [手机](FR004/header-v1/phone.mp4) · [记录](FR004/header-v1/RECORD.md) |
| 那根弯弯的触角 | 2:35.20 | 月夜封面上，金线沿一根直触角和一根弯触角亮起。皮皮说“开了”时留在第 6 页，随后翻向白花。 | [正片](FR005/header-v1/video.mp4) · [手机](FR005/header-v1/phone.mp4) · [记录](FR005/header-v1/RECORD.md) |

## 后续制作

先读[视频工作台](../README.md)及[剪辑与验收](../EDITING.md)，对照固定页眉规范及第一集第 12 页。以下脚本用于复现这四集。制作新故事时另建版本，先锁定本集原稿、原画、音轨、对白、句子时间与 WordBoundary，画出分镜并检查角色位置。不得把其他集的页码、裁切、声轨或气泡坐标搬到新集。

- [edition.py](tools/edition.py) 按原声词时断句并分别合成固定页眉和下方纸页。[layouts.py](tools/layouts.py) 保存角色坐标、裁切重心和对白版式。在原画缩略图坐标中标出气泡中心及靠近头部的终点，渲染时统一换算至实际裁切区域。每条对白至少看一张校稿图。
- 第 2–4 集读取各集 initial-v1 里的第一轮 video.mp4 音轨与 timeline.json 翻页表，配合各集 v003 的音频时间线、原稿快照、拼音卡和原画。第 2 集取 v001 原画，第 4 集取 FR004/legacy/watercolor/art。[moth.py](tools/moth.py) 读取第 5 集 v001 原画、原配音、字幕和分镜，按真实词时间重排长句，加上开书提示音和翻纸声。
- 每集 header-v1/timeline.json 均使用成片帧号，区间含起点、不含终点。第一幅画最迟在 2.84 秒进入。每集的 51 帧原声偏移已经计入。checks.json 记录实际导出检查，验收和平台发布另行记录。

### 独立副本复现

需要本目录 [README](README.md) 所列依赖和原始文件。命令会重写所选集的固定页眉文件，勿在已交付版上直接运行。先用 proof 看 tmp/layoutN.jpg 的全部气泡，复核后再 render。编码后用 audit_edition.py 完整解码，查看 tmp/finalN.jpg 并实际试听。

```bash
cd StorybookMotion/ForestPages
python3 tools/edition.py 5 proof
python3 tools/edition.py 5 render
python3 tools/audit_edition.py 5
```

集号可换为 2、3、4。四集均已完成后可运行 `python3 tools/openings_edition.py` 生成开场合辑。需要复现第五集封面时运行 `python3 tools/package_edition.py cover`。

## 第六至十集

每集沿用 v001 完整原声，统一加 51 帧片头偏移。首幅画在第 71 帧进入，原声第一句话随后响起。各集的原视频仍在剪辑素材库的单集历史正片中。

| 集数 | 故事 | 时长 | 页数 | 片内线索 |
|---|---|---|---|---|
| 6 | [树外真的有大鸟吗？](FR006/header-v1/RECORD.md) | 2:26.40 | 12 | 洞口两圈金纹回应树外的啾声 |
| 7 | [鸟巢怎么越垫越浅？](FR007/header-v1/RECORD.md) | 2:17.88 | 13 | 一根弯草轻落在巢沿 |
| 8 | [谁说鸟巢掉下来了？](FR008/header-v1/RECORD.md) | 2:26.00 | 10 | 细光从树枝缝隙里透出 |
| 9 | [害怕的话，也可以说](FR009/header-v1/RECORD.md) | 2:28.36 | 14 | 风拂枝头，金线随风折返 |
| 10 | [枫树怎么掉榛子？](FR010/header-v1/RECORD.md) | 2:27.68 | 15 | 榛子顺着弧线落下弹起 |

[woodland.py](tools/woodland.py) 读取各集 v001 下的原稿快照、阅读表、逐字拼音、audio/timeline.json、audio/dialogue.flac 和 art。第六和九集从原 render.py 静态读取分镜列表，第七集读取 visual-timing.json，第八和十集读取 beat-map.json。按本集语句、画面和说话人重排。第九集把两处短动作并入相邻页。使用 [leaf_sound.py](tools/leaf_sound.py) 叠加轻声纸响和短引子。第六集的原声已含树枝拟声，无需另加。

**复查**　在 ForestPages 目录运行上文的 proof、render 和 audit_edition.py，集号可取 6 到 10。需要保留上文的原始依赖及 FR004/legacy/watercolor、FR004/legacy/page-tests 的书装代码和素材。已验证的同名成片会检查摘要后跳过渲染。要重新制作，请用独立副本及新版本目录，勿覆盖历史成片。当前平台封面和文案在各集 publish-v1 内，封面 SVG 的 data-movie 指向当前剪辑，data-prior-movie 追溯上一版。
