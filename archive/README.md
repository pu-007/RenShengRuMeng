# 从十幕短片到三幕长片

[回到首页](../README.md) · [逐版改动](../CHANGELOG.md) · [主创想法](creative-notes.md) · [视觉拆解](visual-style.md) · [接手制作](../AGENT.md)

这里按制作顺序放样片和验证资料。找 V10 用[总轴](../v10/timeline.csv)和[交件清单](../v10/inputs.json)。版本号跟着制作轮次走，现行片头用 V8，江月用 V6，幕后用 V9。下文七位编号指向制片端历史，公开仓库从 [53f0997](https://github.com/pu-007/RenShengRuMeng/commit/53f09970db386b378d67110f66282486e2cb4715) 起另存。

## 早期画面可以单独试

初剪 `cb8dc7b` 用 Remotion 把十幕排在一条 5 分 50 秒的时间线上。这里保存它的[窗口转场](v1-v2/src/transitions/NightWindows.tsx)、[光点](v1-v2/src/components/Singularity.tsx)、[火种](v1-v2/blender/fire/build.py)、[工业机械](v1-v2/blender/industrial/build.py)和[奇点](v1-v2/blender/singularity/build.py)。Blender 三场共用 [stage.py](v1-v2/blender/stage.py)，旧版江月当时还用二维占位。

后来每个组都要先交一段可以单独看的样片。以下三个无声组件沿用早期 React 和 Remotion 锁文件。公开版新加了[共同入口](v1-v2/src/index.tsx)，裁去旧旁白、歌词层和无关分镜，只保留样片所需的提示和时序。旧新闻选择、标题和数字用于对照当时的设计，成片口径请查[正式逐镜表](../v10/sources/news.csv)。

| 样片 | 最初怎么画 | 成片去向 |
|---|---|---|
| [NewsYear](v1-v2/src/v2/news/FullYear.tsx) · 1756566 | 每月固定 300 帧，SVG 纹理用固定种子生成 | [报纸](../v3-paper/v3/paper/v10/)按新闻长短分配 44 窗 |
| [Chair](v1-v2/src/v2/vertigo/Chair.tsx) · 6672a5a | 剪影下坠，椅面到第 30 帧才压下 | [幕间](../v3-fall/v3/fall/v7/)和[开场](../v3-fall/v3/fall/v8/)各有一次落座 |
| [Room](v1-v2/src/v2/human/Room.tsx) | 桌面、手和按键，旁边是[手绘草图](v1-v2/src/v2/human/Sketch.tsx) | [人文](../v2-human/v10/human/)以预约开场，书房移到片头 |

在仓库根目录运行。Studio 需要 Node、npm 和本地浏览器。选择 NewsYear、Chair 或 Room，在时间尺上拖动。序章还需安装[活字片头的 Python 依赖和字体](../v10/rebuild.md)。

~~~sh
cd archive/v1-v2
npm ci --ignore-scripts --no-audit --no-fund
npm run check
python3 -B prologue/render.py --frames 0,150,240,1610 --out work/prologue/preview
npm run studio
~~~

[序章样片](v1-v2/prologue/shots.py)用剪影的模糊透明度近似高度，沿边缘打光。这一版从 `2c7ed88` 所在的序章树中选取，保留[初排的两张字卡与六问](v1-v2/prologue/storyboard.json)。V10 的工具史用[另一套画布](../v3-swarm/v3/swarm/v7/)。归档时核验过 TypeScript 和上面四帧的 PNG 输出。Studio 交互、旧混音和早期全片未重跑。

## 从交样到合片

| 阶段 | 可查的原件 | 制作时怎样用 |
|---|---|---|
| 资料与核查 | [事实](../content/claims.json) · [原始链接](../content/references.json) · [人文出处](../v10/sources/human.csv) | 四份调查先对照，数据、匿名转述、生活清单和新闻窗口分别复核。多个组维护的同一记录只存一次。 |
| V2 | [六段粗剪](v1-v2/rough-cut/build.py) · [七段初剪](v1-v2/first-pass/master.py) | 前者以 44.1 kHz、每帧 1470 采样接片，后者保留录制位置。这里只收编排源，原预剪、试音和录制提示留在制片端。历史临时目录映射为 `work/`。旧手机幕后方案、初剪审片意见可从[创作档案](creative-notes.md)追溯。 |
| V3–V5 | [联剪](../v2-rough-cut/v3/) · [补卡](../v2-rough-cut/v4/) · [分开处理声音和画面](../v2-rough-cut/v5/) | 开始按段进出帧接片，逐步替换演示卡和表演。 |
| V6–V8 | [V6 合成](../v2-rough-cut/v6/) · [V7 合成](../v2-rough-cut/v7/) · [V8 合成](../v2-rough-cut/v8/) | 无旁白版固定下来，江月、动效、音乐和字幕各自验收。[三维末景](../v2-finale/blender/finale/v6/)和[片头](../v3-fall/v3/fall/v8/)保留当版源码。 |
| V9 | [两张候选卡](v9/candidates/bsd/cards.mjs) · [正式精排](../v3-paper/v3/paper/v9/bsd/) · [水声 B](../v2-rough-cut/v9/water_b.py) | 候选脚本在新闻组工作目录调用画布，输出两张固定帧。正式版另算停留、翻动和灰烬。水声 B 成为下轮底片。 |
| V10 | [总剪](../v2-rough-cut/v10/) · [词潮和六问](../v3-words/v3/words/) · [片尾](../v2-joins/v9/credits/) · [字幕](../brant/v10/subtitles/) | 按五个画面区间交接。旧目录兼作当前程序的输入，保留原有相对层级。 |
| 定稿之后 | [十章与简介](../v10/publish/) · [封面](../v10/covers/README.md) · [九帧](../v10/stills/README.md) · [壁纸](../v10/wallpapers/README.md) | 时码、图像与字幕都以同一份 1080p 母版为准。 |

## 独立复核

按工序找原始时序和测量表。分章数据的第一帧为本章零点，带 film 或 global 的列用全片帧号。

| 工序 | 留下的对照资料 |
|---|---|
| 三维与群绘 | [开场 270 帧相机投影与关节](v10-review/v3-fall/motion.json) · [指针旧版和新版](v10-review/v3-swarm/compare-1.jpg) · [热点坐标和透明度](v10-review/v3-swarm/frames.csv) |
| 新闻 | [重绘和直拷区间](v10-review/v3-paper/cuts.csv) · [纸声](v10-review/v3-paper/foley.csv) · [按键采样点](v10-review/v3-paper/keys.csv) |
| 人文与江月 | [接点](v10-review/v2-human/bridges.csv) · [动作](v10-review/v2-human/actions.csv) · [拟音](v10-review/v2-human/sound.csv) · [重绘范围](v10-review/v2-human/conform.csv) · [生活三角](v10-review/v2-rough-cut/master-triangle.jpg) · [江岸精修前后](v10-review/v2-finale/bank-ab.png) |
| 总剪 | [历版同镜定位](v10-review/v2-rough-cut/history.csv) · [切口灰差](v10-review/v2-rough-cut/master-joins.csv) · [星诗包络](v10-review/v2-rough-cut/master-breath.csv) · [江水](v10-review/v2-rough-cut/master-water.csv) · [总线限制](v10-review/v2-rough-cut/bus.json) · [评审片音频](v10-review/v2-rough-cut/review-audio.json) · [视频](v10-review/v2-rough-cut/review-video.json) |

[解码比对](v10-review/review/pictures.json)记录两版逐帧差异，[声音](v10-review/review/audio.json)记录主唱拟合、声道与响度，[AAC 尾部](v10-review/review/aac-tail.json)对照从头解码与中途重启。[画质表](v10-review/review/quality.csv)和[星诗声点](v10-review/review/hd-stars.csv)能定位具体一帧。报告中的文件名改为公开树相对路径。

复核脚本按当时的输入锁定。先在另一份副本按[手册](../AGENT.md)配齐 31 项，并放好 V9 B 与 V10 的高清和评审片及四份同名外挂字幕。V9 B 字幕可用 [V8 版](../brant/v8/subtitles/film.srt)。另需系统 libxxhash.so、FFmpeg、PyAV、Pillow、NumPy 和 SciPy。进入 `archive/v10-review/review`，依次运行 `python3 common.py`、`python3 pictures.py`、`python3 pages.py`、`python3 sound.py`、`python3 details.py` 和 `python3 quality.py`。首次运行会生成指纹数组、画面对照和新的测量表，写入脚本目录。旧审片截图、内存缓存、私稿、调查底稿、带音乐的样片、孤立的工程二进制和本机历史保留在制作机。
