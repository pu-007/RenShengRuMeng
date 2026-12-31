"""Check the V10 release with Python's standard library and no local media."""

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MASTER = json.loads((HERE / "master-video.json").read_text())
FRAMES = 28919
FPS = 30


def require(condition, context):
    if not condition:
        raise ValueError(context)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def coverage(path, start, stop, end):
    cursor = 0
    for row in rows(path):
        require(cursor == int(row[start]) < int(row[stop]), (path, cursor, row))
        cursor = int(row[stop])
    require(cursor == end, (path, cursor, end))


def check_tables():
    require(MASTER["frames"] == FRAMES and MASTER["samples"] == FRAMES * 1600, MASTER)
    coverage(HERE / "timeline.csv", "in", "out_exclusive", FRAMES)
    sections = {row["chapter"]: row for row in rows(HERE / "timeline.csv")}
    for filename, section, start, stop in [
        ("news", "news", "in", "out"),
        ("return", "questions", "start", "end"),
        ("questions", "human", "入帧", "出帧不含"),
        ("credits", "credits", "in", "out_exclusive"),
    ]:
        entry = sections[section]
        count = int(entry["out_exclusive"]) - int(entry["in"])
        coverage(HERE / "sources" / (filename + ".csv"), start, stop, count)
    # Several words may be on screen at the same time.
    cursor = 0
    for row in rows(HERE / "sources/words.csv"):
        start, stop = int(row["start"]), int(row["end"])
        require(0 <= start <= cursor and start < stop, row)
        cursor = max(cursor, stop)
    require(cursor == int(sections["words"]["out_exclusive"]) - int(sections["words"]["in"]), "words")
    shots = {
        name: {(r["镜头"], r["入帧"], r["出帧不含"]) for r in rows(HERE / "sources" / name)}
        for name in ("questions.csv", "human.csv")
    }
    require(shots["questions.csv"] == shots["human.csv"], "human sources")
    claims = json.loads((ROOT / "content/claims.json").read_text())["claims"]
    refs = json.loads((ROOT / "content/references.json").read_text())["references"]
    urls = {ref["id"]: ref["url"] for ref in refs}
    require(len(urls) == len(refs), "duplicate reference")
    ids = {claim["id"] for claim in claims}
    require(len(ids) == len(claims), "duplicate claim")
    for url in urls.values():
        parts = urlsplit(url)
        require(parts.scheme in ("http", "https") and parts.hostname and not parts.username, url)
    for claim in claims:
        require(claim["source_url"] == urls[claim["reference_id"]], claim["id"])
        require(claim["source_type"] in {"official", "media", "personal", "third-party"}, claim["id"])
    for path in (HERE / "sources").glob("*.csv"):
        cited = set(re.findall(r"\bc-\d{3}\b", path.read_text()))
        require(cited <= ids, (path, cited - ids))
    print(f"{FRAMES} frames, {len(claims)} claims, {len(refs)} references")


def check_publication():
    file = HERE / "人生如梦-V10-1080p.srt"
    require(digest(file) == MASTER["srt"], file)
    require(file.read_bytes() == (ROOT / "brant/v10/subtitles/film.srt").read_bytes(), file)
    publication = HERE / "publish"
    body = (publication / "description.txt").read_text().strip()
    markdown = (publication / "description.md").read_text()
    require(body and markdown.split("\n\n", 1)[1].split("\n---\n")[0].strip() == body, "description")
    chapters = (publication / "chapters.txt").read_text().splitlines()
    # The last entry starts after the one-second black lead-in to the credits.
    entries = [0, 2169, 3909, 5409, 8237, 11609, 12149, 18089, 22949, 26669]
    require(len(chapters) == len(entries), "chapters")
    previous = -5
    for line, frame in zip(chapters, entries, strict=True):
        require(re.fullmatch(r"00:[0-5]\d:[0-5]\d .+", line), line)
        now = int(line[3:5]) * 60 + int(line[6:8])
        require(0 <= now * FPS - frame < FPS, line)
        require(now >= previous + 5 and now * FPS < FRAMES, line)
        previous = now
    print(f"{len(chapters)} chapters, matching descriptions and sidecars")


def check_gallery():
    stills = HERE / "stills"
    manifest = {}
    for line in (stills / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        manifest[name] = expected
    require(manifest["../out/人生如梦-V10-1080p.mp4"] == MASTER["sha256"], "gallery master")
    for name in ("九图时码与角色.csv", "人生如梦-V10-九宫格预览.jpg"):
        require(digest(stills / name) == manifest[name], name)
    downloads = {}
    for line in (stills / "release.sha256").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        downloads[name] = expected
    with (stills / "九图时码与角色.csv").open(encoding="utf-8-sig", newline="") as stream:
        frames = list(csv.reader(stream))[1:]
    require(len(frames) == 9 and frames[4][2] == "10616", "gallery layout")
    for i, row in enumerate(frames, 1):
        name, frame = row[0], int(row[2])
        asset = f"v10-{i:02}-f{frame}.png"
        require(int(row[5]) == frame * 1000 and row[11] == "0", name)
        require(downloads[asset] == row[8] == manifest["原图/" + name], asset)
    require(downloads["v10-grid-4k.png"] == manifest["人生如梦-V10-九宫格.png"], "4K grid")
    require(downloads["v10-stills.zip"] == manifest["人生如梦-V10-九张原图.zip"], "stills ZIP")
    paths = [*ROOT.glob("*.md"), *HERE.rglob("*.md"), *(ROOT / "archive").glob("*.md"), ROOT / "archive/v10-review/README.md"]
    prefix = "https://github.com/pu-007/RenShengRuMeng/releases/download/v10-gallery/"
    assets = set(downloads) | {"release.sha256"}
    require(len(assets) == 15, "release asset count")
    for path in paths:
        linked = set()
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text()):
            if target.startswith(prefix):
                linked.add(target.removeprefix(prefix))
            elif not target.startswith("https://"):
                require((path.parent / target.split("#")[0]).exists(), (path, target))
        require(linked <= assets, (path, linked - assets))
        if path == ROOT / "README.md":
            require(linked == assets, assets - linked)
    print(f"{len(paths)} documents, nine stills, {len(assets)} release links")


def check_assets():
    for manifest in [HERE / "covers/SHA256SUMS", *sorted((HERE / "covers").glob("*.sha256"))]:
        for line in manifest.read_text().splitlines():
            expected, name = line.split(maxsplit=1)
            require(digest(manifest.parent / name) == expected, name)
    atlas = ROOT / "v2-human/v8/human/out/cursors"
    data = (atlas / "manifest.json").read_bytes()
    checksum = hashlib.sha256(data)
    for theme in json.loads(data)["themes"].values():
        for state in theme.values():
            for frame in state["frames"]:
                checksum.update((atlas / frame["file"]).read_bytes())
    require(checksum.hexdigest() == "2f233954ffc77d05d9f47be9636c9f687a2e0b8d8def905f2aaa20b6a6de018c", atlas)
    print("Cover and cursor checksums verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--master", type=Path, help="Verify an existing V10 1080p master")
    args = parser.parse_args()
    check_tables()
    check_publication()
    check_gallery()
    check_assets()
    if args.master:
        require(digest(args.master) == MASTER["sha256"], args.master)
        print("V10 1080p master verified")
