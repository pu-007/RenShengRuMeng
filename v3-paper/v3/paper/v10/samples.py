"""Continuous naming proof and synchronous A/B at the editor's local mix level."""

from make import ff, lock, work, out, full, sp, Path
import numpy as np
from scipy.io import wavfile

score = Path("../../../v2-rough-cut/v10/out/names-score.wav")
bus = score.parent.parent / "work/mix.f32"


def compare_names(preview):
    source = out / "names.mp4" if preview else out / "news.mp4"
    start = 0 if preview else 5181 / 30
    with lock():
        if preview:
            hz, data = wavfile.read(score)
            assert hz == 48000 and data.shape == (1050 * 1600, 2)
            for stem in ["foley", "typewriter"]:
                data += wavfile.read(out / (stem + ".wav"), mmap=True)[1][
                    5181 * 1600 : 6231 * 1600
                ]
            data *= 10 ** (-5 / 20)
        else:
            data = np.memmap(bus, "<f4", "r").reshape(-1, 2)[7350 * 1600 : 8400 * 1600]
        print("true sample peak", np.max(abs(data)))
        wavfile.write(work / "names.wav", 48000, data)
        sp.run(
            ff
            + [
                "-ss",
                str(start),
                "-i",
                source,
                "-i",
                work / "names.wav",
                "-t",
                "35",
                "-c:v",
                "libx264",
                "-threads:v",
                "4",
                "-crf",
                "15",
                "-preset",
                "veryfast",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                out / "names-sound.mp4",
            ],
            check=True,
        )
    with lock():
        sp.run(
            ff
            + [
                "-ss",
                "245",
                "-i",
                full,
                "-i",
                out / "names-sound.mp4",
                "-filter_complex",
                "[0:v]scale=960:540[v0];[1:v]scale=960:540[v1];[v0][v1]hstack=shortest=1[v]",
                "-map",
                "[v]",
                "-map",
                "1:a",
                "-map",
                "0:a",
                "-t",
                "35",
                "-metadata:s:a:0",
                "title=V10",
                "-metadata:s:a:1",
                "title=V9-B",
                "-c:v",
                "libx264",
                "-threads:v",
                "4",
                "-preset",
                "veryfast",
                "-crf",
                "15",
                "-c:a",
                "aac",
                "-b:a",
                "224k",
                out / "names-ab.mp4",
            ],
            check=True,
        )


if __name__ == "__main__":
    import sys

    compare_names("preview" in sys.argv)
