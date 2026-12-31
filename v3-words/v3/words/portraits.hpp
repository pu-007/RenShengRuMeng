#pragma once
#include "margins.hpp"
#include <cstdint>
#include <span>

namespace cast {
struct Pose {
  string file, model;
  int first, last;
  P center, focus, eyes;
  double scale;
  Color dye;
  string tool = "";
};
// Centers in source pixels. The lifted hands point towards the next stream.
array<Pose, 6> poses = {{{"claude",
                          "Claude",
                          801,
                          884,
                          {463, 660},
                          {1280, 544},
                          {425, 438},
                          .85,
                          0xb84620},
                         {"gemini",
                          "Gemini",
                          868,
                          951,
                          {356, 574},
                          {1280, 544},
                          {393, 414},
                          .99,
                          0x5539aa},
                         {"chatgpt",
                          "ChatGPT",
                          935,
                          1018,
                          {387, 553},
                          {549, 536},
                          {362, 395},
                          .97,
                          0x6d4d85},
                         {"grok",
                          "Grok",
                          1002,
                          1085,
                          {332, 570},
                          {535, 534},
                          {338, 394},
                          .99,
                          0x9f2437},
                         {"rice",
                          "DeepSeek",
                          1069,
                          1144,
                          {450, 527},
                          {1335, 548},
                          {402, 532},
                          1.19,
                          0x1c4b9a},
                         {"box",
                          "DeepSeek",
                          1128,
                          1213,
                          {640, 635},
                          {1335, 539},
                          {549, 502},
                          .78,
                          0x1c4b9a}}};
struct Tile {
  int x, y, w, h;
  double delay, drift;
};
struct Plate {
  cairo_surface_t *atlas = nullptr;
  vector<Tile> tiles;
  // Rows of the actual ink mask, in the character's own coordinate system.
  array<vector<P>, 2> outline;
  ~Plate() {
    if (atlas)
      cairo_surface_destroy(atlas);
  }
};
array<Plate, 6> plates;

// Build a type forme in source coordinates. Per-pixel ink follows the color
// separations through the letters. Keep a fine keyline on fast color changes
// so eyes, fingers and hairline details survive a five-fold reduction.
void compose(Plate &plate, const Pose &pose) {
  string file = "out/cast/" + pose.file + ".png";
  auto *source = cairo_image_surface_create_from_png(file.c_str());
  if (cairo_surface_status(source))
    throw runtime_error(file);
  int w = cairo_image_surface_get_width(source),
      h = cairo_image_surface_get_height(source);
  auto pixels =
      reinterpret_cast<uint32_t *>(cairo_image_surface_get_data(source));
  plate.atlas = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, w, h);
  auto mask = cairo_image_surface_create(CAIRO_FORMAT_A8, w, h);
  auto ctx = cairo_create(mask);
  cairo_set_font_face(ctx, faces[sans]);
  const array<string, 14> vocabulary = {
      pose.model, "MCP",  "Agent", "Loop", "Bot",   pose.model, "Skill",
      "pi",       "校样", "Orca",  "ADE",  "Swarm", "核对",     "T3"};
  int row = 0;
  for (int y = 0; y < h; row++) {
    int pitch = (row % 5 == 1 ? 24 : 17);
    if (pose.file == "rice")
      pitch -= 3;
    int x = 0;
    while (x < w) {
      while (x < w && !pixels[min(h - 1, y + pitch / 2) * w + x])
        x++;
      if (x >= w)
        break;
      int n = plate.tiles.size();
      string word = pose.tool.empty()
                        ? vocabulary[(n * 5 + row * 3) % vocabulary.size()]
                        : pose.tool;
      double size = pitch * 1.06;
      cairo_set_font_size(ctx, size);
      cairo_text_extents_t ex;
      cairo_text_extents(ctx, word.c_str(), &ex);
      int width = ceil(ex.width) + 6;
      if (x + width > w ||
          !pixels[min(h - 1, y + pitch / 2) * w + min(w - 1, x + width - 1)]) {
        // Fit the same product name into a small cuff or loose lock.
        // Each shortened line remains attached to the original ink mask.
        if (pose.tool.empty())
          word = "pi";
        else
          cairo_set_font_size(ctx, size * .74);
        cairo_text_extents(ctx, word.c_str(), &ex);
        width = ceil(ex.width) + 4;
      }
      cairo_move_to(ctx, x + 1 - ex.x_bearing,
                    y + (pitch - ex.height) * .5 - ex.y_bearing);
      cairo_show_text(ctx, word.c_str());
      x += width;
      // Do not start the next word beyond a gap in the silhouette.
      int left = plate.tiles.empty() || plate.tiles.back().y != y
                     ? 0
                     : plate.tiles.back().x + plate.tiles.back().w;
      int right = min(w, x);
      plate.tiles.push_back({left, y, right - left, min(h - y, pitch),
                             .5 + .5 * sin(y * .018 + x * .006),
                             sin(y * .009 + x * .003)});
    }
    if (!plate.tiles.empty() && plate.tiles.back().y == y)
      plate.tiles.back().w = w - plate.tiles.back().x;
    y += pitch;
  }
  cairo_destroy(ctx);
  cairo_surface_flush(mask);
  auto glyphs = cairo_image_surface_get_data(mask);
  auto data =
      reinterpret_cast<uint32_t *>(cairo_image_surface_get_data(plate.atlas));
  auto value = [](uint32_t color) {
    return ((color >> 16 & 255) * 3 + (color >> 8 & 255) * 5 +
            (color & 255) * 2) /
           2550.;
  };
  for (int y = 2; y < h - 2; y++)
    for (int x = 2; x < w - 2; x++) {
      int i = y * w + x;
      if ((pixels[i] >> 24) < 160)
        continue;
      Color c = pixels[i] & 0xffffff;
      double brightness = value(c), edge = 0;
      for (int d : {-2, 2, -2 * w, 2 * w})
        edge = max(edge, abs(value(pixels[i + d]) - brightness));
      double bend =
          10 * sin(.010 * x + .006 * y) + 9 * cos(.019 * x - .003 * y);
      int line = clamp(y + int(round(bend)), 0, h - 1);
      double letter =
          glyphs[line * cairo_image_surface_get_stride(mask) + x] / 255.;
      double face = ramp(
          hypot((x - pose.eyes.x) / 178., (y - pose.eyes.y) / 114.), 1.22, .56);
      double key = ramp(edge, .10, .56);
      double dark = ramp(brightness, .49, .07);
      double density = .16 + .42 * dark + .78 * key + .67 * face;
      double saturation = abs((c >> 16) - (c & 255)) / 255.;
      density += .32 * ramp(saturation, .12, .48);
      Color dye = tint(c, pose.dye, .23 + .38 * ramp(brightness, .50, .97));
      if (brightness < .45)
        dye = tint(c, 0x060719, .53);
      Color color = tint(c, dye, letter * (1 - .88 * face));
      double opacity = mix(unit(density), 1., letter);
      uint32_t packed = uint32_t(opacity * 255) << 24;
      for (int shift : {0, 8, 16})
        packed |= int((color >> shift & 255) * opacity) << shift;
      data[i] = packed;
    }
  cairo_surface_mark_dirty(plate.atlas);
  if (relay::ensemble) {
    for (int y = 6; y < h - 6; y += 6) {
      int left = 0, right = w - 1;
      while (left < w && !(data[y * w + left] >> 24))
        ++left;
      if (left == w)
        continue;
      while (right > left && !(data[y * w + right] >> 24))
        --right;
      plate.outline[0].push_back({double(left), double(y)});
      plate.outline[1].push_back({double(right), double(y)});
    }
  }
  cairo_surface_destroy(mask);
  cairo_surface_destroy(source);
}
void tracePlate(const Plate &plate, const Pose &pose, int f, int i) {
  double time = f - pose.first;
  int finish = i == 4 ? 1123 : pose.last - 5;
  double weight = ramp(time, 1, 10) * (1 - ramp(f, finish - 14, finish));
  if (weight <= 0)
    return;
  for (int side : {-1, 1}) {
    auto &edge = plate.outline[side > 0];
    if (edge.size() < 2)
      continue;
    // Following a row of type into the silhouette, each gutter gets half
    // the team. Keep the head and the name on the opposite page clear.
    for (int k = 0; k < 15; k++) {
      int batch = (k * 3 + (side + 1)) % 7;
      double delay = batch * 1.1;
      double t = ramp(time, delay, delay + 14);
      double u = ramp(time, delay + 10, delay + 35);
      P p = relay::along(edge, (k + u) / 15.);
      double d = side * (12 + (184 + batch * 19) * (1 - t));
      P tip = p + P{d, -65 * (1 - t)};
      double alpha = weight * ramp(time, delay, delay + 6) *
                     (1 - ramp(time, delay + 28, delay + 42));
      P prev = relay::along(edge, (k + max(0., u - .44)) / 15.);
      if (hypot(prev.x - p.x, prev.y - p.y) < 100)
        rule(prev, p, pose.dye, 2.6, .38 * alpha * t);
      pointer(tip, k % 3 ? blue : red, .75 / pose.scale, side < 0 ? 1.78 : -.36,
              alpha);
    }
    if ((pose.focus.x > 960) == (side > 0)) {
      P tip = relay::along(edge, ramp(time, 8, finish - pose.first - 5));
      int style = array{6, 4, 3, 4, 3}[i];
      relay::lead(style, tip, .98 * weight, side < 0 ? 1.78 : -.36);
    }
  }
}
void printPose(int f, int i) {
  auto &pose = poses[i];
  if (f < pose.first || f >= pose.last)
    return;
  auto &plate = plates[i];
  if (!plate.atlas)
    compose(plate, pose);
  double time = (f - pose.first) / double(pose.last - pose.first);
  double side = pose.focus.x > 960 ? 1 : -1;
  double in = ramp(f, pose.first, pose.first + 22),
         out = ramp(f, pose.last - 21, pose.last - 1);
  P seat = pose.focus + P{side * (time - .5) * 64, 13 * cos(tau * time)};
  clearInk(seat, 647, 708, in * (1 - out) * .96);
  start();
  place(seat, side * .035 * (.5 - time), pose.scale * (.962 + .061 * time));
  place(pose.center * -1.);
  if (in == 1 && out == 0) {
    cairo_set_source_surface(g, plate.atlas, 0, 0);
    cairo_paint(g);
  } else {
    cairo_set_antialias(g, CAIRO_ANTIALIAS_NONE);
    for (auto &tile : plate.tiles) {
      double delay = tile.delay * 5 + tile.y * .003;
      double a = ramp(f, pose.first + delay, pose.first + 12 + delay);
      double b = ramp(f, pose.last - 21 + delay, pose.last - 11 + delay);
      if (a == 0 || b == 1)
        continue;
      double t = 1 - a + b;
      double travel = (b > 0 ? 1 : -1) * t;
      double spread = tile.drift * 260;
      // A few loose lead sorts keep their complete, legible word in flight.
      if (tile.w > 31 && tile.w < 130 && tile.y % 5 == 0 && t > .025) {
        double u = sin(pi * t);
        P center{tile.x + tile.w * .5, tile.y + tile.h * .5};
        P motion{side * travel * (990 + spread),
                 spread * u + (tile.y - pose.center.y) * t * .38};
        type(pose.tool.empty() ? operation[4 + (tile.x / 7) % 6] : pose.tool,
             center + motion, 18 + u * 24, pose.dye, latin, u * .8);
      }
      start();
      place({side * travel * (990 + spread),
             spread * sin(pi * t) + (tile.y - pose.center.y) * t * .38});
      box(tile.x, tile.y, tile.w, tile.h);
      cairo_clip(g);
      cairo_set_source_surface(g, plate.atlas, 0, 0);
      cairo_paint_with_alpha(g, 1 - t * t);
      end();
      // On broad rows a small pen brings in the same physical piece of type.
      // The handoff to the edge crew happens before the full figure settles.
      if (relay::ensemble && tile.y % 3 == 0 && tile.w > 58 && t > .02 &&
          t < .88) {
        P inkTip{tile.x + (side > 0 ? tile.w : 0.), tile.y + tile.h * .5};
        P travelBy{side * travel * (990 + spread),
                   spread * sin(pi * t) + (tile.y - pose.center.y) * t * .38};
        if (abs(inkTip.y - pose.eyes.y) > 114)
          pointer(inkTip + travelBy, blue, .69 / pose.scale,
                  side > 0 ? 1.8 : -.38, sin(pi * t));
      }
    }
  }
  if (relay::ensemble && i < 5) {
    cairo_set_antialias(g, CAIRO_ANTIALIAS_DEFAULT);
    tracePlate(plate, pose, f, i);
  }
  end();
}

// Each stream follows the gesture across the gutter. Enlarged sorts travel
// in the same order as the type on the coat, hair and face.
void stream(int f, const Pose &pose) {
  if (f < pose.first || f >= pose.last)
    return;
  double flow = (f - pose.first) / double(pose.last - pose.first);
  double weight = ramp(flow, 0, .21) * (1 - ramp(flow, .76, 1));
  if (f >= 1075)
    weight *= 1 - ramp(f, 1075, 1100);
  int side = pose.focus.x > 960 ? 1 : -1;
  for (int row : {-1, 1}) {
    if (row == 1 && pose.focus.x < 960)
      continue;
    P a = {960. - side * 1150, 540. + row * 248};
    P b = {960. - side * 648, 540. + row * 574};
    P c = {960. - side * 363, 540. + row * 244};
    P d = pose.focus + P{-side * 95., row * 74.};
    move(a);
    curve(b, c, d);
    stroke(pose.dye, 1.4, .38 * weight);
    for (int j = 0; j < 6; j++) {
      double t = fmod(j / 6. + flow * .64 + .12 * row + 1, 1.);
      P p = cubic(a, b, c, d, t), v = cubic(a, b, c, d, t + .002) - p;
      double arrival =
          pose.tool.empty() ? ramp(t, .15, .24) : ramp(t, .215, .29);
      double alpha = weight * arrival * (1 - ramp(t, .61, .82));
      if (j % 3 == 1)
        pointer(p, pose.dye, .62 * alpha, atan2(v.y, v.x) - .86);
      else {
        start();
        place(p, atan(v.y / v.x));
        type(j % 3 == 2          ? pose.model
             : pose.tool.empty() ? operation[4 + j % 6]
                                 : pose.tool,
             {}, 42 - 22 * t, pose.dye, italic, alpha);
        end();
      }
    }
  }
}
const array<Cue, 4> tools = {
    {{"T3", 809, 874, {504, 521}, 246, petrol},
     {"pi", 874, 939, {507, 505}, 245, copper},
     {"ohmypi", 1014, 1077, {1405, 365}, 174, petrol},
     {"DeepSeek Harness", 1083, 1198, {470, 501}, 81, copper}}};
const array<Cue, 9> revised = {
    {{"Orca", 687, 743, {366, 333}, 181, petrol},
     {"Mira", 743, 802, {1540, 690}, 171, copper},
     {"Claude Code", 809, 874, {482, 517}, 113, 0x943517},
     {"T3", 874, 939, {345, 314}, 138, petrol},
     {"pi", 874, 939, {624, 314}, 149, copper},
     {"ohmypi", 874, 939, {478, 554}, 159, petrol},
     {"Codex", 942, 1007, {1506, 251}, 164, 0x55336d},
     {"Grok Bot", 1010, 1077, {1392, 237}, 151, 0x932236},
     {"DeepSeek Harness", 1083, 1198, {488, 501}, 78, copper}}};
void assignTools() {
  poses[0].tool = revised[2].word;
  poses[2].tool = revised[6].word;
  poses[2].model = "GPT";
  poses[3].tool = revised[7].word;
}
void perform(int f, bool v6, bool mobile = false) {
  if (v6 ? f < 608 : f < 802 && !(f >= 608 && f < 672))
    marginalia(f);
  if (f >= 1073 && f < 1207)
    clearInk({499, 523}, 880, 780,
             .74 * ramp(f, 1073, 1092) * (1 - ramp(f, 1189, 1207)));
  for (int i = 0; i < int(poses.size()); i++) {
    if (mobile && (i == 5 || (i == 4 && f >= 1123)))
      continue;
    stream(f, poses[i]);
    printPose(f, i);
  }
  auto labels = v6 ? span<const Cue>(revised) : span<const Cue>(tools);
  for (auto &cue : labels) {
    if (mobile && cue.word == "DeepSeek Harness")
      continue;
    if (f < cue.first || f >= cue.last)
      continue;
    double enter = ramp(f, cue.first, cue.first + 12),
           leave = ramp(f, cue.last - 11, cue.last - 1);
    bool rack = v6 && cue.first == 874;
    bool shortName = rack && cue.word != "ohmypi";
    clearInk(cue.seat, shortName ? 163 : 517, rack ? 143 : 231,
             enter * (1 - leave) * .98);
    start();
    cairo_push_group(g);
    cairo_set_line_join(g, CAIRO_LINE_JOIN_ROUND);
    if (shortName) {
      place(cue.seat + P{0, 98 * (1 - enter) - 63 * leave}, -.05,
            .64 + .36 * enter);
      edged(cue.word, {}, cue.size, cue.word == "pi" ? italic : latin,
            cue.pigment, paper, 5);
    } else {
      int index = cue.word == "Orca"   ? 3
                  : cue.word == "Mira" ? 4
                  : cue.word == "T3"   ? 6
                  : cue.word == "DeepSeek Harness" || cue.word == "Claude Code"
                      ? 10
                      : 9;
      route(index, f, cue, enter, leave);
      if (cue.word == "Codex") {
        clearInk({1050, 228}, 155, 102, enter);
        edged("GPT", {1045, 228}, 82, latin, cue.pigment, paper, 6);
        rule({1152, 228}, {1215, 228}, cue.pigment, 5);
        poly({{1200, 216}, {1224, 228}, {1200, 240}}, cue.pigment);
      }
      if (cue.word == "Grok Bot") {
        clearInk({1507, 436}, 232, 83, enter);
        edged("云端队友", {1507, 436}, 71, black, ink, paper, 6);
      }
    }
    cairo_pop_group_to_source(g);
    cairo_paint_with_alpha(g, unit(enter * 1.7) * (1 - leave));
    end();
  }
}
} // namespace cast
