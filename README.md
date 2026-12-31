# 眩晕瘫坐，人生如梦？年度AI新闻大盘点！

[![从片头第 118 帧做成的年度总结封面](v10/covers/sprout-safe-upload.jpg)](v10/covers/README.md)

> 2026 年，AI 到底变了多少？我是个大一学生，学人工智能的。平时刷到一条新闻就看一条，我想做支片子，把这一年的新闻连起来看一遍，也想想自己在这股浪里该怎么走。

Zion Pu（ZP）与 AI 团队共同制作。片中一月到十二月的新闻排成了一份报纸。翻完最后一版，音乐停下来，屏幕上留下六个问题。[制作手记与片尾署名](v10/publish/description.md) · [纯文字简介](v10/publish/description.txt)

## 观看与查阅

V10 正式版长 **16:03.967**，1920 × 1080，30 fps。完整影片含五首配乐，仓库只提供工程和发布资料。已有影片的观众可把下面的 SRT 和同名 MP4 放在同一目录，播放时选中外部字幕。浏览器里可以直接翻看封面、逐句字幕和按镜头排列的新闻。

[三幕十章与跳转时间](v10/publish/chapters.txt) · [中文字幕，74 条](v10/人生如梦-V10-1080p.srt) · [封面原图与排版](v10/covers/README.md) · [逐帧时间轴](v10/timeline.csv)

[投稿封面 16:9](v10/covers/sprout-safe-upload.jpg) · [首页居中裁切 4:3](v10/covers/sprout-safe-home-4x3.jpg) · [两种尺寸对照](v10/covers/sprout-safe-preview.png)

## 按画面查工程

| 播放位置 | 画面 | 去哪里看制作和出处 |
| --- | --- | --- |
| 00:00 | 夜里一点三十七，字从显示器里喷出来 | [开场三维场景](v3-fall/v3/fall/v8/build.py) · [动作与拟音](v3-fall/v3/fall/v8/cue.csv) · [片头活字](v2-rough-cut/v8/letterpress.py) |
| 00:35 | 从代码、弓钻到织机与电脑 | [群绘指针](v3-swarm/v3/swarm/v10/) · [工具史出处](v3-swarm/v3/swarm/v7/sources.csv) |
| 01:13 | 每月的报头怎样接到下一页 | [44 个新闻窗口与原始链接](v10/sources/news.csv) · [11 次换月](v10/sources/months.csv) · [绘制程序](v3-paper/v3/paper/v10/) |
| 05:36 | 分头排一朵玫瑰，词潮涌到窗边 | [动效表](v10/sources/words.csv) · [C++ 画布](v3-words/v3/words/) · [幕间](v3-fall/v3/fall/v7/) |
| 06:27 | 六问，再回到生活里去看 | [六问题面](v10/sources/return.csv) · [人文分镜](v10/sources/questions.csv) · [资料与限定](v10/sources/human.csv) · [绘制程序](v2-human/v10/human/) |
| 14:24 | 江月、幕后、配乐与署名 | [江月场景](v2-finale/blender/finale/v6/) · [幕后合成](v2-joins/v9/credits/) · [片尾各镜](v10/sources/credits.csv) |

按章查事实时，先看表里的画面、日期和限定，再用编号找记录。比如三月那条曲线画的是微信指数，查 `c-028` 就能看到三次观测的日期和报道链接。调查样本、厂商自述、预印本和个人体验各有适用范围。[235 条资料记录](content/claims.json) · [264 条来源](content/references.json) · [字幕依据](brant/v8/subtitles/sources.csv) · [飞鸟段四窗](brant/v10/subtitles/timing.csv)

## 运行

在仓库根目录运行。离线校验只需 Python 3.11+ 和 just。它会重建并核对两轮字幕，检查章节、分镜覆盖、引用关系、封面与指针图集。

~~~sh
git clone https://github.com/pu-007/RenShengRuMeng.git
cd RenShengRuMeng
just check
~~~

两段无声画面可直接从公开文件生成。Linux 下先装 FFmpeg（含 libx264）、Noto CJK 和 Liberation 字体。片头另需 Pillow、NumPy、SciPy，工具史另需 Node.js、npm、Bash、flock 和 GNU patch。字体位置和环境版本见重建说明。

~~~sh
just titles    # 6.5 秒，v2-rough-cut/v8/work/titles.mp4
just tools     # 8 秒，v3-swarm/v3/swarm/v10/out/head.mp4
~~~

全片沿用 V9 B 底片。要运行 `just build`，还需自备匹配的章节母版、获准使用的录音、分轨、混音及水声文件。`just assets` 会逐项核对本地输入。影片、歌曲、分轨、工作截图、调研原件和缺少再分发许可的图片均由制作者本地保管。[重建说明](v10/rebuild.md) · [31 项本地输入与 SHA-256](v10/local-inputs.sha256) · [总剪源码](v2-rough-cut/v10/) · [验收母版指纹](v10/master-video.json)

## 许可

片尾使用 [JetBrains Mono](v2-joins/assets/fonts/jetbrains-mono/JetBrainsMono.ttf)，© 2020 The JetBrains Mono Project Authors，随字体附 [SIL Open Font License 1.1](v2-joins/assets/fonts/jetbrains-mono/OFL.txt)。

代码采用 MIT，原创文字与画面采用 CC BY-NC-SA 4.0。第三方作品的权利归各自权利人。字幕第 70 至 73 条为张震岳《很难》的节引。Sam Toki Mouse Cursors 3–7 © 2022 SAM TOKI STUDIO，按 30 fps 转成透明图并制作点按、复位与群绘动画，指针及其改编沿用 CC BY-NC-SA 3.0。转载时请保留相应署名与许可。[项目许可](LICENSE) · [指针图集清单](v2-human/v8/human/out/cursors/manifest.json) · [指针原项目](https://github.com/SamToki/Sam-Toki-Mouse-Cursors) · [指针许可](https://creativecommons.org/licenses/by-nc-sa/3.0/)
