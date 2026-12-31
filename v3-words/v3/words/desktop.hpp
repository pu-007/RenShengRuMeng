#pragma once
#include "margins.hpp"

// The wheeled wooden toy illustrates the newspaper headline on a separate
// desktop.
void toyHorse(double phase) {
  constexpr Color wood = 0xcd8044, shade = 0x884123, honey = 0xf5c977;
  start();
  place({0, -5 * sin(phase * 2)}, .045 * sin(phase));
  move({-113, -33});
  curve({-192, -86}, {-174, 13}, {-219, 14});
  curve({-166, 52}, {-161, -30}, {-115, -1});
  fill(shade);
  for (int j : {-1, 1}) {
    double x = 80. * j;
    poly({{x - 31, 16},
          {x + 29, 12},
          {x + 39 * j + 15, 103},
          {x + 39 * j - 17, 103}},
         shade);
    rule({x, 36}, {x + 34 * j, 98}, honey, 5);
  }
  move({-125, -39});
  line({34, -39});
  line({80, -154});
  line({110, -171});
  line({123, -217});
  line({141, -175});
  line({155, -174});
  line({214, -128});
  line({201, -92});
  line({140, -102});
  line({123, 3});
  curve({120, 76}, {-143, 74}, {-125, -39});
  closePath();
  color(wood);
  cairo_fill_preserve(g);
  stroke(ink, 7);
  start();
  move({-119, -35});
  line({39, -35});
  line({84, -146});
  line({118, -162});
  line({115, 0});
  curve({116, 69}, {-133, 69}, {-119, -35});
  closePath();
  cairo_clip(g);
  for (int j = -6; j < 4; j++) {
    move({-138, 26. * j});
    curve({-39, 33. * j + 15}, {39, 28. * j - 13}, {137, 26. * j});
    stroke(shade, 3, .8);
  }
  end();
  for (int j = 0; j < 5; j++) {
    P root{83. - 10 * j, -162. + 23 * j};
    poly({root, root + P{-39, 25}, root + P{-10, 26}}, ink);
  }
  dot({145, -144}, 10, ink);
  dot({148, -146}, 3, paper);
  rule({179, -151}, {164, -99}, red, 11);
  rule({72, -92}, {130, -63}, red, 13);
  dot({102, -77}, 8, honey);
  box(-160, 95, 325, 22);
  fill(ink);
  for (int j : {-1, 1}) {
    P p{112. * j, 124};
    dot(p, 39, ink);
    dot(p, 32, honey);
    for (int i = 0; i < 6; i++)
      rule(p, p + polar(phase + i * tau / 6, 32), shade, 5);
    dot(p, 11, red);
  }
  end();
}

void desktop(int f) {
  double enter = ramp(f, 603, 618), leave = ramp(f, 674, 686);
  double open = enter * (1 - leave), scan = ramp(f, 615, 669);
  // Move the eye inside the display, then let it expand into the profile.
  start();
  place(mix(P{960, 540}, P{506, 463}, open), 0, 1 - .57 * open);
  place({-960, -540});
  composition(f, true);
  end();
  if (!open)
    return;
  start();
  cairo_push_group(g);
  start();
  place({506, 417}, -.012 * open, .95 + .05 * open);
  box(-438, -268, 876, 539);
  stroke(ink, 11);
  box(-422, -252, 844, 505);
  stroke(blue, 3);
  rule({-171, 303}, {171, 303}, ink, 9);
  rule({0, 275}, {0, 299}, ink, 55);
  double x = -404 + scan * 808;
  box(x - 36, -249, 36, 497);
  fill(red, .12);
  rule({x, -247}, {x, 247}, red, 6);
  for (int s : {-1, 1})
    dot({x, s * 250.}, 9, red);
  pen({x, 146}, red, .89);
  end();
  start();
  place({1395, 446 + 55 * (1 - enter) - 40 * leave});
  type("Claude Desktop", {0, -201}, 97, petrol, latin);
  rule({-397, -121}, {397, -121}, ink, 4);
  rule({-397, -111}, {397, -111}, ink, 1.5);
  type("反欺诈测试", {0, -34}, 76, ink, black);
  type("设备检查引争议", {0, 90}, 101, red, black);
  rule({-397, 170}, {397, 170}, ink, 3);
  type("公司称测试已停用", {0, 258}, 73, petrol, black);
  end();
  start();
  place({185 + 120 * scan, 857}, 0, .51);
  toyHorse((f - 607) * .17);
  end();
  type("量子位标题称“木马”", {718, 852}, 61, ink, black);
  cairo_pop_group_to_source(g);
  cairo_paint_with_alpha(g, open);
  end();
}
