#pragma once
#include "press.hpp"

// Positions in a printing galley travel through the near plane. All rows share
// one camera, but the near rows overtake the moving vanishing point.
const array<string, 12> operation = {
    "查改动", "排花瓣",  "检查手稿", "复原虹桥", "Agent", "MCP",
    "Skill",  "Harness", "Loop",     "Swarm",    "校样",  "交回任务"};
const array<string, 12> news = {
    "千问春节免单",   "腾讯 QClaw 停运", "Sora API 停服", "马车制造专业",
    "春晚机器人叠衣", "闲时价",          "青年焦虑自评",  "无锡昇腾集群",
    "图书版权案",     "预印本",          "黎曼猜想",      "学界仍在核验"};
const array<string, 10> models = {
    "GPT-6.3 Astra",       "Claude Opus 5.6", "Gemini 3.1 Pro", "Grok 4.7",
    "DeepSeek V4.1 Flash", "Seedance 2.0",    "Qwen4-35B-A3B",  "Grok 4.6",
    "GPT-6 Astra",         "MiniMax H3"};
void tunnel(int f, double density, double dusk, bool v7 = false) {
  // Save the maths story, including small type, for the screen in the room.
  static const array<string, 12> columns = {
      "编程助手", "检查手稿", "交回任务", "云端队友", "工具调用", "自动排版",
      "复原虹桥", "校对", "改代码", "绘制轮廓", "检查改动", "重排花瓣"};
  const auto &headlines = v7 ? columns : news;
  double rush = ramp(f, 1160, 1319),
         dolly = (f - 795) * .009 + 4.75 * pow(rush, 2);
  P vanishing{960 + 185 * sin(f * .022) + 410 * dusk,
              540 + 89 * cos(f * .033) - 170 * dusk};
  for (int n = 11; n >= 0; n--) {
    double z = (n + 1 - fmod(dolly, 1.)) * .65 + .026;
    int layer = n + int(dolly);
    double scale = 1.48 / z,
           roll = .072 * sin(z + f * .02) + rush * .59 * sin(f * .04 - z * .3);
    start();
    place(vanishing, roll, scale);
    for (int j = -6; j <= 6; j++)
      for (int i = -2; i <= 2; i++) {
        if (abs(j) < 3 && abs(i) < 2)
          continue;
        int idx = abs(13 * i + 7 * j + layer * 17);
        double x = 530 * i + 77 * sin(layer + j * .63), y = 113 * j;
        double r = hypot(x * scale / 950, y * scale / 540);
        if (r < .29 || abs(x * scale) > 1600 || abs(y * scale) > 981)
          continue;
        double weight = density * ramp(r, .38, .94) * ramp(z, 7.4, 1.6);
        if (f > 1060) {
          P screen = vanishing + polar(roll + atan2(y, x), scale * hypot(y, x));
          double clear =
              max(abs(screen.x - 960) / 610., abs(screen.y - 530) / 275.);
          weight *= .1 + .9 * ramp(clear, .75, 1.38);
        }
        if (weight < .025)
          continue;
        Color c = tint(idx % 4 == 1 ? red
                       : idx % 6    ? ink
                                    : blue,
                       idx % 4 ? 0x93d0cf : paper, dusk);
        int track = layer % 3;
        const auto &word = track == 0   ? operation[idx % operation.size()]
                           : track == 1 ? headlines[idx % headlines.size()]
                                        : models[idx % models.size()];
        if (word == "黎曼猜想")
          c = red;
        type(word, {x, y},
             track == 2 ? 42
             : idx % 5  ? 43
                        : 56,
             c,
             track == 2 ? italic
             : idx % 3  ? black
                        : serif,
             weight);
        if (idx % 6 == 2) {
          rule({x - 170, y + 41}, {x + 170, y + 41}, c, 2, weight);
          pointer({x + 168, y + 38}, c, .72 * weight);
        }
      }
    end();
  }
}
void math(double f) {
  double progress = ramp(f, 819, 847), scan = ramp(f, 846, 886),
         leave = ramp(f, 922, 946);
  start();
  place({486 - 760 * leave, 540}, -.07 + .04 * scan, .58 + .42 * progress);
  for (int i = -10; i <= 10; i++) {
    rule({-387., 42. * i}, {387., 42. * i}, blue, 1, .26);
    rule({i * 38., -420}, {i * 38., 420}, blue, 1, .26);
  }
  teeth({}, 340, 132, f * .0018, blue);
  ring({}, 324, blue, 2);
  ring({}, 341, ink, 1);
  // A line through the critical strip, not a plot of measured roots.
  rule({-364, 0}, {364, 0}, ink, 2);
  rule({0, -443}, {0, 443}, red, 5);
  type("ζ", {0, -40}, 482, ink, black);
  type("Re(s) = 1/2", {0, 253}, 52, red, italic);
  double y = 382 - 755 * scan;
  rule({-380, y}, {380, y}, red, 4);
  pointer({380, y}, red, 1.28);
  for (double r : {18., 31., 49.})
    ring({0, y}, r, red, 3);
  end();
  start();
  place({960 + 180 * (1 - progress) + 1150 * leave, 523 - 29 * scan}, 0,
        progress * .04 + .96);
  type("黎曼猜想", {-87, -235}, 232, red, black, progress, 0);
  rule({0, -92}, {710 * progress, -92}, ink, 4);
  rule({0, -80}, {710 * progress, -80}, red, 1.5);
  type("Lean FRO  /  Mathlib Initiative", {0, -18}, 45, blue, latin, progress,
       0);
  type("陈述和代码通过形式化检查", {0, 98}, 62, ink, serif, ramp(f, 831, 848),
       0);
  type("证明宣称仍待学界核验", {0, 234}, 73, red, black, ramp(f, 847, 862), 0);
  if (f > 865) {
    double t = ramp(f, 865, 892);
    move({0, 307});
    curve({222, 323}, {374 * t, 290}, {725 * t, 302});
    stroke(red, 5);
  }
  end();
}
double arch(double x) { return 857 - 300 * (1 - pow((x - 960) / 880., 2)); }
void woodcut(int f, bool recut = false) {
  double u = ramp(f, 916, 972), drift = (f - 940) / 120.,
         out = ramp(f, 1048, 1079);
  start();
  place({960, 570 + 465 * (1 - u) + 560 * out}, 0, .96 + .15 * drift);
  place({-960, -570});
  gen.seed(718);
  for (int k = 0; k < 220; k++) {
    double x = rnd() * 2380 - 340 + drift * 67, y = 892 + 238 * rnd();
    rule({x, y}, {x + 17 + 72 * rnd(), y}, blue, rnd() * 3, .6);
  }
  for (int i = 0; i < 3; i++) {
    start();
    place({-250 + 1000. * i, 812. + i * 37}, 0, 1.05);
    for (int k = 0; k < 48; k++) {
      double x = rnd() * 560, y = -55 - (1 - abs(x - 280) / 300) * 192 * rnd();
      rule({x, y}, {x, 60}, blue, 3, .24);
      rule({x, y}, {x + 54, y + 43}, blue, 2, .24);
    }
    end();
  }
  // Build the timber ribs out from both banks. The cursor that places the
  // last member turns into the red parasol on the moving crowd.
  for (int side : {-1, 1}) {
    for (int i = 0; i < 22; i++) {
      double x = 960 + side * (880 - 40 * i),
             t = ramp(f, 914 + i * 1.16, 926 + i * 1.16);
      if (t == 0)
        continue;
      double z = x - side * 40 * t;
      poly({{x, arch(x)}, {x, arch(x) + 89}, {z, arch(z) + 89}, {z, arch(z)}},
           0xc18b53);
      for (int k = 0; k < 6; k++)
        rule({x, arch(x) + k * 13.}, {z, arch(z) + k * 13.}, ink,
             k % 3 ? 1.35 : 4.5);
      for (int j : {-1, 1}) {
        double d = z + side * 98 * j;
        rule({x, arch(x) + 61}, {d, arch(d) + 145}, ink, 13);
        rule({x, arch(x) + 61}, {d, arch(d) + 145}, paper, 2.5);
      }
      if (i % 2 == 0) {
        rule({x, arch(x)}, {x, arch(x) - 86}, ink, 9);
        dot({x, arch(x) - 90}, 8, ink);
      }
      for (int j : {0, 1})
        rule({x, arch(x) - 67 + j * 29.}, {z, arch(z) - 67 + j * 29.}, ink, 5);
    }
    double x = 960 + side * 880 * (1 - ramp(f, 917, 957));
    if (f < 958)
      pointer({x, arch(x)}, side < 0 ? red : blue, 1.4);
  }
  for (int j = 0; j < 28; j++) {
    double x = 52 + j * 66 + 84 * drift + 8 * sin(j), y = arch(x),
           stride = sin(j + f * .23) * 12;
    start();
    double height = .69 + .31 * rnd();
    if (abs(x - 960) < 880 * (1 - ramp(f, 917, 957))) {
      end();
      continue;
    }
    place({x, y}, -.15, height);
    dot({0, -113}, 14, ink);
    dot({-8, -126}, 7, ink);
    poly({{-9, -100}, {10, -98}, {26, -33}, {-22, -33}}, j % 4 ? ink : blue);
    rule({0, -88}, {26, -57}, ink, 8);
    rule({3, -44}, {9 + stride, 0}, ink, 9);
    rule({-2, -44}, {-9 - stride, 0}, ink, 9);
    if (j % 7 == 3) {
      rule({26, -57}, {12, -174}, ink, 4);
      move({-54, -146});
      curve({-40, -179}, {65, -193}, {80, -158});
      closePath();
      fill(red);
      for (int k = -3; k <= 3; k++)
        rule({10, -178}, {12. + k * 20, -152. - k * 2}, paper, 1.7);
    }
    end();
  }
  start();
  place({590 + 376 * drift, 913}, 0, .9);
  poly({{-211, -60}, {195, -57}, {124, 4}, {-159, 4}}, ink);
  for (int j = 0; j < 5; j++)
    rule({-157., -9. - j * 9}, {119., -9. - j * 9}, paper, 1.6);
  move({-114, -62});
  curve({-106, -153}, {76, -175}, {104, -62});
  closePath();
  fill(blue);
  for (int j = -4; j <= 4; j++)
    rule({j * 20., -66}, {j * 17., -122. + j * j * 1.5}, paper, 2.2);
  rule({143, -62}, {211, 40}, red, 6);
  dot({147, -129}, 12, ink);
  rule({147, -118}, {146, -64}, ink, 17);
  end();
  end();
  double alpha = ramp(f, 934, 951) * (1 - out);
  if (recut)
    return;
  type("《清明上河图》", {937, 167}, 108, ink, black, alpha);
  type("卡兹克的复原短片里有座虹桥", {955, 300}, 54, blue, serif, alpha);
}
void cascade(int f, bool recut = false, bool v7 = false) {
  double dark = v7 ? ramp(f, 1211, 1259) : ramp(f, 1271, 1319);
  double burst = ramp(f, 1150, 1292);
  if (!recut && f >= 820 && f < 946)
    math(f);
  if (f > 913 && f < 1080)
    woodcut(f, recut);
  if (!recut && f >= 1058) {
    double duration = ramp(f, 1058, 1077) * (1 - ramp(f, 1120, 1136));
    start();
    place({960, 520}, -.042, .86 + .21 * ramp(f, 1058, 1147));
    type("Sora API 停服", {}, 143, ink, black, duration);
    type("OpenAI 帮助页仍列出导出步骤", {0, 165}, 57, blue, serif, duration);
    rule({-532, -138}, {532, -138}, red, 6, duration);
    end();
    double emotion = ramp(f, 1136, 1148) * (1 - ramp(f, 1195, 1206));
    start();
    place({960, 514}, .055, .94 + .1 * ramp(f, 1134, 1206));
    type("B 站旧评 · 匿名转述", {0, -170}, 48, blue, sans, emotion);
    type("能省时间", {0, -38}, 106, ink, black, emotion);
    type("也担心考核和裁员", {0, 113}, 101, red, black, emotion);
    end();
  }
  paint(night, dark);
  tunnel(f, (.17 + .62 * ramp(f, 1040, 1190)) * (1 - dark), dark, v7);
  if (f >= (recut ? 1206 : 1068) && f < 1300) {
    // Foreground type races past the camera. Keep the central reading area
    // clear.
    for (int i = 0; i < 6; i++) {
      double u = unit((f - 1068 - i * 34) / 54.);
      if (u <= 0 || u >= 1)
        continue;
      double z = 1. / (1.12 - u), side = i % 2 ? 1. : -1.;
      start();
      place({960 + side * 211 * z, 540 - side * (161 + 115 * z)},
            .12 * side - .17 * u, z);
      type(array<string, 6>{"Grok 4.7", "春晚机器人叠衣", "Agent",
                            "千问春节免单", "GPT-6.3 Astra", "校样"}[i],
           {}, i == 4 ? 52 : 66, i % 3 ? ink : blue,
           (i == 0 || i == 2 || i == 4) ? italic : black,
           .79 * ramp(u, 0, .44) * (1 - dark));
      end();
    }
  }
  if (f >= 1186) {
    P origin{960 + 489 * dark, 540 - 222 * dark};
    for (int i = 0; i < 170; i++) {
      double t = fmod((i * .073) + .017 * (f - 1186) + burst * .57, 1.),
             angle = i * 2.4 + sin(f * .021) * .68;
      P q = origin + polar(angle, 510 + 750 * t * t);
      double size = (.27 + t * 1.25) * ramp(f, 1186, 1261) * (1 - dark);
      pointer(q, i % 4 == 1 ? red : i % 2 ? ink : blue, size, angle - .4);
    }
    if (relay::ensemble) {
      for (int j = 0; j < 3; j++) {
        double fly = ramp(f, 1201 + 3 * j, 1254 + j);
        P p = cubic({230. + 712 * j, 865. - 351 * j},
                    {640. + 341 * j, 436. + 103 * j},
                    {648. + 208 * j, 966. - 324 * j}, {1449, 318}, fly);
        double alpha =
            ramp(f, 1206, 1215) * (1 - ramp(f, 1244 - j * 3, 1255 - j * 4));
        relay::lead(array{3, 4, 6}[j], p, .98 * alpha, 1.15);
      }
    }
    if (!v7) {
      double alpha = ramp(f, 1205, 1215) * (1 - ramp(f, 1255, 1271));
      start();
      place({960, 525}, .067 * sin((f - 1213) * .065),
            .88 + .25 * ramp(f, 1203, 1288));
      type("效率越高，", {0, -91}, 136, ink, black, alpha);
      type("为什么越累？", {0, 89}, 153, red, black, alpha);
      end();
    }
    // Match the following hand-off's lit screen at (1449,318).
    if (dark > 0) {
      for (int i = 0; i < 34; i++) {
        double x = 406. + i * 39 + 41 * (1 - dark),
               y = 308 + 122 * sin(i * 1.4) + 94 * sin(i * .34);
        box(x, y, 38, 706 - y);
        fill(0x43717c, dark * .4);
        for (int k = 0; k < 10; k++)
          if ((i * 11 + k * 5) % 9 < 4) {
            box(x + 4 + (k % 2) * 14, y + k * 23, 7, 5);
            fill(0xffdd95, dark * .45);
          }
      }
      for (int i = 0; i < 3; i++) {
        move({460, 63. + i * 20});
        curve({781, 150. + i * 20}, {1303, 81. + i * 20}, {1530, 3. + i * 20});
        stroke(ink, 3, dark);
      }
      move({1400, 80});
      line({1688, 143});
      line({1688, 367});
      line({1400, 352});
      closePath();
      color(night, dark);
      cairo_fill_preserve(g);
      stroke(0x90d6df, 4, dark);
      for (int i = 0; i < 8; i++) {
        double y = 147 + i * 23.;
        rule({1426, y}, {1426 + 180 + 50 * cos(i * 3.), y + 33}, 0x90d6df, 4,
             dark * .5);
      }
      dot(origin, 15, 0xfff4d6, dark);
      ring(origin, 24, 0xffb347, 3, dark);
      ring(origin, 47, 0xffb347, 1, dark);
    }
    if (!v7 && f >= 1262) {
      double enter = ramp(f, 1262, 1285), near = ramp(f, 1285, 1319);
      start();
      place({960 - 554 * near, 531 + 17 * near}, -.06 + .06 * near,
            .28 + .85 * enter - .65 * near);
      type("黎曼猜想", {0, 0}, 307, tint(red, 0xff5239, dark), black, enter);
      type("证明宣称仍待学界核验", {0, 242}, 66, tint(ink, paper, dark), black,
           enter);
      end();
    }
  }
}
