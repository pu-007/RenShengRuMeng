"""Only brief supplemental text is exported. The last question is picture-only."""

import csv
import re
import unicodedata
from config import (
    NEWS,
    WORDS,
    HUMAN,
    PATCH,
    TOKEN,
    CREDITS,
    OUT,
    MASTER,
    REVIEW,
    JAN,
    TIDE,
    ACTOR,
    PRESS,
    MOON,
    END,
    QUESTIONS,
    stamp,
    srt,
    table,
)

OPENING = [
    (4, 52, '凌晨一点三十七分'),
    (195, 252, '从养虾到奶茶免单'),
    (556, 631, '从汴河，一转眼到了圆明园'),
    (697, 757, '全选这一年的词'),
    (829, 918, '一按回车，光标散开了'),
    (990, 1090, '弓弦带着钻杆转'),
    (1150, 1245, '火星落进了炉膛'),
    (1344, 1432, '梭子穿过经线'),
    (1470, 1546, '那些线，成了电路'),
    (1640, 1746, '光标停在一月'),
]


def check_human():
    events = table(PATCH / 'events.csv')
    windows = table(PATCH / 'windows.csv')
    beats = table(PATCH / 'beats.csv')
    assert len(events) == len(windows) == len(beats)
    names = {}
    prev = 0
    for row, w, beat in zip(events, windows, beats):
        question, name, x, y, *_ = row
        a, b = int(x), int(y)
        assert prev == a < b and w[:3] == [name, x, y] and beat[:2] == [x, y]
        assert [int(w[3]), int(w[4])] == [PRESS + a, PRESS + b] and w[5] == stamp(PRESS + a)
        names.setdefault(question, a)
        if a >= 10080:
            assert row[9] == ''
            assert row[6] == {'question': QUESTIONS[10080], 'brush': '给岁月以文明'}.get(name, '')
        prev = b
    assert prev == MOON - PRESS and {n: q for q, n in names.items()} == QUESTIONS
    assert [r[1] for r in events if 10080 <= int(r[2]) < 10440] == ['artwork', 'idea', 'street', 'town']
    assert [row[1] for row in events if int(row[2]) == 2700] == ['meme-token']
    original = list(srt(HUMAN / 'human.srt'))
    assert list(srt(PATCH / 'human.srt')) == [
        (a, b, line) for a, b, line in original if b <= 2700 or a >= 2880
    ]
    return events


def length(line):
    return sum(1 if unicodedata.east_asian_width(c) in ('W', 'F') else 0.5 for c in line if not c.isspace())


def export():
    check_human()
    rows = OPENING.copy()
    for path, start, stop in [
        (NEWS / 'news.srt', JAN, TIDE),
        (WORDS / 'words.srt', TIDE, ACTOR),
        (PATCH / 'human.srt', PRESS, PRESS + 10080),
        (CREDITS / 'master.srt', MOON, END),
    ]:
        for a, b, line in srt(path):
            assert 0 <= a < b <= stop - start, (path, a, b)
            rows.append((start + a, start + b, line))
    assert all(i[1] <= j[0] for i, j in zip(rows, rows[1:]))
    for a, b in [
        (53, 195),
        (ACTOR, PRESS),
        (TOKEN, TOKEN + 180),
        (PRESS + 10080, MOON + 870),
        (MOON + 960, MOON + 1470),
        (MOON + 5100, END),
    ]:
        assert all(y <= a or x >= b for x, y, _ in rows), (a, b)
    with (OUT / 'reading.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.writer(stream)
        writer.writerow(['序', '入点', '出点', '秒', '折合汉字每秒', '最长行', '短句'])
        for n, (a, b, line) in enumerate(rows, 1):
            seconds = (b - a) / 30
            cps = length(line) / seconds
            longest = max(map(length, line.splitlines()))
            assert longest <= 18 and cps <= 6 and seconds >= 1.4, (a, b, line, cps)
            assert not re.search(
                '知识属于谁|决定不了时代|决定我要|真人口播|录音待|照片待|我自己录|咖啡代位|旁白待|作者待',
                line,
            )
            writer.writerow([n, stamp(a), stamp(b), round(seconds, 3), round(cps, 2), longest, line])
    for movie in [MASTER, REVIEW]:
        path = (OUT / movie).with_suffix('.srt')
        with path.open('w', encoding='utf-8') as f:
            for i, (a, b, line) in enumerate(rows, 1):
                print(i, stamp(a) + ' --> ' + stamp(b), line, '', sep=chr(10), file=f)
        assert list(srt(path)) == rows
    print('Cues', len(rows), 'max reading speed', max(length(line) * 30 / (b - a) for a, b, line in rows))
    return rows


if __name__ == '__main__':
    export()
