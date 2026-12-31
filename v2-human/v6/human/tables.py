"""One chapter clock for the illustrated pages, inserts and supplemental captions."""

import csv
import json
from pathlib import Path

OUT = Path("out")
OUT.mkdir(exist_ok=True)
START = 11721
END = 11520
QUESTIONS = [
    "技术平权，还是赛博朋克？",
    "AI 会抢走我的工作吗？",
    "我们该学什么？",
    "我们为何创造？",
    "效率越高，为什么越累？",
    "我要怎样的幸福？",
]
# Reuse V5 plates that already have the right question, art and attribution.
REUSE = {
    "localQ": 960,
    "noteQ": 1140,
    "release": 1860,
    "memory": 1320,
    "cluster": 1500,
    "vase": 2790,
    "wait": 2970,
    "teach": 3150,
    "suno": 6210,
    "flash": 6390,
    "magi": 5850,
}


def stamp(f):
    seconds, ms = divmod(round(f * 1000 / 30), 1000)
    return f"00:{seconds//60:02}:{seconds%60:02},{ms:03}"


def table(name, head, rows):
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(head.split())
        writer.writerows(rows)


def prepare():
    shots = []
    for row in Path("pages.txt").read_text().splitlines():
        sec, q, kind, date, source, title, copy, answer, caption, key = row.split("|")
        question = QUESTIONS[int(q) - 1]
        shots.append(
            dict(
                start=int(sec) * 30,
                q=int(q),
                question=question,
                kind=kind,
                date=date,
                source=source,
                title=title,
                copy=copy,
                answer=answer,
                caption=caption,
                key=key,
                old=REUSE.get(kind),
            )
        )
    beats = []
    windows = []
    captions = []
    events = []
    for shot, stop in zip(shots, [s["start"] for s in shots[1:]] + [END]):
        start, kind = shot["start"], shot["kind"]
        shot["stop"] = stop
        assert stop > start and (shot["old"] is None or stop - start == 180)
        beats.append(
            (
                start,
                stop,
                stamp(start),
                kind,
                shot["date"] + " " + shot["source"],
                shot["title"],
                shot["copy"] + " " + shot["answer"],
            )
        )
        windows.append(
            (
                kind,
                start,
                stop,
                start + START,
                stop + START,
                stamp(start + START),
                shot["key"],
            )
        )
        caption = shot["caption"]
        if shot["q"] == 6:
            assert not caption and not shot["answer"] and not shot["copy"]
        if caption:
            a, b = start + 35, stop - 10
            assert len(caption) <= 18 and len(caption) * 30 / (b - a) <= 4.1, caption
            captions.append(
                f"{len(captions)+1}\n{stamp(a)} --> {stamp(b)}\n{caption}\n\n"
            )
        events.append(
            [
                shot[k]
                for k in (
                    "question",
                    "kind",
                    "start",
                    "stop",
                    "date",
                    "source",
                    "title",
                    "copy",
                    "answer",
                    "caption",
                    "key",
                )
            ]
        )
    assert [min(s["start"] for s in shots if s["q"] == i) for i in range(1, 7)] == [
        0,
        2520,
        4320,
        5760,
        8460,
        10080,
    ]
    assert len(set(s["kind"] for s in shots)) == len(shots)
    table("beats.csv", "入帧 出帧不含 时间 画法 出处 屏幕字 注记", beats)
    table(
        "windows.csv",
        "镜头 章内入 章内出不含 全片入 全片出不含 全片入点 来源键",
        windows,
    )
    table(
        "events.csv",
        "问题 镜头 入帧 出帧不含 日期 来源 标题 事件 反应或条件 补充字幕 来源键",
        events,
    )
    for name in ["master.srt", "human.srt"]:
        (OUT / name).write_text("".join(captions))
    (OUT / "shots.json").write_text(json.dumps(shots, ensure_ascii=False, indent=2))
    print(len(shots), "shots", len(captions), "captions", END, "frames")


if __name__ == "__main__":
    prepare()
