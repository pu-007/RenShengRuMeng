#pragma once
#include "press.hpp"

// The same engraved specimen passes from one tool to the next.
void leaf(P p, double angle, double scale, Color c) {
  start();
  place(p, angle, scale);
  move({0, 0});
  curve({35, -94}, {127, -83}, {249, 0});
  curve({164, -9}, {104, 112}, {0, 0});
  fill(c);
  for (int i = 0; i < 43; i++) {
    double u = i / 44., x = u * 238, y = 55 * sin(u * pi);
    move({x, 0});
    curve({x + 13, -20 * u}, {x + 21, -y}, {x + 42 - 21 * u, -y * .93});
    move({x, 0});
    curve({x + 10, 7}, {x + 18, y * .64}, {x + 29, y * .71});
  }
  stroke(paper, 1.45, .88);
  rule({0, 0}, {249, 0}, paper, 3);
  end();
}
void stem() {
  move({-15, 130});
  curve({28, 271}, {-105, 317}, {-21, 602});
  stroke(ink, 13);
  move({-17, 130});
  curve({25, 271}, {-108, 317}, {-23, 602});
  stroke(paper, 2);
  leaf({-47, 380}, -2.55, 1.12, blue);
  leaf({-29, 310}, -.72, 1, blue);
  leaf({-46, 475}, -.41, .77, ink);
  poly({{-41, 329}, {-76, 296}, {-49, 359}}, ink);
  poly({{-44, 502}, {-92, 468}, {-45, 529}}, ink);
}
void blossom(int rings = 5, Color c = red) {
  for (int k = rings - 1; k >= 0; k--) {
    int n = k + 3;
    for (int j = 0; j < n; j++) {
      start();
      place({}, tau * j / n + 1.16 * k, .36 + .36 * k);
      move({0, 0});
      curve({-51, -10}, {-70, -77}, {-42, -103});
      curve({-33, -126}, {8, -107}, {32, -114});
      curve({88, -96}, {39, -7}, {0, 0});
      color(c);
      cairo_fill_preserve(g);
      stroke(paper, 2.5);
      for (int h = -13; h <= 13; h++) {
        double x = h * 3.4;
        move({0, 0});
        curve({x * .45, -14}, {x * .89, -37},
              {x, -93 + 17 * sin(x * .035 + k)});
      }
      stroke(paper, .89, .68);
      end();
    }
  }
  dot({}, 11, ink);
}
void specimen(P p, double scale, double angle = 0) {
  start();
  place(p, angle, scale);
  stem();
  blossom();
  end();
}
void pathCursor(P a, P b, double t, Color c, int style) {
  P m{(a.x + b.x) / 2, a.y}, n{(a.x + b.x) / 2, b.y};
  move(a);
  curve(m, n, b);
  stroke(c, 1.5, .35);
  for (int i = 0; i <= 50; i++)
    line(cubic(a, m, n, b, i * t / 50));
  stroke(c, 5);
  pen(cubic(a, m, n, b, t), c, 1.2, 0, style);
}
void reveal(const string &s, P p, double size, double u, Color c,
            Font face = black) {
  start();
  box(p.x - 6, p.y - size, size * (s.size() / 3. + .15) * u, size * 2);
  cairo_clip(g);
  type(s, p, size, c, face, 1, 0);
  end();
}
void agent(double f) {
  start();
  place({0, 0}, 0, 1 + .00038 * f);
  double split = ramp(f, 8, 33);
  for (int j = 0; j < 3; j++) {
    double y = (j - 1) * 269;
    Color c = j == 0 ? red : j == 1 ? blue : ink;
    P hub{750, 533}, dest{1300, y + 533};
    double u = ramp(f, 10 + 5 * j, 38 + 5 * j);
    pathCursor(hub, dest, u, c, array{3, 4, 6}[j]);
    // The three copies leave the original A and set down their own plates.
    P worker = cubic(hub, {1025, hub.y}, {1025, dest.y}, dest, u);
    type("Agent", worker + P{-73, -41}, 44, c, italic, ramp(u, .46, .8));
    start();
    place({1340, dest.y}, 0, .08 + .92 * u);
    if (j == 0) {
      start();
      place({100, -4}, .1, .43);
      blossom();
      end();
    }
    if (j == 1)
      leaf({0, 44}, -.4, .9, blue);
    if (j == 2) {
      move({0, 0});
      curve({23, -122}, {139, 112}, {196, -66});
      stroke(ink, 9);
      poly({{74, -29}, {97, -69}, {96, -20}}, ink);
    }
    end();
    reveal(array<string, 3>{"排花瓣", "刻叶脉", "勾花茎"}[j], {1590, dest.y},
           57, ramp(f, 31 + j * 6, 47 + j * 6), c);
  }
  teeth({420, 526}, 358, 130, -f * .002, ink, .38);
  ring({420, 526}, 351, ink, 2);
  ring({420, 526}, 322, blue, 1.5, .6, .45, 4.6);
  cross({420, 175});
  cross({420, 877});
  type("一朵玫瑰，分头来排", {421, 697}, 49, ink, black, split);
  type("Agent", {413, 505}, 186, ink, italic);
  for (int i = 0; i < 3; i++)
    pointer({586 + 74. * i * split, 585 + 44. * i * split}, i ? blue : red,
            1.13);
  end();
}
void mcp(double f) {
  double plug = ramp(f, 0, 25), run = ramp(f, 22, 66);
  start();
  place({960, 513}, 0, .91 + .09 * plug + .0007 * f);
  for (int j = -1; j <= 1; j++) {
    double y = j * 96.;
    Color c = j ? blue : red;
    P a{-1260, y * 3.6}, b{-392, y};
    P m{-635, y * 4}, n{-860, y};
    move(a);
    curve(m, n, b);
    stroke(c, 16);
    move(a);
    curve(m, n, b);
    stroke(paper, 3);
    for (int i = 0; i < 2; i++)
      pointer(cubic(a, m, n, b, unit(.45 + f * .019 - i * .32)), c, .86, -.45);
    for (int i = 0; i < 8; i++)
      rule({-470. + 8 * i, y - 20}, {-470. + 8 * i, y + 20}, ink, 4);
    box(-409, y - 25, 66, 50);
    fill(ink);
    rule({-343, y}, {-329 + 72 * plug, y}, c, 14);
    auto phase = ramp(f, 20 + 5 * j, 45 + 5 * j);
    pathCursor({300, y}, {592, y * 3.1}, phase, c, array{4, 6, 3}[j + 1]);
    reveal(array<string, 3>{"字库", "画笔", "校样"}[j + 1], {660, y * 3.1}, 70,
           phase, c);
  }
  // Separate terminals snap into one word when the plug lands.
  for (int j = -1; j <= 1; j++) {
    double join = ramp(f, 4 + j * 4, 29 + j * 4);
    type(string(1, "MCP"[j + 1]), {j * 214., j * 120. * (1 - join)},
         j == 0 ? 240 : 213, ink, latin);
  }
  type("把工具接进来", {0, 242}, 67, red, black, plug);
  for (double y : {-169., 169.}) {
    rule({-267, y}, {276, y}, ink, 3);
    cross({-286, y});
    cross({294, y});
  }
  pointer({-240 + 530 * run, 120}, red, relay::ensemble ? .8 : 1.7, -.27);
  end();
}
void skill(double f) {
  double fold = ramp(f, 6, 56), copy = ramp(f, 41, 72);
  start();
  place({965, 530}, -.115 + .105 * fold, .9 + .11 * fold);
  for (int j = 3; j >= 0; j--) {
    start();
    double dir = j == 2 ? -1 : 1;
    place({dir * (j * 14 + j * 113 * copy), j * 14. + j * 33 * copy},
          dir * j * .115 * copy);
    double cut = 12 + 178 * fold;
    auto page = [&]() {
      move({-351, -424});
      line({352 - cut, -424});
      line({352, -424 + cut});
      line({352, 424});
      line({-351, 424});
      closePath();
    };
    start();
    place({14, 14});
    page();
    hatch(-360, -430, 740, 890, ink, 5, .53);
    end();
    page();
    color(paper);
    cairo_fill_preserve(g);
    stroke(ink, 3);
    if (!j) {
      type("Skill", {-79, -242}, 164, ink, italic);
      rule({-275, -106}, {264, -106}, red, 4);
      type("把排法写下来", {0, -29}, 64, ink);
      type("下回照着用", {0, 62}, 62, blue);
      for (int i = 0; i < 3; i++)
        specimen({(i - 1) * 186., 215}, .309, i * .06 - .04);
    } else {
      for (int i = 0; i < 18; i++)
        rule({-304, -372. + i * 42}, {246, -372. + i * 42}, blue, i % 4 ? 2 : 6,
             .65);
      specimen({-145, -250}, .51);
      specimen({180, 15}, .59);
    }
    poly({{352 - cut, -424}, {352 - cut, -424 + cut}, {352, -424 + cut}}, red);
    for (int k = 0; k < 33; k++)
      rule({352 - cut, -424 + cut * k / 33},
           {352 - cut + cut * k / 33, -424 + cut * k / 33}, paper, 1, .67);
    if (!j) {
      start();
      place({352 - cut * .68, -424 + cut * .69}, pi * .25);
      type("Skill", {}, cut * .235, paper, italic, fold);
      end();
      pen({352 - cut, -424 + cut}, ink, 1.35);
    }
    end();
  }
  for (int j : {-1, 1}) {
    double x = j * 720.;
    for (int i = -3; i <= 3; i++)
      cross({x, i * 127.}, blue, 10);
  }
  end();
}
constexpr Color petrol = 0x104853, copper = 0x884426;
void harness(double f, bool recut = false) {
  double clampIn = ramp(f, 0, 32), run = ramp(f, 20, 79);
  start();
  place({960, 535}, -.11 + .11 * clampIn);
  double off = 415 - 230 * clampIn;
  for (int j : {-1, 1}) {
    double y = j * off;
    rule({-1300, y}, {1300, y}, ink, 6);
    rule({-1300, y + j * 52}, {1300, y + j * 52}, ink, 2);
    for (int i = -65; i <= 65; i++) {
      double x = i * 19. - 280 * run;
      rule({x, y}, {x + 20, y + 52 * j}, ink, 2, .76);
    }
    for (int i = -1; i <= 1; i++) {
      dot({i * 595., y + 26 * j}, 42, ink);
      dot({i * 595., y + 26 * j}, 29, paper);
      cross({i * 595., y + 26 * j}, red, 25);
    }
  }
  start();
  cairo_scale(g, 1, 1 + .88 * (1 - clampIn));
  if (recut)
    type("Harness", {3, -2}, 223, copper, latin);
  type("Harness", {0, -7}, 223, recut ? petrol : ink, latin);
  end();
  for (int j = -1; j <= 1; j++) {
    double x = j * 595.;
    rule({x, off + 70}, {x, off + 123}, red, 3);
    type(array<string, 3>{"限定目录", "选好工具", "交工检查"}[j + 1],
         {x, off + 185}, 61, run >= (j + 1) * .47 ? red : ink);
  }
  for (int j = -5; j <= 5; j++)
    specimen({j * 224. - 380 + run * 225, -off - 129}, .254);
  pen({-695 + run * 1392, off - 47}, red, 1.64, -.67);
  ring({-695 + run * 1392, off - 47}, 36, red, 3);
  end();
}
void loop(double f) {
  double t = unit(f / 51), a = tau * t - .5 * pi;
  start();
  place({944, 535}, 0, .93 + .07 * ramp(f, 0, 21));
  for (int j = 0; j < 7; j++)
    ring({}, 351 + j * 9, j == 3 ? red : ink, j == 3 ? 5 : 1, .55);
  teeth({}, 425, 158, -t * .35, ink, .6);
  ring({}, 378, red, 9, 1, -pi * .5, a);
  type("Loop", {0, -39}, 207, ink, italic);
  for (int j = 0; j < 2; j++) {
    double phase = t * tau + j * pi;
    P sort = polar(phase - pi * .5, 379);
    dot(sort, 42, paper);
    type("o", sort, 110, j ? blue : red, italic);
  }
  type(f < 51 ? "没过，再排一次" : "通过，停下", {0, 140}, 54,
       f < 51 ? red : blue);
  for (int j : {-1, 1}) {
    P p{j * 378., 0};
    dot(p, 28, j == 1 ? blue : red);
    dot(p, 12, paper);
    type(j == 1 ? "校样" : "重排", {j * 616., 0}, 82, j == 1 ? blue : red);
    for (int k = -1; k <= 1; k++)
      rule({j * 530., 90. + k * 5}, {j * 705., 90. + k * 5}, ink, 1.5);
  }
  pen(polar(a, 378), red, 1.65, a + pi * .75);
  if (f > 51) {
    double u = ramp(f, 51, 69);
    rule({0, -378}, {u * 1030, -378}, blue, 5);
    pen({u * 1030, -378}, blue, 1.6, 0, 3);
  }
  end();
}
void swarm(double f) {
  double out = ramp(f, 38, 64);
  start();
  place({960, 512}, 0, .91 + .004 * f);
  // Three pens set successive thirds of the word. Let the old swarm
  // carry the ink out on exactly the V7 seeded cubic paths.
  if (relay::ensemble) {
    for (int j = 0; j < 3; ++j) {
      double run = ramp(f, j * 2, 11 + j * 2);
      box(-510. + 340 * j, -155, 340 * run, 310);
    }
    start();
    cairo_clip(g);
    type("Swarm", {}, 275, ink, italic, 1 - out);
    end();
  } else {
    type("Swarm", {}, 275, ink, italic, 1 - out);
  }
  type("一群光标，一起排", {0, 232}, 60, red, black, 1 - out);
  // Sample the actual letter outlines; each little pointer takes one piece
  // away.
  static vector<P> samples;
  if (samples.empty()) {
    font(italic, 275);
    cairo_text_extents_t e;
    cairo_text_extents(g, "Swarm", &e);
    move({-e.x_bearing - e.width * .5, -e.y_bearing - e.height * .5});
    cairo_text_path(g, "Swarm");
    for (int y = -130; y <= 130; y += 15)
      for (int x = -580; x <= 580; x += 15)
        if (cairo_in_fill(g, x, y))
          samples.push_back({double(x), double(y)});
    cairo_new_path(g);
  }
  gen.seed(23);
  for (P p : samples) {
    double angle = rnd() * tau, r = rnd(),
           u = ramp(f, 28 + r * 14, 58 + r * 16);
    P to = polar(angle, 180 + r * 610);
    P q = cubic(p, p + polar(angle + 1, 230), to + polar(angle - .81, 330), to,
                u);
    if (relay::ensemble && f < 31) {
      double delay = int(r * 7) + 7 * unit((p.x + 490) / 980.);
      double reach = ramp(f, delay, delay + 16);
      P origin = {p.x * 1.52, (p.y > 0 ? 1. : -1.) * (348 + r * 177)};
      q = cubic(origin, origin + P{210, 0}, p - P{130, 0}, q, reach);
    }
    double size = (.24 + .6 * r) * ramp(f, 8, 34);
    if (relay::ensemble)
      size = (.5 + .27 * r) * ramp(f, 3, 18);
    double opacity = 1;
    if (relay::ensemble) {
      double gap = max(abs(q.x) - 285, abs(q.y - 218) - 60);
      opacity = mix(ramp(gap, 0, 50), 1., out) * (.60 + .40 * ramp(f, 32, 42));
    }
    pointer(q,
            r < .32   ? blue
            : r < .66 ? red
                      : ink,
            size * (1 - ramp(f, 60, 76)), angle * u, opacity);
  }
  if (relay::ensemble) {
    for (int j = 0; j < 3; ++j) {
      double run = ramp(f, j * 2, 11 + j * 2),
             scatter = ramp(f, 30 + 3 * j, 61 + j * 3);
      P p{-510. + 340 * (j + run), -104. + 39 * sin(run * tau + j)};
      P dest = array<P, 3>{{{-465, -329}, {-51, -277}, {415, -258}}}[j];
      p = cubic(p, p + P{68, -175}, dest + P{239, -20}, dest, scatter);
      relay::lead(array{3, 4, 6}[j], p,
                  .98 * ramp(f, 0, 5) * (1 - ramp(f, 50, 60)), pi * .63);
    }
  }
  end();
}
void workshop(int f, bool recut = false) {
  // The next print plate pushes its predecessor along the same guide.
  constexpr int cuts[] = {0, 87, 174, 250, 345, 427, 530};
  void (*scenes[])(double) = {agent, mcp, skill, nullptr, loop, swarm};
  for (int i = 0; i < 6; i++) {
    if (f < cuts[i] - 8 || f >= cuts[i + 1] + 6)
      continue;
    double offset = (i ? ramp(f, cuts[i] + 5, cuts[i] - 8) : 0) -
                    (i < 5 ? ramp(f, cuts[i + 1] - 8, cuts[i + 1] + 5) : 0);
    start();
    place({offset * W, 0});
    box(0, 0, W, H);
    cairo_clip(g);
    if (i == 3)
      harness(max(0, f - cuts[i]), recut);
    else
      scenes[i](max(0, f - cuts[i]));
    end();
  }
}
