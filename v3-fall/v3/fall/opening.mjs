import chronology from './chronology.json' with { type: 'json' };
import { GlobalFonts } from '@napi-rs/canvas';
import {
  W,
  H,
  g,
  layer,
  local,
  opacity,
  oval,
  box,
  path,
  line,
  shade,
  light,
  text,
  grain,
  seed,
  ease,
  rad,
  clamp,
} from './ink.mjs';
import { night } from './night.mjs';
const ink = '#181c20',
  red = '#b4341d',
  blue = '#125068',
  cream = '#f8eccf',
  dark = '#040506';
let fibre, stock;
const serif = 'Book',
  sans = 'Poster';
function title(str, x, y, size, c = ink, align = 'left', type = serif) {
  text(str, x, y, size, c, type, align, 900);
}
function pointer(x, y, c, angle = 0, k = 1) {
  local(x, y, angle, () => path('M0 0L7 58 23 42 36 65 47 59 34 37 58 35Z', c, cream, 3), k);
}
function printStock() {
  const random = seed(161);
  box(0, 0, W, H, shade(0, 0, W, H, '#cfb888', '#f3e4c5', '#faedcf', '#dfc598'));
  for (let j = 0; j < 450; j++) {
    const x = random() * W,
      y = random() * H,
      r = 40 + random() * 200;
    box(x - r, y - r, r * 2, r * 2, light(x, y, r, j % 2 ? '#94541613' : '#ffefd432'));
  }
  for (let i = 0; i < 4500; i++) {
    const x = random() * W,
      y = random() * H;
    box(x, y, random() * 4, random() * 2, '#48200627');
  }
}
// The lunar reflection is made from moving slivers of light. Its cut lines return under the bridge.
function moon(f) {
  const rand = seed(27);
  box(0, 0, W, H, shade(0, 0, 0, H, '#061224', '#25536b', '#0c2e41', '#0b1e2c'));
  box(0, 0, W, H, light(960, 267, 668, '#a1ede99c'));
  oval(963, 191, 133, 133, '#fff4cf');
  for (let i = 0; i < 4; i++) {
    const y = 346 + i * 27;
    path(
      'M0 ' +
        (y - 190) +
        ' Q325 ' +
        (y - 116) +
        ' 777 ' +
        y +
        ' L1123 ' +
        y +
        ' Q1450 ' +
        (y - 120) +
        ' 1920 ' +
        (y - 204) +
        ' L1920 497 0 497Z',
      ['#468196', '#376279', '#224a61', '#0f2b40'][i],
    );
  }
  for (let i = 0; i < 1300; i++) {
    const y = 464 + rand() * 623,
      x = rand() * 1970 + 13 * Math.sin(f * 0.21 + y);
    box(x, y, rand() * 104, 1 + rand() * 3, '#85cfdb42');
    if (i % 5 === 0) {
      const dx = (rand() - 0.5) * (y * 0.43) + Math.sin(y + f * 0.31) * 47;
      box(960 + dx, y, rand() * 105, rand() * 6, '#fff1c7d3');
    }
  }
  for (let j = 0; j < 60; j++)
    local(j % 2 ? rand() * 335 : 1660 + rand() * 280, 1080, rand() * 43 - 22, () => {
      const h = 180 + rand() * 420;
      line('M0 0Q-62 -217 -32 -' + h, dark, 4);
      oval(-32, -h, 9, 59, dark);
    });
}
function blackTitle(f) {
  box(0, 0, W, H, dark);
  if (f >= 92 && f < 110) {
    moon(f);
    return;
  }
  if (f >= 147 && f < 153) return;
  if (f >= 153) {
    const u = ease(f, 153, 161);
    local(
      960,
      540,
      0,
      () => {
        title('2026', -765, 105, 306, cream);
        title('AI', 26, 97, 245, red);
        title('年度回顾', 343, 81, 118, cream);
        box(-746, 148, 1514 * ease(f, 159, 189), 5, red);
      },
      1.11 - 0.15 * u + 0.022 * ease(f, 164, 195),
    );
    return;
  }
  const dream = f >= 110,
    t = dream ? f - 110 : f - 53;
  const phrase = dream ? '人生如梦' : '眩晕瘫坐';
  const k = 1 - ease(t, 0, 6);
  local(
    960,
    540,
    dream ? 0 : -1,
    () => {
      [...(phrase + '？')].forEach((s, i) => {
        const x = -650 + i * 349,
          y = (dream ? 147 : 141) + [13, -16, 17, -11, 5][i];
        local(
          x,
          y + k * (i % 2 ? 61 : -45),
          k * (i - 2) * 3,
          () => {
            if (!dream) title(s, 9 + 22 * k, 5, 338, i === 4 ? blue : '#77291e', 'center');
            title(s, 0, 0, 338, i === 4 ? '#e45132' : cream, 'center');
          },
          0.99,
          1.18,
        );
      });
    },
    (dream ? 0.94 + 0.055 * ease(t, 0, 38) : 1.02 - 0.047 * ease(t, 0, 39)) + 0.18 * k,
  );
  const rand = seed(192);
  for (let i = 0; i < 5900; i++) box(rand() * W, rand() * H, rand() * 6 + 0.4, rand() * 2 + 1, '#0e141448');
}
function hatch(x, y, w, h, c, spacing = 9) {
  for (let i = 0; i < h; i += spacing) line('M' + x + ' ' + (y + i) + ' l' + w + ' -16', c, 1.5);
}
function sunburst(x, y, r, rot, c) {
  local(x, y, rot, () => {
    for (let i = 0; i < 152; i++)
      local(0, 0, (i * 360) / 152, () => {
        const a = i % 4 === 0 ? 1 : 0.92;
        line('M0 ' + a * r + ' L0 ' + r * 2.32, c, i % 3 ? 1 : 3);
      });
  });
}
function lobster(t, ordered = false) {
  const lift = Math.sin(t * 0.13),
    snap = ease(t, 12, 19) - ease(t, 35, 43);
  sunburst(572, 575, 416, t * 0.05, '#53321d48');
  oval(564, 576, 389, 386, blue);
  for (let i = 0; i < 48; i++) {
    const dy = i * 15 - 356,
      h = Math.sqrt(387 * 387 - dy * dy);
    line('M' + (565 - h) + ' ' + (576 + dy) + ' q' + h + ' -18 ' + 2 * h + ' 0', '#8fced380', 2);
  }
  local(
    565,
    573 + lift * 9,
    -8 + lift * 3,
    () => {
      for (const dir of [-1, 1])
        local(
          0,
          0,
          0,
          () => {
            for (let i = 0; i < 4; i++)
              local(64, i * 51 - 69, 4 * i - 13 + lift * 4, () => {
                path('M0 0L117 -8 203 74 222 161 180 86 99 17 9 34Z', red, ink, 6);
                line('M23 9 L108 5 181 69', cream, 4);
              });
            local(75, -39, 11 + lift * 6, () => {
              path('M-16 12Q215 47 139 -179 L86 -157 Q137 -54 -13 -40Z', red, ink, 8);
              local(104, -133, -11 + 13 * snap, () => {
                path(
                  'M0 0 Q-131 -76 -13 -288 Q-91 -211 10 -108 L53 -159 47 -119 77 -140 Q118 -56 52 -2Z',
                  red,
                  ink,
                  7,
                );
                local(53, -20, 24 * snap, () =>
                  path('M-3 7Q122 -111 51 -249 Q196 -152 103 -34 Q63 35 -3 7Z', '#d34222', ink, 7),
                );
                line('M-21 -46 Q-81 -105 -32 -223 M87 -50 Q142 -106 104 -165', cream, 5);
                for (let i = 0; i < 8; i++) line('M-29 ' + (-64 - i * 10) + 'l24 -14', ink, 2);
              });
            });
            line('M24 -154 Q' + (66 + lift * 24) + ' -467 331 -500', ink, 6);
          },
          dir,
          1,
        );
      path('M-22 244 Q-179 305 -113 375 L-66 356 Q-18 434 45 365 L117 377 Q158 279 22 245Z', red, ink, 7);
      for (let i = 0; i < 5; i++)
        local(
          0,
          218 - i * 42,
          0,
          () => {
            path('M-69 30 Q-120 -90 0 -55 Q114 -89 74 33 Q-2 76 -69 30Z', '#ba321c', ink, 8);
            line('M-66 12 Q-39 58 56 29', cream, 3);
          },
          0.81 + i * 0.084,
        );
      path('M0 -231 L28 -185 Q136 -181 103 33 Q39 99 -104 30 Q-141 -158 -34 -183Z', '#ce3920', ink, 8);
      for (let i = 0; i < 18; i++) line('M-92 ' + (-113 + i * 8) + 'l' + (19 + i * 1.4) + ' -23', ink, 2);
      for (const x of [-46, 46]) {
        oval(x, -165, 23, 28, ink, cream, 3);
        oval(x + 5, -178, 6, 8, cream);
      }
      line('M24 -112Q87 -88 78 3 M-49 29Q12 51 63 22', cream, 6);
    },
    0.92 + 0.07 * ease(t, 0, 14),
  );
  local(1070, 393, -3, () => {
    title(ordered ? '一月末' : '开春，', 0, -96, 95, blue);
    title('「养虾」', -75, 180, 207, ink);
    title('OpenClaw', 0, 309, 99, red, 'left', sans);
    box(6, 348, Math.min(637, 44 * t), 6, ink);
    pointer(Math.min(643, 6 + 44 * t), 348, red, -9);
  });
  pointer(255 + 106 * ease(t, 0, 14), 438 - 153 * ease(t, 0, 14), blue, 35);
}
function cup(t, ordered = false) {
  const u = ease(t, 0, 12),
    r = seed(773);
  sunburst(536, 539, 358, -t * 0.04, '#2b493d52');
  oval(540, 534, 378, 382, red);
  local(529, 563 + 95 * (1 - u), -11 + t * 0.096, () => {
    path(
      'M-229 -242L-152 352 Q0 411 148 352 L226 -242Z',
      shade(-218, 0, 213, 0, '#8c431f', '#e7b460', '#ffe2ac', '#de9051'),
      ink,
      10,
    );
    for (let j = 0; j < 46; j++) {
      const x = r() * 246 - 123,
        y = 319 - r() * 123 - (1 - ease(t, j * 0.37, j * 0.37 + 13)) * (180 + r() * 193);
      oval(x, y, 22, 22, ink, cream, 2);
      oval(x - 7, y - 8, 5, 4, cream);
    }
    for (let j = 0; j < 50; j++)
      line('M' + (-217 + j * 1.3) + ' ' + (-216 + j * 11) + 'l35 -8', '#3624139c', 2);
    local(37, -180, 18, () => {
      box(-32, -310, 57, 290, blue);
      box(-25, -310, 5, 251, cream);
    });
    path('M-243 -274 Q0 -302 244 -272 L249 -222 -254 -222Z', cream, ink, 9);
    box(-253, -255, 498, 13, red);
    title('奶茶', 0, 83, 113, ink, 'center');
  });
  local(1316, 503 - 182 * (1 - u), 2, () => {
    path(
      'M-425 -562L425 -562 425 448 ' +
        Array.from({ length: 35 }, (_, i) => 425 - i * 25 + ' ' + (449 - (i % 2) * 18)).join(' ') +
        'Z',
      '#fffae8',
      ink,
      3,
    );
    title(ordered ? '千问春节' : '千问春节免单', 0, -233, 92, ink, 'center');
    g.setLineDash([19, 15]);
    line('M-364 -167 L369 -167', ink, 4);
    g.setLineDash([]);
    if (ordered) {
      title('免单券', 0, 115, 166, red, 'center');
      for (let j = 0; j < 68; j++) box(-281 + j * 8, 197, 2 + ((j * 7) % 5), 83, ink);
    } else {
      title('据平台统计，上线', 0, -56, 59, blue, 'center');
      title('5 小时', 0, 111, 143, ink, 'center');
      title('超 500 万单', 0, 280, 126, red, 'center');
    }
    line('M-350 347L350 347', ink, 4);
  });
  pointer(1629 - 327 * ease(t, 21, 43), 874 - 67 * ease(t, 21, 43), blue);
}

function rates(t) {
  const c = blue,
    turn = ease(t, 0, 17),
    u = ease(t, 2, 13);
  local(519, 526, 16 * turn, () => {
    oval(0, 0, 383, 383, null, c, 7);
    oval(0, 0, 346, 346, null, c, 2);
    for (let i = 0; i < 120; i++) local(0, 0, i * 3, () => box(-2, -380, i % 5 ? 2 : 8, i % 5 ? 21 : 53, c));
  });
  local(520, 531, 0, () => {
    for (const a of [61 + t * 1.3, 164 + t * 0.25]) local(0, 0, a, () => path('M-14 0 L0 -263 14 0Z', ink));
    oval(0, 0, 24, 24, red);
    title('闲时', 0, 154, 74, c, 'center');
  });
  local(990, 0, 0, () => {
    title('DeepSeek V4.1 Flash', 0, 256, 78, ink, 'left', sans);
    title('API   /   每百万输出 token', 0, 379, 53, c, 'left', sans);
    box(0, 420, 806, 4, ink);
    title('高峰', 0, 603, 89, ink);
    title('8 元', 736, 607, 132, ink, 'right');
    title('闲时', 0, 805, 89, blue);
    title('4 元', 736, 808, 132, blue, 'right');
    box(0, 882, 786 * u, 9, c);
    pointer(785 * u, 882, c);
  });
}

// Each joint is drawn on its own axis, with independent hip, knee and ankle rotation.
function plate(len, w, paint) {
  local(
    0,
    0,
    0,
    () => {
      path('M-19 4L-24 16 -17 84 -10 99 14 99 23 73 22 11 10 4Z', cream, ink, 5);
      path('M-20 14 L-7 20 -2 90 -13 87Z', paint);
      for (let i = 0; i < 5; i++) line('M3 ' + (19 + i * 8) + 'l14 -5', ink, 2);
      oval(0, 0, 18, 18, ink, cream, 2);
      oval(0, 0, 10, 10, paint, cream, 2);
    },
    w / 48,
    len / 100,
  );
}
function sparringBot(t, flank) {
  const mirror = flank < 0 ? -1 : 1;
  const lane = Math.abs(flank);
  const advance = ease(t, 0, 14);
  const dip = ease(t, 9, 19) - ease(t, 19, 23);
  const airborne = clamp((t - 23) / 27);
  const height = 4 * airborne * (1 - airborne);
  const tuck = ease(t, 23, 30) - ease(t, 42, 50);
  const kick = ease(t, 32, 37) - ease(t, 39, 47);
  const brake = ease(t, 49, 53) - ease(t, 53, 62);
  const punch = ease(t, 1, 8) - ease(t, 11, 17) + ease(t, 46, 54);
  const bend = 12 + 36 * dip + 33 * brake + 48 * tuck;
  const scale = (lane === 0 ? 1.16 : lane === 1 ? 0.92 : 0.72) * (0.75 + 0.25 * advance);
  const ground = 982 - lane * (22 + advance * 40);
  const x = 960 + flank * (301 + 60 * advance + 44 * height) - (1 - advance) * 240;
  const pelvis = ground - (205 * Math.cos(rad(bend)) + 25) * scale - height * (312 - lane * 31);
  const accent = lane === 1 ? blue : red;
  oval(x, ground + 6, (193 - 73 * height) * scale, 13 * scale, '#3a21195c');
  local(
    x,
    pelvis,
    0,
    () => {
      for (const side of [-1, 1]) {
        const thigh = -side * bend - (side === 1 ? 36 : 6) * kick;
        const shin = side * bend - (side === 1 ? 134 : 0) * kick;
        local(side * 37, 0, thigh, () => {
          plate(100, 57, accent);
          local(0, 100, shin - thigh, () => {
            plate(105, 46, blue);
            local(
              0,
              105,
              -shin + side * 13 * tuck,
              () => {
                path('M-23 -8 L21 -8 45 10 46 24 -29 24Z', ink, cream, 3);
                box(-19, 11, 52, 5, accent);
              },
              side,
              1,
            );
          });
        });
      }
      local(0, -7, 15 * dip + 18 * brake - 12 * kick, () => {
        path('M-48 14L-51 -34 -31 -61 -41 -113 46 -113 28 -57 53 -27 46 11Z', ink, cream, 3);
        for (let i = 0; i < 4; i++) line('M-25 ' + (-30 - i * 12) + 'h48', cream, 3);
        path('M-48 -66L-75 -128 -65 -163 0 -178 68 -159 76 -125 48 -68 0 -50Z', accent, ink, 6);
        path('M-65 -150L0 -131 66 -148 46 -126 0 -104 -44 -122Z', cream, ink, 3);
        for (let i = 0; i < 5; i++) line('M-35 ' + (-99 + i * 7) + 'l27 10', ink, 2);
        oval(1, -114, 15, 15, ink);
        oval(1, -114, 7, 7, cream);
        box(-19, -201, 38, 35, ink);
        local(4, -222, 10 * dip - 8 * tuck, () => {
          path('M-47 0 L-43 -31 -21 -46 28 -45 49 -29 49 15 27 36 -22 35 -40 18Z', cream, ink, 6);
          path('M-35 -24L44 -22 46 5 23 17 -28 14Z', ink);
          line('M-19 -6L31 -7', cream, 5);
          box(13, -11, 18, 7, red);
          oval(-42, -4, 11, 21, accent, ink, 3);
        });
        for (const side of [-1, 1]) {
          const extension = side === 1 ? punch : 0.55 * tuck;
          const upper = -side * (27 + 60 * extension + 23 * tuck);
          const lower = -side * (153 - 64 * extension - 17 * tuck);
          local(side * 72, -144, upper, () => {
            plate(81, 53, accent);
            local(0, 81, lower - upper, () => {
              plate(82, 46, accent);
              path('M-21 75L20 76 24 105 15 117 -19 114 -28 94Z', ink, cream, 3);
              for (let i = 0; i < 3; i++) box(-19 + i * 10, 95, 4, 14, cream);
            });
          });
        }
      });
    },
    scale * mirror,
    scale,
  );
}
function robots(t) {
  local(
    960,
    485,
    0,
    () => {
      oval(0, 0, 378, 378, red);
      for (let i = 0; i < 70; i++) {
        const y = i * 10 - 345,
          w = Math.sqrt(374 ** 2 - y * y);
        line('M' + -w + ' ' + y + 'h' + 2 * w, '#f7d0a252', 2);
      }
    },
    0.6 + 0.44 * ease(t, 0, 23),
  );
  sunburst(960, 495, 391, 4 * ease(t, 0, 38), '#8e40174b');
  for (let j = 0; j < 18; j++) line('M' + (j * 118 - 38) + ' 805 l' + (j - 8) * 84 + ' 295', blue, 2);
  for (let j = 0; j < 8; j++) box(0, 805 + 4 * j * j, W, 3, blue);
  title('春晚', 110, 128, 100, ink);
  title('《武BOT》', 61, 237, 104, ink);
  for (const n of [-2, 2, -1, 1, 0]) sparringBot(t, n);
  const shock = ease(t, 50, 59);
  if (shock)
    opacity(1 - shock * 0.75, () => {
      for (let i = 0; i < 3; i++)
        oval(960, 988, 196 + shock * 810 + i * 56, 9 + shock * 49 + i * 7, null, red, 6);
    });
}
function ipo(t, ordered = false) {
  const u = ease(t, 0, 9),
    slide = ease(t, 21, 66);
  for (let i = 0; i < 12; i++)
    local(-130 + i * 233 + slide * 133, 954, 0, () => {
      path('M0 0L10 -624 43 -624 56 -721 177 -721 190 -624 210 -624 232 0Z', '#183b4c');
      for (let j = 0; j < 28; j++)
        for (let k = 0; k < 5; k++)
          box(31 + k * 35, -584 + j * 21, 17, 14, (k + j + i) % 4 ? '#a2c6ba' : '#1a3541');
    });
  local(
    935,
    540,
    -5 + u * 3,
    () => {
      path('M-817 -391L818 -391 818 376 -817 379Z', cream, ink, 12);
      for (let k = 0; k < 5; k++) {
        const r = 24 + k * 9;
        line(
          'M' +
            (-817 + r) +
            ' ' +
            (-391 + r) +
            'h' +
            (1635 - 2 * r) +
            'v' +
            (767 - 2 * r) +
            'h-' +
            (1635 - 2 * r) +
            'Z',
          blue,
          2,
        );
      }
      for (const x of [-731, 731])
        for (const y of [-310, 295]) {
          for (let i = 0; i < 17; i++) local(x, y, i * 11, () => oval(0, 0, 39, 18, null, blue, 1.5));
        }
      title('Anthropic', 0, -109, 177, ink, 'center');
      title(ordered ? 'ANT' : 'IPO 定价', 0, 38, 94, blue, 'center');
      title(ordered ? '纳斯达克上市' : '每股 83 美元', 0, 231, 148, ink, 'center');
      local(
        552,
        -8,
        -16,
        () => {
          oval(0, 0, 155, 155, null, red, 12);
          oval(0, 0, 133, 133, null, red, 3);
          title(ordered ? '11.19' : '11.18', 0, 32, 88, red, 'center');
        },
        1 + 0.33 * (1 - ease(t, 12, 19)),
      );
    },
    1.14 - 0.14 * u,
  );
  for (let j = 0; j < 7; j++) line('M0 ' + (1003 + j * 8) + 'L1920 ' + (918 + j * 8), ink, 4);
}
function silicon(t, ordered = false) {
  const u = ease(t, 0, 15),
    rand = seed(4932);
  opacity(1 - u, () => {
    for (let i = 0; i < 3; i++) oval(960, 988, 1006 + i * 56, 58 + i * 7, null, red, 6);
  });
  local(
    546 + 414 * (1 - u),
    538,
    -13 + u * 10 + 7 * ease(t, 51, 67),
    () => {
      for (let j = 0; j < 4; j++)
        local(0, 0, j * 90, () => {
          for (let i = 0; i < 22; i++) {
            const x = i * 30 - 311,
              d = rand() * 180;
            const y = 413 + d;
            line('M' + x + ' -354 v-' + (56 + d) + ' l' + x / 2 + ' -120 v-172', i % 5 ? blue : red, 4);
            box(x - 6, -416, 12, 64, ink);
            if (i % 4 === 0) oval(x, -y + ((t + i) % 20), 8, 8, red);
          }
        });
      box(-363, -366, 726, 732, ink);
      box(-343, -345, 686, 690, blue);
      for (let j = 0; j < 2; j++)
        for (let i = 0; i < 5; i++) {
          const x = j * 540 - 329,
            y = i * 130 - 316;
          box(x, y, 119, 115, ink);
          hatch(x + 8, y + 24, 98, 82, '#75ada9', 7);
        }
      box(-188, -318, 376, 634, '#92b5ac');
      for (let i = 0; i < 22; i++)
        for (let j = 0; j < 36; j++) box(i * 16 - 174, j * 17 - 306, 12, 13, rand() < 0.14 ? cream : blue);
      box(-278, -113, 556, 226, cream);
      title('H200', 0, 54, 149, ink, 'center', sans);
    },
    1.11 - 0.11 * u,
  );
  opacity(ease(t, 3, 11), () => {
    box(995, 0, 925, 1080, shade(995, 0, 1220, 0, '#f4e5c600', '#f3e0b6'));
    title(ordered ? '英伟达季报' : '英伟达披露', 1188, 345, 86, blue);
    title('已停止向', 1184, 535, 129, ink);
    title('中国市场', 1184, 702, 129, ink);
    title('出货', 1184, 883, 142, red);
    line('M1190 931h' + 590 * ease(t, 14, 37), red, 8);
  });
  // The centre mask opens to the dimensions of the typeset manuscript.
  const reveal = ordered ? 0 : ease(t, 57, 67);
  if (reveal)
    local(527, 582, 3, () => {
      const h = 436 * reveal;
      box(-338, -h, 677, 2 * h, cream);
      for (let i = 0; i < 12; i++) {
        const y = 361 - i * 22;
        if (y < h) line('M-288 ' + y + 'h560 M-288 ' + -y + 'h560', ink, 5);
      }
    });
}
function theorem(t, ordered = false) {
  const rand = seed(40);
  for (let j = 0; j < 5; j++)
    local(527, 582, j * 5 - 17 + Math.sin(0.07 * t + j) * 4, () => {
      box(-342, -440, 685, 882, ink);
      box(-338, -436, 677, 874, j === 4 ? '#fff4d7' : '#e5ce9e');
      for (let i = 0; i < 35; i++) {
        const y = -361 + i * 22;
        if (j === 4 && Math.abs(y) < 145) continue;
        for (let x = -288; x < 233; ) {
          const w = 14 + rand() * 53;
          box(x, y, w, rand() * 4 + 3, ink);
          x += w + 7;
        }
      }
      if (j === 4) {
        title('ζ(s)', 0, 84, 231, blue, 'center');
        local(186, 284, -17, () => {
          box(-118, -57, 237, 112, red);
          title('待核验', 0, 23, 63, cream, 'center');
        });
      }
    });
  title('黎曼猜想', 1057, 368, 157, ink);
  title('Alpöge 称与 Claude', 1063, 524, 71, blue);
  title('找到了证明', 1061, 687, 108, ink);
  title('学界仍在核验', 1062, 834, 87, red);
  pointer(1082 + 498 * ease(t, 19, 50), 869, red);
  const span = ordered ? 0 : ease(t, 55, 66);
  if (span)
    local(
      960,
      829,
      0,
      () => {
        for (let i = 0; i < 5; i++)
          line('M-970 ' + (-59 + i * 8) + ' Q0 ' + (-609 + i * 12) + ' 970 ' + (-59 + i * 8), ink, 4);
      },
      0.91 * span,
      0.91,
    );
}
function bridge(t, ordered = false) {
  const rand = seed(908);
  const u = ease(t, 0, 60),
    water = 795;
  for (let j = 0; j < 3; j++) {
    for (let i = 0; i < 13; i++) {
      const x = i * 199 - 220 + rand() * 87 - u * (32 + j * 22),
        y = 473 + j * 102 + rand() * 46;
      local(
        x,
        y,
        0,
        () => {
          box(-79, 0, 158, 147, j === 2 ? blue : '#b99e77');
          path('M-135 2Q-42 -13 -21 -84L25 -84Q69 -23 138 3 Q65 -6 -135 2Z', j ? ink : blue);
          for (let k = 0; k < 7; k++) box(-70 + k * 22, 21, 14, 65, cream);
          for (let k = 0; k < 12; k++) line('M' + (k * 4 - 24) + ' -76 l' + (k * 12 - 67) + ' 64', cream, 1);
        },
        0.72 + rand() * 0.5,
      );
    }
  }
  box(0, water, W, 330, shade(0, water, 0, H, '#b7c0a8', '#f3ddb5'));
  for (let i = 0; i < 370; i++) {
    const y = water + rand() * 291;
    box(rand() * 2000 - 64 + 19 * Math.cos(y + t * 0.2), y, rand() * 142 + 3, rand() * 3, blue);
  }
  local(
    960,
    829,
    0,
    () => {
      path('M-1020 -41 Q0 -634 1020 -41 L1020 21 792 31 Q0 -440 -792 31 L-1020 21Z', '#cc9559', ink, 9);
      for (let j = 0; j < 8; j++)
        line('M-970 ' + (-59 + j * 8) + ' Q0 ' + (-609 + j * 12) + ' 970 ' + (-59 + j * 8), ink, 3);
      for (let i = -20; i <= 20; i++) {
        const x = i * 44,
          y = -333 + 0.00028 * x * x;
        line('M' + x + ' ' + y + ' l72 102 M' + x + ' ' + y + 'l-74 101', ink, 4);
        line('M' + x + ' ' + y + ' v-73', ink, 5);
      }
      line('M-883 -187 Q0 -619 883 -187', ink, 6);
      for (let i = 0; i < 33; i++) {
        const x = i * 47 - 742 + u * (i % 2 ? 65 : -73),
          y = -342 + 0.00028 * x * x;
        local(
          x,
          y,
          0,
          () => {
            oval(0, -95, 11, 12, ink);
            path('M-9 -83 L9 -83 19 -17 -23 -17Z', i % 5 ? ink : red);
            line('M-6 -21 l-5 20 M5 -21 l9 20', ink, 6);
            if (i % 6 === 2) path('M-44 -112 Q0 -157 47 -112Z', red, ink, 2);
          },
          0.69 + rand() * 0.24,
        );
      }
    },
    0.91 + 0.14 * u,
  );
  local(610 + 510 * u, 898, 0, () => {
    path('M-221 -22 Q-71 4 195 -19 L144 24 -147 27Z', ink);
    path('M-99 -15 Q-94 -145 64 -93 Q120 -71 111 -14Z', '#b4683f', ink, 7);
    for (let j = 0; j < 10; j++) line('M' + (-92 + j * 18) + ' -16q11 -74 41 -76', ink, 3);
    line('M-137 -12 l-136 -182 M-166 -64 L-292 44', ink, 5);
  });
  if (ordered) return;
  title('《清明上河图》', 967, 197, 146, ink, 'center');
  title('卡兹克的三维复原短片', 965, 307, 65, blue, 'center');
  pointer(360 + 990 * u, 570 - 113 * Math.sin(u * Math.PI), red);
  const seal = ease(t, 74, 89);
  if (seal)
    local(
      410 + 20 * seal,
      476 - 220 * seal,
      0,
      () => {
        oval(0, 0, 221, 221, red);
        title('汴河', 0, 44, 136, cream, 'center');
      },
      seal,
    );
}

// Match the incoming swarm shot's ten rows, text selection and final cursor coordinates.
const stream = [
  'OpenClaw',
  '词元',
  '图形推理',
  'DeepSeek',
  '微信指数',
  '春晚',
  'Agent',
  '版权',
  '服务器',
  'MCP',
  '机器人',
  '黎曼猜想',
  '推理成本',
  '模型',
  '训练',
  'Sora',
  '具身智能',
  'API',
  '自动化',
  '实验室',
];
function flood(t, ordered = false) {
  const freeze = Math.min(t, 69),
    select = ease(t, 35, 66),
    squeeze = ease(t, 2, 29);
  const carry = ordered ? 1 - ease(t, 0, 45) : 0;
  const x = 430 + 997 * ease(freeze, 0, 64) + 961 * carry,
    y = 256 + 501 * ease(freeze, 5, 62) + 504 * carry;
  const r = 238 * (1 - ease(t, 22, 45));
  const rand = seed(899);
  local(960, 540, -6 * (1 - squeeze), () => {
    g.translate(-960, -540);
    for (let row = 0; row < 10; row++) {
      const baseline = 68 + row * 115;
      const delta = Math.abs(y - baseline + 42);
      const gap = Math.sqrt(Math.max(0, r * r - delta * delta));
      const speed = 12 + rand() * 23;
      let pos = -175 - speed * (65 - freeze) * (1 - ease(freeze, 48, 65));
      for (let j = 0; pos < W + 260; j++) {
        const index = (j * 3 + row * 7) % stream.length;
        const s = stream[index];
        const v = Math.sin(index * 892.37 + 432.12) * 60765.9732;
        const size = 52 + (v - Math.floor(v)) * 53;
        g.font = 'bold ' + size + 'px "Noto Serif CJK SC"';
        const w = g.measureText(s).width;
        if (gap && pos < x + gap && pos + w > x - gap) pos = x + gap;
        text(s, pos, baseline, size, [ink, blue, red, ink][index % 4], 'Noto Serif CJK SC', 'left');
        const highlight = clamp(select * 11 - row - pos / W);
        if (highlight > 0) box(pos, baseline - size + 10, w * highlight, size + 4, '#15859e66');
        pos += w + 26;
      }
    }
  });
  if (r > 0 && !ordered) {
    oval(x, y, r * 0.93, r * 0.93, red);
    local(x, y, 0, () => title('汴河', 0, 44, 136, cream, 'center'), r / 238);
  }
  if (!ordered)
    for (let i = 0; i < 6; i++) {
      const move = ease(freeze, 0, 33 + i * 4);
      const a = rad(i * 60 + freeze);
      const target = 215 + i * 280;
      const sweep = ease(t, 31 + i * 2, 53 + i * 2);
      opacity(1 - ease(t, 56, 66), () =>
        pointer(
          x + Math.cos(a) * (1 - move) * 456 + (target - x) * sweep,
          y + Math.sin(a) * (1 - move) * 394 + (945 - y) * sweep,
          i % 2 ? red : blue,
          -35 + i * 9,
          1.2,
        ),
      );
    }
  const stop = ease(freeze, 44, 68);
  if (ordered && r > 0) {
    oval(x, y, r * 0.7, r * 0.7, null, red, 3);
    oval(x, y, r * 0.65, r * 0.65, null, blue, 1.8);
  }
  pointer(x + (1740 - x) * stop, y + (857 - y) * stop, red, 0, ordered ? 0.91 + 0.74 * carry : 0.91);
}
// Adjacent exposures of the same engraved swallow advance with the film stock.
function seedance(t) {
  const travel = ease(t, 0, 36);
  title('Seedance 2.0', 103, 247, 192, ink, 'left', sans);
  title('视频模型', 1807, 239, 100, red, 'right');
  local(-150 - travel * 694, 415, -2, () => {
    box(0, -55, 3900, 628, ink);
    for (let i = 0; i < 56; i++) {
      for (const y of [-43, 527]) box(i * 68 + 19, y, 36, 33, cream);
    }
    for (let i = 0; i < 5; i++) {
      local(350 + 694 * i, 253, 0, () => {
        box(-337, -251, 674, 502, '#afc3b4');
        oval(110, -56, 145, 145, red);
        for (let k = 0; k < 44; k++) {
          const y = 16 + k * 5;
          const wave = 51 * Math.cos(i + k * 0.09 - t * 0.06);
          line('M-336 ' + (y + 30) + 'q154 ' + wave + ' 336 0 t336 0', blue, 3);
        }
        const phase = (t - 13) * 0.25 + (i - 1) * 1.23;
        local(
          0,
          46 * Math.cos(phase),
          -8 + 9 * Math.sin(phase),
          () => {
            const wing = 147 * Math.cos(phase);
            path('M-17 -16 Q-40 -90 -166 ' + (-95 + wing * 0.49) + ' Q-31 -20 -29 8Z', blue);
            path(
              'M-208 -39 L-62 -24 Q34 -47 99 -24 Q131 -77 169 -42 L223 -37 166 -20 Q115 39 -68 15 L-238 82 -116 4Z',
              ink,
            );
            path('M-66 -6 Q-120 ' + wing * 0.48 + ' -181 ' + wing + ' Q-26 ' + wing + ' 82 -12Z', ink);
            for (let j = 0; j < 6; j++)
              line(
                'M' +
                  (-55 + j * 15) +
                  ' -6 Q' +
                  (-80 + j * 16) +
                  ' ' +
                  wing * 0.48 +
                  ' ' +
                  (-143 + j * 18) +
                  ' ' +
                  wing * 0.82,
                cream,
                2,
              );
            oval(143, -42, 5, 5, cream);
            line('M-57 5 Q78 34 137 -16', cream, 5);
          },
          1.19,
        );
      });
    }
  });
  pointer(182 + 1520 * travel, 990 - 48 * travel, red, -13, 1.2);
}

// The clock face resolves into type blocks, then a cursor completes the matrix.
function astra(t) {
  const turn = ease(t, 0, 21);
  local(519, 526, -13 + turn * 13, () => {
    for (let j = 0; j < 9; j++)
      for (let i = 0; i < 9; i++) {
        const x = (i - 4) * 91,
          y = (j - 4) * 91;
        const order = i + j;
        const u = ease(t, order * 0.45, order * 0.45 + 9);
        const radius = Math.hypot(x, y);
        const radial = radius ? 369 / radius : 1;
        const scale = radial + (1 - radial) * u;
        const dist = Math.abs(i - 4) + Math.abs(j - 4);
        const fill = dist === 4 ? red : dist === 2 || dist === 0 ? blue : cream;
        local(
          x * scale,
          y * scale,
          30 * (1 - u),
          () => {
            box(-44, -44, 88, 88, ink);
            box(-40, -40, 80, 80, fill);
            if (fill !== cream) hatch(-33, -19, 66, 56, '#ffefca96', 9);
          },
          0.33 + 0.67 * u,
        );
      }
  });
  title('GPT-6', 1000, 449, 228, ink, 'left', sans);
  for (const [i, ch] of [...'Astra'].entries()) {
    const settle = ease(t, i, 6 + i);
    local(1096 + i * 157, 720 + (i % 2 ? -1 : 1) * 100 * (1 - settle), 12 * (1 - settle), () =>
      title(ch, 0, 0, 203, blue, 'center', sans),
    );
  }
  const x = 1000 + 770 * ease(t, 8, 28);
  box(1000, 799, x - 1000, 9, red);
  pointer(x, 799, red, -5, 1.35);
}

// Vertical covers fan out around a fixed spine. All artwork is original typography.
function shortDrama(t) {
  const spread = ease(t, 0, 14);
  const play = ease(t, 13, 22);
  sunburst(451, 521, 336, -t * 0.1, '#875b295b');
  for (const i of [-2, 2, -1, 1, 0]) {
    local(482 + i * 76 * spread, 534 + Math.abs(i) * 25 * spread, (i * 6 - 2) * spread, () => {
      box(-244, -434, 488, 868, ink);
      box(-231, -421, 462, 842, i % 2 ? red : blue);
      for (let j = 0; j < 80; j++) {
        const y = -395 + 10 * j;
        line('M-230 ' + y + ' q145 -32 230 0t230 0', '#f8eccf56', 2);
      }
      for (let j = 0; j < 3; j++) {
        const y = 260 - j * 62;
        path('M-229 ' + y + ' q142 -7 218 -78 l22 0 q80 71 218 78 l-75 -5 v39 h-303 v-39Z', ink, cream, 3);
      }
      if (i !== 0) return;
      oval(0, -42, 175, 175, red, cream, 4);
      for (const [k, char] of [...'持械入宋'].entries())
        title(char, k % 2 ? 85 : -85, k < 2 ? -135 : 61, 176, cream, 'center');
      local(
        0,
        265,
        0,
        () => {
          oval(0, 0, 71, 71, red, cream, 5);
          path('M-19 -36L39 0 -19 36Z', cream);
        },
        1 - 0.2 * Math.sin(play * Math.PI),
      );
      box(-193, 362, 386, 8, cream);
      box(-193, 362, 386 * ease(t, 22, 66), 8, red);
    });
  }
  pointer(660 - 171 * play, 931 - 122 * play, red, 2, 1.18);
  title('AI 短剧', 958, 178, 83, blue);
  title('《持械入宋》', 869, 372, 149, ink);
  title('全网累计播放', 959, 531, 94, ink);
  local(955, 796, 0, () => title('超 40 亿', 0, 0, 219, red), 1 + 0.047 * Math.sin(play * Math.PI));
  box(965, 844, 817 * ease(t, 12, 32), 6, blue);
  title('10 月 8 日', 966, 923, 60, ink);
  title('老十一剧场披露（新榜转引）', 966, 1003, 58, ink);
}

const headlines = [
  [195, (t) => lobster((t * 44) / 30)],
  [226, (t) => cup((t * 59) / 39)],
  [266, seedance],
  [303, (t) => rates((t * 59) / 32)],
  [336, astra],
  [374, (t) => ipo((t * 44) / 30)],
  [405, robots],
  [465, (t) => silicon((t * 67) / 42)],
  [508, shortDrama],
  [584, (t) => theorem((t * 66) / 54)],
  [639, (t) => bridge((t * 89) / 50)],
  [690, flood],
];

const scenes = [
  [195, lobster],
  [240, cup],
  [300, rates],
  [360, ipo],
  [405, robots],
  [465, silicon],
  [533, theorem],
  [600, bridge],
  [690, flood],
];
export function opening(f, mode) {
  if (f < 53) {
    night(f + 70);
    return;
  }
  if (!stock) {
    for (const [file, name] of [
      ['Serif', serif],
      ['Sans', sans],
    ]) {
      if (!GlobalFonts.registerFromPath('out/' + file + '.otf', name)) throw Error('Run typeface.py');
    }
    stock = layer(printStock);
    fibre = grain(true);
  }
  if (f < 195) {
    blackTitle(f);
    opacity(0.48, () => g.drawImage(fibre, 0, 0));
    return;
  }
  if (mode === 'chronology') {
    g.drawImage(stock, 0, 0);
    orderedShot(f);
    g.drawImage(fibre, 0, 0);
    return;
  }
  const hotspots = mode === 'hotspots';
  const [start, draw] = (hotspots ? headlines : scenes).findLast(([a]) => a <= f);
  const t = f - start;
  g.drawImage(stock, 0, 0);
  draw(t);
  if (t < 9 && start < 405 && (!hotspots || start === 195)) {
    const u = 1 - ease(t, 0, 9);
    for (let j = 0; j < 90; j++) {
      const edge = 1920 - u * (920 + Math.cos(j * 0.15) * 60);
      box(edge, j * 12, W, 12, '#ecd9b2');
      box(edge - 11, j * 12, 8, 12, j % 2 ? blue : ink);
    }
    pointer(W - u * 920, 260 + 380 * u, red);
  }
  g.drawImage(fibre, 0, 0);
}

// The bridge soffit becomes the arch of an imagined fountain court. Both buildings
// are drawn here from simple parts, with the same vanishing point on the river.
function garden(t) {
  const grow = ease(t, 2, 27);
  const rise = ease(t, 13, 32);
  const spray = ease(t, 22, 40);
  const rand = seed(1214);
  box(0, 800, W, 280, shade(0, 800, 0, 1080, '#80a7a0', '#efd59e'));
  for (let i = 0; i < 286; i++) {
    const y = 803 + rand() * 275;
    box(rand() * 1920 + 20 * Math.sin(y + t * 0.13), y, 13 + rand() * 110, 2, blue);
  }
  local(
    960,
    816,
    0,
    () => {
      for (let i = -13; i <= 13; i++) line('M' + i * 50 + ' 0 L' + i * 98 + ' 270', '#1a313f70', 2);
      for (let i = 0; i < 7; i++) box(-895 + i * 17, -13 * i, 1790 - 34 * i, 12, i % 2 ? ink : '#b58151');
      for (const side of [-1, 1])
        local(
          0,
          0,
          0,
          () => {
            // Broken stone courses are visible behind the rising facade.
            for (let i = 0; i < 35; i++) {
              const x = rand() * 672 + 120,
                y = rand() * 75 - 100;
              local(x, y, rand() * 30 - 15, () => {
                box(-45, -22, 89, 44, ink);
                box(-41, -18, 81, 36, '#b59873');
                hatch(-36, -4, 70, 21, ink, 6);
              });
            }
            const wing = 260 * grow;
            box(225, -80 - wing, 555, wing, '#cfab74');
            for (let i = 0; i < 4; i++) {
              const x = 287 + i * 133;
              local(
                x,
                -77,
                0,
                () => {
                  path('M-45 0V-136 A45 45 0 0 1 45 -136V0Z', blue, ink, 5);
                  line('M0 -177V0 M-45 -135H45 M-45 -66H45', cream, 5);
                },
                1,
                Math.max(0.001, grow),
              );
            }
            for (let i = 0; i < 5; i++) {
              const x = 239 + i * 133;
              const ruin = [185, 106, 63, 82, 149][i];
              const h = ruin + (284 - ruin) * grow;
              local(x, -74, 0, () => {
                path('M-29 0 L-23 -' + h + ' l18 8 12 -17 17 6 L29 0Z', '#f4dab0', ink, 5);
                for (let k = -2; k < 3; k++) box(k * 8, -h + 13, 3, h - 13, blue);
                for (let k = 0; k < 3; k++) box(-37 + k * 3, -12 * k, 74 - 6 * k, 6, ink);
                if (grow > 0.6) for (let k = 0; k < 3; k++) box(-35 - k * 3, -h - 10 * k, 70 + k * 6, 6, ink);
              });
            }
            local(
              200,
              -360,
              0,
              () => {
                box(0, -43, 645, 50, ink);
                box(0, -39, 645, 27, '#b59156');
                for (let i = 0; i < 36; i++) box(18 * i, -34, 10, 17, cream);
                for (let i = 0; i < 12; i++) {
                  box(i * 52 + 26, -91, 10, 50, ink);
                  oval(i * 52 + 31, -63, 10, 11, blue, ink, 2);
                }
                box(0, -92, 642, 9, ink);
              },
              Math.max(0.001, rise),
              1,
            );
          },
          side,
          1,
        );
      const crown = 174 * rise;
      local(
        0,
        -63,
        0,
        () => {
          path(
            'M-208 0 V-303 Q-168 -457 0 -457 Q168 -457 208 -303 V0 H136 V-240 A136 136 0 0 0 -136 -240 V0Z',
            '#e5c792',
            ink,
            8,
          );
          for (let i = 0; i < 5; i++)
            line(
              'M-' +
                (147 + i * 10) +
                ' -240 a' +
                (147 + i * 10) +
                ' ' +
                (147 + i * 10) +
                ' 0 0 1 ' +
                (294 + i * 20) +
                ' 0',
              blue,
              3,
            );
          for (let i = 0; i < 21; i++) local(0, -240, i * 9, () => line('M142 0H204', ink, 3));
          for (const x of [-201, -151, 151, 201]) box(x, -248, 9, 248, ink);
          if (rise > 0)
            local(
              0,
              -411,
              0,
              () => {
                path(
                  'M-286 26 Q-198 13 -151 -32 Q-38 -118 0 -93 Q65 -99 151 -32 Q191 4 286 26 L286 47 H-286Z',
                  cream,
                  ink,
                  7,
                );
                line('M-265 25 Q-137 -4 0 -84 Q152 -1 265 25', red, 8);
                oval(0, -19, 34, 34, red, ink, 4);
                for (let i = 0; i < 20; i++) local(0, -19, i * 18, () => line('M5 0H26', cream, 2));
              },
              1,
              rise,
            );
        },
        1,
        0.65 + crown / 574,
      );
      for (let j = 0; j < 3; j++) {
        const y = 80 - j * 65;
        oval(0, y, 452 - j * 108, 42 - j * 7, cream, ink, 7);
        oval(0, y - 10, 430 - j * 108, 23 - j * 4, blue, ink, 4);
      }
      for (let i = -10; i <= 10; i++) {
        const x = i * 37;
        const h = spray * (475 - Math.abs(i) * 26 + 14 * Math.cos(i + t * 0.35));
        if (spray > 0) line('M0 -60 Q' + x * 0.62 + ' ' + (-h - 55) + ' ' + x * spray + ' 59', '#fff4d7', 4);
      }
    },
    1 + 0.02 * spray,
  );
}

function recreation(t) {
  const wipe = ease(t, 29, 44);
  if (wipe < 1) bridge(Math.min(t * 1.7, 60), true);
  if (wipe > 0) {
    g.save();
    g.beginPath();
    g.ellipse(960, 823, 1460 * wipe, 1010 * wipe, 0, 0, Math.PI * 2);
    g.clip();
    g.drawImage(stock, 0, 0);
    garden(t - 36);
    g.restore();
  }
  title(t < 36 ? '《清明上河图》' : '圆明园', 960, 137, 122, ink, 'center');
  title('数字生命卡兹克的创意复原    /    GPT-6.3 Astra', 960, 222, 59, blue, 'center');
  pointer(260 + 1390 * ease(t, 0, 78), 610 - 125 * Math.sin((Math.PI * t) / 81), red, 0, 1.2);
}

function skydive(t) {
  // One instruction is carried from an email selection into a maps search.
  const select = ease(t, 10, 18);
  const transfer = ease(t, 18, 27);
  const type = ease(t, 27, 36);
  const search = ease(t, 37, 44);
  const jump = ease(t, 43, 54);
  title('Skydive', 100, 181, 132, ink, 'left', sans);
  title('用地图查邮件里的地址', 1811, 171, 86, blue, 'right');
  box(106, 221, 1700, 6, ink);
  function window(x, y, w, h, label, color) {
    box(x + 15, y + 17, w, h, '#39230d4f');
    box(x, y, w, h, ink);
    box(x + 6, y + 6, w - 12, h - 12, cream);
    box(x + 6, y + 6, w - 12, 103, color);
    title(label, x + 48, y + 81, 65, cream);
    for (let i = 0; i < 3; i++) oval(x + w - 60 - i * 46, y + 54, 13, 13, cream);
  }
  window(99, 298, 730, 614, '邮件', blue);
  path('M165 473H288V554H165Z M165 473L226 523 288 473', null, blue, 6);
  title('见面地点', 335, 543, 67, ink);
  box(160, 600, 575, 3, ink);
  box(154, 648, 499 * select, 114, '#4caaa593');
  title('梧桐路口', 174, 741, 102, ink);
  for (let i = 0; i < 3; i++) box(173, 802 + 22 * i, 457 - i * 64, 5, blue);
  window(887, 286, 916, 674, '地图', ink);
  g.save();
  g.beginPath();
  g.rect(893, 396, 904, 558);
  g.clip();
  local(
    1391,
    760,
    0,
    () => {
      box(-700, -461, 1310, 900, '#d8cc9e');
      path('M-685 -300 Q-128 -340 -194 -51 T-148 310 H-352 Q-373 134 -326 -49 T-680 -199Z', '#71a5a4');
      for (let i = -8; i < 9; i++) {
        line('M' + i * 119 + ' -440l-286 996', cream, 18);
        line('M-656 ' + i * 92 + 'l1210 118', cream, 15);
      }
      line('M-610 0H660M0 -440V440', ink, 34);
      line('M-610 0H660M0 -440V440', cream, 24);
    },
    0.85 + 0.35 * search,
  );
  g.restore();
  box(937, 425, 813, 136, ink);
  box(944, 432, 799, 122, cream);
  title('梧桐路口'.slice(0, Math.floor(4 * type)), 980, 522, 80, ink);
  box(1600, 431, 144, 124, red);
  oval(1662, 484, 29, 29, null, cream, 9);
  line('M1683 505l31 30', cream, 9);
  if (search)
    local(
      1391,
      760,
      0,
      () => {
        path('M0 0 Q-86 -93 -67 -136 A70 70 0 1 1 67 -136 Q86 -93 0 0Z', red, cream, 6);
        oval(0, -121, 27, 27, cream);
      },
      search,
    );
  const start = ease(t, 0, 10);
  const x = 1650 - 1474 * start + 471 * select + 356 * transfer + 630 * type - 242 * jump;
  const y = 610 + 115 * start - 217 * transfer + 252 * jump;
  pointer(x, y, red, 0, 1.2 + 0.45 * jump);
}

const orderedDrawings = {
  lobster: (t) => lobster(t * 1.75, true),
  cup: (t) => cup(t * 1.8, true),
  seedance: (t) => seedance(t * 1.25),
  robots: (t) => robots((t * 59) / 50),
  astra: (t) => astra(t * 1.3),
  rates: (t) => rates(t * 1.8),
  shortDrama: (t) => shortDrama(t * 1.21),
  ipo: (t) => ipo(t * 1.65, true),
  theorem: (t) => theorem(t * 1.8, true),
  silicon: (t) => silicon(t * 1.8, true),
  bridge: recreation,
  garden: (t) => recreation(t + 36),
  skydive,
};
function orderedShot(f) {
  if (f >= 690) return flood(f - 690, true);
  const entry = chronology.findLast((e) => e.frame <= f);
  orderedDrawings[entry.shot](f - entry.frame);
}
