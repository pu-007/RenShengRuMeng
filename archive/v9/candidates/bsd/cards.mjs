// Run with the original news renderer's working directory. Only write stills here.
import { writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const fromPaper = (path) => import(pathToFileURL(resolve(path)));
const { c, sheet, ink, red, blue, sans, label, line, box, hatch, ivory, roman, finish } =
  await fromPaper('year/desk.mjs');
const { mathPage } = await fromPaper('v7/math.mjs');

for (const frame of [9640, 9750]) {
  const strong = frame === 9640;
  const top = strong ? 294 : 362;
  const color = strong ? blue : red;
  c.save();
  c.fillStyle = '#fff';
  c.fillRect(0, 0, 1920, 1080);
  c.lineJoin = c.lineCap = 'round';
  mathPage(frame - 9621 + 724);
  c.beginPath();
  c.rect(108, top - 2, 1704, 1006 - top);
  c.clip();
  box(110, top, 1700, 1002 - top, '#fffdf6', 0, ink, 4);
  const header = box(110, top, 1700, 116, color);
  hatch(header, 112, top, 1696, 116, '#ffefc721', 10, -0.42, 2);
  label(strong ? '12.27' : '12.29', 154, top + 88, 86, ivory, roman);
  label(strong ? 'OpenAI' : 'anonymous', 520, top + 85, 70, ivory, sans);
  label(strong ? '手稿入库' : '制作中追加', 1754, top + 82, 57, ivory, sans, 'right');
  if (strong) {
    label('强 BSD', 154, 643, 114, ink);
    label('有理数域上的椭圆曲线', 578, 631, 68, blue, sans);
    label('尚在核验中', 1754, 631, 76, red, sans, 'right');
    line(150, 706, 1760, 706, ink, 3);
    label('12.25 版宣称给出首项系数公式', 154, 861, 94, ink, sans);
  } else {
    label('匿名新库宣称证明朗兰兹互反', 154, 627, 106, ink);
    label('数域上的 GL', 154, 754, 78, blue, sans);
    const end = 154 + c.measureText('数域上的 GL').width;
    label('n', end, 767, 49, blue, roman);
    label('数学结论尚在核验中', 1754, 754, 78, red, sans, 'right');
    line(150, 809, 1760, 809, ink, 3);
    label('作者身份、AI 是否参与，均待核', 154, 919, 60, red, sans);
    label('constantterm/gln', 1754, 919, 52, blue, sans, 'right');
  }
  finish();
  c.restore();
  writeFileSync(new URL('./card-' + frame + '.png', import.meta.url), sheet.toBuffer('image/png'));
}
