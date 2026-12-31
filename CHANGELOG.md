# 《人生如梦》制作日志

[观看与制作](README.md) · [原始想法节选](archive/creative-notes.md) · [归档导航](archive/README.md) · [接手手册](AGENT.md)

按制作时间顺读。七位短码是原库的本地提交，右栏直接通向公开材料。日期据手记和制作提交，发布资料按交件先后排列。

| 时间与版本 | 看片后改了什么 | 记录 |
|---|---|---|
| 2026-12-27 起意 | 在图书馆想到把零散新闻接成一年。听 Dylan 的歌，想起苏轼的江月。 | [手记](v10/publish/description.md) |
| 12-28 V1 · cb8dc7b | 先做能从头放到尾的五分五十秒，固定歌位、四卡、十幕。江月先用二维占位。 | [初版窗口](archive/v1-v2/src/transitions/NightWindows.tsx) |
| 12-28 V2 · 42341ad、d768ed4 | 长片给十二个月和六问留时间。先拼六段，再剪七段，尚有录音位。早期的知识归属问题后来换成就业。 | [初排问题](archive/v1-v2/prologue/storyboard.json) · [七段](archive/v1-v2/first-pass/master.py) |
| 12-30 V3 · 856d149 | 多组各交画面、干声和分章字幕，总剪要能核对每个接点。 | [组装与核验](v2-rough-cut/v3/) |
| 12-30 V4 · 75893cb | 重剪三维表演，插入数学快讯，六问题面另对时码。 | [插卡](v2-rough-cut/v4/cards.py) |
| 12-30 V5 · 4fe68e4 | 两幕音乐听感有落差，分开测电平和声音接点。 | [电平](v2-rough-cut/v5/levels.py) · [混音](v2-rough-cut/v5/mix.py) |
| 12-30 V6 · 6c41916 | 已采用无旁白长片，补伴奏断点。江月从近水升至远山，机位最后停八秒，给幕后留循环。 | [总声轨](v2-rough-cut/v6/sound.py) · [江月](v2-finale/blender/finale/v6/) |
| 12-30 V7 · 4260425 | 修片名、七月音乐和报头跳位，工具史末尾与一月重新对版心。 | [剪辑](v2-rough-cut/v7/edit.py) · [报头](v3-swarm/v3/swarm/v7/end.mjs) |
| 12-31 V8 · 68f4260 | 开场改成侧面全身落座，长叹后才起歌。五曲联剪，第三问用马车毕业照还原作文题意。 | [表演](v3-fall/v3/fall/v8/) · [作文](v2-human/v8/human/carriage/) · [五曲](v2-rough-cut/v8/music.py) |
| 12-31 V9 · d1de8ed、b9dc9b2、8ec2280 | 核翻页、重排两张数学卡、调整人声和器乐回接。鲸落试过静场和薄水声，选 B，让落水声能接到江声。片尾更新录音来源和作者署名。 | [候选](archive/v9/candidates/bsd/cards.mjs) · [水声](v2-rough-cut/v9/water_b.py) · [幕后](v2-joins/v9/credits/) |
| 12-31 V10 · 576f5ef | 恢复斜飞燕群和二月封印，星点向诗行收拢，三支领笔带普通箭头。生活三页合为三角，三位主唱分开调。飞鸟四窗加入后共 74 条字幕。 | [总剪](v2-rough-cut/v10/) · [字幕 547c9b8](brant/v10/subtitles/) · [复验](archive/v10-review/review/pictures.json) |
| 发布定稿 | 从六张原帧中选 f118 加年度总结，眉心加四枝 AI。首页裁掉两侧文字，改为双比例安全版。38 条索引压成十章，简介以主创自述定稿。 | [封面 d5b334b → 5e88ea7 → 2c66ec1 → 05a5f8e](v10/covers/README.md) · [十章 75e89b5](v10/publish/chapters.txt) · [简介 04edb31](v10/publish/description.md) |
| 公开工程与画廊 | [53f0997](https://github.com/pu-007/RenShengRuMeng/commit/53f09970db386b378d67110f66282486e2cb4715) 收录源码、字幕和重建入口。随后按母版选九帧，回到三维场景重渲三幅壁纸，补回可演示的历史镜头和复核程序。 | [九帧](v10/stills/README.md) · [壁纸](v10/wallpapers/README.md) · [视觉指南](archive/visual-style.md) |

V2 到无旁白版之间，具体哪次对话定下取消录音，现有节选无法定位。可确认的节点是初剪代码保留录音位、V6 已交无旁白版。原标签、完整旧分镜与早期对谈仅可在制片端核查。
