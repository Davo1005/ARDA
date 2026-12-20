"use strict";
const data = {
  "salt-idle-miss-1x-webgl.webp": [
    0,
    0,
    11
  ],
  "salt-idle-miss-1x-canvas.webp": [
    0,
    0,
    11
  ],
  "salt-idle-miss-3x-webgl.webp": [
    0,
    0,
    11
  ],
  "salt-idle-miss-3x-canvas.webp": [
    0,
    0,
    11
  ],
  "salt-idle-hit-1x-webgl.webp": [
    118,
    312,
    12
  ],
  "salt-idle-hit-1x-canvas.webp": [
    118,
    312,
    12
  ],
  "salt-idle-hit-3x-webgl.webp": [
    0,
    312,
    12
  ],
  "salt-idle-hit-3x-canvas.webp": [
    0,
    312,
    12
  ],
  "salt-idle-open-1x-webgl.webp": [
    118,
    312,
    15
  ],
  "salt-idle-open-1x-canvas.webp": [
    118,
    312,
    15
  ],
  "salt-idle-open-3x-webgl.webp": [
    0,
    312,
    15
  ],
  "salt-idle-open-3x-canvas.webp": [
    0,
    312,
    15
  ],
  "salt-walk-miss-1x-webgl.webp": [
    0,
    0,
    11
  ],
  "salt-walk-miss-1x-canvas.webp": [
    0,
    0,
    11
  ],
  "salt-walk-miss-3x-webgl.webp": [
    0,
    0,
    11
  ],
  "salt-walk-miss-3x-canvas.webp": [
    0,
    0,
    11
  ],
  "salt-walk-hit-1x-webgl.webp": [
    118,
    312,
    12
  ],
  "salt-walk-hit-1x-canvas.webp": [
    118,
    312,
    12
  ],
  "salt-walk-hit-3x-webgl.webp": [
    0,
    312,
    12
  ],
  "salt-walk-hit-3x-canvas.webp": [
    0,
    312,
    12
  ],
  "salt-walk-open-1x-webgl.webp": [
    118,
    312,
    15
  ],
  "salt-walk-open-1x-canvas.webp": [
    118,
    312,
    15
  ],
  "salt-walk-open-3x-webgl.webp": [
    0,
    312,
    15
  ],
  "salt-walk-open-3x-canvas.webp": [
    0,
    312,
    15
  ],
  "north-idle-miss-1x-webgl.webp": [
    0,
    0,
    0
  ],
  "north-idle-miss-1x-canvas.webp": [
    0,
    0,
    0
  ],
  "north-idle-miss-3x-webgl.webp": [
    0,
    0,
    0
  ],
  "north-idle-miss-3x-canvas.webp": [
    0,
    0,
    0
  ],
  "north-idle-hit-1x-webgl.webp": [
    118,
    312,
    0
  ],
  "north-idle-hit-1x-canvas.webp": [
    118,
    312,
    0
  ],
  "north-idle-hit-3x-webgl.webp": [
    0,
    312,
    0
  ],
  "north-idle-hit-3x-canvas.webp": [
    0,
    312,
    0
  ],
  "north-idle-open-1x-webgl.webp": [
    118,
    312,
    5
  ],
  "north-idle-open-1x-canvas.webp": [
    118,
    312,
    5
  ],
  "north-idle-open-3x-webgl.webp": [
    0,
    312,
    5
  ],
  "north-idle-open-3x-canvas.webp": [
    0,
    312,
    5
  ],
  "shelf-idle-miss-1x-webgl.webp": [
    0,
    0,
    0
  ],
  "shelf-idle-miss-1x-canvas.webp": [
    0,
    0,
    0
  ],
  "shelf-idle-miss-3x-webgl.webp": [
    0,
    0,
    0
  ],
  "shelf-idle-miss-3x-canvas.webp": [
    0,
    0,
    0
  ],
  "shelf-idle-hit-1x-webgl.webp": [
    118,
    312,
    0
  ],
  "shelf-idle-hit-1x-canvas.webp": [
    118,
    312,
    0
  ],
  "shelf-idle-hit-3x-webgl.webp": [
    0,
    311,
    0
  ],
  "shelf-idle-hit-3x-canvas.webp": [
    0,
    312,
    0
  ],
  "shelf-idle-open-1x-webgl.webp": [
    118,
    312,
    5
  ],
  "shelf-idle-open-1x-canvas.webp": [
    118,
    312,
    5
  ],
  "shelf-idle-open-3x-webgl.webp": [
    0,
    312,
    5
  ],
  "shelf-idle-open-3x-canvas.webp": [
    0,
    312,
    5
  ],
  "north-walk-miss-1x-webgl.webp": [
    0,
    0,
    0
  ],
  "north-walk-miss-1x-canvas.webp": [
    0,
    0,
    0
  ],
  "north-walk-miss-3x-webgl.webp": [
    0,
    0,
    0
  ],
  "north-walk-miss-3x-canvas.webp": [
    0,
    0,
    0
  ],
  "north-walk-hit-1x-webgl.webp": [
    118,
    312,
    0
  ],
  "north-walk-hit-1x-canvas.webp": [
    118,
    312,
    0
  ],
  "north-walk-hit-3x-webgl.webp": [
    0,
    312,
    0
  ],
  "north-walk-hit-3x-canvas.webp": [
    0,
    312,
    0
  ],
  "north-walk-open-1x-webgl.webp": [
    118,
    312,
    5
  ],
  "north-walk-open-1x-canvas.webp": [
    118,
    312,
    5
  ],
  "north-walk-open-3x-webgl.webp": [
    0,
    312,
    5
  ],
  "north-walk-open-3x-canvas.webp": [
    0,
    312,
    5
  ],
  "shelf-walk-miss-1x-webgl.webp": [
    0,
    0,
    0
  ],
  "shelf-walk-miss-1x-canvas.webp": [
    0,
    0,
    0
  ],
  "shelf-walk-miss-3x-webgl.webp": [
    0,
    0,
    0
  ],
  "shelf-walk-miss-3x-canvas.webp": [
    0,
    0,
    0
  ],
  "shelf-walk-hit-1x-webgl.webp": [
    118,
    312,
    0
  ],
  "shelf-walk-hit-1x-canvas.webp": [
    118,
    312,
    0
  ],
  "shelf-walk-hit-3x-webgl.webp": [
    0,
    311,
    0
  ],
  "shelf-walk-hit-3x-canvas.webp": [
    0,
    312,
    0
  ],
  "shelf-walk-open-1x-webgl.webp": [
    118,
    312,
    5
  ],
  "shelf-walk-open-1x-canvas.webp": [
    118,
    312,
    5
  ],
  "shelf-walk-open-3x-webgl.webp": [
    0,
    312,
    5
  ],
  "shelf-walk-open-3x-canvas.webp": [
    0,
    312,
    5
  ],
  "east-1x-webgl.webp": [
    118,
    312,
    12
  ],
  "east-1x-canvas.webp": [
    118,
    312,
    12
  ],
  "west-1x-webgl.webp": [
    118,
    312,
    12
  ],
  "west-1x-canvas.webp": [
    118,
    312,
    12
  ],
  "east-3x-webgl.webp": [
    0,
    312,
    12
  ],
  "east-3x-canvas.webp": [
    0,
    312,
    12
  ],
  "west-3x-webgl.webp": [
    0,
    312,
    12
  ],
  "west-3x-canvas.webp": [
    0,
    312,
    12
  ]
};
const byId = id => document.getElementById(id);
const selected = [0, 1, 1, 1, 0, 0, 1];
const groups = [...document.querySelectorAll(".group")].map((group, i) =>
  [...group.querySelectorAll("button")].map((button, j) => {
    button.onclick = () => {
      selected[i] = j;
      display();
    };
    return button;
  })
);
function display() {
  groups.forEach((buttons, i) => buttons.forEach((button, j) =>
    button.setAttribute("aria-pressed", j === selected[i])));
  const [site, kind, optic, motion, mode, offset, time] = selected;
  const movable = site === 0 && kind === 1 && motion === 1;
  document.querySelector(".cross").hidden = !movable;
  const shifted = movable && offset !== 0;
  const filename = shifted ? [["", "west", "east"][offset], optic ? "3x" : "1x", mode ? "canvas" : "webgl"].join("-") + ".webp" : [["salt", "north", "shelf"][site], motion ? "walk" : "idle",
    ["miss", "hit", "open"][kind], optic ? "3x" : "1x", mode ? "canvas" : "webgl"].join("-") + ".webp";
  const [before, after, tick] = data[filename];
  const result = byId("result");
  result.textContent = (kind ? "Հարված" : "Վրիպում") + "  ·  Քայլ " + tick;
  result.toggleAttribute("data-miss", !kind);
  byId("play").href = "http://127.0.0.1:5081/?world=" + (site ? "yerevan" : "salt-archive");
  for (const [id, label, pixels] of [["before","old",before], ["after","new",after]]) {
    const img = byId(id);
    const src = (shifted ? "edges/crossing/photos/" : "edges/photos/") + id + "/" + filename;
    if (img.getAttribute("src") !== src) {
      img.onload = () => {
        const ctx = img.parentElement.querySelector("canvas").getContext("2d");
        ctx.drawImage(img, 200, 156, 240, 48, 0, 0, 240, 48);
      };
      img.src = src;
    }
    byId(label).textContent = pixels ? "Նշանը փոխել է " + pixels + " պիքսել" : "Նշան չկա";
  }
  const where = [
    "Պահարանի անկյունում մի խաղացողը մյուսի առջև է։",
    "Հյուսիսային դարպասի մոտ հակառակորդը պատի եզրին է։",
    "Բրուտների դարակի մոտ հակառակորդին ծածկում է սյունակը։"
  ][site];
  const reason = !kind ? "Կրակոցը վրիպել է։ Երկու կադրերն էլ նույնն են։" :
    (optic ? "Նախկինում դիպուկահարային նշանոցով հարվածի նշանը չէր երևում։" :
      "Նոր գծիկների մուգ եզրագիծը երևում է նաև լուսավոր պատի վրա։");
  byId("story").textContent = where + " " + reason +
    " Երկու նկարն էլ կրակոցից 105 մվ հետո են։ Ներքևում կադրի կենտրոնն է։";
  const ms = groups[6][time].textContent;
  byId("sample").src = "signal/" + ms + ".png";
  byId("sample").alt = "Հարվածի նշանը " + ms + " մվ անց";
}
display();
