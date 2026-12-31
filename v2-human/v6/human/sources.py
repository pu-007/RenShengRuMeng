"""Index the original source rows for each frame range, including the reused plates."""

import csv
import json
from pathlib import Path
from tables import OUT, table

SOL = Path("../../../langouste/research/v6/sources.csv")
V5 = Path("../../../content/claims.json")
news = {
    "wang": "metro",
    "limits": "access answer",
    "boycott": "objection",
    "desktop": "desktop desktop-report",
    "ada": "ada apply vase",
    "wait": "wait",
    "agents": "agents",
    "github": "github-pr",
    "outage": "github-outage",
    "legacy": "cobol",
    "draft": "plans",
    "records": "files",
    "backend": "backend",
    "front": "front",
    "editing": "editing",
    "written": "c-exam",
    "offline": "c-lab",
    "textbook": "c-book",
    "fudan": "c-list",
    "exam": "exam-title",
    "lyrics": "writer",
    "select": "producer",
    "bridge": "scroll",
    "camera": "photo",
    "studio": "studio",
    "face": "license",
    "drama": "settlement face",
    "food": "food",
    "flood": "dramas",
    "poem": "recite",
    "lunch": "lunch",
    "price": "tariff",
    "poll": "survey anxiety",
    "rest": "schedule",
    "habits": "list",
    "jokeAI": "wait",
    "feng": "rest",
}
reused = {
    "qwen": [117, 118, 119, 120],
    "release": [125, 126, 127, 128],
    "memory": [129, 130],
    "cluster": [131, 132],
    "suno": [110],
    "flash": [111, 112, 113, 114],
    "magi": [105],
}
editorial = {
    "wait": ("本片戏称，等模型升级后试抓。", "片中戏称"),
    "teach": (
        "本片设想，示教动作参考 ALOHA 项目。",
        "https://tonyzhaozh.github.io/aloha/",
    ),
    "example": (
        "本片自拟换元练习，按积分规则验算。",
        "../../v3/human/coffee/social.mjs",
    ),
    "joke": ("作者三拍原话，2026-12-30 经负责人转交。", "pages.txt"),
    "park": (
        "作者提供的四张人物图，外景与行走动作由本片绘制。",
        "../../../v3-words/v3/words/cast.sh",
    ),
    "book": (
        "刘慈欣《三体Ⅱ·黑暗森林》节引。",
        "https://www.chinawriter.com.cn/n1/2020/0904/c404080-31849418.html",
    ),
}


def export():
    shots = json.loads((OUT / "shots.json").read_text())
    assert set(s["key"] for s in shots) == set(news) | set(reused) | set(editorial)
    with SOL.open(encoding="utf-8-sig") as stream:
        sources = {r["id"]: r for r in csv.DictReader(stream)}
    claims = {
        r["id"]: r
        for path in (V5, Path("../../v5/human/claims.json"))
        for r in json.loads(path.read_text())["claims"]
    }
    rows = []
    for s in shots:
        key = s["key"]
        lead = [s["kind"], s["start"], s["stop"], key]
        for src in news.get(key, "").split():
            r = sources[src]
            assert r["claim_id"] not in ["c-039", "c-058"] and r["url"]
            rows.append(
                [
                    *lead,
                    r["claim_id"],
                    r["date"],
                    r["date_kind"],
                    r["publisher"],
                    r["url"],
                    r["fact"],
                    r["limit"],
                ]
            )
        refs = [f"c-{n}" for n in reused.get(key, [])]
        if key == "magi":
            refs.append("human-magi-repeat")
        for ref in refs:
            r = claims[ref]
            rows.append(
                [
                    *lead,
                    ref,
                    r["as_of"],
                    "据原条目",
                    r["source_type"],
                    r["source_url"],
                    r["claim"],
                    r.get("notes", ""),
                ]
            )
        if key in editorial:
            note, url = editorial[key]
            rows.append([*lead, "", "", "", "创作依据", url, note, ""])
    table(
        "sources.csv",
        "镜头 入帧 出帧不含 来源键 编号 日期 日期口径 归属 链接或路径 依据 限定",
        rows,
    )
    print(len(rows), "source rows for", len(shots), "shots")


if __name__ == "__main__":
    export()
