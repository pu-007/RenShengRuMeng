#pragma once
#include "workshop.hpp"

// Character routes, measured in paper pixels. Fractional source indices keep
// the same sorts in motion even when two contours need different lengths.
struct Sort {
  P p;
  double size;
  Color c;
};
using Block = vector<Sort>;
Block rose, eye, face;
const string words = "找文件改代码跑测试查改动交回任务核对来源检查手稿工具接入"
                     "校样验收复原虹桥重排花瓣叶脉";
string glyph(int i) { return words.substr((i % (words.size() / 3)) * 3, 3); }
void row(Block &b, P a, P z, double sz, Color c) {
  int n = max(1, int(hypot(a.x - z.x, a.y - z.y) / sz));
  for (int i = 0; i < n; i++)
    b.push_back({mix(a, z, (i + .5) / n), sz, c});
}
void arcText(Block &b, P center, double rx, double ry, double start,
             double length, double sz, Color c) {
  int n = max(1, int(abs(length) * sqrt(rx * ry) / sz));
  for (int i = 0; i < n; i++) {
    double a = start + length * i / n;
    b.push_back({center + P{rx * cos(a), ry * sin(a)}, sz, c});
  }
}
void botanical() {
  // Wrapped overlapping lobes: small type in the half tones, solid strokes on
  // the lip.
  P bud{946, 407};
  for (int k = 6; k >= 0; k--) {
    int n = 3 + k / 2;
    double radius = 46 + k * 49;
    for (int j = 0; j < n; j++) {
      double a = j * tau / n + 1.13 * k;
      for (int h = 0; h < 5; h++) {
        double size = 18 - h * 1.6, prev = -1e3;
        for (int i = 0; i <= 160; i++) {
          double v = i / 80. - 1, theta = a + v * pi / n + .054 * sin(v * pi);
          double r = (radius - 13 * h) *
                         (1 - .24 * pow(v, 2) + .068 * sin(v * 4 + j * 3. + k) +
                          .04 * cos(theta * 7)) +
                     .135 * radius * v;
          if (r < 12 || i - prev < 1)
            continue;
          P p = bud + P{cos(theta) * r * 1.23, sin(theta) * r * .9};
          if (prev < 0 || hypot(p.x - rose.back().p.x, p.y - rose.back().p.y) >
                              size * .86) {
            rose.push_back({p, size, h < 3 ? red : 0x84281d});
            prev = i;
          }
        }
      }
    }
  }
  for (int k = 0; k < 3; k++)
    for (int i = 0; i < 29; i++) {
      double t = i / 29.;
      P p = cubic({953, 622}, {1067, 832}, {871, 871}, {955, 1130}, t);
      rose.push_back({p + P{k * 11., 0}, 18, k == 1 ? blue : ink});
    }
  for (int j : {-1, 1}) {
    P root{968, j == 1 ? 872. : 947.};
    for (int i = 0; i < 29; i++) {
      double u = i / 29.;
      P p = root + P{j * u * 446, -137 * u - 45 * sin(u * pi)};
      for (int h = -6; h <= 6; h++) {
        double y = h * 17.;
        if (abs(y) > 94 * sin(pi * u))
          continue;
        rose.push_back(
            {p + P{j * y * .32, y}, h == 0 ? 8. : 16., h < 1 ? blue : ink});
      }
    }
  }
}
void looking() {
  P center{965, 535};
  for (int r = 10; r <= 269; r += 13)
    arcText(eye, center, r, r, r * .05, tau, r < 116 ? 19 : 14,
            r < 116 ? ink
            : r % 3 ? blue
                    : ink);
  for (int x = -790; x < 790; x += 15) {
    double u = x / 790., y = sin((u + 1) * pi * .5);
    double upper = 514 - 319 * y - 39 * u, lower = 514 + 313 * y - 39 * u;
    for (int j = 0; j < 5; j++)
      eye.push_back({{960. + x, upper - j * 13}, 18. - j, ink});
    for (int j = 0; j < 3; j++)
      eye.push_back({{960. + x, lower + j * 12}, 15. - j * 2, ink});
    eye.push_back({{960. + x, upper - 120 * y - 35}, 14, blue});
    if (x % 45 == 0)
      row(eye, {960. + x, upper - 54}, {960. + 1.075 * x, upper - 66 - y * 91},
          12, ink);
  }
}
void profilePath() {
  move({314, 1110});
  curve({510, 981}, {624, 911}, {628, 798});
  curve({633, 680}, {437, 635}, {462, 369});
  curve({490, 91}, {695, -16}, {1008, 39});
  curve({1180, 51}, {1273, 153}, {1304, 292});
  curve({1338, 345}, {1290, 370}, {1327, 424});
  curve({1360, 488}, {1453, 525}, {1420, 555});
  curve({1395, 576}, {1344, 561}, {1350, 597});
  curve({1358, 615}, {1386, 616}, {1386, 637});
  curve({1380, 649}, {1349, 658}, {1349, 661});
  curve({1353, 664}, {1389, 678}, {1362, 700});
  curve({1323, 719}, {1352, 746}, {1338, 791});
  curve({1313, 862}, {1155, 806}, {1101, 823});
  curve({1036, 860}, {1156, 987}, {1320, 1114});
  closePath();
}
void portrait() {
  profilePath();
  for (int y = 25; y < 1100; y += 15) {
    for (int x = 280; x < 1460; x += 15) {
      if (!cairo_in_fill(g, x, y))
        continue;
      double shade = .5 + .45 * cos((x - 650) * .007 + .55 * sin(y * .015));
      if (x > 1090 && y > 315 && y < 470 &&
          abs(y - 403 + .17 * (x - 1177)) < .34 * (x - 1079))
        continue;
      if (x > 1230 && abs(y - 657) < 11)
        continue;
      if (!cairo_in_fill(g, x + 18, y))
        shade = 1;
      if (y > 821 && y < 961)
        shade = .75;
      face.push_back(
          {{double(x), double(y)}, 11 + shade * 8, x < 930 ? ink : blue});
    }
  }
  cairo_new_path(g);
  for (int k = 0; k < 3; k++)
    row(face, {1080., 395. + k * 8}, {1277., 347. + k * 8}, 14, ink);
  for (int k = 0; k < 7; k++)
    arcText(face, {1204, 394}, 13 + k * 2, 21 + k * 2, -pi * .41, pi * .82, 14,
            ink);
}
void arrange(Block &b) {
  // Follow the reading direction around each contour, placing near neighbours
  // together.
  stable_sort(b.begin(), b.end(), [](const Sort &a, const Sort &z) {
    int d = int(a.p.y / 23) - int(z.p.y / 23);
    return d ? d < 0 : a.p.x < z.p.x;
  });
}
void initShapes() {
  botanical();
  looking();
  portrait();
  arrange(rose);
  arrange(eye);
  arrange(face);
}
// Use measured text edges, including the gaps between the stem and leaves.
// Each worker inks one part of the contour and passes it to the next.
void traceSorts(const Block &block, int f, int first, int last) {
  double time = f - first;
  double strength = ramp(time, 0, 9) * (1 - ramp(f, last - 11, last));
  if (strength <= 0)
    return;
  for (int side : {-1, 1}) {
    vector<P> edge;
    for (int row = 2; row < 43; ++row) {
      double x = side == 1 ? 0 : W;
      for (auto &sort : block) {
        if (abs(sort.p.y - row * 23.) < 13)
          x = side == 1 ? max(x, sort.p.x) : min(x, sort.p.x);
      }
      if (x > 0 && x < W)
        edge.push_back({x, row * 23.});
    }
    if (edge.size() < 2)
      continue;
    for (int k = 0; k < 15; ++k) {
      double delay = (k % 7) * 1.1 + (side + 1) * 2;
      double u = ramp(time, delay, last - first - 10 + delay);
      double v = (k + u) / 15.;
      P p = relay::along(edge, v);
      double spread = 1 - ramp(time, delay, delay + 16);
      P tip = p + P{side * (14 + 223 * spread), -72 * spread};
      rule(relay::along(edge, k / 15.), tip, blue, 2,
           .16 * strength * (1 - spread));
      pointer(tip, k % 3 == 0 ? red : blue, .73, side < 0 ? 1.73 : -.41,
              strength);
    }
    double phase = ramp(time, side < 0 ? 1 : 7, last - first - 5);
    P tip = relay::along(edge, phase);
    double x = tip.x, y = tip.y;
    cairo_user_to_device(g, &x, &y);
    double margin = min({x, W - x, y, H - y});
    relay::lead(side < 0 ? 3 : 4, tip, .98 * strength * ramp(margin, 40, 96),
                side < 0 ? 1.73 : -.41);
  }
}
void composition(int f, bool recut = false) {
  double t = ramp(f, 487, 543), look = ramp(f, 588, 631),
         human = ramp(f, 680, 735);
  double zoom = 1 + .00052 * (f - 530) + pow(ramp(f, 775, 832), 3) * 4;
  start();
  if (recut) {
    // Make space under the lid for the hand-written line, and beside the
    // jaw for Mira. The peripheral text is measured in this same space.
    double lift = ramp(f, 587, 628) * (1 - ramp(f, 659, 688));
    double turn = ramp(f, 703, 743) * (1 - ramp(f, 775, 813));
    place({-202 * turn, -110 * lift});
  }
  place({960, 540}, 0, zoom);
  place({-960 - 255 * ramp(f, 745, 828), -540 + 145 * ramp(f, 745, 828)});
  const Block &a = f < 660 ? rose : eye, &b = f < 660 ? eye : face;
  double step = f < 660 ? look : human;
  array<double, 80> left, right;
  left.fill(W);
  right.fill(0);
  int count = max(a.size(), b.size());
  for (int i = 0; i < count; i++) {
    auto from = a[i * a.size() / count], to = b[i * b.size() / count];
    double phase = sin(31. * i), u = unit(step + .34 * phase * sin(step * pi));
    P p = mix(from.p, to.p, u) + polar(i * .15, 114 * sin(pi * u));
    double arrival = ramp(f, 477 + (i % 19) * 1., 521 + (i % 19) * 1.);
    if (arrival == 0)
      continue;
    if (t < 1)
      p = mix(P{960, 540} + polar(i * .319, 500 + (i % 23) * 27.), p, arrival);
    double size = mix(from.size, to.size, u);

    // Avoid doubling ink when one contour contains fewer sorts.
    bool duplicateA =
        i > 0 && i * a.size() / count == (i - 1) * a.size() / count;
    bool duplicateB =
        i > 0 && i * b.size() / count == (i - 1) * b.size() / count;
    double opacity = mix(duplicateA ? 0. : 1., duplicateB ? 0. : 1., u);
    if (opacity == 0)
      continue;
    int j = clamp(int(p.y / 24), 0, 79);
    left[j] = min(left[j], p.x);
    right[j] = max(right[j], p.x);
    type(glyph(f < 660 ? i * b.size() / count : i * a.size() / count), p,
         round(size), tint(from.c, to.c, u), black, arrival * opacity);
  }
  // Leading and trailing columns reflow against the measured outline on every
  // line.
  for (int j = 0; j < 46; j++) {
    double l = left[j], r = right[j];
    for (int k = max(0, j - 1); k <= j + 1; k++) {
      l = min(l, left[k]);
      r = max(r, right[k]);
    }
    for (int side : {-1, 1}) {
      int limit = side < 0 ? min(663., l - 36) : min(630., W - r - 36);
      for (int i = 0; i < limit / 21; i++) {
        double x = side < 0 ? i * 21. : W - i * 21.;
        type(glyph(i + j * 17), {x, j * 24. + 11}, 17, j % 7 ? ink : blue,
             serif, .26 * t * (1 - ramp(f, 756, 795)));
      }
    }
  }
  if (f < 589) {
    for (int j = 0; j < 9; j++) {
      double r = 95 + j * 41;
      double a = f * .021 + j * 2.3;
      pointer({950 + r * cos(a), 397 + .76 * r * sin(a)}, j % 2 ? red : blue,
              (1 - ramp(f, 543, 586)) * .95, a);
    }
  }
  if (look > 0 && human < 1) {
    double alpha = look * (1 - human);
    ring({965, 535}, 269, blue, 4, alpha);
    teeth({965, 535}, 125, 120, f * .011, ink, alpha);
    dot({925, 470}, 34, paper, alpha);
    dot({984, 499}, 12, paper, alpha);
    ring({965, 535}, 117, red, 7, alpha);
  }
  if (human > 0) {
    profilePath();
    stroke(ink, 2.3, human);
    for (int j = 0; j < 24; j++) {
      move({502. + j * 4, 540. + j * 5});
      curve({382. + j * 6, 178}, {804, 4. + j * 4},
            {1054. + j * 3, 85. + j * 4});
    }
    stroke(ink, 1.7, .72 * human);
    dot({1212, 397}, 19, red, human);
    dot({1220, 386}, 6, paper, human);
  }
  if (relay::ensemble) {
    traceSorts(rose, f, 489, 592);
    traceSorts(eye, f, 592, 706);
    traceSorts(face, f, 706, 787);
  }
  end();
}
