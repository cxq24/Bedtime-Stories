# FR004 · 翻页样片 01

本次授权为更新剪辑文档、制作一支开书与连续翻页示例。仅用《森林居民》第四集已有原画、原声与拼音时间轴验证版式。不重制整集，不覆盖 FR004-v003，不变更整集队列、验收和发布状态。

## 试看片段

[高清样片](FR004-turn.mp4) · [手机小文件](FR004-phone.mp4) · [通用剪辑规范](../../../../TurningPages/README.md)

沿用[第四集 v003 的故事与读音](../../../../../episodes/fr004/v003/RECORD.md)，从[上版样片工程](../watercolor/README.md)只读引用 01、02、03、04f、04、04g 六幅水彩、红叶、原声 AAC 和前 22 张拼音卡。保留原来的布面精装书与立起的纸林，本次把红叶引到书封前，让开场页背、正文翻页和叶枝页码使用同一套纹样。角色不拆层。新增三音短句、纸声与水响，原配音未改速或变调。

| 样片时间（秒） | 画面 |
|---|---|
| 0–2.84 | 红叶掠过，书封打开，纸林立起，进入第一页。原声整体后移 51 帧，第一张对白卡在 2.92 秒出现 |
| 9.28–10.44 | 小啄木鸟转向水洼 |
| 16.84–17.96 | 米米拿着本子出现 |
| 30.96–32.08 | 小啄木鸟飞出去 |
| 33.04–34.00 | 它又停在水边 |
| 38.64–39.72 | 它衔起红叶 |
| 41.60 | 在原声句间结束，非故事结局 |

## 复现与检查

从仓库根目录运行。保留相邻 watercolor 的 src 和 art。需要 Python 3、NumPy、Pillow、SciPy、OpenCV、FFmpeg、Noto CJK 和 DejaVu Sans。输出写入本目录，临时文件在 preview 中。重建前先另存样片，制作新集需另建版本，按对应主题、稿源和词时重排。

~~~sh
cd StorybookMotion/ForestPages/FR004/legacy/page-tests
python sample.py
ffmpeg -i FR004-turn.mp4 -vf scale=540:960:flags=lanczos -c:v libx264 -crf 21 -preset veryfast -threads 3 -pix_fmt yuv420p -movflags +faststart -c:a copy FR004-phone.mp4
ffmpeg -v error -xerror -i FR004-turn.mp4 -f null -
ffmpeg -v error -xerror -i FR004-phone.mp4 -f null -
~~~

高清 1080×1920，手机 540×960，25 fps，1040 帧，H.264 / AAC。两版完成解码，核对开场、五个转场和逐卡抽帧。试听开场及部分翻页，未完成全片逐字听审、手机实机验证或用户验收。没有发布到社交平台。
