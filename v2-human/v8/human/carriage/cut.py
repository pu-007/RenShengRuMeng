"""Equally timed replacement. Run from v8/human, keeping d91e15d's out intact."""

import csv
import fcntl
import json
import os
import shutil
import subprocess as sp
import sys
from contextlib import contextmanager
from pathlib import Path

BASE = Path("out")
OUT = Path("carriage/out")
OUT.mkdir(exist_ok=True)
START = 6300
END = 6480
TIMELINE = Path("../../../v2-rough-cut/v8/out/timeline.csv")


@contextmanager
def batch():
    with open("/tmp/rsrm-121-render.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def read(file):
    with file.open(encoding="utf-8-sig") as f:
        return list(csv.reader(f))


def write(name, rows):
    with (OUT / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)


def table(name, replace):
    rows = read(BASE / (name + ".csv"))
    (where,) = [i for i, row in enumerate(rows) if "booklet" in row]
    rows[where : where + 1] = replace(rows[where])
    write(name, rows)


def insert(name, by, entry):
    rows = read(BASE / (name + ".csv"))
    rows.append(entry)
    write(name, rows[:1] + sorted(rows[1:], key=lambda row: int(row[by])))


def tables():
    assert ["human", "12149", "25919"] in read(TIMELINE)
    shots = json.loads((BASE / "shots.json").read_text())
    (old,) = [s for s in shots if s["kind"] == "booklet"]
    assert (old["start"], old["stop"], old["theme"]) == (START, END, 5)
    title = "马车制造专业的毕业照"
    copy = "有人听说，汽车已经发明了"
    answer = "学过的东西，哪些还用得上？"
    date = "12.25 报道"
    source = "广州高三作文题 · 题意转述"
    byline = "据《中国青年报》报道 · 21 财经转载"
    x, y = 1644, 293
    old.update(
        kind="carriage",
        title=title,
        copy=copy,
        answer=answer,
        date=date,
        source=source,
        byline=byline,
        key="c-055",
        replace=True,
        action=dict(start=0, x=x, y=y, actor="", count=1),
    )
    (OUT / "shots.json").write_text(json.dumps(shots, ensure_ascii=False, indent=2))
    table(
        "events",
        lambda r: [
            [r[0], "carriage", START, END, date, source, title, copy, answer, "c-055"]
        ],
    )
    table("windows", lambda r: [["carriage", *r[1:-1], "c-055"]])
    table(
        "beats",
        lambda r: [
            [
                *r[:3],
                "carriage",
                date + " " + source,
                title,
                copy + " " + answer + " · " + byline,
            ]
        ],
    )
    table(
        "sources",
        lambda r: [
            [
                "carriage",
                START,
                END,
                "c-055",
                "c-055",
                "2026-12-25",
                "报道日 09:29",
                "21 财经转载中国青年报，文中引都市快报核实",
                "https://m.21jingji.com/article/20261225/herald/682e1458f22b05aaa01e1ae9d37d0fb9.html",
                "报道据截图描述，马车制造专业学生正在拍毕业合影，一人听说汽车已经发明。题图据报道出自广州市高三年级调研测试语文卷。",
                "日期取报道日，考试确日和教育部门原卷待核。题意转述，画面原创示意，片中追问由本片提出。",
            ],
            [
                "carriage",
                START,
                END,
                "c-055",
                "r-051",
                "2026-12-27",
                "报道日 11:57",
                "封面新闻 · 马晓玉、杨旭斌",
                "https://www.thecover.cn/news/7JSswaZz4cOH90qSdq8Jkw==",
                "报道依据流传的漫画截图，提到毕业合影、气泡里汽车已发明的消息及据此作文的要求。",
                "12 月 25 日也是文中受访教师谈话日期。画中人物、场景和车辆均属题设示意。",
            ],
        ],
    )
    insert(
        "actions",
        2,
        [
            "carriage",
            5,
            6300,
            6310,
            6321,
            6330,
            6336,
            6342,
            6369,
            1,
            "",
            "",
            "",
            x,
            y,
        ],
    )
    insert(
        "cursors",
        3,
        [
            3,
            "STMC 5",
            "carriage",
            6300,
            6321,
            6330,
            6336,
            6357,
            6369,
            18449,
            "00:10:14,967",
        ],
    )
    insert("sound", 0, [6330, "carriage", "原轨短响对齐按下"])
    shutil.copyfile(BASE / "bridges.csv", OUT / "bridges.csv")
    write(
        "reading",
        [
            [
                "画面",
                "章内入",
                "章内出不含",
                "全片入",
                "全片出不含",
                "全片入点",
                "全片出点",
                "足量显示秒数",
            ],
            [title, 6300, 6480, 18449, 18629, "00:10:14,967", "00:10:20,967", 6],
            [copy, 6336, 6480, 18485, 18629, "00:10:16,167", "00:10:20,967", 4.8],
            [answer, 6372, 6480, 18521, 18629, "00:10:17,367", "00:10:20,967", 3.6],
        ],
    )
    return shots


ff = [
    "ffmpeg",
    "-y",
    "-v",
    "error",
    "-xerror",
    "-nostdin",
    "-threads",
    "2",
    "-filter_threads",
    "2",
]


def render():
    tmp = OUT / "carriage.tmp.mp4"
    with batch(), sp.Popen(["node", "carriage/draw.mjs"], stdout=sp.PIPE) as p:
        sp.run(
            [
                *ff,
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgba",
                "-s",
                "1920x1080",
                "-framerate",
                "30",
                "-i",
                "-",
                "-an",
                "-c:v",
                "libx264",
                "-bf",
                "0",
                "-threads",
                "3",
                "-preset",
                "veryfast",
                "-crf",
                "14",
                "-pix_fmt",
                "yuv420p",
                "-g",
                "90",
                tmp,
            ],
            stdin=p.stdout,
            check=True,
        )
        if p.wait():
            raise RuntimeError("canvas renderer failed")
    tmp.replace(OUT / "carriage.mp4")


def assemble(shots):
    clips = []
    paths = (BASE / "clips.txt").read_text().splitlines()
    for shot, row in zip(shots, paths, strict=True):
        source = BASE / row.split()[1]
        if shot["kind"] == "carriage":
            assert source.name.startswith("booklet-")
            source = OUT / "carriage.mp4"
        assert source.exists()
        clips.append((shot, "file " + os.path.relpath(source, OUT) + chr(10)))
    for name, a, b in [
        ("preview", 6120, 6660),
        ("q3", 5940, 7380),
        ("human", 0, 13770),
    ]:
        listing = OUT / (name + ".txt")
        listing.write_text(
            "".join(row for shot, row in clips if a <= shot["start"] < b)
        )
        tmp = OUT / (name + ".tmp.mp4")
        with batch():
            sp.run(
                [
                    *ff,
                    "-f",
                    "concat",
                    "-safe",
                    "0",
                    "-i",
                    listing,
                    "-an",
                    "-c:v",
                    "copy",
                    "-movflags",
                    "+faststart",
                    tmp,
                ],
                check=True,
            )
            tmp.replace(OUT / (name + ".mp4"))
        print(name, a, b, flush=True)


if __name__ == "__main__":
    shots = tables()
    if "--proof" in sys.argv:
        with batch():
            sp.run(["node", "carriage/draw.mjs", "proof"], check=True)
    elif "--tables" not in sys.argv:
        render()
        assemble(shots)
