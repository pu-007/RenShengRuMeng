import { Path2D } from '@napi-rs/canvas';
import {
  ctx,
  ink,
  blue,
  red,
  light,
  sin,
  cos,
  tau,
  rand,
  mix,
  ease,
  group,
  path,
  line,
  oval,
  rect,
  gradient,
  hatch,
  trace,
} from './press.mjs';

// Each contour has its own time and pen. Shading is pulled across the completed plate.
function engrave(t, contours, draw, bounds) {
  if (t <= 0) return;
  const tone = ease(t, 0.52, 1);
  if (tone > 0) {
    group(() => {
      const [x, y, w, h] = bounds;
      const edge = x + (w + 120) * tone;
      ctx.clip(new Path2D('M' + x + ' ' + y + ' H' + edge + ' l-120 ' + h + ' H' + x + ' Z'));
      draw();
    });
  }
  if (t >= 1) return;
  contours.forEach((d, i) =>
    trace(d, ease(t, 0.075 * (i % 5), 0.54 + 0.08 * (i % 5)), ink, i ? 3 : 6, [red, blue, ink][i % 3]),
  );
}
const skin = ['#fff2d4', '#efce98', '#ce8954', '#845036'];
function hand(d, x, y, w, h, shade = 0.55) {
  const shape = path(d, gradient(0, y, 0, y + h, skin), ink, 5);
  hatch(shape, [x, y + h * shade, w, h * (1 - shade)], 5, -0.64, '#593524cc', 1.6);
  hatch(shape, [x, y + h * 0.8, w, h * 0.2], 5, 0.8, ink, 1.65);
  return shape;
}
function cuff(x, y, w, h, slope) {
  const outline = 'M' + x + ' ' + y + ' l' + w + ' -26 l' + slope + ' ' + h + ' l' + -w + ' 42 Z';
  const cloth = path(outline, gradient(x, y, x, y + h, [blue, '#398184', '#132e35']), ink, 6);
  hatch(cloth, [Math.min(x, x + w) - 40, y - 28, Math.abs(w) + 110, h + 100], 6, 0.42, '#0f2329', 2);
  for (let i = 0; i < 9; i++)
    line(
      x + w - Math.sign(w) * (5 + i * 5),
      y - 23,
      x + w + slope - Math.sign(w) * (6 + i * 5),
      y + h - 25,
      i % 2 ? ink : light,
      2,
    );
}
function nail(x, y, angle = 0) {
  group(
    () => {
      path('M-20 -12 Q-32 0 -19 12 Q1 16 23 7 Q32 0 24 -12 Q4 -17 -20 -12Z', '#f6dab0', ink, 2);
      path('M-15 -11 Q-24 0 -15 12 M-14 -7 L15 -9 M5 10 L19 6', null, '#805139', 1.6);
    },
    x,
    y,
    1,
    angle,
  );
}
const palm =
  'M-100 74 Q265 156 477 164 C558 160 618 104 693 99 Q750 85 790 105 L914 151 Q955 151 994 180 C1013 198 1025 213 1020 240 Q1016 259 987 257 Q987 288 958 288 Q955 316 923 317 Q910 351 865 346 L778 335 Q692 379 607 347 Q565 329 519 328 L-100 356Z';
const thumb =
  'M653 228 Q700 211 742 227 L804 232 Q837 223 883 245 Q906 267 871 292 Q817 310 754 295 Q713 318 665 310 C632 302 610 288 588 285';
const joints = [
  'M791 138 Q847 137 933 190 L987 257 M901 183 Q924 182 934 174',
  'M784 176 Q828 169 898 208 Q938 238 958 288 M867 204 Q888 205 897 194',
  'M791 212 Q871 210 923 317 M762 327 Q823 318 863 345',
  'M573 177 Q638 171 671 141 M562 190 Q635 186 687 152 M558 301 Q583 318 628 316 M746 248 Q754 264 745 283',
];
const stone =
  'M805 342 Q810 298 881 270 Q934 254 1014 272 Q1063 286 1097 348 L1080 374 Q952 401 819 374Z';
function pressHand(t, load) {
  group(
    () =>
      engrave(
        t,
        [palm, thumb, stone, ...joints],
        () => {
          const block = path(
            stone,
            gradient(843, 264, 865, 385, ['#c3b7a1', '#787267', '#272521']),
            ink,
            7,
          );
          hatch(block, [795, 293, 320, 110], 5, 0.55, ink, 2.1);
          path(
            'M986 275 L1019 299 L1054 307 L1061 327 M976 292 L956 303 L987 300 M1029 312 L1008 356 L939 381',
            null,
            light,
            2,
          );
          const arm = hand(palm, -100, 90, 1130, 260);
          hatch(arm, [-20, 175, 605, 126], 10, -1.9, '#63381988');
          for (let i = 0; i < 28; i++) {
            const y = 176 + i * 5.1;
            path(
              'M230 ' + y + ' q145 ' + i * 0.8 + ' ' + (265 + 80 * rand(i)) + ' ' + (rand(i) * 12 - 6),
              null,
              '#44261799',
              1.3,
            );
          }
          joints.forEach((d) => path(d, null, ink, 3.3));
          path(thumb, gradient(0, 219, 0, 312, skin), ink, 4);
          nail(859, 255, 0.13);
          for (let k = 0; k < 3; k++) {
            for (let i = 0; i < 9; i++)
              line(
                919 - k * 32 + i * 3,
                195 + 28 * k + i * 3,
                910 - k * 32 + i * 3,
                207 + 28 * k + i * 3,
                ink,
                1.3,
              );
          }
          for (let i = 0; i < 23; i++)
            line(640 + i * 5, 299 + 10 * sin(i / 6), 647 + i * 5, 282 + 14 * sin(i / 6), ink, 1.4);
          cuff(-105, 93, 477, 296, -45);
        },
        [-140, 20, 1290, 400],
      ),
    0,
    load,
  );
}

const grip =
  'M2250 356 L1698 412 Q1658 416 1611 395 Q1576 373 1548 384 L1430 397 Q1385 396 1375 438 L1349 523 Q1341 558 1371 573 Q1366 615 1401 622 Q1411 660 1450 654 Q1479 690 1514 658 Q1573 661 1616 611 L1699 578 L2250 622 Z';
const fingers = Array.from({ length: 4 }, (_, i) => {
  const x = 1366 + i * 52,
    y = [433, 409, 412, 434][i],
    h = [148, 197, 199, 149][i];
  return (
    'M' +
    x +
    ' ' +
    y +
    ' q25 -23 52 0 q11 10 4 57 l-10 ' +
    (h - 67) +
    ' q-3 31 -27 31 q-33 -2 -31 -35 l9 ' +
    (35 - h) +
    ' Q' +
    (x - 5) +
    ' ' +
    (y + 9) +
    ' ' +
    x +
    ' ' +
    y +
    'Z'
  );
});
function pullHand(t, offset) {
  group(
    () =>
      engrave(
        t,
        [grip, ...fingers],
        () => {
          hand(grip, 1310, 376, 990, 299, 0.44);
          for (let i = 0; i < 26; i++) {
            const y = 438 + 5 * i;
            path(
              'M1639 ' + y + ' q142 ' + (45 - i * 2) + ' 328 ' + (22 - i * 1.5),
              null,
              '#412719aa',
              1.5,
            );
          }
          fingers.forEach((d, i) => {
            const x = 1366 + i * 52,
              y = [433, 409, 412, 434][i];
            hand(d, x - 24, y - 6, 92, [164, 209, 212, 165][i]);
            for (let j = 0; j < 3; j++)
              path('M' + (x + 3) + ' ' + (y + 49 + j * 5) + ' q18 -10 41 -1', null, ink, 1.6);
            for (let j = 0; j < 8; j++) line(x + 35 + j * 2, y + 33, x + 29 + j * 2, y + 89, ink, 1.2);
          });
          hand(
            'M1635 495 Q1639 463 1618 439 Q1600 418 1563 431 L1497 496 Q1473 534 1510 546 Q1530 556 1579 521 L1610 510',
            1470,
            424,
            178,
            122,
            0.7,
          );
          nail(1518, 518, -0.75);
          cuff(2250, 345, -466, 293, 42);
        },
        [1300, 280, 1000, 455],
      ),
    offset,
  );
}
const logFace =
  'M331 787 Q591 767 757 794 L991 788 L1291 766 L1584 788 L1610 860 L1585 926 L1455 928 L1373 942 L928 922 L702 935 L457 919 L335 925 L303 862Z';
const logTop =
  'M331 787 L473 712 L729 718 L1083 702 L1469 720 L1584 788 L1302 776 L975 807 L724 803 L536 787Z';
function timber(t) {
  engrave(
    t,
    [logFace, logTop, 'M475 808 Q740 829 846 816 T1387 810 M421 881 L855 899 L949 890 L1316 901'],
    () => {
      for (let i = 0; i < 110; i++) {
        const x = 135 + rand(i) * 1510,
          y = 887 + rand(i + 500) * 112;
        line(x, y, x + rand(i + 100) * 200, y - 11, '#432c19aa', 1 + rand(i) * 2);
      }
      const bark = path(logFace, gradient(0, 778, 0, 939, ['#c2864a', '#76401e', '#392113']), ink, 7);
      group(() => {
        ctx.clip(bark);
        for (let i = 0; i < 360; i++) {
          const x = 310 + rand(i) * 1280,
            y = 780 + rand(i + 300) * 157;
          path(
            'M' +
              x +
              ' ' +
              y +
              ' q44 ' +
              (rand(i) * 30 - 15) +
              ' ' +
              (45 + rand(i + 1) * 290) +
              ' ' +
              15 * sin(i),
            null,
            i % 5 ? ink : '#dda65e',
            1 + rand(i + 3) * 4,
          );
        }
        for (let i = 0; i < 9; i++)
          oval(1245, 854, 92 - i * 10, 31 - i * 3, null, i % 2 ? ink : '#ae7135', 3);
        for (let i = 0; i < 10; i++)
          oval(363, 846, 65 - i * 6, 88 - i * 8, i === 0 ? '#e1ab61' : null, ink, 2.8);
      });
      const top = path(logTop, gradient(0, 711, 0, 802, ['#c28a50', '#f8d692']), ink, 5);
      group(() => {
        ctx.clip(top);
        for (let i = 0; i < 76; i++) {
          const x = 310 + rand(i + 1) * 1170,
            y = 710 + rand(i) * 93;
          path(
            'M' + x + ' ' + y + ' q126 ' + 15 * sin(i) + ' ' + (100 + rand(i + 8) * 245) + ' -7',
            null,
            '#6b3a20',
            1.6,
          );
        }
      });
      oval(960, 764, 89, 19, '#382319', ink, 3);
    },
    [110, 693, 1820, 325],
  );
}
const bow = 'M412 558 C592 340 1214 308 1681 531 L1670 555 C1284 395 665 356 428 567Z';
const shaft = 'M928 349 L990 361 L986 712 L971 767 L947 767 L931 718Z';
function rope(t, offset) {
  if (t <= 0) return;
  const left = 421 + offset,
    right = 1659 + offset;
  const d = 'M' + left + ' 554 L928 519 C1007 496 1005 577 930 550 Q912 519 991 530 L' + right + ' 543';
  trace(d, ease(t, 0, 0.86), ink, 16, blue);
  trace(d, ease(t, 0, 0.86), '#dfb874', 9);
  const p = ease(t, 0.23, 1);
  for (let x = left; x < left + (right - left) * p; x += 10) {
    const y =
      x < 960 ? mix(554, 519, (x - left) / (928 - left)) : mix(530, 543, (x - 991) / (right - 991));
    line(x, y + 4, x + 5, y - 4, ink, 2.5);
  }
  if (t >= 0.9) path('M929 522 Q962 513 989 537 M929 539 Q964 532 986 555', null, ink, 6);
}
const strokePhase = (t) => (t - 8.7) * tau * 1.26;
export function drill(t) {
  const work = ease(t, 8.4, 9.42);
  const offset = work * 155 * sin(strokePhase(t));
  timber((t - 4.43) / 3);
  group(
    () =>
      engrave(
        (t - 5.4) / 2.9,
        [bow],
        () => {
          const shape = path(bow, gradient(0, 350, 0, 530, ['#b97938', '#edbc77', '#82411e']), ink, 6);
          hatch(shape, [387, 344, 1320, 240], 6, -0.6, '#502c18', 1.65);
          path('M435 542 C652 343 1222 351 1663 540', null, light, 3);
          for (const x of [428, 1653])
            for (let i = 0; i < 6; i++) line(x + i * 5, 519, x + i * 5 + 8, 561, ink, 4);
        },
        [396, 286, 1335, 302],
      ),
    offset,
  );
  engrave(
    (t - 4.68) / 2.75,
    [shaft],
    () => {
      const shaftPath = path(
        shaft,
        gradient(925, 0, 990, 0, ['#764121', '#efbe7b', '#a66033', '#4d2d1e']),
        ink,
        6,
      );
      group(() => {
        ctx.clip(shaftPath);
        for (let i = 0; i < 24; i++) {
          const x = 960 + 31 * sin((tau * i) / 24 + offset / 30);
          path(
            'M' + x + ' 367 q' + 7 * sin(i) + ' 92 0 181 t0 205',
            null,
            i % 3 ? '#452616aa' : light,
            1.6,
          );
        }
      });
    },
    [906, 340, 110, 460],
  );
  // The last pen pulls the bowstring taut across the first instrumental pickup.
  rope((t - 6.6) / 1.8, offset);
  pressHand((t - 4.8) / 3.5, -24 * (1 - work) + work * 3 * cos(2 * strokePhase(t)));
  pullHand((t - 5.33) / 3.3, offset);
  if (!work) return;
  for (let i = 0; i < 174; i++) {
    const age = (t * 1.7 + rand(i)) % 1;
    const side = i % 2 ? -1 : 1;
    const x = 960 + side * (26 + rand(i + 20) * age * 305 * work);
    const y = 762 + age * age * 207 - (100 + rand(i + 30) * 204) * age * work;
    group(
      () => path('M0 0 l15 -3 l-6 7 Z', i % 4 ? '#a7632b' : light, ink, 1.2),
      x,
      y,
      0.32 + rand(i) * 0.75,
      age * (i % 9),
      work * (1 - age ** 4),
    );
  }
}

// The wrist rocks about the last fingertip. Only the index extends on the downstroke.
export function typingHand(x, y, press) {
  group(
    () => {
      for (let j = 0; j < 3; j++)
        group(
          () => {
            hand(
              'M354 -174 Q282 -208 237 -179 L137 -144 L69 -34 Q61 -1 94 1 Q119 3 133 -31 L196 -100 L336 -73 Z',
              52,
              -192,
              310,
              199,
            );
          },
          130 + j * 76,
          24 - j * 12,
          1,
          -0.11 * j,
        );
      const tip = -24 + press * 32;
      const outline =
        'M1293 -278 Q742 -193 589 -222 Q506 -265 383 -268 Q332 -280 285 -247 L119 -180 Q85 -169 63 -133 L-16 ' +
        (tip - 43) +
        ' Q-32 ' +
        tip +
        ' 9 ' +
        tip +
        ' Q36 ' +
        (tip + 1) +
        ' 60 ' +
        (tip - 34) +
        ' L144 -107 L288 -135 Q310 -85 390 -85 Q458 -39 556 -51 L1282 62Z';
      const shape = hand(outline, -60, -265, 1390, 327, 0.52);
      hatch(shape, [250, -201, 650, 94], 8, -2, '#5c392788', 1.5);
      for (let i = 0; i < 18; i++)
        path(
          'M' + (301 + i * 4) + ' -235 q105 ' + (6 + i * 3) + ' 224 ' + (47 + i * 4),
          null,
          '#65381dbb',
          1.5,
        );
      for (let i = 0; i < 6; i++) path('M' + (94 + i * 4) + ' -167 q12 6 17 34', null, ink, 2);
      nail(10, tip - 35, -1.02);
      hand(
        'M472 -87 Q392 -93 352 -67 L279 -36 Q222 -16 264 15 Q283 29 324 15 L406 4 L537 -27',
        222,
        -92,
        340,
        112,
        0.6,
      );
      nail(279, -5, -0.2);
      cuff(1650, -248, -977, 286, -41);
    },
    x,
    y,
    1,
    -0.018 * press,
  );
}
