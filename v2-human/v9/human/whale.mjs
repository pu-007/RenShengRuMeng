// Original V7 woodcut with a separate pivot for the flukes.
import {
  g,
  local,
  path,
  line,
  oval,
} from "../../v3/human/coffee/out/fall/ink.mjs";
import { Path2D } from "../../v3/human/coffee/out/fall/node_modules/@napi-rs/canvas/index.js";
import { ink, cream } from "../../v3/human/press/plates.mjs";
export function whaleBody(tail) {
  const { sin } = Math;
  local(208, -25, tail, () =>
    path(
      "M-64 -4Q-3 -41 17 -107Q88 -182 134 -131Q88 -69 36 -73Q120 -62 136 21Q36 25 5 -38L-35 54Z",
      "#6372a5",
      ink,
      6,
    ),
  );
  path(
    "M-272 4C-268 -170 -84 -171 36 -87Q138 -11 227 -58Q191 116 -18 139Q-252 154 -272 4Z",
    "#6372a5",
    "#292744",
    8,
  );
  path(
    "M-268 10Q-221 45 -64 40Q43 44 160 9Q82 171 -145 126Q-246 109 -268 10Z",
    "#f4edce",
    "#292744",
    5,
  );
  g.save();
  g.clip(
    new Path2D(
      "M-268 10Q-221 45 -64 40Q43 44 160 9Q82 171 -145 126Q-246 109 -268 10Z",
    ),
  );
  for (let j = 0; j < 9; j++)
    line("M" + (-217 + j * 36) + " 43q11 42 57 73", "#937e6a", 3);
  g.restore();
  path("M-33 1Q39 59 143 41Q50 -25 24 -40", "#383d75", "#292744", 5);
  oval(-173, -38, 17, 19, ink);
  oval(-178, -44, 6, 6, cream);
  for (let k = 0; k < 4; k++)
    oval(-175 + 44 * k, -97 - 16 * sin(k), 17, 7, "#a6d3dd");
}
