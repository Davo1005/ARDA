"use strict";
const stops = [
  ["entry", "Մուտք", "Հովանոցի տակ", "Երեք աստղ քարի վրա", "Ութաթև աստղերը կապում են կառամատույցի երկու ծայրերը։ Դիմացի պատին երևում է ժամագործի ցուցանակը։"],
  ["start", "Մեկնարկ", "Դեպի հրապարակ", "Կես քայլ ձախ", "Աջ կողմի պահարանի կողքով ուղիղ անցնելիս ընդամենը 25 մմ տեղ է մնում։ Քայլիր դեպի կանաչ շերտի մեջտեղը։"],
  ["bend", "Անկյուն", "Առաջին շրջադարձ", "Պահարանը թող աջ կողմում", "Պղնձագույն եզրերը ցույց են տալիս բաց ճանապարհը։ Վերջին աստղից հետո կարող ես հետ գալ դեպի հարթակի կենտրոնը։"],
  ["relay", "Ռելե", "Կարմիր կողապատը", "Երկու նշան՝ իրար վերև", "Ավտոմատի լծակների կողքին մեծահասակն ու երեխան պատսպարվել են նույն կամարի տակ։ Վերևի աստղը կապում է նրանց նշանը հատակի ուղու հետ։"],
  ["sign", "Աստղ", "Երկու սլաք", "Ուղին բաց է երկու կողմից", "Այստեղ մոտիկից երևում են ոսկեգույն ու սպիտակ ճառագայթները։ Կքանստիր՝ ներքևի պատկերին նայելու համար։"],
  ["leave", "Ելք", "Հրապարակի կողմից", "Հետդարձի ճանապարհը", "Կառամատույց մտնելիս պահարանն արդեն ձախ կողմում է։ Ոսկեգույն եզրերն անցնում են առաջին ամուր հենարանի կողքով։"],
  ["back", "Վերադարձ", "Դեպի ժամացույց", "Այս անգամ՝ աջ", "Շարժվիր նշագծի վրայով դեպի կախովի ժամացույցը։ Ռելեի կապույտ լույսը մնում է ձախ կողմում։"],
  ["home", "Վերջ", "Նեղ անցման վերջում", "Մինչև վերջին աստղը", "Կանաչ շերտը քեզ տանում է երկու պահարանների միջով։ Հետդարձին նույն գծի վրա նույնքան ազատ տեղ կա։"]
];
const byId = id => document.getElementById(id);
const choices = [0, 0, 0];
let current = 1;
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


// One SVG unit is 10 mm. The western cabinet edge sits at x = -1525 mm.
const lane = byId("lane");
const presets = [...document.querySelectorAll("[data-x]")];
function place(x) {
  lane.value = x;
  const clearance = -1525 - x - 450;
  const position = 130 + (x + 2440) / 10;
  byId("person").setAttribute("transform", "translate(" + position + " 104)");
  byId("person").firstElementChild.setAttribute("fill", clearance < 0 ? "#ff5b45" : "#8be0bb");
  byId("gap").setAttribute("d", "M" + (position + 45) + " 104H221.5");
  const message = clearance < 0 ? "Բախում · " + -clearance + " մմ ներս" :
    clearance === 0 ? "0 մմ · անցնում ես եզրով" : clearance + " մմ ազատ տեղ";
  byId("distance").textContent = message;
  lane.setAttribute("aria-valuetext", message);
  for (const button of presets) button.setAttribute("aria-pressed", Number(button.dataset.x) === x);
}
for (const button of presets) button.onclick = () => place(Number(button.dataset.x));
lane.oninput = () => place(lane.valueAsNumber);
place(lane.valueAsNumber);
