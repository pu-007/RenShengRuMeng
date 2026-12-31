"""V7 frame coordinates and project file locations."""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'v6'))
from config import (
    STEP,
    RATE,
    ff,
    probe,
    sha,
    read,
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
    table,
    DYLAN,
    BACKING,
    ZITHER,
    RIVER,
    WATER,
    QUESTIONS,
)
from titles import length
from picture import sequence
from mix import ride, ceiling, FIRST
from levels import measure

sys.path.insert(0, str(HERE))
WORK = HERE / 'work'
OUT = HERE / 'out'
for directory in [WORK, OUT]:
    directory.mkdir(exist_ok=True)

FALL = TREES / 'v3-fall/v3/fall/v7/out'
TOOLS = TREES / 'v3-swarm/v3/swarm/v7/out'
NEWS = TREES / 'v3-paper/v3/paper/out/v7'
WORDS = TREES / 'v3-words/v3/words/out/v7'
HUMAN = TREES / 'v2-human/v7/human/out'
CREDITS = TREES / 'v2-joins/v7/credits/out'
SUBS = TREES / 'brant/v7/subtitles'
MASTER = '人生如梦-V7-1080p.mp4'
REVIEW = '人生如梦-V7.mp4'
LENGTHS = dict(
    opening=180,
    titles=195,
    montage=564,
    tools=1140,
    news=8262,
    words=1260,
    climax=210,
    phone=72,
    questions=540,
    human=13770,
    credits=5400,
)
START = {}
END = 0
for chapter, frames in LENGTHS.items():
    START[chapter] = END
    END += frames


def timeline():
    with (OUT / 'timeline.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['chapter', 'in', 'out_exclusive'])
        for key, start in START.items():
            writer.writerow([key, start, start + LENGTHS[key]])


if __name__ == '__main__':
    timeline()
