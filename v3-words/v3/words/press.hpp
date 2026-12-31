#pragma once
#include <algorithm>
#include <array>
#include <cairo-ft.h>
#include <cmath>
#include <iostream>
#include <random>
#include <string>
#include <vector>
using namespace std;
constexpr int W = 1920, H = 1080;
constexpr double pi = M_PI, tau = 2 * pi;
using Color = int;
constexpr Color paper = 0xf4e7cc, ink = 0x201d1b, red = 0xbe3523,
                blue = 0x146373, pale = 0xd7c4a3, night = 0x0c1d2a;
struct P {
  double x = 0, y = 0;
  P operator+(P b) const { return {x + b.x, y + b.y}; }
  P operator-(P b) const { return {x - b.x, y - b.y}; }
  P operator*(double r) const { return {x * r, y * r}; }
};
P polar(double angle, double radius) {
  return {cos(angle) * radius, sin(angle) * radius};
}
double unit(double a) { return clamp(a, 0., 1.); }
double ease(double a) {
  a = unit(a);
  return a * a * (3 - 2 * a);
}
double ramp(double f, double a, double b) { return ease((f - a) / (b - a)); }
template <class T> T mix(T a, T b, double f) { return a + (b - a) * f; }
Color tint(Color a, Color b, double f) {
  int v = 0;
  for (int i : {0, 8, 16})
    v |= int(mix(double(a >> i & 255), double(b >> i & 255), unit(f))) << i;
  return v;
}
P cubic(P a, P b, P c, P d, double t) {
  double s = 1 - t;
  return a * (s * s * s) + b * (3 * s * s * t) + c * (3 * s * t * t) +
         d * (t * t * t);
}
mt19937 gen(413);
double rnd() { return double(gen()) / gen.max(); }
cairo_t *g;
void start() { cairo_save(g); }
void end() { cairo_restore(g); }
void place(P p, double a = 0, double s = 1) {
  cairo_translate(g, p.x, p.y);
  cairo_rotate(g, a);
  cairo_scale(g, s, s);
}
void color(Color c, double alpha = 1) {
  cairo_set_source_rgba(g, (c >> 16) / 255., (c >> 8 & 255) / 255.,
                        (c & 255) / 255., unit(alpha));
}
void paint(Color c, double alpha = 1) {
  color(c, alpha);
  cairo_paint(g);
}
void move(P p) { cairo_move_to(g, p.x, p.y); }
void line(P p) { cairo_line_to(g, p.x, p.y); }
void curve(P a, P b, P c) { cairo_curve_to(g, a.x, a.y, b.x, b.y, c.x, c.y); }
void closePath() { cairo_close_path(g); }
void fill(Color c, double alpha = 1) {
  color(c, alpha);
  cairo_fill(g);
}
void stroke(Color c, double w = 1, double alpha = 1) {
  color(c, alpha);
  cairo_set_line_width(g, w);
  cairo_stroke(g);
}
void rule(P a, P b, Color c, double w = 1, double alpha = 1) {
  move(a);
  line(b);
  stroke(c, w, alpha);
}
void ring(P p, double r, Color c, double w = 1, double alpha = 1, double a = 0,
          double b = tau) {
  cairo_arc(g, p.x, p.y, r, a, b);
  stroke(c, w, alpha);
}
void dot(P p, double r, Color c, double alpha = 1) {
  cairo_arc(g, p.x, p.y, r, 0, tau);
  fill(c, alpha);
}
void box(double x, double y, double w, double h) {
  cairo_rectangle(g, x, y, w, h);
}
void poly(initializer_list<P> pts, Color c, double alpha = 1) {
  for (P p : pts)
    line(p);
  closePath();
  fill(c, alpha);
}
void hatch(double x, double y, double w, double h, Color c, double gap = 6,
           double alpha = .7) {
  start();
  cairo_clip(g);
  for (double i = x - h; i < x + w; i += gap) {
    move({i, y + h});
    line({i + h, y});
  }
  stroke(c, 1.2, alpha);
  end();
}
enum Font { serif, black, latin, italic, roman, sans };
cairo_font_face_t *faces[6];
FT_Face ft[6];
void fonts() {
  FT_Library lib;
  FT_Init_FreeType(&lib);
  const char *files[] = {"noto-cjk/NotoSerifCJK-Regular.ttc",
                         "noto-cjk/NotoSerifCJK-Black.ttc",
                         "gsfonts/C059-Bold.otf",
                         "gsfonts/C059-BdIta.otf",
                         "gsfonts/C059-Roman.otf",
                         "noto-cjk/NotoSansCJK-Bold.ttc"};
  for (int i = 0; i < 6; i++) {
    if (FT_New_Face(lib, (string("/usr/share/fonts/") + files[i]).c_str(),
                    i < 2 || i == 5 ? 2 : 0, &ft[i]))
      throw runtime_error(files[i]);
    faces[i] = cairo_ft_font_face_create_for_ft_face(ft[i], FT_LOAD_NO_HINTING);
  }
}
void font(Font face, double size) {
  cairo_set_font_face(g, faces[face]);
  cairo_set_font_size(g, size);
}
void type(const string &s, P p, double size, Color c = ink, Font face = black,
          double alpha = 1, double align = .5, bool outline = false) {
  if (alpha <= 0 || size < 1)
    return;
  font(face, size);
  cairo_text_extents_t e;
  cairo_text_extents(g, s.c_str(), &e);
  move({p.x - e.x_bearing - align * e.width, p.y - e.y_bearing - e.height / 2});
  color(c, alpha);
  if (outline) {
    cairo_text_path(g, s.c_str());
    stroke(c, 1.2, alpha);
  } else {
    cairo_show_text(g, s.c_str());
    cairo_new_path(g);
  }
}
namespace relay {
extern int theme;
inline bool ensemble = false;
void trail(P, double, double);
void lead(int style, P p, double opacity, double angle = 0);
P along(const vector<P> &edge, double t) {
  double position = unit(t) * (edge.size() - 1);
  int index = min(int(position), int(edge.size()) - 2);
  return mix(edge[index], edge[index + 1], position - index);
}
} // namespace relay
void pointer(P p, Color c = red, double s = 1, double a = 0,
             double weight = 1) {
  if (s < .01)
    return;
  bool worker = relay::ensemble && relay::theme;
  if (relay::theme && !worker) {
    relay::trail(p, s, a);
    return;
  }
  start();
  place(p, a, s);
  move({0, 0});
  line({10, 46});
  line({20, 33});
  line({33, 51});
  line({41, 46});
  line({28, 28});
  line({45, 24});
  closePath();
  double alpha = worker ? .48 * weight : 1;
  color(paper, alpha);
  cairo_set_line_width(g, 7);
  cairo_stroke_preserve(g);
  Color muted = c == red ? 0x75382c : c == blue ? 0x234952 : 0x332e29;
  fill(worker ? muted : c, alpha);
  end();
}
void pen(P p, Color c, double s, double angle = 0, int style = 0) {
  if (relay::ensemble && relay::theme)
    relay::lead(style ? style : relay::theme, p, .98, angle);
  else
    pointer(p, c, s, angle);
}
void cross(P p, Color c = red, double r = 15) {
  rule({p.x - r, p.y}, {p.x + r, p.y}, c, 1.4);
  rule({p.x, p.y - r}, {p.x, p.y + r}, c, 1.4);
  ring(p, r * .55, c);
}
void teeth(P p, double radius, int n, double angle, Color c, double alpha = 1) {
  start();
  place(p, angle);
  for (int j = 0; j < n; j++) {
    double a = j * tau / n;
    move(polar(a, radius));
    line(polar(a, radius + (j % 5 ? 10 : 23)));
  }
  stroke(c, 1.8, alpha);
  end();
}
// Fixed rag paper with long embedded strands, stipple and uneven ink pickup.
cairo_surface_t *sheet;
array<signed char, W * H> grain;
void stock() {
  sheet = cairo_image_surface_create(CAIRO_FORMAT_RGB24, W, H);
  g = cairo_create(sheet);
  paint(paper);
  for (int i = 0; i < 15000; i++) {
    double x = W * rnd(), y = H * rnd(), l = 3 + pow(rnd(), 4) * 41,
           a = pi * (rnd() - .5);
    move({x, y});
    curve({x + l * cos(a) * .3, y + l * sin(a) * .4 + 1},
          {x + l * cos(a) * .6, y + l * sin(a) * .65 - 1},
          {x + l * cos(a), y + l * sin(a)});
    stroke(i % 2 ? 0x78472a : 0xffffff, .35 + rnd(), i % 2 ? .108 : .44);
  }
  for (int i = 0; i < 7200; i++)
    dot({rnd() * W, rnd() * H}, .3 + 1.3 * pow(rnd(), 7), ink, .16 * rnd());
  cairo_destroy(g);
  cairo_surface_flush(sheet);
  auto *data = cairo_image_surface_get_data(sheet);
  for (int i = 0; i < W * H; i++) {
    double x = i % W, y = i / W;
    double tone = 1.4 * cos(.041 * x + .03 * y) +
                  1.5 * sin(.084 * y - .023 * x) +
                  2 * sin(.021 * x + .008 * y) -
                  5 * pow(hypot((x - 900) / 1050, (y - 480) / 750), 2);
    grain[i] = int((rnd() + rnd() - 1) * 12 + pow(rnd(), 150) * 35);
    for (int j = 0; j < 3; j++)
      data[4 * i + j] = clamp(int(data[4 * i + j] + tone), 0, 255);
  }
  cairo_surface_mark_dirty(sheet);
}
void printGrain(cairo_surface_t *image) {
  cairo_surface_flush(image);
  auto *data = cairo_image_surface_get_data(image);
  for (int i = 0; i < W * H; i++)
    for (int j = 0; j < 3; j++)
      data[4 * i + j] = clamp(data[4 * i + j] + grain[i], 0, 255);
  cairo_surface_mark_dirty(image);
}
