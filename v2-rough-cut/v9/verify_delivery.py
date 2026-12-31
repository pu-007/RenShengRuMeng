"""Freeze the source references and verify the edit and its local deliverables."""

import json
import subprocess

from tracks import FILES, HERE, MODEL, OUT, SOURCE, V8, WORK, render_lock, sha

# isort: split
from film import SUBS, TREES, ZITHER
from music import DRY, GUZHENG, HARD, KEYS, SUMMARY
from publish import CHAPTERS, CREDITS, HUMAN, NEWS, ORIGINAL, SRT_HASH, TITLES, packet_hash
from voices import target


def inputs():
    commits = {}
    for name in ['v3-paper', 'v2-human', 'v2-joins', 'brant']:
        commits[name] = subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], cwd=TREES / name, text=True
        ).strip()
    commits['v2-rough-cut'] = '68f4260527d9c70f670621a4f7ef1ced58cda666'
    chapters = {k: sha(p) for k, (_, _, p, _) in CHAPTERS.items()}
    paths = [
        V8 / 'inputs.json',
        V8 / 'out/timeline.csv',
        V8 / 'out/measurements-V8-R3.json',
        V8 / 'work/方大同-总结.wav',
        V8 / 'work/张震岳-很难.wav',
        SUBS / 'film.srt',
        SUMMARY,
        HARD,
        ZITHER,
        KEYS,
        GUZHENG,
        MODEL,
        *DRY.values(),
    ]
    for path in ORIGINAL.values():
        paths.extend([path, path.with_suffix('.srt')])
    for name, _, expected in FILES.values():
        assert sha(SOURCE / name) == expected
        paths.append(SOURCE / name)
    for filename, folder in [
        ('cuts.csv', NEWS),
        ('events.csv', NEWS),
        ('keys.csv', NEWS),
        ('windows.csv', HUMAN),
        ('bridges.csv', HUMAN),
        ('sound.csv', HUMAN),
        ('sources.csv', HUMAN),
        ('cuts.csv', CREDITS),
        ('sources.json', CREDITS),
    ]:
        paths.append(folder / filename)
    for old, new in [
        (SUBS / 'film.srt', NEWS / 'film.srt'),
        (DRY['news'].with_name('keys.csv'), NEWS / 'keys.csv'),
        (DRY['news'], NEWS / 'foley.wav'),
        (KEYS, NEWS / 'typewriter.wav'),
        (DRY['human'], HUMAN / 'chapter-foley.wav'),
        (DRY['human'].with_name('water-tail.wav'), HUMAN / 'water-tail.wav'),
        (GUZHENG, CREDITS / 'music.wav'),
        (DRY['credits'], CREDITS / 'foley.wav'),
    ]:
        assert sha(old) == sha(new)
        paths.append(new)
    expected = json.loads((V8 / 'inputs.json').read_text())['sha256']
    for song in SOURCE.iterdir():
        if str(song) in expected:
            assert sha(song) == expected[str(song)]
            paths.append(song)
    files = {
        str(p.relative_to(TREES) if p.is_relative_to(TREES) else p): sha(p) for p in sorted(set(paths))
    }
    return {'commits': commits, 'chapters': chapters, 'files': files}


def check():
    delivery = json.loads((OUT / 'delivery.json').read_text())
    audit = json.loads((OUT / 'audit.json').read_text())
    assert sha(SUBS / 'film.srt') == SRT_HASH
    assert audit['master']['changed_vs_v8'] == 2642 + 1890 + 1185
    assert len((OUT / 'news-turns.csv').read_text().splitlines()) == 501
    for part, (_, _, src, _) in zip((1, 3, 4), CHAPTERS.values(), strict=True):
        assert sha(src) == delivery['master']['parts'][part][2]
    for key, title in TITLES.items():
        movie = OUT / title
        assert sha(movie) == delivery[key]['sha'] == audit[key]['sha256']
        assert sha(movie.with_suffix('.srt')) == SRT_HASH
        levels = json.loads((OUT / (key + '-levels.json')).read_text())
        lossy = json.loads((OUT / (key + '-lossy.json')).read_text())
        assert levels['aac'] == packet_hash(movie)
        assert len(lossy) == 3 and all(
            r['input'] == levels['aac'] and r['TP'] <= -1 and 'sun-3' in r['joins'] for r in lossy
        )
        assert levels['keyboard']['count'] == 325 and levels['keyboard']['july_count'] == 83
        assert levels['spread'] < 1
        assert levels['sources']['dylan']['sha256'] == sha(target('dylan'))
        assert levels['sources']['sun']['sha256'] == sha(target('sun'))
        assert (OUT / (key + '-return.json')).is_file()
    for name in ('dylan', 'sun'):
        path = target(name)
        report = json.loads((OUT / (name + '.json')).read_text())
        assert sha(path) == report['sha']
        assert sha(WORK / (name + '.wav')) == report['estimate_sha']
        assert (
            sha(path.with_name(path.stem + '-AB.mp4'))
            == json.loads((OUT / (name + '-AB.json')).read_text())['sha256']
        )
    with render_lock():
        manifest = inputs()
        path = HERE / 'inputs.json'
        if path.exists():
            existing = json.loads(path.read_text())
            assert (
                existing['chapters'] == manifest['chapters'] and existing['files'] == manifest['files']
            )
        else:
            path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
        sums = OUT / 'SHA256SUMS'
        files = [p for p in sorted(OUT.iterdir()) if p.is_file() and p != sums]
        sums.write_text(''.join(f'{sha(p)}  {p.name}\n' for p in files))
        subprocess.run(['sha256sum', '--check', '--quiet', 'SHA256SUMS'], cwd=OUT, check=True)
    print('Verified', len(files), 'outputs,', len(manifest['files']), 'inputs plus three chapters')


if __name__ == '__main__':
    check()
