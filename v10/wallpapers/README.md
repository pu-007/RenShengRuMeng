# 江月、云山、舟火

[回到首页](../../README.md) · [九张剧照](../stills/README.md) · [场景与相机](../../v2-finale/blender/finale/v6/scene.py) · [视觉指南](../../archive/visual-style.md)

![江月、云山、舟火三幅无字壁纸对照](preview.jpg)

| 按构图下载 ZIP | 对应成片时刻 | 全片帧 | 三维底片 |
|---|---|---:|---:|
| [江月 · 片尾最后的大全景](https://github.com/pu-007/RenShengRuMeng/releases/download/v10-gallery/01-jiangyue.zip) | 16:02.933 | 28888 | 659 |
| [云山 · 镜头升到山间](https://github.com/pu-007/RenShengRuMeng/releases/download/v10-gallery/02-yunshan.zip) | 14:35.633 | 26269 | 350 |
| [舟火 · 月轮还在画外](https://github.com/pu-007/RenShengRuMeng/releases/download/v10-gallery/03-zhouhuo.zip) | 14:32.567 | 26177 | 258 |

每包有一张 JPEG 预览，`originals/` 里是影片制作时的 1920 × 1080 RGB 8 位无字底片，另有 3840 × 2160、2560 × 1440、1920 × 1080 三张 RGB 16 位 PNG。桌面用图可以直接挑对应分辨率。4K 来自原机位的 Blender 5.3.1 Cycles CUDA 单帧重渲，自适应 32–128 样本，OpenImageDenoise 降噪，AgX Medium High Contrast。两张小图在线性 RGB 下用 Lanczos 缩小，再转回 sRGB。

[第九图](https://github.com/pu-007/RenShengRuMeng/releases/download/v10-gallery/v10-09-f26398.png) 取自 14:39.933，镜头刚要停下。壁纸《江月》取片尾署名消失、画面将暗未暗的瞬间。幕后从全片 f26789 开始循环底片的 [480,720)，所以 f28888 落在 480 + (28888 − 26789) mod 240 = 659。移除署名段 39% 的深蓝遮罩，便能看清山脚和舟影。

公开 PNG 去除了渲染器写入的路径等元数据，保留位深、色彩信息和压缩像素数据。先用[附件指纹](../stills/release.sha256)核对分包，再在解压目录放入[包内文件校验表](SHA256SUMS)，执行 `sha256sum --check --ignore-missing SHA256SUMS`，每包应列出五个通过项。

Zion Pu（ZP）与 AI 团队共同制作。原创画面采用 [CC BY-NC-SA 4.0](../../LICENSE)。
