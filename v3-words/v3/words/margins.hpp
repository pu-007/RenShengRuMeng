#pragma once
#include "typeset.hpp"

// Locations in final 1920 x 1080 paper coordinates.
struct Cue {
  string word;
  int first, last;
  P seat;
  double size;
  Color pigment;
};
constexpr Color navy = 0x2b294b, denim = 0x6372a5, pearl = 0xe8dee6;
constexpr Color violet = 0x6a6270, lilac = 0xbcafc7, frost = 0xe8e1e9;
constexpr Color sienna = 0xb65b3d, ivory = 0xf6e6df, umber = 0x2a1d1b;
const array<Cue, 11> marginCues = {
    {{"ADE", 487, 550, {368, 353}, 189, petrol},
     {"Bot", 550, 608, {1562, 675}, 208, copper},
     {"大肥鱼", 608, 672, {496, 829}, 148, navy},
     {"Orca", 672, 733, {366, 333}, 181, petrol},
     {"Mira", 733, 802, {1540, 690}, 171, copper},
     {"GPT 龙娘", 802, 874, {1027, 503}, 178, violet},
     {"T3", 874, 937, {993, 491}, 301, petrol},
     {"pi", 937, 994, {887, 223}, 239, copper},
     {"Claude 大小姐", 994, 1063, {1037, 222}, 158, sienna},
     {"ohmypi", 1063, 1121, {965, 522}, 229, petrol},
     {"DeepSeek Harness", 1121, 1206, {960, 518}, 147, copper}}};

void clearInk(P origin, double rx, double ry, double opacity) {
  start();
  auto mask = cairo_pattern_create_radial(0, 0, .69, 0, 0, 1);
  cairo_pattern_add_color_stop_rgba(mask, 0, 1, 1, 1, opacity);
  cairo_pattern_add_color_stop_rgba(mask, 1, 1, 1, 1, 0);
  cairo_matrix_t m;
  cairo_matrix_init(&m, 1 / rx, 0, 0, 1 / ry, -origin.x / rx, -origin.y / ry);
  cairo_pattern_set_matrix(mask, &m);
  cairo_set_source_surface(g, sheet, 0, 0);
  cairo_mask(g, mask);
  cairo_pattern_destroy(mask);
  end();
}

// Engraved line changing thickness from the pen's shoulder to the point.
void quill(P p, P a, P b, P q, double width, Color inkColor, double t = 1) {
  P prev = p;
  for (int k = 1; k <= 48; k++) {
    double u = t * k / 48.;
    P next = cubic(p, a, b, q, u);
    rule(prev, next, inkColor, width * (.12 + .88 * sin(pi * pow(u, .68))));
    prev = next;
  }
}
void edged(const string &word, P pos, double size, Font face, Color main,
           Color edge, double width) {
  font(face, size);
  cairo_text_extents_t ex;
  cairo_text_extents(g, word.c_str(), &ex);
  move({pos.x - ex.x_bearing - ex.width / 2,
        pos.y - ex.y_bearing - ex.height / 2});
  cairo_text_path(g, word.c_str());
  double x1, y1, x2, y2;
  cairo_path_extents(g, &x1, &y1, &x2, &y2);
  for (double x : {x1, x2})
    for (double y : {y1, y2}) {
      double px = x, py = y;
      cairo_user_to_device(g, &px, &py);
      if (px < width || px > W - width || py < width || py > H - width)
        throw runtime_error("Clipped glyph: " + word);
    }
  color(edge);
  cairo_set_line_width(g, width);
  cairo_stroke_preserve(g);
  fill(main);
}
void fish(int f, double enter) {
  double phase = f * .165;
  for (int j = 0; j < 3; j++) {
    double wave = sin(phase - .94 * j);
    start();
    place({(j - 1) * 166., wave * (j == 2 ? 25 : 14)},
          wave * (j == 2 ? .18 : .09));
    string part = marginCues[2].word.substr(j * 3, 3);
    edged(part, {3, 5}, 148, black, denim, pearl, 8);
    type(part, {}, 148, navy, black);
    end();
  }
  double sweep = 29 * sin(phase - 2);
  for (int j = -1; j <= 1; j += 2) {
    quill({243, 9 + sweep}, {285, 6 + sweep}, {278, 61. * j + sweep},
          {338., 60. * j + sweep}, 9, denim, enter);
    quill({255, 11 + sweep}, {277, 19 + sweep}, {295, 46. * j + sweep},
          {333., 36. * j + sweep}, 4, navy, enter);
  }
  quill({-280, 85}, {-118, 163}, {44, 44}, {217, 120}, 7, denim, enter);
  for (int j = 0; j < 3; j++)
    ring({-277. - j * 24, -13. - 29 * j + 9 * sin(phase + j)}, 11. - 2 * j,
         denim, 4);
}
void dragon(int f, double enter) {
  double a = (1 - enter) * tau * .88;
  // The two brush marks follow the widening curl, then the word uncurls.
  for (int j = 0; j < 3; j++) {
    start();
    place({}, -.095 + j * .023 + .05 * sin(f * .09));
    double r = 1 - j * .06;
    quill({-474 * r, 69}, {-734 * r, -178}, {-155, -254 * r}, {292, -138 * r},
          j ? 4 : 12, j ? lilac : violet, enter);
    quill({464 * r, -78}, {758 * r, 165}, {-123, 284 * r}, {-403, 79 * r},
          j ? 4 : 12, j ? lilac : violet, enter);
    end();
  }
  for (int j = 0; j < 3; j++) {
    start();
    place(P{j == 0   ? -227.
            : j == 1 ? 121.
                     : 326.,
            10 * sin(f * .101 - j)} +
              polar(a + j, 141 * (1 - enter)),
          a * .25 + .036 * sin(f * .132 - j));
    string part =
        j == 0 ? "GPT" : marginCues[5].word.substr(4 + 3 * (j - 1), 3);
    auto face = j == 0 ? italic : black;
    edged(part, {3, 6}, 178, face, lilac, 0x443b55, 16);
    edged(part, {}, 178, face, frost, violet, 7);
    end();
  }
  for (int j : {-1, 1}) {
    start();
    place({j * 486., -75. * j}, .14 * f);
    poly({{-21, 0},
          {-4, -5},
          {0, -29},
          {5, -6},
          {22, 0},
          {4, 5},
          {0, 29},
          {-4, 5}},
         violet);
    end();
  }
}
void signature(int f, double enter) {
  double bounce = sin((f - 994) * .34) * exp(-.09 * (f - 994));
  start();
  place({-286, -12 + 64 * bounce}, -.019);
  edged("Claude", {}, 149, italic, sienna, umber, 4);
  end();
  for (int i = 0; i < 3; i++) {
    start();
    place({79. + 168 * i, 2. + 38 * bounce * (3 - i)}, .045 * i);
    cairo_matrix_t slant;
    cairo_matrix_init(&slant, 1, 0, -.14, 1, 0, 0);
    cairo_transform(g, &slant);
    edged(marginCues[8].word.substr(7 + i * 3, 3), {3, 5}, 157, black, ivory,
          umber, 5);
    edged(marginCues[8].word.substr(7 + i * 3, 3), {}, 157, black, sienna,
          umber, 3);
    end();
  }
  double sign = ramp(f, 1004, 1031);
  quill({-536, 89}, {-634, 177}, {117, 90}, {511, 128}, 11, sienna, sign);
  quill({-421, 144}, {-172, 168}, {268, 97}, {564, 108}, 5, umber, sign);
  start();
  place({554, 77}, .64 * enter + .004 * f, .02 + sign);
  for (int j = 0; j < 6; j++) {
    cairo_rotate(g, tau / 6);
    move({0, 0});
    curve({-27, -34}, {27, -34}, {0, 0});
    fill(sienna);
  }
  dot({}, 8, ivory);
  end();
}

// The cursor follows a contour extracted from each type sculpture. A growing
// strip of ink leaves the contour at the tangent and becomes a readable word.
P boundary(const Block &block, double y, bool right) {
  double x = right ? 0 : W;
  for (auto &sort : block)
    if (abs(sort.p.y - y) < 18)
      x = right ? max(x, sort.p.x) : min(x, sort.p.x);
  return {x, y};
}
void route(int index, int frame, const Cue &cue, double enter, double leave) {
  const Block &shape = index < 2 ? rose : index < 4 ? eye : face;
  bool right = index == 1 || index == 4;
  P a = boundary(shape, right ? 332 : 663, right);
  if (index >= 5)
    a = {960, 520};
  P b = {clamp(a.x + (right ? 228 : -228), 275., 1580.),
         a.y + (right ? 315 : -315)};
  P c = {max(334., cue.seat.x - 451), cue.seat.y + 202};
  P d = cue.seat + P{-118, cue.size * .59};
  double run = unit((frame - cue.first) / double(cue.last - cue.first));
  for (int j = 0; j < 3; j++) {
    double t = unit(enter - .12 * j);
    P prev = a;
    for (int i = 1; i <= 50; i++) {
      double u = t * i / 50;
      P p = cubic(a, b, c, d, u) + P{0, j * 14 * sin(pi * u)};
      rule(prev, p, cue.pigment, j ? 1.6 : 3, .52);
      prev = p;
    }
    if (j == 0 && index < 5) {
      for (int n = 0; n < 14; n++) {
        double v = fmod(n / 14. + run * .51, 1.);
        auto point = cubic(a, b, c, d, v);
        if (v < t && v < .8)
          pointer(point, cue.pigment, .37 + .23 * v, -v * pi);
      }
    }
  }
  if (index >= 5) {
    for (int j = 0; j < 3; j++) {
      double r = 182 + j * 28 + 37 * run;
      start();
      place(cue.seat, .18 * run);
      cairo_scale(g, 1.32, .9);
      ring({}, r, cue.pigment, j ? 1 : 2, .48, run * pi + j,
           run * pi + j + 3.66);
      teeth({}, r, 85, run * pi + j, cue.pigment, .41);
      end();
    }
  }
  start();
  double swing = sin(pi * run);
  auto seat = cue.seat + P{34 * (run - .5), 12 * swing};
  P startPoint = cubic(a, b, c, seat, enter);
  startPoint.x = clamp(startPoint.x, 335., 1570.);
  place(mix(startPoint, {960, 536}, leave), -.105 + .126 * run,
        .28 + .72 * enter + .04 * swing - .75 * leave);
  double alpha = enter * (1 - leave);
  Font face = index == 6 || index == 0 || index == 10 ? latin : italic;
  double size = cue.size;
  font(face, size);
  cairo_text_extents_t ex;
  cairo_text_extents(g, cue.word.c_str(), &ex);
  double half = ex.width / 2;
  type(cue.word, {4, 5}, size, paper, face, alpha);
  edged(cue.word, {}, size, face, cue.pigment, paper, 6);
  double underline = size * .56;
  rule({-half, underline}, {half, underline}, cue.pigment, 2, alpha);
  P nib = {mix(-half, half, ramp(run, .21, .81)), underline};
  cross(nib, cue.pigment, 15);
  if (relay::ensemble && index >= 5)
    pointer(nib, cue.pigment, .79, -.1);
  else
    pen(nib, cue.pigment, 1.16, -.1, relay::theme == 6 ? 3 : 6);
  end();
}
void marginalia(int f) {
  for (int i = 0; i < int(marginCues.size()); i++) {
    auto &cue = marginCues[i];
    if (f < cue.first || f >= cue.last)
      continue;
    double enter = ramp(f, cue.first, cue.first + 12),
           leave = ramp(f, cue.last - 11, cue.last - 1);
    double t = (f - cue.first) / double(cue.last - cue.first);
    bool note = i == 2 || i == 5 || i == 8;
    double w = i == 2    ? 546
               : i == 5  ? 937
               : i == 8  ? 877
               : i == 10 ? 1150
               : i >= 6  ? 668
                         : 385;
    double radius = i == 2 ? 163 : i == 8 ? 187 : note ? 327 : 214;
    clearInk(cue.seat, w, radius, enter * (1 - leave) * .96);
    start();
    cairo_push_group(g);
    cairo_set_line_join(g, CAIRO_LINE_JOIN_ROUND);
    cairo_set_line_cap(g, CAIRO_LINE_CAP_ROUND);
    if (note) {
      P p = cue.seat;
      if (i == 2)
        p = p + P{(t - .5) * 194, 12 * sin(t * tau)};
      if (i == 5)
        p = p + polar(t * tau, (1 - enter) * 187);
      if (i == 8)
        p.y -= 113 * (1 - enter);
      place(p, -.093 + .018 * sin(t * tau), .33 + .67 * enter - .23 * leave);
      if (i == 2)
        fish(f, enter);
      if (i == 5)
        dragon(f, enter);
      if (i == 8)
        signature(f, enter);
    } else
      route(i, f, cue, enter, leave);
    cairo_pop_group_to_source(g);
    cairo_paint_with_alpha(g, unit(enter * 1.7) * (1 - leave));
    end();
  }
}
