"""Shift chapter cues in integer frames. Check every emitted time against the recording lists."""

import csv
import hashlib
import re

from build import COFFEE, CREDITS, END, FULL, HUMAN, MASTER, MOON, OUT, REVIEW


def stamp(frame):
    ms = round(frame * 1000 / 30)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'


def frame_at(value):
    h, m, s, ms = map(int, re.split('[:,]', value))
    frame = (3600 * h + 60 * m + s) * 30 + round(ms * 30 / 1000)
    assert stamp(frame) == value
    return frame


def srt(path):
    blocks = path.read_text(encoding='utf-8-sig').strip().split(chr(10) * 2)
    for number, block in enumerate(blocks, 1):
        index, timing, *lines = block.splitlines()
        a, b = map(frame_at, timing.split(' --> '))
        assert int(index) == number and a < b and 1 <= len(lines) <= 2 and all(lines)
        yield a, b, chr(10).join(lines)


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.reader(f))[1:]


def screen(text):
    # Keep the author's phrasing, replacing pauses with space and preserving line breaks.
    text = text.replace('凌晨 01:37', '凌晨一点三十七分')
    text = re.sub('[《》“”]', '', text)
    return chr(10).join(re.sub('[，。、？]+', '　', line).strip() for line in text.splitlines())


def export():
    OUT.mkdir(exist_ok=True)
    captions = []
    voice = []
    for path, offset, first in [(HUMAN / 'human.srt', COFFEE, 0), (CREDITS / 'full.srt', FULL, 1350)]:
        for a, b, text in srt(path):
            assert not a < first < b
            if a >= first:
                captions.append((a + offset, b + offset, screen(text)))
    for _, a, b, _, _, direction, spoken, picture in table(HUMAN / 'voice.csv'):
        voice.append((COFFEE + int(a), COFFEE + int(b), '人文', direction, spoken, picture))
    shots = table(CREDITS / 'full.csv')
    for a, b, role, _, spoken in table(CREDITS / 'full-vo.csv'):
        a, b = int(a), int(b)
        if a < 1350:
            assert (FULL + a, FULL + b) in [(x, y) for x, y, *_ in voice]
            continue
        picture = next(key for left, right, key, *_ in shots if int(left) <= a < int(right))
        voice.append((FULL + a, FULL + b, '幕后', role, spoken.replace('/', '　'), picture))
    assert len(voice) == 143 and len(captions) == 142
    assert voice[84][4] == '给岁月以文明'
    # Check the original voice sheet without embedding its unpublished draft.
    phrase = voice[79][4] + voice[80][4]
    assert hashlib.sha256(phrase.encode()).hexdigest() == (
        "b89fa65180dc67500e4050ce521d190247c8c14959844026a9cd6818bf66383e"
    )
    assert captions[83][1] < COFFEE + 12510 < voice[84][0] < voice[84][1] < MOON
    assert captions[84][0] == FULL + 2103
    for a, b, _, kind, *_ in table(HUMAN / 'beats.csv'):
        if kind == 'black':
            assert all(y <= COFFEE + int(a) or x >= COFFEE + int(b) for x, y, *_ in voice)
    expected = [(a, b) for a, b, _, _, spoken, _ in voice if spoken != '给岁月以文明']
    for movie in (MASTER, REVIEW):
        target = (OUT / movie).with_suffix('.srt')
        with target.open('w', encoding='utf-8') as dest:
            for i, (a, b, line) in enumerate(captions, 1):
                assert not re.search('[。，、？！：“”《》:]', line)
                print(i, stamp(a) + ' --> ' + stamp(b), line, '', file=dest, sep=chr(10))
        assert [(a, b) for a, b, _ in srt(target)] == expected
    with (OUT / 'voice.csv').open('w', encoding='utf-8-sig', newline='') as dest:
        writer = csv.writer(dest)
        writer.writerow(
            [
                '句',
                '章节',
                '全片入点',
                '全片出点',
                '起帧',
                '止帧不含',
                '句后留帧',
                '录音提示',
                '待录原稿',
                '画面',
                '外挂字幕序号',
            ]
        )
        next_starts = [r[0] for r in voice[1:]] + [END]
        numbers = {a: n for n, (a, _, _) in enumerate(captions, 1)}
        for i, ((a, b, section, note, line, scene), nxt) in enumerate(zip(voice, next_starts), 1):
            assert 0 <= a < b <= nxt
            writer.writerow(
                [i, section, stamp(a), stamp(b), a, b, nxt - b, note, line, scene, numbers.get(a, '随题字读')]
            )
    print('SRT', len(captions), 'voice', len(voice), 'frames', sum(b - a for a, b, *_ in voice))


if __name__ == '__main__':
    export()
