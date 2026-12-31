"""V8 human chapter: the edit stays on the relative clock, absolute positions follow the cut."""

import csv
import json
import shutil
from pathlib import Path

OUT = Path("out")
BASE = Path("../../v7/human/out")
EDIT = Path("../../../v2-rough-cut/v8/out/timeline.csv")


def read(file):
    with file.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def stamp(f):
    seconds, ms = divmod((f * 1000 + 15) // 30, 1000)
    return f"{seconds//3600:02}:{seconds//60%60:02}:{seconds%60:02},{ms:03}"


def table(name, fields, rows):
    with (OUT / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(fields.split())
        w.writerows(rows)


CHAPTERS = {x["chapter"]: (int(x["in"]), int(x["out_exclusive"])) for x in read(EDIT)}
OFFSET, LAST = CHAPTERS["human"]
THEMES = [3, 4, 5, 6, 7, 3]
# local start, target, actor, number of cooperating pointers; all positions are on the illustration side.
GESTURES = {
    "booking": (0, 1358, 519, "claude", 1),
    "engine": (43, 1512, 639, "", 1),
    "dsh": (64, 1352, 738, "", 1),
    "agents": (25, 1396, 572, "chatgpt", 1),
    "split": (28, 1544, 448, "", 3),
    "xqc": (35, 1488, 674, "", 2),
    "pencil": (27, 1544, 582, "gemini", 1),
    "course": (38, 1507, 662, "", 1),
    "lyrics": (23, 1447, 594, "grok", 1),
    "suno": (36, 1508, 600, "", 1),
    "student": (41, 1410, 715, "", 2),
    "lunch": (75, 1597, 546, "rice", 1),
    "sleep": (0, 1504, 736, "", 1),
    "idea": (0, 1500, 544, "box", 1),
}
BRIDGES = [
    ("teach", "agents", "手把手扶瓶，示教记录飞出，落成分工的方格", "纸片落桌"),
    ("editing", "pencil", "剪辑轨道抽成一根横线，铅笔顺着它写下 C", "划纸"),
    ("pancake3", "lyrics", "摊边的包饼纸翻面，杨先生在纸上填词", "翻纸"),
    ("choice", "lunch", "诗句的波形停一拍，两条细线落成午饭的筷子", "换气留白"),
    ("steps", "artwork", "脚印拐向湖边，变成画框里飞鹭的翅膀", "脚步"),
]
# Keep quotes, sources and individuals separate across the match cuts.
COPY = {
    "teach": ("「自强派」", "自己训练专用模型", "人带着机械臂抓，机器记下动作"),
    "agents": (
        "一件活，怎么分给 16 个助手？",
        "Carlini 让它们用 Rust 写 C 编译器",
        "撞上同一个错，改动会互相覆盖",
    ),
    "editing": (
        "被裁以后，他学起了剪辑",
        "这位前端投了简历，少有回音",
        "他还接了做 AI 短剧的兼职",
    ),
    "pencil": (
        "这回，换你动笔",
        "安徽建筑大学专升本，闭卷考 C 编程",
        "漏写一个符号，谁来报错？",
    ),
    "lyrics": (
        "写好的词，谁来唱？",
        "杨先生爱写词，不会编曲，也不会唱",
        "他请 AI 编曲、演唱",
    ),
    "choice": (
        "一句诗，在哪儿换气？",
        "柴西和有山先生在宁夏练《使至塞上》",
        "停一下，换口气，再念一遍",
    ),
    "lunch": (
        "吃饭时，能歇口气吗？",
        "研究者看到，有人午饭时想起工作",
        "顺手就给 AI 发了条指令",
    ),
    "steps": (
        "冯骥写下四件事",
        "好好睡觉、好好吃饭、好好运动、与人为善",
        "省下的时间，你想怎么过？",
    ),
    "engine": (
        "文件压小了，怎么跑？",
        "Strata 加载权重，另读 n-gram 表",
        "Codex 在这台电脑上跑了编程题",
    ),
    "student": (
        "玩家的评论，改了哪儿？",
        "高中生小哲定玩法，让 AI 写代码",
        "他自己试玩，照着评论调灵敏度",
    ),
}


def prepare():
    OUT.mkdir(exist_ok=True)
    shots = json.loads((BASE / "shots.json").read_text())
    cuts = {s["kind"]: s["start"] for s in shots}
    gestures = []
    cursors = []
    events = []
    beats = []
    windows = []
    bridges = []
    for prev, nxt, motif, foley in BRIDGES:
        f = cuts[nxt]
        bridges.append(
            [prev, nxt, f - 45, f, f + 45, OFFSET + f, stamp(OFFSET + f), motif, foley]
        )
    for s in shots:
        k = s["kind"]
        q = s["q"]
        a = s["start"]
        b = s["stop"]
        assert s["pointer"] is None or k in GESTURES
        s.pop("pointer")
        s.pop("reuse")
        s.pop("module")
        s["replace"] = k in GESTURES or k in COPY or k == "pancake3" or k == "artwork"
        s["theme"] = THEMES[q - 1]
        if k in COPY:
            s["title"], s["copy"], s["answer"] = COPY[k]
        if k in GESTURES:
            start, x, y, actor, count = GESTURES[k]
            s["action"] = dict(start=start, x=x, y=y, actor=actor, count=count)
            p = a + start
            assert p + 84 + 5 * (count - 1) <= b
            cursors.append(
                [
                    q,
                    "STMC " + str(s["theme"]),
                    k,
                    p,
                    p + 31,
                    p + 45,
                    p + 51,
                    p + 72,
                    p + 84 + 5 * (count - 1),
                    OFFSET + p,
                    stamp(OFFSET + p),
                ]
            )
            gestures.append(
                [
                    k,
                    s["theme"],
                    p,
                    p + 14,
                    p + 31,
                    p + 45,
                    p + 51,
                    p + 57,
                    p + 84 + 5 * (count - 1),
                    count,
                    actor,
                    p + 56 if actor else "",
                    p + 68 if actor else "",
                    x,
                    y,
                ]
            )
        events.append(
            [
                s["question"],
                k,
                a,
                b,
                s["date"],
                s["source"],
                s["title"],
                s["copy"],
                s["answer"],
                s["key"],
            ]
        )
        windows.append(
            [
                k,
                a,
                b,
                OFFSET + a,
                OFFSET + b,
                stamp(OFFSET + a),
                stamp(OFFSET + b),
                s["key"],
            ]
        )
        beats.append(
            [
                a,
                b,
                stamp(a),
                k,
                s["date"] + " " + s["source"],
                s["title"],
                s["copy"] + " " + s["answer"],
            ]
        )
    assert LAST - OFFSET == shots[-1]["stop"] == 13770
    assert [x[3] for x in bridges] == [3600, 5940, 7380, 10800, 12150]
    table(
        "events",
        "问题 镜头 入帧 出帧不含 日期 来源 标题 事件 反应或条件 来源键",
        events,
    )
    table(
        "windows",
        "镜头 章内入 章内出不含 全片入 全片出不含 全片入点 全片出点 来源键",
        windows,
    )
    table("beats", "入帧 出帧不含 时间 画法 出处 屏幕字 注记", beats)
    table(
        "cursors",
        "题序 主题 镜头 指向 等待 点击 复位 淡出 全退不含 全片起帧 全片起点",
        cursors,
    )
    table(
        "actions",
        "镜头 套系 指向 后台 等待 点按 复位 回指 全退不含 光标数 角色 首跳峰 次跳峰 热点X 热点Y",
        gestures,
    )
    table(
        "bridges", "出镜 入镜 起帧 接点 止帧不含 全片接点 时间 画面接力 拟音", bridges
    )
    shutil.copyfile(BASE / "sources.csv", OUT / "sources.csv")
    (OUT / "shots.json").write_text(json.dumps(shots, ensure_ascii=False, indent=2))
    print(
        len(shots),
        "shots",
        sum(s["replace"] for s in shots),
        "new",
        len(gestures),
        "actions",
    )
    return shots


if __name__ == "__main__":
    prepare()
