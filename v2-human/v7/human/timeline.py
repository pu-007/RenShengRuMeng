"""The chapter edit is in frames. Full-film time comes from the assembly sheet."""

import csv
import json
from pathlib import Path

OUT = Path("out")
BASE = Path("../../v6/human/out")
SOL = Path("../../../langouste/research/v7/sources.csv")
EDIT = Path("../../../v2-rough-cut/v7/out/timeline.csv")
with EDIT.open(encoding="utf-8-sig") as f:
    CHAPTERS = {
        x["chapter"]: (int(x["in"]), int(x["out_exclusive"])) for x in csv.DictReader(f)
    }
OFFSET, LAST = CHAPTERS["human"]
POINTERS = {
    "engine": 52,
    "dsh": 32,
    "xqc": 45,
    "course": 45,
    "suno": 60,
    "student": 32,
    "sleep": 1,
    "idea": 1,
}
THEMES = ["呆毛发卡", "双向箭头", "问号", "点按手", "幽灵", "气球"]


def stamp(f):
    seconds, ms = divmod(round(1000 * f / 30), 1000)
    hours, seconds = divmod(seconds, 3600)
    return f"{hours:02}:{seconds//60:02}:{seconds%60:02},{ms:03}"


def read(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def table(name, header, data):
    with (OUT / (name + ".csv")).open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header.split())
        w.writerows(data)


def prepare():
    OUT.mkdir(exist_ok=True)
    prev = {}
    references = {}
    for base in [BASE, BASE / "meme-token"]:
        prev.update({x["镜头"]: list(x.values()) for x in read(base / "events.csv")})
        for x in read(base / "sources.csv"):
            rows = references.setdefault(x["来源键"], [])
            if list(x.values())[4:] not in rows:
                rows.append(list(x.values())[4:])
    for x in read(SOL):
        references[x["id"]] = [
            [x[k] for k in "claim_id date date_kind publisher url fact limit".split()]
        ]
    references["dsh"].append(
        [
            "",
            "2026-12-30",
            "项目自述",
            "DSH Go",
            "https://raw.githubusercontent.com/xian-Prototype/DSH-Go/main/README.md",
            "手机可运行本地引擎，亦可遥控电脑上的 DSH。客户端支持命令和文件修改。",
            "读文件、改代码、跑测试为本片绘制的任务示意。",
        ]
    )
    references["park"] = [
        [
            "",
            "",
            "作者供图",
            "词潮与人文",
            "../../../v3-words/v3/words/out/cast",
            "四位行人及鲸耳纸箱为作者供图，纸刻街景、鲸和漩涡由人文组绘制。",
            "公园戏剧动作。",
        ]
    ]
    questions = list(dict.fromkeys(x[0] for x in prev.values()))
    shots = []
    events = []
    sources = []
    windows = []
    beats = []
    cursors = []
    f = 0
    for line in Path("pages.txt").read_text().splitlines():
        sec, num, kind, *info = line.split("|")
        q = int(num)
        end = f + 30 * int(sec)
        question = questions[q - 1]
        if info:
            date, source, title, copy, answer, key = info
        else:
            date, source, title, copy, answer, _, key = prev[kind][4:]
        for ref in key.split():
            for record in references[ref]:
                sources.append([kind, f, end, ref, *record])
        start = f
        stop = end
        pointer = POINTERS.get(kind)
        if pointer is not None:
            a = f + pointer
            assert a + 86 <= end
            cursors.append(
                [
                    q,
                    THEMES[q - 1],
                    kind,
                    a,
                    a + 19,
                    a + 30,
                    a + 42,
                    a + 56,
                    a + 86,
                    OFFSET + a,
                    stamp(OFFSET + a),
                ]
            )
        reuse = (
            not info
            and not kind.startswith("pancake")
            and (q != 6 or kind in ("question", "ripple", "brush"))
        )
        module = (
            "park"
            if q == 6
            else (
                "pie"
                if kind.startswith("pancake")
                else "access" if q == 1 else "stories"
            )
        )
        shots.append(
            dict(
                module=module,
                q=q,
                kind=kind,
                start=start,
                stop=stop,
                question=question,
                date=date,
                source=source,
                title=title,
                copy=copy,
                answer=answer,
                key=key,
                pointer=pointer,
                reuse=reuse,
            )
        )
        events.append([question, kind, f, end, date, source, title, copy, answer, key])
        windows.append(
            [
                kind,
                f,
                end,
                f + OFFSET,
                end + OFFSET,
                stamp(f + OFFSET),
                stamp(end + OFFSET),
                key,
            ]
        )
        beats.append(
            [f, end, stamp(f), kind, date + " " + source, title, copy + " " + answer]
        )
        f = end
    assert f == LAST - OFFSET == 13770 and len({x["kind"] for x in shots}) == len(shots)
    assert [min(x["start"] for x in shots if x["q"] == q) for q in range(1, 7)] == [
        0,
        3600,
        5940,
        7380,
        10800,
        12150,
    ]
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
    table(
        "sources",
        "镜头 入帧 出帧不含 来源键 编号 日期 日期口径 归属 链接或路径 依据 限定",
        sources,
    )
    table("beats", "入帧 出帧不含 时间 画法 出处 屏幕字 注记", beats)
    table(
        "cursors",
        "题序 主题 镜头 指向 等待 点击 复位 淡出 全退不含 全片起帧 全片起点",
        cursors,
    )
    (OUT / "shots.json").write_text(json.dumps(shots, ensure_ascii=False, indent=2))
    print(len(shots), "shots", len(sources), "records", f, "frames")
    return shots


if __name__ == "__main__":
    prepare()
