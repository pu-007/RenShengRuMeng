"""Continuous picture-only pass over the released chapter. Mark motion and cut points."""

import av, csv, fcntl, json, hashlib
import numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
from contextlib import contextmanager

OUT = Path("out")
V8 = Path("../../v8/human/carriage/out")
DRY = Path("../../v8/human/out")
EDIT = Path("../../../v2-rough-cut")
FILM = EDIT / "v8/out/人生如梦-V8-1080p.mp4"
SUBS = FILM.with_suffix(".srt")
OFFSET = 12149
N = 13770
SHOTS = json.loads((V8 / "shots.json").read_text())


@contextmanager
def batch():
    with open("/tmp/rsrm-121-render.lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def inspect():
    OUT.mkdir(exist_ok=True)
    assert (EDIT / "v8/out/timeline.csv").read_bytes() == (
        EDIT / "v9/out/timeline.csv"
    ).read_bytes()
    assert (
        digest(SUBS)
        == "411e176f35bd06dda7f5c78175600cd27c721773bc1225c0aea8514cc86c2342"
    )
    assert digest(V8 / "human.mp4").startswith("1255937d80e3a2f7")
    mids = {
        s["start"] + (s["stop"] - s["start"]) * 2 // 3: i for i, s in enumerate(SHOTS)
    }
    panels = [Image.new("RGB", (1280, 7 * 202), "#161514") for _ in range(3)]
    before = None
    with av.open(str(FILM)) as movie, (OUT / "motion.csv").open("w") as log:
        st = movie.streams.video[0]
        st.thread_count = 3
        movie.seek(int(OFFSET / (30 * st.time_base)), stream=st)
        video = movie.decode(st)
        rows = csv.writer(log)
        rows.writerow(["frame", "mean_delta", "right_delta", "key"])
        for start in range(0, N, 3000):
            with batch():
                for i in range(start, min(start + 3000, N)):
                    frame = next(video)
                    assert frame.pts * frame.time_base * 30 == i + OFFSET
                    plane = frame.planes[0]
                    y = (
                        np.frombuffer(plane, np.uint8)
                        .reshape(-1, plane.line_size)[:1080:8, :1920:8]
                        .astype(np.int16)
                    )
                    delta = abs(y - before) if before is not None else y * 0
                    rows.writerow(
                        [
                            i,
                            round(delta.mean(), 3),
                            round(delta[:, 134:].mean(), 3),
                            int(frame.key_frame),
                        ]
                    )
                    before = y
                    if i in mids:
                        j = mids[i]
                        img = panels[j // 28]
                        x = j % 4 * 320
                        top = (j % 28 // 4) * 202
                        img.paste(
                            frame.reformat(width=320, height=180).to_image(), (x, top)
                        )
                        ImageDraw.Draw(img).text(
                            (x + 6, top + 182),
                            str(i) + " " + SHOTS[j]["kind"],
                            fill="white",
                        )
                print("V8 no subtitles", i, flush=True)
        for j, panel in enumerate(panels):
            panel.save(OUT / f"baseline-{j}.jpg", quality=94)


if __name__ == "__main__":
    inspect()
