# 用一支笔把三维场景、活字和江水接起来

[全片制作](../README.md) · [操作与复验](../AGENT.md) · [版本归档](README.md) · [九张剧照](../v10/stills/README.md)

先决定观众此刻要看哪里。片头看眼睛，报纸上看笔尖，结尾看船灯。让这个点先动，等人跟上了，周围才跟着变。下列位置用 1920 × 1080 画面、左上原点、30 fps 表示。换画幅时先重排版心和摄影机，字高与线宽再按目标尺寸试。

## 00:00–00:09 · 先让人失去支撑

[![爆鸣前后的表情](../v10/covers/thumbs/01-opening.png)](../v10/covers/01-opening.png)

[侧面全身 f123](../v10/covers/06-chair.png) · [布景与表情](../v3-fall/v3/fall/v8/build.py) · [屏幕字效](../v3-fall/v3/fall/v8/grade.mjs) · [声音分镜](../v3-fall/v3/fall/v8/cue.csv)

先把脚、髋、椅面和掌根在侧面摆准。Blender 工程帧 −30 才是成片 f0。远处楼房分三层冷蓝，近处阳台多一层栏杆和晾衣，暖窗只点几扇。摄影机从约 42 mm 变到 39 mm，焦点从窗外挪向双眼和屏幕之间。窗框与远楼的相对位移会告诉人房间有多深。换布景可以换成工位或车厢，保留前、中、远三层和一处照亮脸的光源。

f113 闭眼，f118 爆鸣，f120 硬切到固定的 32.7 mm 全身机位。f126 手离支点，f133 空一帧，f134 才触椅。f137 坐垫压下 36 mm，f150 椅背后仰 14°，八帧后回到 8°。眼镜迟到 f175 才滑。近景收至 48 mm 后停住，肩线、眼皮和嘴形接着动，衣袖随肩上提，腰和袖口固定。f210 开始长叹，最后十帧听房间底噪。换角色先看这几个姿势，再补中间帧。

在[片头目录](../v3-fall/v3/fall/v8/)先用工作台看 f0、120、134、210，再做 EEVEE 试光。正式底片 64 采样、RGB 16 位。逐帧投影显示器位置和人体控制点到 `out/motion.json`，8 位 Canvas 以投影点为喷字源，按距离和景别减淡遮脸文字，再叠颗粒和暗角。若字漂出屏幕，先检查 −30 帧偏移。缩到 480 × 270，头顶、鞋底、手腕和椅座应同时读得清。换到下一首音乐时，把第一拍放在 f270 的第一枚活字上。

## 00:09–01:13 · 手稿怎样绕开弓身

[活字](../v2-rough-cut/v8/letterpress.py) · [弓钻与手](../v3-swarm/v3/swarm/carving.mjs) · [正文绕排](../v3-swarm/v3/swarm/swarm.mjs) · [纸纹](../v3-paper/v3/paper/prepare.py) · [图一炉火与飞轮](https://github.com/pu-007/RenShengRuMeng/releases/download/v10-gallery/v10-01-f1533.png)

先用 `just titles` 看两行引文。每字相隔 3 帧，第二行晚 27 帧，126 px 的 Noto Serif CJK Black 字形从下方 7 px 处落下，第四字下横线随后伸展。若文案换长，先改行首、字距和读完后的停留，再找落字声。

纸面底色 RGB (239,222,183)，随机种子 202602，在 4、19、48、320 px 四档噪声上叠 36,000 根纤维。固定纸纹让小字移动时背景安静。画面里的红色负责指示动作，蓝色给图和线，黑色留给读得最久的正文。换新闻内容时先只排一栏，日期、来源与结论同屏看一遍。

**Pretext 的作用。** 早期设计参考 Cheng Lou 的 Pretext，希望文字能按每行剩余宽度跟着物件走。查过交件锁文件和调用点，成片里没有引入 Pretext 包。工具史的 `reflow(t)` 先按九个汉字排，左边 x142，首行基线 y432，字高 34。每行用 `414 + abs(560 − y)² / 142` 近似弓缘，向左留 61 px，5.85–6.46 秒过渡到新行宽，行首若会出现逗号或句号就让上一行多收一个字。报纸的混排用 `measureText` 量宽，词潮用 Cairo / FreeType 量字形和路径。替换成杯子或人物时可从每行的遮罩求最左边界，再算这一行装几个字。保证最窄行至少能放一个字，按目标字体重测标点和中英文宽度。[Pretext](https://chenglou.me/pretext/) · [报纸画布](../v3-paper/v3/paper/year/desk.mjs) · [工具画布](../v3-swarm/v3/swarm/press.mjs) · [字形边界](../v3-words/v3/words/margins.hpp)

## 00:37.800、02:25、08:51.900 · Swarm Cursor 的三个层次

[![斜向的放映胶片](../v10/covers/thumbs/04-sora.png)](../v10/covers/04-sora.png)

[工具史三支主笔](../v3-swarm/v3/swarm/v10/ensemble.mjs) · [新闻的落点](../v3-paper/v3/paper/v10/swarm.mjs) · [人文分工](../v2-human/v10/human/swarm.mjs) · [动作参考 Swarm Cursors](https://github.com/DhvanilPatel/swarm-cursors)

1. 先定主笔的任务。工具史 f1125 回车，等 9 帧，红箭头从 (1419,549) 分开。金白星拉横线，绿叶选字，蓝水滴绕刻度圆滑到弓梢。三枚 STMC 3、4、6 原图都是 128 px 方形，热点 (16,16)，实墨高 88、109、107 px，缩放取 81 除以对应墨高，最高不透明度 0.98。按下时缩小一成，笔尖位置固定。
2. 再给普通箭头分活。三十个目标分七批，余下 27 支用七点轮廓，纸色描边后填墨。新闻用 `#332e29`、`#234952`、`#75382c`，高度循环 30、34、38、42 px。普通箭头先画到独立图层，再以 0.48 合成一次，防止交叠时抢眼。工具史向前回取九帧走线，近端粗、远端淡。新闻笔尖先吸附约 3.4 帧才下笔。编译器分工用 3 + 13，代码肖像用 3 + 42，数量跟着目标点走。
3. 让观众看动作的结果。新闻 11 次换月，报头和日期同帧换，旧物件可以跨过切口。胶片向右上方走，片孔和翼尖同向。二月 f3337 盖印，印声峰值在前半帧，随后两侧揭纸。04:24.500 起，118 个星点分三排，f7977 落笔时音乐压 7.5 dB，纸声留 8%。验收时把画面停在笔尖刚落下的一帧，若指向空白，先校热点，再改曲线。[换页表](../v10/sources/months.csv) · [胶片](../v3-paper/v3/paper/v10/film.mjs) · [星诗](../v3-paper/v3/paper/v10/sky.mjs)

[V9 和 V10 的五个动作对照](v10-review/v3-swarm/compare-1.jpg) · [笔尖坐标与透明度](v10-review/v3-swarm/frames.csv)

最小试做用 `just tools`。程序把补丁打到暂存副本，改笔触要改 `ensemble.mjs` 或 [scene.patch](../v3-swarm/v3/swarm/v10/scene.patch)。对比局部 f105、119、149、189、198，看分散、吸附、弓梢和交回旧稿时有无跳点。

## 05:36–06:45 · 让字变成花、眼睛和人

[![f10616 字符玫瑰](../v10/covers/thumbs/02-rose.png)](https://github.com/pu-007/RenShengRuMeng/releases/download/v10-gallery/v10-05-f10616.png)

[字阵](../v3-words/v3/words/typeset.hpp) · [人物遮罩](../v3-words/v3/words/portraits.hpp) · [眼睛位置](../v3-words/v3/words/eyes.json) · [真实出帧表](../v10/sources/words.csv)

这朵 ASCII 玫瑰里也有汉字。C++ 先按线长、椭圆弧长和字号放置字符，把位置、字号、颜色存成一组。再给不同长度的花瓣、眼睑、侧脸分配比例索引，让同一个字沿路线过去。轮廓点不等量时要压掉重合的墨迹。局部 f427 三笔相隔两帧写出 Swarm，f442 排完，f455 起散开。左右各 15 支箭头描花，在 f549 留下九宫格正中那一帧，下一帧开始散成眼睛。替换为另一件物品时先只画轮廓，缩到 384 × 216 认得出来再加字。

人物用自备授权图。先备齐[六张输入](../v3-words/v3/words/cast.sh)，用 [cut.cpp](../v3-words/v3/words/cut.cpp) 处理轮廓，标眼睛位置。Cairo 的 A8 遮罩控制笔画覆盖，按字宽调字号，颜色和密度随原图变化。主笔依次去手掌、木马、碗和纸箱。检查瞳孔、指尖和箱沿有没有糊成一团，衣褶中的细字回原尺寸看。f11216 箱沿变成手机边框，结尾 170 支放射箭头汇到夜窗 (1449,318)。六问桥给题面留中心空白，副笔晚五帧，到每问局部 f56 双笔退净。[九图人物对照](../v10/stills/README.md) · [题面时序](../v10/sources/return.csv)

## 14:23.967–16:03.967 · 江面留一点动静

[![三种构图](../v10/wallpapers/preview.jpg)](../v10/wallpapers/README.md)

[基础场景](../v2-finale/blender/finale/build.py) · [相机与波纹](../v2-finale/blender/finale/v6/scene.py) · [河岸、雾与材质](../v2-finale/blender/finale/v6/shore.py) · [渲染入口](../v2-finale/blender/finale/v6/render.py)

[岸线细节对照](v10-review/v2-finale/bank-ab.png)上半张是组装版，下半张是精修版，同取局部 f480。开场的光从显示器里冲出来，末景的光在水里。前一镜落叶触水，圆心 (960,670)。把首帧三圈波纹投到三维江面上，固定投影，摄影机离开后水纹还留在水面。用米作单位，Z 向上。先搭月路、地平线和小舟的剪影，在画面左上给题字留空。月光用能量 2.8 的掠射太阳灯，舟灯随船，暖色 `#ff8c35`，功率 61，半径 0.19。近岸放碎岩、湿石和树冠，六道石滩从 185 米排到 1090 米。近岸暗，远岸让两层薄雾拉开深浅。水面粗糙度 0.024，长波托起月路，短波把灯影打散。换季节时先试雾色和船灯亮度，缩图里灯影仍要能和月路分开。

`rise = ease((f − 42) / 438)`。相机从近水的 0.64 米升至 5.58 米，同时沿 Y 退 2.3 米，50 mm 放宽到 35 mm。到局部 f480 停住机位，水、舟、云雾按 240 帧一圈继续走。先试 f0、258、350、480、659，检查岸边的遮挡和空处。再对 f719 → 480 和额外 f720 → 480。制片时前一对平均灰差 0.6165/255，后一对最大差 1/255。若水面闪，先查随机种子、降噪和运动相位。

Cycles 精修版用 32–128 自适应采样，阈值 0.009，Blackman–Harris 宽 1.35，固定种子，OIDN 同时读颜色、反照率、法线。AgX Medium High Contrast 后出 1080p RGB8 底片。片尾另加深蓝遮罩和署名。做壁纸时回到三维场景，选相同帧，设 3840 × 2160、100%、RGB16，去掉报幕合成层。生产脚本里的 `still` 是四分之一尺寸的构图预览。桌面成品和原生底片见[分包](../v10/wallpapers/README.md)，复用命令见[手册](../AGENT.md)。

## 换一部片时保留署名

指针图集改编自 Sam Toki Mouse Cursors 3–7，© 2022 SAM TOKI STUDIO。提取为透明帧，另做点按、回弹和群绘。复用时保留作者、来源、变更和 CC BY-NC-SA 3.0，商业场景需另行取得相应授权。JetBrains Mono 随附 OFL 1.1。Noto CJK、Liberation、gsfonts 等按各自发行包许可使用。人物供图需自行取得使用权。[图集清单](../v2-human/v8/human/out/cursors/manifest.json) · [指针来源](https://github.com/SamToki/Sam-Toki-Mouse-Cursors) · [许可](https://creativecommons.org/licenses/by-nc-sa/3.0/) · [字体许可](../v2-joins/assets/fonts/jetbrains-mono/OFL.txt) · [项目许可](../LICENSE)
