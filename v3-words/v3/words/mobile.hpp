#pragma once
#include "portraits.hpp"

namespace mobile {
void shell(double width, double height, double r, Color dye) {
  double x = width / 2 - r, y = height / 2 - r;
  cairo_new_sub_path(g);
  cairo_arc(g, x, -y, r, -pi / 2, 0);
  cairo_arc(g, x, y, r, 0, pi / 2);
  cairo_arc(g, -x, y, r, pi / 2, pi);
  cairo_arc(g, -x, -y, r, pi, 3 * pi / 2);
  closePath();
  fill(dye);
}

// Split the user's box at its top fold. The same type portrait peeks over
// the corrugated edge, then over the first row of the mobile client.
void carton(bool head, P anchor, double scale, double opacity) {
  auto &plate = cast::plates[5];
  if (!plate.atlas)
    cast::compose(plate, cast::poses[5]);
  start();
  place(anchor, 0, scale);
  place({-556, -644});
  box(0, head ? 0 : 644, 1254, head ? 644 : 610);
  cairo_clip(g);
  cairo_set_source_surface(g, plate.atlas, 0, 0);
  cairo_paint_with_alpha(g, opacity);
  end();
}

void phone(int f) {
  double fold = ramp(f, 1149, 1158);
  double bounce = sin(pi * ramp(f, 1149, 1166));
  double inset = ramp(f, 1152, 1158);
  double peek = ramp(f, 1140, 1149);
  double rim = 44 + 90 * (1 - peek);
  double w = mix(716., 516., fold), h = mix(412., 964., fold);
  double y = mix(rim + 204, 0., fold);
  start();
  place({0, y});
  shell(w, h, 6 + 63 * fold, tint(0xaf825a, navy, fold));
  shell(w - 18, h - 18, 5 + 56 * fold, tint(0xe3b878, denim, fold));
  shell(w - 43, h - 43, 5 + 42 * fold, tint(0xe8c99e, 0xfff7e5, fold));
  end();
  // The head and box are separate so the edge passes in front of the chin.
  double hop = 243 * (1 - peek) - 24 * bounce;
  start();
  box(-550, -560, 1100, 560 + rim);
  cairo_clip(g);
  carton(true, {0, mix(rim + hop, -96., fold)}, mix(.72, .34, fold),
         ramp(f, 1141, 1147));
  end();
  carton(false, {-52, rim}, .7 - .24 * fold, 1 - fold);
  if (relay::ensemble) {
    double alpha = ramp(f, 1132, 1140) * (1 - ramp(f, 1163, 1175));
    for (int side : {-1, 1}) {
      for (int k = 0; k < 15; k++) {
        double t = ramp(f, 1132 + k % 7, 1157 + k % 7);
        double x = side * (w / 2 + 6 + 78 * (1 - t));
        double row = y + h * ((k + t) / 15. - .5);
        pointer({x, row}, k % 3 ? blue : ink, .72, side < 0 ? 1.83 : -.36,
                alpha);
      }
    }
    relay::lead(6, {w / 2, y + h * (.4 - .8 * fold)}, .98 * alpha, -.43);
  }
  if (inset <= 0)
    return;
  start();
  cairo_push_group(g);
  start();
  place({0, -425});
  shell(139, 23, 11, navy);
  end();
  dot({91, -425}, 9, denim);
  type("DSH Go", {0, -350}, 69, navy, latin);
  rule({-219, -97}, {219, -97}, denim, 5);
  type("移动 Agent", {0, -29}, 66, navy, sans);
  for (int j = 0; j < 3; ++j) {
    double row = 81. + 103 * j;
    double check = ramp(f, 1155 + 15 * j, 1162 + 15 * j);
    ring({-151, row}, 23, blue, 5);
    if (check > 0) {
      dot({-151, row}, 23, blue, check);
      move({-164, row});
      line({-154, row + 9});
      line({-138, row - 10});
      stroke(paper, 6, check);
    }
    type(array<string, 3>{"读文件", "改代码", "跑测试"}[j], {35, row}, 61, ink,
         sans);
  }
  rule({-177, 364}, {177, 364}, pale, 11);
  rule({-177, 364}, {-177 + 354 * ramp(f, 1155, 1195), 364}, blue, 11);
  rule({-78, 428}, {78, 428}, navy, 9);
  cairo_pop_group_to_source(g);
  cairo_paint_with_alpha(g, inset);
  end();
}
int exportPhone() {
  cairo_destroy(g);
  auto surface = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, 600, 1020);
  g = cairo_create(surface);
  place({300, 510});
  phone(1183);
  int result = cairo_surface_write_to_png(surface, "out/v7/phone.png");
  cairo_destroy(g);
  cairo_surface_destroy(surface);
  return result;
}

// Track the D, S and H from their original positions. Two departing sorts
// swing back as Go. The remaining letters are pulled into the open box.
void abbreviation(int f, double t) {
  const string full = "DeepSeek Harness", shortName = "DSH Go";
  auto offset = [](const string &s, int i, double size) {
    font(latin, size);
    cairo_text_extents_t all, before, letter;
    cairo_text_extents(g, s.c_str(), &all);
    cairo_text_extents(g, s.substr(0, i).c_str(), &before);
    cairo_text_extents(g, s.substr(i, 1).c_str(), &letter);
    return before.x_advance + letter.x_bearing + letter.width / 2 -
           all.x_advance / 2;
  };
  double appear = ramp(f, 1083, 1095);
  double leave = ramp(f, 1201, 1212);
  start();
  place({495 + 33 * t, 486 - 123 * t}, -.049 * (1 - t),
        .77 + .23 * appear - .34 * leave);
  for (int i = 0; i < int(full.size()); ++i) {
    if (full[i] == ' ')
      continue;
    int index = i == 0    ? 0
                : i == 4  ? 1
                : i == 9  ? 2
                : i == 12 ? 4
                : i == 15 ? 5
                          : -1;
    P a{offset(full, i, 81), full[i] == 'p' ? 9. : isupper(full[i]) ? -8. : 0.};
    double arc = sin(pi * t);
    if (index < 0) {
      P to{760., 147.};
      P p = cubic(a, a + P{96., (i % 2 ? 1. : -1.) * 244},
                  to + P{-90., sin(i) * 330}, to, t);
      type(full.substr(i, 1), p, 81 - 41 * t, copper, latin, appear * (1 - t));
      continue;
    }
    P b{offset(shortName, index, 180), index == 5 ? 14. : -3.};
    P p = mix(a, b, t) + P{0, (i % 2 ? 1. : -1.) * arc * 94};
    string letter = t < .82 ? full.substr(i, 1) : shortName.substr(index, 1);
    type(letter, p, 81 + 99 * t, tint(copper, navy, t), latin,
         appear * (1 - leave));
  }
  end();
  double show = ramp(f, 1149, 1157) * (1 - leave);
  rule({152, 568 - 93 * t}, {152 + 734 * appear, 568 - 93 * t},
       tint(copper, denim, t), 4, appear * (1 - leave));
  type("社区开发的手机端", {528, 556}, 72, blue, black, show);
  if (f < 1134) {
    double push = ramp(f, 1083, 1113);
    pointer({152 + 734 * push, 568}, copper,
            appear * (1 - ramp(f, 1122, 1134)));
  }
}

void dive(int f) {
  double heading = ramp(f, 1134, 1149);
  double leave = ramp(f, 1201, 1212);
  clearInk({457, 470}, 492, 356, .98 * ramp(f, 1083, 1095) * (1 - leave));
  if (f >= 1123) {
    clearInk({1350, 535}, 686, 814, .96 * (1 - leave));
    if (f < 1143) {
      double down = ramp(f, 1132, 1143);
      start();
      box(0, 0, 1920, 1080 - 425 * ramp(f, 1123, 1139));
      cairo_clip(g);
      place({1347, 553 + 351 * down - 121 * sin(pi * ramp(f, 1123, 1140))},
            -.088 * sin(pi * down), 1 - .41 * down);
      place({-1347, -553});
      cast::printPose(1122, 4);
      end();
    }
    if (f > 1126) {
      double enter = ramp(f, 1126, 1139);
      start();
      place({1370 + 54 * leave, 530 + 445 * (1 - enter) - 52 * leave},
            .033 * leave, .95 * enter * (1 - .85 * leave));
      cairo_push_group(g);
      phone(f);
      cairo_pop_group_to_source(g);
      cairo_paint_with_alpha(g, 1 - leave);
      end();
    }
  }
  abbreviation(f, heading);
}
} // namespace mobile
