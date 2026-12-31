"""V8 delivery clock and read-only chapter inputs."""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'v7'))
import edit as prior
from edit import (
    STEP,
    RATE,
    ff,
    read,
    sha,
    probe,
    frame,
    sheet,
    decoded,
    alignment,
    render_lock,
    TREES,
    base,
    AVC,
    Shot,
    stamp,
    srt,
    length,
    sequence,
    ride,
    measure,
    DYLAN,
    BACKING,
    ZITHER,
    RIVER,
    WATER,
    TOOLS,
)
from score import overlap
from front import card, font, ease, DARK, IVORY, RED
from bus import title_effects

sys.path.insert(0, str(HERE))
WORK = HERE / 'work'
OUT = HERE / 'out'
for directory in (WORK, OUT):
    directory.mkdir(exist_ok=True)
FALL = TREES / 'v3-fall/v3/fall/v8/out'
NEWS = TREES / 'v3-paper/v3/paper/out/v8'
WORDS = TREES / 'v3-words/v3/words/out/v8'
HUMAN = TREES / 'v2-human/v8/human/out'
ESSAY = HUMAN.parent / 'carriage/out'
CREDITS = TREES / 'v2-joins/v8/credits/serif/out'
SUBS = TREES / 'brant/v8/subtitles'
MASTER = '人生如梦-V8-1080p.mp4'
REVIEW = '人生如梦-V8.mp4'
LENGTHS = dict(prior.LENGTHS, opening=270, news=7898, credits=3000)
START = {}
END = 0
for section, frames in LENGTHS.items():
    START[section] = END
    END += frames
assert (START['titles'], START['news'], START['human'], START['credits'], END) == (
    270,
    2169,
    12149,
    25919,
    28919,
)


def timeline():
    with (OUT / 'timeline.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['chapter', 'in', 'out_exclusive'])
        for section, start in START.items():
            writer.writerow([section, start, start + LENGTHS[section]])


if __name__ == '__main__':
    timeline()
