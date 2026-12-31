# 接手《人生如梦》V10

[首页](README.md) · [协作约定 AGENTS.md](AGENTS.md) · [未来规划](ROADMAP.md) · [重建与环境](v10/rebuild.md) · [视觉指南](archive/visual-style.md) · [创作档案](archive/creative-notes.md) · [版本日志](CHANGELOG.md) · [旧样片](archive/README.md)

现行入口是根目录的 [justfile](justfile)。V10 以 V9 B 的两份影片为底，在五段画面和四段声音上做局部更新。旧目录名跟随制作轮次。开场取 V8，幕间取 V7，江月取 V6，片尾取 V9。早期 Remotion Studio 的十幕和预留的旁白只用于翻看旧稿。

## 先确认要修改的是什么

[母版](v10/master-video.json)长 16:03.967，28,919 帧，30 fps。f0 是首帧，f28918 是末帧。区间 [a,b) 包含 a，b 属于下一镜。以[总轴](v10/timeline.csv)定位，用[各章逐镜表](v10/sources/)找具体素材。稿件的十个跳转点取进入后首个整秒。精剪、声点和外挂按帧走。

- PTS 时基 1/30000 秒，显示帧 n 对应 n × 1000。首包 DTS 可为 −2000，核显示顺序时看 PTS。音乐和拟音统一为 48 kHz 双声道，每帧是 1,600 个立体声采样帧。全片每声道 46,270,400 样本。浮点总线为小端 float32，交错 L、R，一帧画面占 12,800 字节。
- 新闻章内 f1168 + 2169 = 全片 f3337，即 01:51.233，采样点 5,339,200。人文加 12149，江月与幕后加 25919。SRT 端点用 `round(n * 1000 / 30)` 毫秒，反算回帧核对。切音乐用样本点，保留帧间的细小偏移。
- 先确认工作树、版本和正在写入的文件。由一个组写自己的目录，交件附源版本、相对路径、入出帧、声轨起点、帧数、哈希和首尾参照。总剪收到后在独立副本验证，再出预览和两档母片。原始调查、个人录音、音乐、角色供图和验收母版只读。使用新分支或副本留住旧版代码与产物，重跑前尤其要保留旧 `out/`、`work/` 和锁定的媒体清单。

## 从公开 clone 起步

~~~sh
git clone https://github.com/pu-007/RenShengRuMeng.git
cd RenShengRuMeng
git status --short --branch
just check
~~~

离线检查只需 just、Python 3.11+。制作机为 Linux / WSL、Python 3.14、Node 26、FFmpeg 9.1、just 1.60。安装 FFmpeg 与 ffprobe，需 libx264、AAC、libass、ebur128。准备 Bash、flock、GNU patch、fontconfig、npm、Noto CJK 和 Liberation。字体查找位置见[环境说明](v10/rebuild.md)。生成画面和验收时用过 PyAV 19.0.2、NumPy 2.6.0、Pillow 13.0.0。封面还需 jpegtran。

~~~sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install numpy scipy pillow av soundfile fonttools
just titles
just tools
sha256sum v2-rough-cut/v8/work/titles.mp4 v3-swarm/v3/swarm/v10/out/head.mp4
~~~

活字片头占 [270,465)，195 帧，制作机指纹 a733d34c。工具史接头占 [1029,1269)，240 帧，442b549b。两个文件都是无声视频。在 30 fps 播放器逐帧看笔尖，或从工具史取局部 f119，输出到忽略目录。

~~~sh
mkdir -p work
ffmpeg -v error -i v3-swarm/v3/swarm/v10/out/head.mp4 -vf 'select=eq(n\,119)' -frames:v 1 -update 1 work/tool-119.png
~~~

## 31 项自备输入怎样放

[清单](v10/local-inputs.sha256)每行就是文件 SHA-256 和公开根目录下的路径。公开树把各工作区放成同名的并列目录。制片端用同级工作树，交接时按下表映射，勿把整棵生产树复制进公开历史。

| 路径 | 由谁提供，哪一步使用 |
|---|---|
| `local/assets/audio/` | 原音源库中获准使用的 Dylan MP3、孙燕姿人声版 M4A 和张震岳 MP3。仅供本机重混。 |
| `v2-rough-cut/v8/{work,out}` | 张震岳估计人声 WAV、R3 无损旧混音。 |
| `v2-rough-cut/v9/` | `delivery-B` 两档带曲影片，`delivery` 鲸落对照，`out` 两支 FLAC，`work` 的两个估计人声、三份 shaped、音乐、效果、总混和两个 water-B 缓存。 |
| `v3-swarm/v3/swarm/v10/out`、`v3-paper/v3/paper/out/v10` | head.mp4、news.mp4、foley.wav、typewriter.wav。工具史拟音沿用旧底。 |
| `v3-words/v3/words/out/v10`、`v2-human/v10/human/out` | words、questions 各一个 MP4 和一条独立拟音，human.mp4 与 chapter-foley.wav。 |
| `v2-finale/blender/finale/v6/delivery` | water.wav。总剪引用已经选定的水声 B。 |

在根目录运行 `just assets`。有文件不符时，对照版本和指纹找回原件。生产输入包括旧片的派生文件，单独准备歌曲无法补齐。字幕底稿随仓库提供。合片可跳过下节的重新绘制。若要从更早一轮重做，还需各组旧版画面、拟音、字体、角色、已获许可的原录音与伴奏、分离模型、场景及若干仅存生产机的检查脚本。[旧输入](v2-rough-cut/v9/inputs.json) · [交剪指纹](v10/inputs.json)

## 分章重绘与预览

以下制作端命令按脚本参数和交件记录整理。它们会调用外部输入，本轮归档没有重跑分章长渲、全片或混音。除特别说明，每组先回到仓库根再进入表中目录。输出默认在该组目录的 out 或 work。`/tmp/rsrm-121-render.lock` 在各组共享，Blender 还取 `/tmp/rsrm-blender-render.lock`。程序按外锁、内锁顺序持有，等前一个任务释放。切勿再套同名锁。单卡逐批跑，主机或显存检查失败先查占用，保留失败现场和原片。

**开场 270 帧。** [V8](v3-fall/v3/fall/v8/)依赖 V7 的 midnight-v007.blend、V7 拟音、上层锁定的 Canvas、另一组的 [preview.py](v2-finale/blender/finale/preview.py) 和自备 `local/inspect_blender_scene.py`。早期建景见[初始角色](v3-fall/v3/fall/three/build.py)。在 `v3-fall/v3/fall/v8` 依次执行 `python3 batch.py probe`、`python3 batch.py build`、`python3 batch.py wb 0 120 134 210`、`python3 batch.py look 0 113 118 120 134 210 269`。批处理传出片帧号，工程帧等于它减 30。检查侧面手掌、椅垫和眼镜再执行 `python3 sound.py`、`python3 roll.py`、`python3 finish.py`、`python3 finish.py --review`。EEVEE 64 采样留 16 位底，Canvas 读 motion.json，投影字源、给眼睛留空、加颗粒和暗角，输出 opening.mp4 和 opening.wav。roll 只在场景与拍摄脚本指纹相同时续拍。开场在 V10 的五段替换范围之外，改它要另建总剪区间。

**新闻 7,898 帧。** 在 `v3-paper/v3/paper` 用 `npm ci --ignore-scripts` 和 `python3 prepare.py` 生成 SC 字面与纸纹。准备 `out/v9/bsd/news.mp4`、V9 B 高清片、旧版画布、角色与 V7/V9 干声。运行 `python3 v10/make.py preview` 先看 `out/v10/names.mp4` 的 35 秒，再执行 `python3 v10/make.py`、`python3 v10/audio.py`。前者按窗口调用 Node 绘图和 FFmpeg 闭合 GOP 接片，后者另交两条 12,636,800 采样帧的干声。只在确认旧画块与代码一致时使用 `resume`。[分镜入口](v3-paper/v3/paper/v10/render.mjs) · [换月定位](v10/sources/months.csv)

**词潮与六问。** 需 C++20、make、pkg-config、Cairo、FreeType、ImageMagick、gsfonts、Noto CJK。按 [cast.sh](v3-words/v3/words/cast.sh) 放 `local/cast/{claude,gemini,chatgpt,grok,rice,box}.jpg`，必要时设 CAST_ROOT 和 CURSOR_DIR。备齐早期画面与拟音、新闻灰烬 f7897、V9 B、时间表和已生成的试听总线。在根目录运行 `bash v3-words/v3/words/v10.sh proof` 先看四段，再去掉 proof 生成 1260 帧词潮和 540 帧六问。A8 遮罩控制字符覆盖，字阵随轮廓移动。`audit` 复核，`audition` 只给已有预览换总线。中间的 210 帧幕间与 72 帧手机来自旧底。[字阵](v3-words/v3/words/typeset.hpp) · [工作流](v3-words/v3/words/v10.sh)

**人文 13,770 帧。** 在根目录 `bash v2-human/v3/human/coffee/setup.sh` 准备 Canvas。另备 `local/meme.jpg`、旧纸页和 V9 human/out 下的母版、shots.json、干声及角色。`remix.py hard` 产出试听所需的 hard-score.wav。在 `v2-human/v10/human` 运行 `python3 build.py` 检查静帧，`python3 build.py pilot` 生成 28 秒 preview.mp4，`python3 build.py master` 写 human.mp4。六块各 120 帧重新绘制，其余取 V9，声音单独交。[替换区间](v2-human/v10/human/build.py) · [生活三角](v2-human/v10/human/wheel.mjs)

**江月与幕后。** 在 `v2-finale` 用下列命令试拍，take 名必须空闲。原流程为 WSL 调 Windows Blender 5.3.1，单卡 RTX 5070 Ti Laptop、Cycles CUDA，暂存盘 `C:/rsrm-render`。移植时先对应设备、脚本和可写目录，保留温度和设备检查。`still` 建景并出 25% 预览，`frames` 的末参数含尾帧，精修每批最多六帧。

~~~sh
python3 blender/finale/v6/render.py v6repro still 480
python3 blender/finale/v6/render.py v6repro frames 258
python3 blender/finale/v6/render.py v6repro frames 480 485
python3 blender/finale/v6/render.py v6repro frames 714 720
~~~

补齐 480–720 后跑 `python3 blender/finale/v6/audit.py v6repro loop`、`python3 blender/finale/v6/encode.py v6repro loop`。补齐全段后将 loop 换为 jiangyue。底片 720 帧，另渲 f720 检查循环。AgX Medium High Contrast 后 RGB8 PNG 经 BT.709 转 yuv420p，母版 CRF 10，每 120 帧一个闭合 GOP。幕后用 f480–719 循环，加深蓝遮罩和文字。在 `v2-joins/v9/credits`，`python3 make.py draft` 先看排版，`python3 make.py render finish` 合成到 `out/master.mp4`。要备齐前版镜头、真实制作图、原始历史差异、署名字形与水尾。底片、题字、黑场、报幕总计 3,000 帧。[合成表](v10/sources/credits.csv) · [无字壁纸](v10/wallpapers/README.md)

## 五曲、拟音与水声

[旧底的分轨增益](v2-rough-cut/v9/out/gains.json)与[本轮人声提升](v2-rough-cut/v10/remix.py)分开读。表中增益施加在旧版已塑形的素材上。V10 从旧总线取回它们，只重算有变化的窗。各项单位 dB。

| 曲目 | 全片落点 | 旧分轨增益 | V10 中置增量 / 长句补偿 |
|---|---|---:|---|
| 方大同《总结》 | f270 首字起，沿用 R3 | +6.52 | 沿用旧混 |
| Bob Dylan《The Times They Are A-Changin’》 | [7565,11430)，保留前导，f7575 首拨 | +0.29 | +4.5 / −0.27 |
| 孙燕姿《我要的幸福》 | [12209,22934)，华纳音乐中国人声版 | +0.54 | +3 / −0.15 |
| 张震岳《很难》 | [22949,25306)，f24809 渐收 | +5.99 | +1.5 / −0.05 |
| 玉面小嫣然《在水一方》纯筝版 | 尾段素材从 f25919 对齐，实际筝声 [26789,28799) | +9.37 | 沿用旧混 |

早期用[本地 MDX 分离](v2-rough-cut/v8/separate.py)与[V9 读轨](v2-rough-cut/v9/tracks.py)，另需 ONNX Runtime 和已有的 `v2-rough-cut/v8/work/UVR-MDX-NET-Voc_FT.onnx`。V10 读取估计人声和旧立体声底，对左右平均的中置沿用衰减线，四阶 85 Hz 零相位高通，仅把提升部分等量送回两侧。按活跃声段 280–6000 Hz 的估计人声与伴奏比核增量。长句补偿按主段三秒短时响度中位数重新算。分离有串音，复核还要听齿音、口琴、低频与单声道。

[器乐接点](v2-rough-cut/v9/out/splices.json)落在 06:02.494、06:16.350，叠 9,120 样本即 190 ms。孙燕姿器乐回接在 10:03.381，叠 13,440 样本即 280 ms。人声增量在叠窗前退出，之后回来。f11430 抽声，下一帧落座。f12194 预约响，f12209 起歌。f22934 到下一首留 15 帧。f7977 星诗落笔时音乐包络 −7.5 dB、纸声幅度 8%，两侧渐变。

片头的 room、type、chair、breath 四路与 opening.wav 二选一。打字、纸声、落印按[动作帧](v3-fall/v3/fall/v8/cue.csv)及[新闻干声程序](v3-paper/v3/paper/v10/audio.py)定位。f25306 纸箱落水时主唱收净。[鲸落 B](v2-rough-cut/v9/whale_ab.py)取 water.wav 从 12.8 秒起的连续片段，幅度 0.12，200 ms 淡入，原江声进来后 750 ms 淡出轻水层。幕后已接水尾，重复叠会把接点推高。末四秒只留江声。

[bus10.py](v2-rough-cut/v10/bus10.py)取旧音乐和效果浮点文件，用二月封印 [3303,3405) 与三个人声区间替换。每侧借一秒让限制器进入相同状态，左右联动、四倍过采样，限制后再加 **0.20 dB**。AAC-LC 按 1024 样本一包，起点向前取整后保留前一包，终点向上取整。检查窗外包一致，再查解码后的波形。

## 合片、换镜头和调人声

生产输入就绪后在根目录执行 `just assets` 和 `just build`。后者含以下阶段。逐条调试时可以从变化处继续。

~~~sh
python3 -B v2-rough-cut/v10/remix.py
python3 -B v2-rough-cut/v10/bus10.py
python3 -B v2-rough-cut/v10/assemble10.py tools news words questions human
python3 -B v2-rough-cut/v10/assemble10.py captions brant/v10/subtitles/film.srt
python3 -B v2-rough-cut/v10/assemble10.py build
python3 -B v2-rough-cut/v10/audit10.py
python3 -B v10/check.py --master v2-rough-cut/v10/out/人生如梦-V10-1080p.mp4
~~~

[组装脚本](v2-rough-cut/v10/assemble10.py)检查 REELS、EXPECTED 和底片索引。[1029,1269)、[2169,10067)、[10067,11327)、[11609,12149)、[12149,25919) 各按闭合 GOP 查 IDR。工具史补齐 BT.709 原色、传递和矩阵后比解码像素。高清复用原 H.264 图像切片，评审版仅对受影响的 GOP 从高清重压并检查字节预算。输出在 `v2-rough-cut/v10/out`，高清为 `人生如梦-V10-1080p.mp4`，720p 为 `人生如梦-V10.mp4`，均配同名 SRT。上面最后一行只适合原定稿对片。

**例一，换一支工具史主笔。** 在新副本改 [ensemble.mjs](v3-swarm/v3/swarm/v10/ensemble.mjs)，执行 `just tools`，检查局部 f105、119、189、198，以及 f239 到底片 f1269。保持 240 帧、同一首个 IDR 和闭合 GOP。确认拟音原位且同帧后，记录新 head.mp4 哈希，在新版本清单与 EXPECTED 同步。已有其余四组 work 索引和声轨时，重做 `python3 -B v2-rough-cut/v10/assemble10.py tools`，再跑 build 与 audit10.py。缺索引则重做全部五组。若点按改了时间，另改拟音、总线替换窗和核验参照。镜长改变时要重排后续总轴、分章偏移、音乐窗、字幕、章节、截图和核验数据。

**例二，只调 Dylan 主唱。** 在新副本改 LIFT 的 dylan 项。先备齐其他两首 score 和五段画面索引，执行 `python3 -B v2-rough-cut/v10/remix.py dylan`、`python3 -B v2-rough-cut/v10/bus10.py`。有 V9 B 同名字幕时可执行 `python3 -B v2-rough-cut/v10/preview.py dylan` 比较等响度片段。核星诗低点、口琴叠窗、人声与伴奏比，重跑 assemble10.py build、audit10.py。画面切片和字幕应匹配旧版，另记两版音频和影片新哈希。任一例都先保留 V10 参照，再用新版本实测值做验收表。失败时回到保留的工作副本和输入清单，重做发生变化的 work 数据，避免混入上一轮的缓存。

## 交件前的核对

- 在根目录运行 `python3 -B brant/v8/subtitles/build.py --timeline v10/timeline.csv`、`python3 -B brant/v10/subtitles/build.py`，用 `cmp brant/v10/subtitles/film.srt v10/人生如梦-V10-1080p.srt` 和 `just check` 核原稿。先前 70 条按原位保留，中间插入四窗，原末条移到 74。改稿需连同编译源、时窗、组装断言和正式副本一起复核。
- 用 `ffprobe -v error -show_streams -of json` 后接文件名，核尺寸、帧率、时基、BT.709 三项、有限范围 yuv420p、AAC 48 kHz 双声道。再跑 `ffmpeg -v error -xerror -i 影片.mp4 -f null -` 全解码。按[独立复核路径](archive/README.md)查两版逐帧和 74 个字幕中点。换字体先用 fc-match 查实际字面，再看省略号、括号、字宽和行首标点。
- `ffmpeg -hide_banner -i 影片.mp4 -vn -af ebur128=peak=true -f null -` 看整段。程序门限为 −14 LUFS-I 上下 0.4 LU 以内，真峰 ≤ −1 dBTP，五曲主段短时中位极差 ≤ 1 LU。高清实测 −14.071 LUFS-I、−2.42 dBTP、LRA 4.50，评审 −14.114、−2.11、4.49。96 个声点里 95 个有声窗对总混零采样偏移，f12149 周围为静场。[声点表](v10/master-cuts.csv) · [复核数据](archive/v10-review/review/audio.json)
- 高清变化的编码切片 6,428 帧，独立解码像素差异 6,433 帧。评审片 7,535 帧像素变化。尾段 5,644 个 AAC 包与旧片一致，720p 从头顺解有 10,240 个样本帧微差，从 15:23 单独起解十秒则相同。定位误差时先确定在比字节、解码样本还是重新编码的画面。[AAC 复验](archive/v10-review/review/aac-tail.json) · [画面对照](archive/v10-review/review/pictures.json)
- 出版文字、封面、图集用[原图校验说明](v10/stills/README.md)和[封面脚本](v10/covers/README.md)核对。仓库只收审过的源、数据、公开图和说明。歌曲、分轨、含曲影片、账户配置、私稿与工作截图留在本地，第三方署名和使用限制见[许可](LICENSE)。
