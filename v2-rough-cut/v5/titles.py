"""Merge picture-matched caption and voice sheets at frame boundaries."""

import csv
import hashlib
from project import base, OUT, MASTER, REVIEW, HUMAN, ORBIT, NEWS, WORDS, TIDE, PRESS, MOON, BTS, END
from cues import table, srt, stamp
from subtitles import plain


def word_windows():
    windows = []
    for table_name, label in [('cues', 'word'), ('poses', 'pose')]:
        with (WORDS.parent / 'v5' / (table_name + '.csv')).open() as stream:
            for row in csv.DictReader(stream):
                a, b, n = (TIDE + int(row[key]) for key in ['in', 'out_exclusive', 'actual_frame'])
                assert a <= n < b <= TIDE + 1320
                if label == 'word':
                    assert (a, b) == (int(row['full_in']), int(row['full_out_exclusive']))
                windows.append((row[label], a, b, n))
    assert [w[0] for w in windows] == [
        'Harness',
        'ADE',
        'Bot',
        'Orca',
        'Mira',
        'T3',
        'pi',
        'ohmypi',
        'DeepSeek Harness',
        'claude',
        'gemini',
        'chatgpt',
        'grok',
        'rice',
        'box',
    ]
    return windows


def export():
    original = list(srt(base.OUT / 'rsrm-v4-master.srt'))
    names = list(srt(NEWS / 'names.srt'))
    assert len(names) == 4 and all(0 <= a < b <= 480 and chr(10) not in text for a, b, text in names)
    assert len([x for x in original if ORBIT <= x[0] < ORBIT + 480]) == 2
    rows = [
        (a, b, line)
        for a, b, line in original
        if (b <= ORBIT or a >= ORBIT + 480) and (b <= PRESS or a >= BTS)
    ]
    rows.extend((ORBIT + a, ORBIT + b, line) for a, b, line in names)
    human = list(srt(HUMAN / 'human.srt'))
    voice = table(HUMAN / 'voice.csv')
    beats = table(HUMAN / 'beats.csv')
    windows = table(HUMAN / 'windows.csv')
    assert len(human) == 55 and len(voice) == 56 and len(beats) == len(windows)
    assert beats[-1][:2] == ['9660', '9900'] and beats[-1][3] == 'brush'
    assert int(beats[0][0]) == 0 and all(i[1] == j[0] for i, j in zip(beats, beats[1:]))
    for (_, a, b, x, y, t, _), beat in zip(windows, beats):
        assert (
            [a, b] == beat[:2]
            and int(a) + PRESS == int(x)
            and int(b) + PRESS == int(y)
            and stamp(int(x)) == t
        )
    assert [x for x in human if 2430 <= x[0] < 3330] == [
        (a + 2430, b + 2430, text) for a, b, text in srt(base.ADA / 'ada.srt')
    ]
    assert human[-7:] == list(srt(base.ADA / 'human.srt'))[-7:]
    assert voice[-1][6] == '给岁月以文明' and voice[-1][1:3] == ['9672', '9840']
    # Check the original voice sheet without embedding its unpublished draft.
    phrase = voice[50][6] + voice[51][6]
    assert hashlib.sha256(phrase.encode()).hexdigest() == (
        "b89fa65180dc67500e4050ce521d190247c8c14959844026a9cd6818bf66383e"
    )
    ledger = []
    for i, (_, a, b, _, _, direction, spoken, scene) in enumerate(voice):
        a, b = int(a), int(b)
        assert any(int(x) <= a < b <= int(y) for x, y, *_ in beats)
        ledger.append(
            [stamp(PRESS + a), stamp(PRESS + b), str(PRESS + a), str(PRESS + b), direction, spoken, scene]
        )
        if i < len(human):
            x, y, line = human[i]
            assert (x, y, plain(line)) == (a, b, plain(spoken))
            rows.append((PRESS + a, PRESS + b, line))
    old = table(base.OUT / 'voice.csv')
    ledger.extend(r for r in old if int(r[2]) >= BTS)
    rows.sort()
    assert len(rows) == 158 and len(ledger) == 114
    assert all(0 <= x < y <= END for x, y, _ in rows)
    assert all(i[1] <= j[0] for i, j in zip(rows, rows[1:]))
    assert all(b <= PRESS + 9654 or a >= BTS + 3 for a, b, _ in rows)
    assert all(b <= TIDE + 1320 or a >= PRESS + 26 for a, b, _ in rows)
    for name, start, end, n in word_windows():
        assert all(y <= start or x >= end for x, y, _ in rows), name
    for movie in [MASTER, REVIEW]:
        path = (OUT / movie).with_suffix('.srt')
        with path.open('w', encoding='utf-8') as f:
            for i, (a, b, text) in enumerate(rows, 1):
                print(i, stamp(a) + ' --> ' + stamp(b), text, '', file=f, sep=chr(10))
        assert list(srt(path)) == rows
    with (OUT / 'voice.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['全片入点', '全片出点', '帧入', '帧出不含', '提示', '原话', '画面'])
        writer.writerows(ledger)
    assert table(OUT / 'voice.csv') == ledger
    print('SRT', len(rows), 'voice', len(ledger))
    return rows


if __name__ == '__main__':
    export()
