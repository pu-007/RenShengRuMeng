#pragma once
#include "desktop.hpp"
#include "flight.hpp"
#include "mobile.hpp"
#include "relay.hpp"

namespace bridge {
// A toy on a curved runner beside Claude. The report and attribution stay
// beside the desktop monitor only.
void asides(int f) {
  if (f > 809 && f < 874) {
    double arrive = ramp(f, 809, 821), exit = ramp(f, 862, 874);
    double phase = (f - 818) * tau / 27;
    double swing = .23 * sin(phase);
    start();
    place({730 + 67 * sin(phase) - 205 * (1 - arrive) + 230 * exit,
           812 + 105 * (1 - arrive) - 117 * exit},
          swing, .61 * arrive * (1 - exit));
    dot({0, -8}, 215, paper, .66);
    toyHorse(phase);
    for (int i : {-1, 1})
      rule({116. * i, 153}, {133. * i, 183}, ink, 13);
    for (int i : {0, 1}) {
      move({-226, 122});
      curve({-144, 232}, {144, 232}, {226, 122});
      stroke(i ? 0xbc6b30 : ink, i ? 14 : 28);
    }
    end();
  }
  if (f >= 1083 && f < 1213)
    mobile::dive(f);
  if (f > 1085 && f < 1196) {
    double enter = ramp(f, 1085, 1100), leave = ramp(f, 1177, 1196);
    double dive = ramp(f, 1124, 1148);
    start();
    place(
        {385 + 127 * dive + 240 * leave, 790 + 36 * sin(f * .11) - 80 * leave},
        -.08 + .13 * dive, .72 * enter * (1 - leave));
    fish(f, enter);
    end();
  }
  if (f >= 1197) {
    // Pull the scattered type into one pixel of the approaching monitor.
    for (int i = 0; i < 146; ++i) {
      double t = ramp(f, 1197 + i % 20, 1238 + i % 22);
      P from = P{952, 515} + polar(i * 2.4, 360 + 38 * (i % 24));
      P point = cubic(from, {960, 525}, {714, 862}, {1449, 318}, t);
      double alpha = ramp(t, 0, .23) * (1 - ramp(t, .88, 1));
      if (alpha <= .01)
        continue;
      start();
      place(point, -.53 * t + .26 * sin(i * 2.4) * (1 - t));
      Color dye = tint(i % 3 ? blue : red, i % 3 ? 0xffefd2 : 0x96d1de,
                       ramp(f, 1214, 1237));
      type(glyph(i), {}, (31 + i % 32) * (1 - .88 * t), dye, black, alpha);
      end();
    }
  }
}

struct Question {
  int first, last;
  string lead, stress;
  array<string, 6> sorts;
};
const array<Question, 6> lines = {
    {{24,
      114,
      "技术平权，",
      "还是赛博朋克？",
      {"技术", "机会", "门槛", "平权", "赛博朋克", "工具"}},
     {114,
      195,
      "AI 会抢走",
      "我的工作吗？",
      {"岗位", "AI", "工作", "简历", "同事", "面试"}},
     {195,
      261,
      "我们该",
      "学什么？",
      {"课本", "上课", "练习", "学习", "读书", "作业"}},
     {261,
      330,
      "我们为何",
      "创造？",
      {"手稿", "想法", "草稿", "创作", "画笔", "修改"}},
     {330,
      423,
      "效率越高，",
      "为什么越累？",
      {"效率", "任务", "交工", "加班", "重排", "检查"}},
     {423,
      540,
      "我要怎样的",
      "幸福？",
      {"时间", "散步", "家人", "朋友", "日子", "公园"}}}};

// Rings of type are printed from the same moving focus. A row is born at
// the inside edge and grows into the next one, keeping the centre open.
void waves(int f, const Question &q, double breath) {
  double flood = ramp(f, 0, 19), open = ramp(f, 19, 39);
  double hush = ramp(f, 420, 506);
  P origin = mix(P{1250, 466}, P{960, 525}, flood);
  for (int row = 0; row < 10; ++row) {
    double u = fmod(row + f * .036 - 1.8 * hush, 10.) / 10.;
    double size = 21 + 42 * u * u;
    double rx = (68 + open * 536 + 824 * u + hush * 384 - breath * 165) *
                (.08 + .92 * flood);
    double ry = (.54 - .09 * open) * rx;
    double a = .92 * ramp(u, 0, .18) * (1 - ramp(u, .85, 1)) * (1 - .83 * hush);
    double offset = .0019 * f + row * .83;
    start();
    place(origin, .065 * sin(.023 * f) + (1 - flood) * -.05);
    for (int k = 0; k < 36; k++) {
      double angle = k * tau / 36 + offset;
      double x = rx * cos(angle), y = ry * sin(angle);
      if (abs(x) > 1160 || abs(y) > 744)
        continue;
      double distance = max(abs(x) / 612., abs(y) / 232.);
      double weight = a * mix(1., ramp(distance, .94, 1.31), open);
      if (weight < .012)
        continue;
      double slope = atan2(-ry * cos(angle), rx * sin(angle));
      if (slope > pi / 2)
        slope -= pi;
      if (slope < -pi / 2)
        slope += pi;
      int index = row * 31 + k;
      Color dye = index % 8 == 1 ? red : index % 3 ? ink : blue;
      start();
      place({x, y}, slope);
      if (index % 11 == 0) {
        pointer({}, dye, weight * .84, -.5);
      } else {
        double width = hypot(rx * sin(angle), ry * cos(angle)) * tau / 36;
        const string &sort = q.sorts[(index + row * 2) % 6];
        double em = min(size, width * .83 / max(2., sort.size() / 3.));
        // Each rotating row has three typesetters. Reveal a word at
        // the moving tip of its local cursor, outside the reading oval.
        double t = f - q.first - (index % 7) * 1.1;
        bool set = relay::ensemble && index % 12 == 2 && t >= 0 && t < 34 &&
                   distance > 1.15;
        double run = ramp(t, 0, 21);
        double half = em * (sort.size() / 3.) * .55;
        if (set) {
          start();
          box(-half, -em, half * 2 * run, em * 2);
          cairo_clip(g);
        }
        type(sort, {}, em, dye, index % 4 ? serif : black,
             weight * (.89 - open * .22));
        if (set) {
          end();
          pointer({half * (2 * run - 1), em * .48}, dye, .78, -.36,
                  weight * ramp(t, 0, 4) * (1 - ramp(t, 23, 34)));
        }
        if (index % 13 == 0)
          rule({-em, em * .66}, {em, em * .66}, dye, 2, weight);
      }
      end();
    }
    end();
  }
}

// STMC 5 · SAM TOKI STUDIO · CC BY-NC-SA 3.0. Use the human chapter's
// redraws of the supplied sheet, including the alternate press pose.
void pointers(int theme, int local) {
  static array<cairo_surface_t *, 6> atlas{};
  for (int j = 1; j >= 0; --j) {
    int t = local - j * 5;
    if (t <= 0 || t >= 51)
      continue;
    double arrive = ramp(t, 0, 14), exit = ramp(t, 41, 51);
    double tap = ramp(t, 29, 35) - ramp(t, 35, 41);
    int shape = (t >= 30 && t < 42) ? (theme == 3 ? 0 : 3) : theme;
    auto &icon = atlas[shape];
    if (!icon) {
      string path = "out/v7/cursors/" + to_string(shape + 1) + ".png";
      icon = cairo_image_surface_create_from_png(path.c_str());
      if (cairo_surface_status(icon))
        throw runtime_error(path);
    }
    double side = j ? -1 : 1;
    double weight = arrive * (1 - exit);
    P center{960 + side * (717 + 181 * (1 - arrive) + 143 * exit),
             (j ? 341. : 676.) + side * (74 * (1 - arrive) - 62 * exit)};
    double size = (j ? 113. : 155.) * (1 - .18 * tap);
    clearInk(center, size * .82, size * .82, weight);
    start();
    place(center, .09 * sin(t * .2 + j));
    if (t >= 19 && t < 29)
      for (int k = 0; k < 7; k++)
        dot(polar(t * .62 + k * .77, size * .54), k + 1, blue, weight);
    if (t >= 35 && t < 46)
      ring({}, size * .39 + (t - 35) * 6, red, 5, weight * (46 - t) / 11.);
    place({-size / 2, -size / 2}, 0,
          size / cairo_image_surface_get_width(icon));
    cairo_set_source_surface(g, icon, 0, 0);
    cairo_paint_with_alpha(g, weight);
    end();
  }
}

void questions(int f, bool v8 = false) {
  auto &q = *find_if(lines.begin(), lines.end(),
                     [f](const auto &line) { return f < line.last; });
  int local = f - q.first;
  int index = int(&q - lines.data());
  if (v8)
    relay::theme = relay::order[index];
  double duration = q.last - q.first;
  double near = ramp(local, 0, duration);
  double release = ramp(local, duration - 10, duration);
  double breath = (1 - ramp(local, 0, 15)) + release;
  double hush = ramp(f, 423, 502);
  waves(f, q, breath);
  // The last lines from the monitor spill across the whole sheet, then
  // separate at the centre as the first pair of lines finds its baseline.
  if (f < 44) {
    double fill = ramp(f, 0, 21);
    double open = ramp(f, 18, 44);
    for (int i = 0; i < 19; i++) {
      double y = (i - 9) * 58.;
      double split = (i % 2 ? -1 : 1) * open;
      for (int j = 0; j < 15; j++) {
        P pos = mix(P{1260. + (j - 7) * 49, 440. + y * .41},
                    P{960. + (j - 7) * 149 + split * 2010, 540. + y}, fill);
        type(operation[(j + 5 * i) % 12], pos, 21 + 18 * fill,
             i % 3 ? ink : blue, black, .72 * (1 - open));
      }
    }
    paint(night, .95 * (1 - ramp(f, 0, 17)));
    start();
    place({1235, 395}, -.05, 1 + fill * 1.5);
    double glow = 1 - ramp(f, 0, 14);
    box(-540, -340, 1080, 680);
    ::fill(0x301e18, glow);
    type("Agent", {-375, -245}, 64, paper, sans, glow);
    for (int i = 0; i < 8; i++)
      type(operation[i], {-450., -172. + i * 54}, 39, i % 3 ? paper : 0xffbd6c,
           black, glow, 0);
    rule({-452, 281}, {-156 + fill * 230, 281}, 0xffbd6c, 13, glow);
    end();
  }
  if (local < 0)
    return;
  if (v8)
    relay::question(index, local);
  else
    pointers(index, local);
  start();
  double angle = .067 * sin((local - 8) * .065) * (1 - hush);
  place({960, 525}, angle, .88 + .25 * near);
  if (q.first == 330) {
    start();
    cairo_scale(g, 1.75, 1);
    teeth({}, 316, 120, local * pi / 60, blue, .54 * (1 - release));
    ring({}, 304, red, 4, .82 * (1 - release), -pi / 2, -pi / 2 + near * tau);
    end();
  }
  for (int line = 0; line < 2; line++) {
    const string &text = line ? q.stress : q.lead;
    double enter = ramp(local, line * 5, line * 5 + 10);
    double size = line ? 153 + 47 * hush : 136;
    double y = line ? 89 : -91;
    double k = (line ? 1. : -1.) * (1 - enter - release);
    start();
    place({401 * k, y + k * 118}, -.18 * k, .72 + .28 * enter);
    type(text, {}, size, line ? red : ink, black, enter * (1 - release));
    end();
  }
  end();
}
} // namespace bridge
