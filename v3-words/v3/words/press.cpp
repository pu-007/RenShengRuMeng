#include "bridge.hpp"
#include "desktop.hpp"
#include "flight.hpp"
#include "portraits.hpp"
int main(int argc, char **argv) {
  fonts();
  stock();
  auto *surface = cairo_image_surface_create(CAIRO_FORMAT_RGB24, W, H);
  g = cairo_create(surface);
  auto options = cairo_font_options_create();
  cairo_font_options_set_hint_metrics(options, CAIRO_HINT_METRICS_OFF);
  cairo_font_options_set_hint_style(options, CAIRO_HINT_STYLE_NONE);
  cairo_set_font_options(g, options);
  cairo_font_options_destroy(options);
  initShapes();
  // Continue the red sort on the incoming performance until its own title
  // takes over. Keep the actor and the wall clock in the clear.
  if (argc == 2 && string(argv[1]) == "carry") {
    cairo_destroy(g);
    cairo_surface_destroy(surface);
    surface = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, 1920, 1080);
    g = cairo_create(surface);
    for (int f = 0; f < 80; f++) {
      cairo_set_operator(g, CAIRO_OPERATOR_CLEAR);
      cairo_paint(g);
      cairo_set_operator(g, CAIRO_OPERATOR_OVER);
      double t = ramp(f, 0, 37), match = ramp(f, 42, 70),
             fade = 1 - ramp(f, 70, 79);
      start();
      place({406 + 71 * t - 38 * match, 548 - 65 * t + 78 * match}, -.157 * t,
            .48 - .15 * t - .075 * match);
      type("黎曼猜想", {}, 307, tint(0xff5239, 0xff8c4b, t), black, fade);
      type("证明宣称仍待学界核验", {0, 242}, 66, paper, black,
           1 - ramp(f, 0, 16));
      end();
      if (cairo_surface_write_to_png(
              surface, ("out/carry-" + to_string(f) + ".png").c_str()))
        return 1;
    }
    return 0;
  }
  string mode = argc > 1 ? argv[1] : "";
  relay::ensemble = mode == "--v10" || mode == "--questions10";
  const bool v8 = mode == "--v8" || mode == "--questions8" || relay::ensemble;
  const bool questions = mode == "--questions" || mode == "--questions8" ||
                         mode == "--questions10";
  const bool v7 = mode == "--v7" || mode == "--v8" || mode == "--v10";
  if (v8)
    relay::load();
  if (v7 || (argc > 1 && string(argv[1]) == "--phone")) {
    cast::poses[4].tool = "DeepSeek Harness";
    cast::poses[5].tool = "DSH Go";
    if (!v7)
      return mobile::exportPhone();
  }
  const bool v6 = v7 || (argc > 1 && string(argv[1]) == "--v6");
  const bool v5 = v6 || (argc > 1 && string(argv[1]) == "--v5");
  if (v6)
    cast::assignTools();
  const bool recut =
      questions || v5 || (argc > 1 && string(argv[1]) == "--recut");
  const bool batch = recut && argc == 5 && string(argv[2]) == "--range";
  const int first = batch ? stoi(argv[3]) : 0;
  const int offset = recut ? 2 : 1;
  bool preview = !batch && argc > offset;
  int duration = questions ? 540 : v7 ? 1260 : 1320;
  int count = batch     ? stoi(argv[4]) - first
              : preview ? argc - offset
                        : duration;
  if (first < 0 || count <= 0 || first + count > duration)
    return 2;
  for (int i = 0; i < count; i++) {
    int frame = preview ? stoi(argv[i + offset]) : i + first;
    if (frame < 0 || frame >= duration)
      return 2;
    cairo_set_source_surface(g, sheet, 0, 0);
    cairo_paint(g);
    if (questions) {
      bridge::questions(frame, v8);
    } else {
      if (v8)
        relay::begin(frame);
      if (frame < 504)
        workshop(frame, recut);
      if (v6 && frame >= 603 && frame < 687)
        desktop(frame);
      else if (frame >= 477 && frame < 826)
        composition(frame, recut);
      if (frame >= 801) {
        if (frame < 826)
          paint(paper, ramp(frame, 801, 825));
        cascade(frame, recut, v7);
      }
      if (v5)
        cast::perform(frame, v6, v7);
      else if (recut)
        marginalia(frame);
      if (v7)
        bridge::asides(frame);
      if (v8)
        relay::interact(frame);
    }
    if (cairo_status(g) != CAIRO_STATUS_SUCCESS)
      throw runtime_error(cairo_status_to_string(cairo_status(g)));
    printGrain(surface);
    if (preview) {
      string prefix = relay::ensemble
                          ? (questions ? "out/v10/q-" : "out/v10/w-")
                      : v8        ? (questions ? "out/v8/q-" : "out/v8/w-")
                      : questions ? "out/v7/q-"
                      : v7        ? "out/v7/w-"
                      : v6        ? "out/v6/proof-"
                      : v5        ? "out/v5-"
                      : recut     ? "out/recut-"
                                  : "out/frame-";
      if (cairo_surface_write_to_png(
              surface, (prefix + to_string(frame) + ".png").c_str()))
        return 1;
    } else if (fwrite(cairo_image_surface_get_data(surface), 4, W * H,
                      stdout) != W * H)
      return 1;
  }
  cairo_destroy(g);
  cairo_surface_destroy(sheet);
  cairo_surface_destroy(surface);
}
