"""Store reusable, font-independent outlines for the letterpress and monitor."""

from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from pathlib import Path
import json, subprocess


class Contours(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.paths = []

    def _moveTo(self, p):
        self.paths.append([[p, p, p]])

    def _lineTo(self, p):
        self.paths[-1].append([p, p, p])

    def _curveToOne(self, b, c, d):
        self.paths[-1][-1][2] = b
        self.paths[-1].append([c, d, d])

    def _closePath(self):
        pts = self.paths[-1]
        if pts[-1][1] == pts[0][1]:
            pts[0][0] = pts.pop()[0]


name, index = subprocess.check_output(
    ["fc-match", "Noto Serif CJK SC:style=Bold", "-f", "%{file} %{index}"], text=True
).rsplit(" ", 1)
font = TTFont(name, fontNumber=int(index))
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()
phrases = "黎曼猜想证明宣称仍待学界核验虹桥形式化检查版权手稿预印本取消订阅缓存命中技术平权三维复原我们该学什么？千问免单交回任务AI 会抢走我的工作吗？汴河人工队数学"
phrases += "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789. -+(){}/=>[]:;"
letters = {}
for ch in sorted(set(phrases)):
    glyph = glyphs[cmap[ord(ch)]]
    pen = Contours(glyphs)
    glyph.draw(pen)
    letters[ch] = dict(width=glyph.width, paths=pen.paths)
Path("out").mkdir(exist_ok=True)
Path("out/letters.json").write_text(json.dumps(letters, ensure_ascii=False))
