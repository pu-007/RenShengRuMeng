// Adapted from our opening print, v3-fall 9d5892d. Extra walking cycles on the arch.
import {
  W,
  H,
  seed,
  ease,
  local,
  box,
  path,
  line,
  oval,
  shade,
} from "./out/fall/ink.mjs";
const ink = "#281c14",
  red = "#a73718",
  cream = "#fff0d5",
  umber = "#764027";
export function bridge(t) {
  const rand = seed(908);
  const u = ease(t, 0, 10),
    water = 795;
  for (let j = 0; j < 3; j++) {
    for (let i = 0; i < 13; i++) {
      const x = i * 199 - 220 + rand() * 87 - u * (32 + j * 22),
        y = 473 + j * 102 + rand() * 46;
      local(
        x,
        y,
        0,
        () => {
          box(-79, 0, 158, 147, j === 2 ? umber : "#b99e77");
          path(
            "M-135 2Q-42 -13 -21 -84L25 -84Q69 -23 138 3 Q65 -6 -135 2Z",
            j ? ink : umber,
          );
          for (let k = 0; k < 7; k++) box(-70 + k * 22, 21, 14, 65, cream);
          for (let k = 0; k < 12; k++)
            line(
              "M" + (k * 4 - 24) + " -76 l" + (k * 12 - 67) + " 64",
              cream,
              1,
            );
        },
        0.72 + rand() * 0.5,
      );
    }
  }
  box(0, water, W, 330, shade(0, water, 0, H, "#e5c893", "#f3ddb5"));
  for (let i = 0; i < 370; i++) {
    const y = water + rand() * 291;
    box(
      rand() * 2000 - 64 + 19 * Math.cos(y + t * 0.2),
      y,
      rand() * 142 + 3,
      rand() * 3,
      umber,
    );
  }
  local(
    960,
    829,
    0,
    () => {
      path(
        "M-1020 -41 Q0 -634 1020 -41 L1020 21 792 31 Q0 -440 -792 31 L-1020 21Z",
        "#cc9559",
        ink,
        9,
      );
      for (let j = 0; j < 8; j++)
        line(
          "M-970 " +
            (-59 + j * 8) +
            " Q0 " +
            (-609 + j * 12) +
            " 970 " +
            (-59 + j * 8),
          ink,
          3,
        );
      for (let i = -20; i <= 20; i++) {
        const x = i * 44,
          y = -333 + 0.00028 * x * x;
        line(
          "M" + x + " " + y + " l72 102 M" + x + " " + y + "l-74 101",
          ink,
          4,
        );
        line("M" + x + " " + y + " v-73", ink, 5);
      }
      line("M-883 -187 Q0 -619 883 -187", ink, 6);
      for (let i = 0; i < 33; i++) {
        const x = i * 47 - 742 + u * (i % 2 ? 135 : -98),
          y = -342 + 0.00028 * x * x;
        local(
          x,
          y,
          0,
          () => {
            oval(0, -95, 11, 12, ink);
            path("M-9 -83 L9 -83 19 -17 -23 -17Z", i % 5 ? ink : red);
            const step = 10 * Math.sin(t * 6 + i);
            line(
              "M-6 -21 l" + (-4 - step) + " 20 M5 -21 l" + (7 + step) + " 20",
              ink,
              6,
            );
          },
          0.69 + rand() * 0.24,
        );
      }
    },
    0.91 + 0.14 * u,
  );
  local(610 + 510 * u, 898, 0, () => {
    path("M-221 -22 Q-71 4 195 -19 L144 24 -147 27Z", ink);
    path("M-99 -15 Q-94 -145 64 -93 Q120 -71 111 -14Z", "#b4683f", ink, 7);
    for (let j = 0; j < 10; j++)
      line("M" + (-92 + j * 18) + " -16q11 -74 41 -76", ink, 3);
    line("M-137 -12 l-136 -182 M-166 -64 L-292 44", ink, 5);
  });
}
