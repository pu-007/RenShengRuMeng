"""Frame-based SRT and recording ledger. All dates and opinions come from the supplied sources."""

import csv
import hashlib
import json
import re
from collections import Counter
from assemble import (
    OUT,
    ADA,
    HUMAN,
    CREDITS,
    PAPER,
    MASTER,
    REVIEW,
    MATH,
    BULLETIN,
    END,
    TIDE,
    PRESS,
    MOON,
    JAN,
    GAPS,
    credit,
)
from cues import stamp, srt, table, screen

# Absolute frames in the music-locked first act. Avoid dialogue over the chair impact.
FIRST = [
    (4, 53, '开场', '凌晨一点三十七分'),
    (193, 279, '开场', '年初那杯奶茶　还记得吗'),
    (553, 631, '开场', '刚才那座桥　一晃就过去了'),
    (696, 776, '开场', '我把这一年的词全选了'),
    (827, 921, '工具', '回车一敲　光标散开了'),
    (989, 1091, '工具', '一根弓弦　带着钻杆转'),
    (1150, 1246, '工具', '火星落进了炉膛'),
    (1344, 1432, '工具', '看梭子穿过经线'),
    (1470, 1546, '工具', '那些线　成了电路'),
    (1640, 1746, '工具', '我敲下今年的第一个月'),
    (1924, 2010, '一月', '购物软件　我想自己挑'),
    (2278, 2366, '一月', '这回　几个助手能分头干活'),
    (2430, 2521, '二月', '春节免单　门店接到一串订单'),
    (2908, 3007, '二月', '一只燕子飞出了画框'),
    (3061, 3162, '二月', '台上　机器人叠起了衣服'),
    (3631, 3768, '三月', '同一个词　这张图快装不下了'),
    (3852, 3968, '三月', '在深圳　有人带着孩子来装机'),
    (4145, 4236, '四月', '这一页　又多了个写代码的帮手'),
    (4365, 4489, '四月', '作品还在里面　怎么带出来'),
    (4603, 4719, '五月', '排好版　把工单交给校对'),
    (4835, 4928, '五月', '想多久　用户可以自己调'),
    (5194, 5335, '六月', '机器筛完　实验员还得挑样复验'),
    (5514, 5657, '七月', '做得快了　心里更有底吗'),
    (6224, 6307, '八月', '主创们共用一套场景图'),
    (6574, 6683, '八月', '活干到一半　也能换人接手'),
    (6990, 7107, '九月', '这份流体研究还在核验中'),
    (7335, 7450, '九月', '有人担心　作息也得跟着改'),
    (7835, 7925, '十月', '有人把这部短剧收进了收藏夹'),
    (7972, 8086, '十月', '做物理题　可以查文献写脚本'),
    (8410, 8529, '十一月', '有观众看完短剧　做了个宋史网站'),
    (9949, 10058, '灰烬', '刚学会的词　已经开始掉墨了'),
    (TIDE + 44, TIDE + 158, '词潮', '先把这朵花分给几个助手'),
    (TIDE + 395, TIDE + 481, '词潮', '光标从笔画里飞了出来'),
]


def plain(text):
    return re.sub(r'[\s，。？、！《》/]', '', text)


def export(dest=OUT):
    dest.mkdir(exist_ok=True)
    rows = list(FIRST)
    intervals = [JAN]
    for month, duration, *_ in json.loads((PAPER.parent.parent / 'year/plan.json').read_text())['months']:
        intervals.append(intervals[-1] + round(duration * 30))
    assert intervals[-1] == TIDE
    intervals[-2] -= 300
    rows.extend(
        [
            (8724, 8829, '十二月', '符合条件的员工可以自愿离职'),
            (8865, 8979, '十二月', '坐地铁时　王慧听手机报路'),
        ]
    )
    for a, b in zip(intervals, intervals[1:]):
        assert any(a <= x < y <= b for x, y, _, _ in rows), (a, b)
    insert = list(srt(MATH / 'insert.srt'))
    assert len(insert) == 8 and insert[0][0] == 0 and insert[-1][1] == 930
    assert all(i[1] == j[0] for i, j in zip(insert, insert[1:]))
    for i, (a, b, line) in enumerate(insert):
        rows.append((BULLETIN + a, BULLETIN + b, '数学' if i >= 4 else '年末对比', line))
    human = list(srt(ADA / 'human.srt'))
    voice = table(ADA / 'voice.csv')
    beats = table(ADA / 'beats.csv')

    def outside(row):
        return row[1] <= 2430 or row[0] >= 3330

    assert [r for r in human if outside(r)] == [r for r in srt(HUMAN / 'human.srt') if outside(r)]
    insert = list(srt(ADA / 'ada.srt'))
    assert len(insert) == 5
    assert [r for r in human if not outside(r)] == [(2430 + a, 2430 + b, line) for a, b, line in insert]
    windows = table(ADA / 'v4.csv')
    assert len(windows) == len(insert)
    for (a, b, _), (start, stop, timecode, local, offset, _) in zip(insert, windows):
        assert int(start) == PRESS + int(local) == PRESS + 2430 + int(offset)
        assert int(stop) == int(start) + 180 and stamp(int(start)) == timecode
        assert int(offset) <= a < b <= int(offset) + 180
    assert len(human) == 55 and len(voice) == 56
    assert beats[-1][:2] == ['9660', '9900'] and beats[-1][3] == 'brush'
    assert int(beats[0][0]) == 0 and all(left[1] == right[0] for left, right in zip(beats, beats[1:]))
    assert voice[-1][6] == '给岁月以文明' and voice[-1][1:3] == ['9672', '9840']
    # Check the original voice sheet without embedding its unpublished draft.
    phrase = voice[50][6] + voice[51][6]
    assert hashlib.sha256(phrase.encode()).hexdigest() == (
        "b89fa65180dc67500e4050ce521d190247c8c14959844026a9cd6818bf66383e"
    )
    ledger = []
    for _, a, b, _, _, note, line, scene in voice:
        a, b = int(a), int(b)
        assert any(int(x) <= a < b <= int(y) for x, y, *_ in beats)
        ledger.append((PRESS + a, PRESS + b, note, line, scene))
    for (a, b, line), (x, y, _, spoken, _) in zip(human, ledger):
        assert (PRESS + a, PRESS + b, plain(line)) == (x, y, plain(spoken)), (a, b, line, spoken)
        rows.append((x, y, '人文', line))
    full = list(srt(CREDITS / 'full.srt'))
    vo = table(CREDITS / 'full-vo.csv')
    assert len(full) == len(vo) == 65
    for i, ((a, b, line), (x, y, role, _, spoken)) in enumerate(zip(full, vo)):
        assert (a, b) == (int(x), int(y))
        if a < 1350:
            old = human[-7 + i]
            assert (a + 8550, b + 8550, plain(line)) == (old[0], old[1], plain(old[2]))
            continue
        assert all(b <= left or a >= right for left, right in GAPS)
        rows.append((credit(a), credit(b), '幕后', screen(line)))
        ledger.append((credit(a), credit(b), role, spoken, '幕后'))
    rows.sort()
    assert len(rows) == len(FIRST) + 2 + 8 + 55 + 58
    assert all(a[1] <= b[0] for a, b in zip(rows, rows[1:]))
    assert all(0 <= a < b <= END and 1 <= len(line.splitlines()) <= 2 for a, b, _, line in rows)
    assert all(b <= PRESS + 9654 or a >= credit(2103) for a, b, *_ in rows)
    assert all(b <= TIDE + 1320 or a >= PRESS + 26 for a, b, *_ in rows)
    assert ledger[-58][0] == credit(2103)
    for movie in (MASTER, REVIEW):
        path = (dest / movie).with_suffix('.srt')
        with path.open('w', encoding='utf-8') as out:
            for i, (a, b, _, line) in enumerate(rows, 1):
                print(i, stamp(a) + ' --> ' + stamp(b), line, '', file=out, sep=chr(10))
        assert list(srt(path)) == [(x, y, line) for x, y, _, line in rows]
    with (dest / 'voice.csv').open('w', newline='', encoding='utf-8-sig') as out:
        writer = csv.writer(out)
        writer.writerow(['全片入点', '全片出点', '帧入', '帧出不含', '提示', '原话', '画面'])
        for a, b, note, line, scene in ledger:
            writer.writerow([stamp(a), stamp(b), a, b, note, line, scene])
    print('SRT', len(rows), 'voice', len(ledger), dict(Counter(row[2] for row in rows)))
    return rows


if __name__ == '__main__':
    export()
