import { once } from 'node:events';
import {
  sheet, finish, c, ink, red, blue, ivory, sans, roman, label, line, box, oval,
  place, ease, print, stamp, rule, kicker, paper,
} from '../../v3-paper/v3/paper/year/desk.mjs';

function queue(t) {
  kicker(t + 0.7, 3, '等着装 OpenClaw 的人', '3 月 6 日　深圳腾讯大厦', '深圳新闻网　现场报道　／　队列示意');
  const advance = ease(t, 0, 1.3) + ease(t, 2, 3.8);
  line(98, 816, 1810, 816, ink, 5);
  for (let j = 0; j < 3; j++) {
    const child = j === 1;
    const color = j === 0 ? blue : ink;
    place(158 + j * 206 + 60 * advance, 812, child ? 0.64 : 1, 0, () => {
      oval(0, -280, 39, 48, color);
      box(-49, -224, 105, 141, color, 35);
      for (const side of [-1, 1]) {
        const stride = side * 29 * Math.sin(advance * Math.PI * 2);
        line(side * 20, -122, side * 20 + stride, -12, color, 28);
      }
      if (!child) {
        box(-4, -189, 100, 81, ivory, 6, ink, 5);
        box(5, -181, 80, 55, blue);
        line(-14, -108, 106, -108, ink, 8);
      }
    });
  }
  box(860, 559, 85, 254, blue, 8, ink, 4);
  line(820, 559, 995, 559, ink, 10);
  box(840, 454, 135, 102, ivory, 8, ink, 6);
  label('装机', 908, 525, 49, red, sans, 'center');
  print(t, 0.26, '队伍里有退休的', 1090, 501, 65);
  print(t, 0.61, '航空技术工程师', 1090, 594, 76, blue);
  rule(t, 1.85, 0.48, 1091, 658, 657, red);
  print(t, 2.05, '也有家长带着孩子来', 1090, 773, 70, ink, undefined, 717);
}

function jobs(t) {
  kicker(t + 0.7, 12, '一份自愿离职方案', '12 月 1 日　JetBrains', 'JetBrains 公司公告　／　公告未说明参与人数');
  for (let i = 3; i >= 0; i--) {
    const u = ease(t, 0.1 + i * 0.23, 1.4 + i * 0.23);
    place(429 + i * 42, 677 - 492 * (1 - u), 1, (i - 2) * 0.08, () => {
      box(-239, -230, 478, 460, paper, 8, ink, 4);
      label('JetBrains', -178, -102, 63, ink, roman);
      for (let k = 0; k < 5; k++) line(-165, -52 + 39 * k, 154 - 18 * k, -52 + 39 * k, blue, 4);
    });
  }
  print(t, 0.45, '符合条件的员工', 937, 530, 80);
  print(t, 1.15, '可以选择离职并领取补偿', 937, 675, 69, blue, undefined, 872);
  stamp(585, 771, '自愿选择', t, 2.38, red, 62);
  rule(t, 2.51, 1.09, 941, 745, 856, red);
}

function transit(t) {
  label('地铁上，她听着手机认路', 126, 236, 111, ink);
  label('新华社　12 月 3 日　／　盲人律师王慧的出行经历', 133, 333, 44, blue, sans);
  const u = ease(t, 0, 4.18);
  line(136, 618, 1779, 618, ink, 15);
  line(136, 618, 142 + u * 1612, 618, red, 15);
  for (let i = 0; i < 6; i++) oval(156 + i * 319, 618, 23, 23, paper, i / 5 < u ? red : ink, 10);
  const x = 154 + u * 1544;
  box(x - 87, 482, 174, 103, blue, 28, ink, 5);
  for (let j = 0; j < 3; j++) box(x - 62 + j * 47, 502, 34, 31, ivory, 4);
  for (let j = -1; j <= 1; j += 2) oval(x + j * 48, 588, 14, 14, ink);
  print(t, 0.46, '读屏软件', 135, 830, 74, red);
  for (let i = 0; i < 76; i++) {
    const height = 6 + 69 * Math.abs(Math.sin(i * 0.34 - 5 * t) * Math.sin(i * 1.35 + t));
    line(556 + i * 16, 803 - height, 556 + i * 16, 803 + height, blue, 7);
  }
}

const motions = {queue, jobs, transit};
const [name, count] = process.argv.slice(2);
for (let f = 0; f < Number(count); f++) {
  c.fillStyle = '#fff';
  c.fillRect(0, 0, 1920, 1080);
  c.lineCap = c.lineJoin = 'round';
  motions[name](f / 30);
  finish();
  if (!process.stdout.write(sheet.data())) await once(process.stdout, 'drain');
}
