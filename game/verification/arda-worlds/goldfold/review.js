"use strict";
const stops = [
  ["soba", "Խոհանոց", "Թասերի հետևում", "Սեղանի մոտ թեքվիր ձախ", "Թասերի վերևում փնտրիր կարմիր հովանոցն ու ոսկե կնիքով ծրարը։ Սլաքը տանում է դեպի լապտերներով դուռը։"],
  ["letter", "Լապտեր", "Խոհանոցի ելք", "Դռնից դուրս՝ աջ", "Այստեղ հովանոցն արդեն բացվել է նամակի վրա։ Շրջվիր աջ ու անցիր պատի և բեռնահարթակի բազրիքի միջով։"],
  ["gate", "Դարպաս", "Հովանոցների բակ", "Երկու հովանոց", "Ձախ կողմում վարպետի կարմիր հովանոցն է։ Աջ պատին դրա նման մեկ ուրիշն է՝ կապույտ կարկատանով։"],
  ["courier", "Առաքիչ", "Անձրևի տակ", "Ոսկե կնիքը տեղում է", "Առաքիչը մի ձեռքով նամակը սեղմել է կրծքին, մյուսով թեքել է հովանոցը։ Մոտիկից երևում են կարկատանի բաց գույնի կարերը։"],
  ["south", "Պատանկար", "Բակի հարավային պատ", "Ինչպես անցավ նամակը", "ԱԲ-ի տեսակավորիչը փորձում է կարդալ ծրարը։ Առաքիչը կարկատած հովանոցով կտրում է ճառագայթի ճանապարհը։ Նամակը մնում է ստվերում։"],
  ["eye", "Աչք", "Տեսակավորիչ", "Կապույտ ճառագայթը", "Հետևիր մեքենայի աչքից եկող գծին։ Այն հասնում է միայն հովանոցի եզրին։ Մեքենայի վրա կարմիր խաչ է վառվում։"],
  ["wing", "Կնիք", "Պատի երկու ծայրերին", "Թևավոր կնիք", "Կնիքի մեջտեղի երկու թեք գծերը կրկնում են փոստատարի մեքենայի նշանը։ Այստեղ կնիքն արդեն թևեր ունի։"],
  ["return", "Վերադարձ", "Հակառակ դարպասից", "Դեպի բազրիք", "Հետդարձին աջ կողմում նախ երևում է հովանոցի մերկ կմախքը, հետո՝ կարմիր կտավը։ Դիմացի դարպասի հետևում բեռնահարթակն է։"]
];
const byId = id => document.getElementById(id);
const choices = [0, 0, 0];
let current = 4;
const keys = ["", "-low", "-close", "-near"];
const groups = Array.from(document.querySelectorAll(".box"), (group, i) =>
  Array.from(group.querySelectorAll("button"), (button, j) => {
    button.onclick = () => { choices[i] = j; display(); };
    return button;
  })
);
const options = stops.map(([name, label], i) => {
  const button = document.createElement("button");
  const image = new Image();
  image.alt = "";
  image.src = "views/after/webgl/" + name + ".webp";
  const caption = document.createElement("span");
  caption.textContent = (i + 1) + "  " + label;
  button.append(image, caption);
  button.onclick = () => { current = i; display(); };
  document.querySelector("nav").append(button);
  return button;
});
function display() {
  const [name, label, kicker, title, copy] = stops[current];
  const [low, close, canvas] = choices;
  const filename = (canvas ? "canvas/" : "webgl/") + name + keys[low + close * 2] + ".webp";
  for (const side of ["before", "after"]) {
    byId(side).src = "views/" + side + "/" + filename;
    byId(side).alt = label + (side === "before" ? "՝ առաջ" : "՝ հիմա");
  }
  byId("count").textContent = "0" + (current + 1) + " / 08";
  byId("kicker").textContent = kicker;
  byId("title").textContent = title;
  byId("copy").textContent = copy;
  options.forEach((btn, i) => btn.setAttribute("aria-pressed", current === i));
  groups.forEach((buttons, i) => buttons.forEach((btn, j) => btn.setAttribute("aria-pressed", choices[i] === j)));
}
const slider = byId("compare");
function split(value) {
  slider.value = value;
  slider.setAttribute("aria-valuetext", value + "% նոր տեսարան");
  byId("photos").style.setProperty("--split", 100 - value + "%");
  byId("edge").hidden = value === 0 || value === 100;
  byId("old").setAttribute("aria-pressed", value === 0);
  byId("new").setAttribute("aria-pressed", value === 100);
}
slider.oninput = () => split(slider.valueAsNumber);
byId("old").onclick = () => split(0);
byId("new").onclick = () => split(100);
display();
split(100);


const {walls, trace, path, stops: ticks} = guide;
const seek = byId("seek"), play = byId("play");
seek.max = trace.length - 1;
function svg(parent, tag, attrs) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const key in attrs) node.setAttribute(key, attrs[key]);
  byId(parent).append(node);
  return node;
}
for (const [x, y, width, height] of walls) svg("blocks", "rect", {x, y, width, height});
const points = path.map(([x, z]) => x + "," + -z);
byId("full").setAttribute("points", points.join(" "));
const waypoints = [
  [0, "Շուկայի մուտք"], [3, "Ձկան վաճառասեղան"], [7, "Կապույտ վարագույրներ"],
  [9, "Թասերի մոտ"], [11, "Լապտերների դուռ"], [13, "Բազրիքի վերջ"],
  [14, "Պատանկար"], [15, "Երկրորդ ելք"]
];
const markers = waypoints.map(([leg, title], i) => {
  const [x, z] = path[leg];
  const circle = svg("pins", "circle", {cx:x, cy:-z, r:.59, fill:"#0e1e30", stroke:"#a9dfd8", "stroke-width":.06});
  svg("pins", "text", {x, y:-z+.245, "font-size":.69, "text-anchor":"middle", fill:"#fff3d6"}).textContent = i+1;
  const button = document.createElement("button");
  button.textContent = (i+1) + " · " + title;
  button.onclick = () => { pause(); draw(ticks[leg]); };
  byId("steps").append(button);
  return {circle, button};
});
let handle = null;
function draw(index) {
  const {x, z, t} = trace[index];
  const reached = ticks.filter(n => n<=index).length;
  byId("passed").setAttribute("points", [...points.slice(0, reached), x + "," + -z].join(" "));
  byId("pos").setAttribute("cx", x);
  byId("pos").setAttribute("cy", -z);
  byId("pos").setAttribute("visibility", waypoints.some(([k])=>ticks[k]===index) ? "hidden" : "visible");
  const active = waypoints.filter(([k])=>ticks[k]<=index).length - 1;
  markers.forEach(({circle, button}, i) => {
    circle.setAttribute("stroke", i===active ? "#ffc45b" : "#a9dfd8");
    circle.setAttribute("stroke-width", i===active ? .18 : .06);
    button.setAttribute("aria-pressed", i===active);
  });
  seek.value = index;
  byId("elapsed").textContent = t.toFixed(1) + " / " + trace.at(-1).t.toFixed(1) + " վ";
}
function pause() {
  if (handle!==null) cancelAnimationFrame(handle);
  handle = null;
  play.textContent = "Դիտել";
}
seek.oninput = () => { pause(); draw(seek.valueAsNumber); };
play.onclick = () => {
  if (handle!==null) return pause();
  let i = seek.valueAsNumber;
  if (i===trace.length-1) i=0;
  const start = performance.now() - trace[i].t*1000;
  play.textContent = "Դադար";
  function frame(now) {
    while (i+1<trace.length && trace[i+1].t*1000<=now-start) i++;
    draw(i);
    if (i===trace.length-1) pause();
    else handle = requestAnimationFrame(frame);
  }
  handle = requestAnimationFrame(frame);
};
draw(0);
