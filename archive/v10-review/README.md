# V10 画面和声音复核

[按工序查资料](../README.md) · [制作手册](../../AGENT.md)

高清片逐帧解码后，工具史、新闻、词潮、六问和人文与交件一致，分别覆盖 240、7,898、1,260、540、13,770 帧。与 V9 B 相比，高清变化 6,433 帧，评审片变化 7,535 帧。[逐帧结果](review/pictures.json) · [评审片画质](review/quality.csv)

[独立复核程序](review/)读取四份影片、外挂字幕和本地授权分轨。重跑时按[归档说明](../README.md)在独立副本准备输入，新的对照图、缓存和测量表会写入脚本目录。另有[星诗](review/hd-stars.csv)、[水声](review/hd-water.csv)、[主唱和响度](review/audio.json)与[AAC 尾部](review/aac-tail.json)可直接查看。
