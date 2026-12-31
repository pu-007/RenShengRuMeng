# V10 工程与重建

[回到首页](../README.md) · [章节](publish/chapters.txt) · [总轴](timeline.csv) · [交剪输入](inputs.json) · [声音测量](master-audio.json) · [画面测量](master-video.json)

所有命令从仓库根目录开始。工程保留各组并排的目录和版本号，脚本会按这些相对位置找文件。帧从 0 开始，出帧归下一镜。每秒 30 帧，48 kHz 双声道，每帧每声道 1,600 个采样。章节文本用整秒方便跳转，剪辑用 CSV 的帧号。人文章内帧加 12,149，新闻章内帧加 2,169，片尾章内帧加 25,919，即为全片帧号。

## 公开文件能重建什么

**字幕。** 旧底片的 70 句与 V8 外挂逐字节一致。第一步从各章 TSV 和总轴重新生成这 70 句，第二步按提供的原文和时码加入飞鸟段四句，原第 70 句顺延至第 74 句。编译器把结果写到各自脚本旁。下列命令在不改稿时可复得正式版字幕。

~~~sh
python3 -B brant/v8/subtitles/build.py --timeline v10/timeline.csv
python3 -B brant/v10/subtitles/build.py
cmp brant/v10/subtitles/film.srt v10/人生如梦-V10-1080p.srt
just check
~~~

**片头和工具史。** 制作环境为 Linux / WSL、Python 3.14、Node.js 26、FFmpeg 9.1。先安装系统字体、FFmpeg、just、Bash、util-linux 和 GNU patch。片头取 /usr/share/fonts/noto-cjk/ 下 NotoSerifCJK 系列 TTC 的 SC 字面，工具史还会找 /usr/share/fonts/liberation/。其他发行版可按安装位置调整路径。工具史命令用 npm 锁文件安装画布依赖。

~~~sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install numpy scipy pillow
just titles
just tools
sha256sum v2-rough-cut/v8/work/titles.mp4 v3-swarm/v3/swarm/v10/out/head.mp4
~~~

| 片段 | 全片帧范围 | 制作环境下的 SHA-256 |
| --- | --- | --- |
| 活字引文与片名 | [270, 465) | a733d34c8d2e2d3f0867b487ca1e3ab5c3a9e6c95f3608c66d9f0c6c8275de13 |
| 工具史首段 | [1029, 1269) | 442b549bf547b7b1ad2a4c8a54e81a7c9dba5b0b3d23670d9ea036d45ec5e228 |

字体、渲染库和编码器版本会影响像素与文件指纹。首段由 V7 画布应用 V10 的 scene.patch，再用词墙和 STMC 图集绘制。三个主笔和 27 支箭头在全片第 1,134 帧散开。整章其余 900 帧来自底片。[渲染脚本](../v3-swarm/v3/swarm/v10/build.sh) · [分段指纹](inputs.json)

**封面。** 推荐用[双比例投稿图](covers/sprout-safe-upload.jpg)。上传图为 16:9，向内收拢的两列文字可完整留在[居中裁出的 4:3 画面](covers/sprout-safe-home-4x3.jpg)里。[缩图对照](covers/sprout-safe-preview.png)包括两种尺寸。另有六张原幅 PNG、三张原帧 JPG、四字版和旧版眉心长草、ASS 图层与手机缩图。复取原帧和叠字要把同指纹 1080p 母版放在 v2-rough-cut/v10/out/ 下。生成时需要 PyAV、Pillow、FFmpeg 的 libass 和 Noto Sans CJK SC。双比例版另需 libjpeg-turbo 的 jpegtran。可直接对已有文件做离线校验。[各版与导出命令](covers/README.md)

## 有完整生产素材时合片

母版用了五首曲子。V9 B 已包含原有画面和声音，V10 总剪用三份本地原录音调整人声，重新接入五段高清画面，更新受影响的音频包。高清与 720p 评审片共用同一总轴。只备齐五首歌仍缺底片、章节和中间混音。[音乐和制作分工](publish/description.md) · [逐项文件名与指纹](local-inputs.sha256)

1. 把清单中 31 项文件放到所列相对路径。包括 V9 B 的两个 MP4、V9 水声对照与江声、V8 和 V9 的估计人声、混音和核验缓存、三份录音、五段画面和五份拟音。音源根目录为 local/assets/audio/。如需从更早版本重做声音，还要准备其余录音和伴奏及本地 UVR-MDX-NET-Voc_FT.onnx 权重。[早期音源记录](../v2-rough-cut/v9/inputs.json) · [分离脚本](../v2-rough-cut/v9/tracks.py)
2. 安装前述 Python 依赖及 PyAV、SoundFile、fontTools 和系统的 fontconfig（fc-match）。制作环境使用 PyAV 19.0.2、NumPy 2.6.0、Pillow 13.0.0，FFmpeg 需支持 H.264、AAC、ebur128、libass。额外的模型分离阶段需要 ONNX Runtime。
3. 执行下列命令。前置校验遇到缺件或指纹不符会列出文件并停止。重建会写入 v2-rough-cut/v10/work/ 与 v2-rough-cut/v10/out/，多轮编码及全片复核需要额外磁盘空间。

~~~sh
python3 -m pip install av soundfile fonttools
just assets
just build
~~~

总剪入口先运行 remix.py 和 bus10.py，再由 assemble10.py 依据闭合 GOP 边界接片和输出 SRT。最后 audit10.py 复核帧、音频、字幕和转场。已持有成片时可单独比对母版，路径换成自己的文件位置。

~~~sh
python3 v10/check.py --master v2-rough-cut/v10/out/人生如梦-V10-1080p.mp4
~~~

## 各镜头从哪里来

表中短编号是制作时的本地版本记录。公开仓库采用独立快照，直接打开各栏中的程序即可阅读。各章脚本使用相对路径。单独重绘时，在 v3-paper/v3/paper 下运行 python3 v10/make.py 和 python3 v10/audio.py，在 v2-human/v10/human 下运行 python3 build.py master。词潮在仓库根目录运行 bash v3-words/v3/words/v10.sh。各章都要先补齐旧片与下表中的输入，直接合片则以 31 项清单为准。

| 镜头与版本 | 代码及另需准备的素材 |
| --- | --- |
| 开场、幕间 0c7ad11 | [V8 开场](../v3-fall/v3/fall/v8/)用 Blender 5.3 EEVEE。V6 从 three/build.py 的骨架搭场景，V7 和 V8 逐代加载先前的 .blend。幕间取 V7。需要本地生成场景、渲染帧、拟音、画布和字体。[开场场景统计](../v3-fall/v3/fall/v8/reports/scene-health.json) |
| 片头与工具史 f236090 | [总剪片头与蒙太奇](../v2-rough-cut/v8/release.py)复用旧镜头。完整工具史还需 V7 原片与拟音。 |
| 新闻 85df4cd | [V10 排版与接片](../v3-paper/v3/paper/v10/make.py)依赖 V9 数学精排、旧画布、角色和纸张。在 v3-paper/v3/paper 下安装锁定的 npm 包，用 prepare.py 生成字体及纸张。社区轨道梗图署名「小脑袋的说明书」，首发链接待核。 |
| 词潮与六问 ea6f1df | [绘制与接片](../v3-words/v3/words/v10.sh)使用 C++20、Cairo、FreeType、ImageMagick、gsfonts、Noto CJK、指针及六张角色附件。附件位置见 [cast.sh](../v3-words/v3/words/cast.sh)。旧版画面、拟音、新闻灰烬尾帧与总混用于接片和复查。 |
| 人文 c6d277c | [V10 人文](../v2-human/v10/human/)复用 V9 画面与镜头表，另需本地梗图 local/meme.jpg、角色、纸张与字体。可用 [setup.sh](../v2-human/v3/human/coffee/setup.sh) 准备共用画布。V10 重绘 720 帧，其余 13,050 帧沿用旧底。 |
| 江月 dd16c52、片尾 9bf613c | [江月](../v2-finale/blender/finale/v6/)使用 Cycles。[片尾](../v2-joins/v9/credits/)复用前版渲染、制作现场画面、旧版工程与历史差异、字体及作者图形。旧版核验还会读取本地制作历史与原报告。WSL 调用 Windows Blender 的脚本按制作机器的 NVIDIA 型号与温度条件检查，暂存路径为 C:/rsrm-render，场景检查脚本需另备 local/inspect_blender_scene.py。[江月场景统计](../v2-finale/blender/finale/v6/master/scene-report.json) |
| 字幕 547c9b8、总剪 576f5ef | [字幕编译](../brant/v10/subtitles/build.py)与[总剪](../v2-rough-cut/v10/assemble10.py)直接读公开的 V8 字幕副本。V9 B 两份外挂与它同指纹。 |
| 发布资料 | [封面](covers/) d5b334b、5e88ea7、2c66ec1、05a5f8e，[章节](publish/chapters.txt) 75e89b5，[制作手记](publish/description.md) 04edb31。 |

资料表汇合 2727893、2c8820d 和 5d91ebe 的记录。同编号内容一致才合并。片中每段的实际取舍见 [V10 逐镜表](sources/)。其中 bc 编号指匿名评论样本，来源列给出相关投稿，无法从投稿链接直接定位到单条留言。历史章节脚本内的核验、旧试片回放和对照表还会引用生产机上的素材。私稿、对谈、原始评论库、截图、角色附件及音乐均未打包。
