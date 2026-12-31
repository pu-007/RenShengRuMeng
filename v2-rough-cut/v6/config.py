"""Local edit points. All chapter intervals use frame zero and exclude the endpoint."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'v5'))
from project import base, TREES, JAN, TIDE, PRESS, RATE, STEP, STOP, render_lock
from assemble import sha, ff, probe, read, Shot, AVC
from verify import frame, sheet, alignment, decoded
from build import DYLAN, BACKING, ZITHER, PERFORMANCE
from cues import stamp, srt, table

# The V3–V5 modules prepend their import directories while loading. Resolve
# picture and titles from this edit regardless of which script is run first.
sys.path.insert(0, str(HERE))

WORK = HERE / 'work'
OUT = HERE / 'out'
for directory in (WORK, OUT):
    directory.mkdir(exist_ok=True)
V5 = HERE.parent / 'v5/out'
NEWS = TREES / 'v3-paper/v3/paper/out/v6'
WORDS = TREES / 'v3-words/v3/words/out/v6'
HUMAN = TREES / 'v2-human/v6/human/out'
THREE = TREES / 'v3-fall/v3/fall/v6/out'
PHONE = HUMAN / 'phone/phone.mp4'
PATCH = HUMAN / 'meme-token'
TOKEN = PRESS + 2700
CREDITS = TREES / 'v2-joins/v6/credits/out'
RIVER = TREES / 'v2-finale/blender/finale/v6/master'
WATER = RIVER.parent / 'delivery/water.wav'
SCREEN = TREES / 'local/screen.png'
MASTER = 'rsrm-v6-master.mp4'
REVIEW = 'rsrm-v6-review.mp4'
ACTOR = TIDE + 1320
MOON = PRESS + 11520
BLACK = MOON + 720
BTS = MOON + 870
END = MOON + 5400
QUESTIONS = {
    0: '技术平权，还是赛博朋克？',
    2520: 'AI 会抢走我的工作吗？',
    4320: '我们该学什么？',
    5760: '我们为何创造？',
    8460: '效率越高，为什么越累？',
    10080: '我要怎样的幸福？',
}
assert (JAN, TIDE, ACTOR, PRESS, MOON, BLACK, BTS, END) == (
    1899,
    10161,
    11481,
    11721,
    23241,
    23961,
    24111,
    28641,
)
