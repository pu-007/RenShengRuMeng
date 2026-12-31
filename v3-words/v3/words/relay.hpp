#pragma once
#include "margins.hpp"
#include <fstream>

// The same PNG sequence, hotspot and 30 fps sampling as v2-human/v8.
namespace relay {
enum State { point, background, wait, click, reset };
struct Sprite {
  P hotspot;
  cairo_surface_t *surface;
};
array<array<vector<Sprite>, 5>, 8> atlas;
constexpr array<int, 6> order{3, 4, 5, 6, 7, 3};
int theme = 0;

void load() {
  const char *env = getenv("CURSOR_DIR");
  string root = env ? env : "../../../v2-human/v8/human/out/cursors";
  ifstream table(ensemble ? "out/v10/atlas.txt" : "out/v8/atlas.txt");
  int family, state;
  P hot;
  string name;
  while (table >> family >> state >> hot.x >> hot.y >> name) {
    auto *surface =
        cairo_image_surface_create_from_png((root + "/" + name).c_str());
    if (cairo_surface_status(surface) != CAIRO_STATUS_SUCCESS)
      throw runtime_error(name);
    atlas.at(family).at(state).push_back({hot, surface});
  }
  for (int style : order)
    for (auto &state : atlas[style])
      if (state.empty())
        throw runtime_error("Incomplete v8 atlas");
}
void stamp(int style, State state, int phase, P p, double side, double opacity,
           double angle = 0) {
  auto &frames = atlas[style][state];
  auto &sprite = frames[phase % frames.size()];
  start();
  place(p, angle, side / 128.);
  cairo_set_source_surface(g, sprite.surface, -sprite.hotspot.x,
                           -sprite.hotspot.y);
  cairo_pattern_set_filter(cairo_get_source(g), CAIRO_FILTER_BILINEAR);
  cairo_paint_with_alpha(g, opacity);
  end();
}
// Preserve the existing swarm paths and sizes. The news group's original
// three-branch frame hands off to the new tools at the first split.
void trail(P p, double scale, double angle) {
  stamp(theme, point, 0, p, 67 * scale, 1, angle);
}
void lead(int style, P p, double opacity, double angle) {
  if (opacity <= .01)
    return;
  stamp(style, point, 0, p, style == 3 ? 102 : 89, opacity, angle);
}
void begin(int f) {
  constexpr int cuts[] = {87,  174, 250, 345, 427,  504,  603,
                          687, 801, 868, 935, 1002, 1069, 1149};
  constexpr int styles[] = {3, 4, 5, 6, 7, 3, 4, 5, 6, 3, 5, 4, 6, 7, 3};
  theme = f < 9
              ? 0
              : styles[upper_bound(std::begin(cuts), std::end(cuts), f) -
                       std::begin(cuts)];
}
// Stage the full press and rebound sequences from the manifest. The two
// idle animations use their own origins instead of inheriting film time.
void gesture(int style, int t, P tip, double size, double weight) {
  State state = point;
  int start = 0;
  if (t >= 43) {
    state = point;
    start = 43;
  } else if (t >= 37) {
    state = reset;
    start = 37;
  } else if (t >= 31) {
    state = click;
    start = 31;
  } else if (t >= 20) {
    state = wait;
    start = 20;
  } else if (t >= 9) {
    state = background;
    start = 9;
  }
  if (t >= 34 && t < 44) {
    double tap = (t - 34) / 10.;
    ring(tip, 9 + 55 * tap, red, 4, weight * (1 - tap));
  }
  stamp(style, state, t - start, tip, size, weight);
}
void question(int index, int t) {
  int style = order[index];
  // Opposite edges of the forme catch the two lines. Alternate which side
  // leads, and let the small partner follow the second line five frames later.
  for (int j = 0; j < 2; j++) {
    int local = t - j * 5;
    if (local < 0 || local >= 51)
      continue;
    bool left = (index + j) % 2 == 0;
    double approach = ramp(local, 0, 11), exit = ramp(local, 37, 51);
    P origin = left ? P{612, 100} : P{1293, 762};
    P seat = left ? P{260, 312} : P{1577, 595};
    P edge = left ? P{88, 214} : P{1701, 690};
    P p = mix(mix(origin, seat, approach), edge, exit);
    p.y += (left ? -1 : 1) * 46 * sin(pi * approach);
    double opacity = ramp(local, 0, 5) * (1 - ramp(local, 43, 51));
    double size = (j ? 117. : 163.) * (1 - .19 * exit);
    clearInk(p + P{size * .25, size * .25}, size * .83, size * .84,
             opacity * .94);
    int peer = ensemble && j ? order[(index + 1) % 5] : style;
    gesture(peer, local, p, size, opacity);
  }
}

struct Pass {
  int first, style;
  P from, hand, land, away;
};
// Arrive from the preceding stream, meet the hand, and land on the prop.
constexpr array<Pass, 6> actors = {
    {{804, 3, {557, 164}, {930, 374}, {781, 699}, {371, 741}},
     {871, 5, {471, 755}, {920, 401}, {732, 375}, {916, 174}},
     {938, 4, {927, 160}, {862, 643}, {1129, 355}, {1475, 151}},
     {1005, 6, {1475, 125}, {803, 438}, {965, 398}, {1107, 598}},
     {1072, 7, {1085, 601}, {917, 703}, {1027, 804}, {840, 686}},
     {1115, 3, {809, 697}, {951, 621}, {1003, 569}, {1101, 691}}}};
void interact(int f) {
  for (auto &pass : actors) {
    int t = f - pass.first;
    if (t < 0 || t >= 57)
      continue;
    P p = mix(pass.from, pass.hand, ramp(t, 0, 18));
    p = mix(p, pass.land, ramp(t, 20, 31));
    p = mix(p, pass.away, ramp(t, 40, 57));
    p.y -= 95 * sin(pi * ramp(t, 0, 18)) + 63 * sin(pi * ramp(t, 20, 31));
    double weight = ramp(t, 0, 7) * (1 - ramp(t, 43, 56));
    gesture(pass.style, t, p, 126, weight);
  }
}
} // namespace relay
