"""V5 has its own outputs and reads the V4 project and reel cache."""

from pathlib import Path
import sys
import fcntl
from contextlib import contextmanager

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'v4'))
import assemble as base
from assemble import TREES, MATH, CREDITS, JAN, TIDE, PRESS, MOON, END, STEP, RATE, LOCK, credit

WORK = HERE / 'work'
OUT = HERE / 'out'
WORK.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)
NEWS = base.PAPER.parent / 'v5'
WORDS = base.WORDS / 'words-v5.mp4'
THREE = TREES / 'v3-fall/v3/fall/v5/out'
HUMAN = TREES / 'v2-human/v5/human/out'
MASTER = 'rsrm-v5-master.mp4'
REVIEW = 'rsrm-v5-review.mp4'
ORBIT = JAN + 5802
BTS = credit(2100)
BLACK = BTS - 30
STOP = TIDE + 1423
assert (JAN, ORBIT, TIDE, PRESS, MOON, BTS, END) == (1899, 7701, 10161, 11721, 21621, 22371, 28606)


@contextmanager
def render_lock():
    with open(LOCK, 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield
