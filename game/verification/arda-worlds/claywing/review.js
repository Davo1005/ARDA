"use strict";
const stops = [
  ["threshold", "Թռչուն", "Ժամագործի կողքի դուռը", "Թռչունը ձախ է նայում", "Դռնից դուրս շրջվիր աջ։ Դիմացի պատուհանին փնտրիր փիրուզագույն թռչունը։ Նրա կտուցի մոտի սլաքը տանում է դեպի կուժի ցուցանակը։"],
  ["north", "Դարպաս", "Բրուտի դարակի մոտ", "Երկու ելք", "Դարակի կողքին կանգնած՝ գտիր հյուսիսային «ԿԱՐԱՍ» դարպասը։ Նրա միջից երևում են տուֆե տները, նոճիներն ու քարե պատի ոսկեգույն սլաքները։"],
  ["arch", "Կամար", "Դարպասի շեմին", "Թաղամասը՝ կամարից", "Նայիր կարմիր ու կանաչ տանիքների միջև։ Տների տակ երևում է քարապատ հրապարակը, իսկ ավելի հեռվում՝ լեռնաշղթան։"],
  ["beyond", "Տեռաս", "Քարե բազրիքի մոտ", "Կարասի նշանը", "Դուրս արի կամարի տակից ու նայիր բազրիքին։ Երկու ոսկե սլաքներն էլ ձախ են ցույց տալիս։ Ընթացիր բազրիքին զուգահեռ։"],
  ["path", "Շրջադարձ", "Արհեստանոցի հետևում", "Երկու ոսկե փետուր", "Հետևիր շեղանկյուններով սալաշարին։ Կապույտ շրջանակի մոտ նորից թեքվիր ձախ։ Դիմացդ երկու կարաս կտեսնես։"],
  ["yard", "Կարաս", "Բրուտի բակը", "Ժամագործի թռչունը", "Բրուտը պատրաստի կարասի վրա պատկերել է մեխանիկական թռչունին։ Նրա թևին աստղաձև հոդն է, պարանոցին՝ երկու բաց գծով կարմիր ժապավենը։"],
  ["shield", "Ափ", "Կարասի ձախ կողմը", "Բրուտի ձեռքը", "Մի ձեռքով վարպետը պահում է թռչունին։ Մյուս ափով փակում է ԱԲ-ի աչքից եկող կարմիր ճառագայթը։"],
  ["key", "Բանալի", "Կարասի աջ կողմը", "Նույն աստղը", "Թռչունի պոչի կողքին ոսկե բանալին է։ Դրա գլխիկի մեջ նույն քառաթև աստղն է, ինչ թռչունի թևին։ Կողքի դարպասով վերադարձիր դարակի մոտ։"]
];
const byId = id => document.getElementById(id);
const choices = [1, 1, 0];
let current = 6;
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
  [0, "Կառամատույց"], [1, "Ժամացույց"], [5, "Ժամագործ"], [7, "Թռչնի նշանը"],
  [9, "Կուժ"], [14, "Դարակ"], [17, "Տեռաս"], [19, "Կարասներ"]
];
const markers = waypoints.map(([leg, title], i) => {
  const [x, z] = path[leg];
  const circle = svg("pins", "circle", {cx:x, cy:-z, r:1.50, fill:"#132f31", stroke:"#9fe3d8", "stroke-width":.15});
  svg("pins", "text", {x, y:-z+.64, "font-size":1.86, "text-anchor":"middle", fill:"#fff3d6"}).textContent = i+1;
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
  const active = index===trace.length-1 ? 5 : waypoints.filter(([k])=>ticks[k]<=index).length - 1;
  markers.forEach(({circle, button}, i) => {
    circle.setAttribute("stroke", i===active ? "#ffbd77" : "#9fe3d8");
    circle.setAttribute("stroke-width", i===active ? .40 : .15);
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

const sites = [["approach","Կառամատույց"],["clock","Ժամացույց"],["turn","Հրապարակ"],["shop","Արհեստանոց"],["bench","Աշխատասեղան"],["side","Կողքի դուռ"],["threshold","Թռչնի նշանը"],["tower","Աշտարակի հետևում"],["jug","Կուժի նշանը"],["shutters","Փեղկեր"],["timber","Փայտե մուտք"],["door","Տան դուռը"],["shelf","Բրուտի դարակ"],["return","Նրբանցք"],["north","Հյուսիսային դարպաս"],["arch","Կամարի տակ"],["beyond","Բազրիք"],["path","Ձախ շրջադարձ"],["curve","Մուտք դեպի բակ"],["yard","Կարասներ"],["home","Կողքի ելք"]];
const select = byId("spot");
sites.forEach(([key, label], i) => select.add(new Option((i + 1) + " · " + label, key)));
let fallback = false;
function station(i, backup = fallback) {
  fallback = backup;
  select.selectedIndex = (i + sites.length) % sites.length;
  const folder = fallback ? "views/fallback/" : "views/";
  const file = "/webgl/" + select.value + ".webp";
  byId("first").src = folder + "before" + file;
  byId("last").src = folder + "after" + file;
  byId("ridge").setAttribute("aria-pressed", !backup);
  byId("backup").setAttribute("aria-pressed", backup);
}
select.onchange = () => station(select.selectedIndex);
byId("prev").onclick = () => station(select.selectedIndex - 1);
byId("next").onclick = () => station(select.selectedIndex + 1);
byId("backup").onclick = () => station(select.selectedIndex, true);
byId("ridge").onclick = () => station(select.selectedIndex, false);
station(15);
