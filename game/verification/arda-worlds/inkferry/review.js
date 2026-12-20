"use strict";
const stops = [
  ["exit", "Բացվածք", "Քարտեզի սեղանից դուրս", "Սյան ձախ կողմով", "Արկղի ու սյան արանքը շատ նեղ է։ Քայլիր սյան ձախ կողմով։ Դիմացի աղյուսե պատին արդեն երևում է տպագրական գլանը։"],
  ["quay-sign", "Շրջադարձ", "Ձկան շուկայի պատը", "Աջ՝ նավամատույցով", "Ոսկե սլաքի վերևում լաստանավն է՝ արևածաղկով ու եղևնիներով։ Հենց այստեղ թեքվիր աջ ու գնա ջրանցքի երկայնքով։"],
  ["turn", "Ափ", "Բաց ճանապարհը", "Մինչև կարմիր պատը", "Անցիր քարտեզների տաղավարի կողքով։ Փնտրիր կարմիր գլանն ու կեռ կղզու ուրվագիծը հաջորդ շենքի փայտե պատին։"],
  ["bank", "Դուռ", "Տպարանի մուտքը", "Կղզու դրոշմը", "Տպագրիչի նշանը կրկնվում է դռան մոտ։ Կից բաց դռնից ներս նայիր՝ տեսնելու համար, թե ով է փոխել ծովային քարտեզը։"],
  ["door", "Տպարան", "Սառած ջրանցք", "Ճանապարհ ջրադարպասի շուրջը", "ԱԲ-ն փակել է ջրադարպասը։ Տպագրիչը ոսկեգույն գծով նոր ուղի է տարել սառույցների միջով։ Հետևիր գծին՝ գլանից մինչև սածիլներով լաստանավը։"],
  ["master", "Վարպետ", "Ափի տպագրիչը", "Թանաքի առաջին շերտը", "Վարպետը թաթախել է գլանը նոր թանաքի մեջ։ Չորացող առաջին թերթի վրա երկու կղզի կա։ Հաջորդի վրա անցումը փակ է։"],
  ["cargo", "Բեռ", "Վերջին երկու թերթերը", "Նոր ուղին պատրաստ է", "Երրորդ թերթին երևում է շրջանցող ճանապարհը։ Չորրորդի կանաչ եղևնին նշանակում է, որ բեռը պատրաստ է։ Փնտրիր նույն նշանը լաստանավի վրա։"],
  ["high", "Ճամփա", "Տպագրական սալերի վերևում", "Դեպի մյուս ափ", "Սեղանին իրար կողքի են փորագրված սալն ու դրա տպված պատկերը։ Վերևում լաստանավն անցնում է տների ու անտառի միջև։"]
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


// Rotate the floor plan to face out of the pavilion. One metre is 100 SVG units.
const frame = byId("frames"), play = byId("play"), side = byId("side"), rate = byId("rate");
let trace, course, request, reverse = false;
function seek(i) {
  frame.value = i;
  const [x, z, yaw] = trace[i];
  const time = ((i + 1) / Number(rate.value)).toFixed(2).replace(".", ",") + " վ";
  byId("elapsed").textContent = time;
  frame.setAttribute("aria-valuetext", time);
  byId("runner").setAttribute("transform",
    "translate(" + (1105 + z * 100) + " " + (1115 + x * 100) + ") rotate(" + yaw * 180 / Math.PI + ")");
  byId("trail").setAttribute("points", course.slice(0, i + 1).join(" "));
}

function pause() {
  cancelAnimationFrame(request);
  request = null;
  play.textContent = "Դիտել";
}

function selectTrack(backward) {
  pause();
  reverse = backward;
  const color = side.value === "cyan" ? "#61ede6" : "#ffd163";
  byId("runner").style.color = color;
  byId("runner").setAttribute("fill", color);
  byId("runner").setAttribute("stroke", color);
  byId("trail").setAttribute("stroke", color);
  byId("forward").setAttribute("aria-pressed", !reverse);
  byId("back").setAttribute("aria-pressed", reverse);
  trace = tracks[side.value][rate.value][reverse ? 1 : 0];
  course = trace.map(([x, z]) => (1105 + z * 100) + "," + (1115 + x * 100));
  byId("route").setAttribute("points", course.join(" "));
  frame.max = trace.length - 1;
  seek(0);
}

frame.oninput = () => { pause(); seek(frame.valueAsNumber); };
byId("forward").onclick = () => selectTrack(false);
byId("back").onclick = () => selectTrack(true);
side.onchange = rate.onchange = () => selectTrack(reverse);
document.addEventListener("visibilitychange", () => { if (document.hidden) pause(); });
play.onclick = () => {
  if (request != null) return pause();
  if (frame.valueAsNumber === trace.length - 1) seek(0);
  const start = performance.now() - 1000 * frame.valueAsNumber / Number(rate.value);
  play.textContent = "Դադար";
  const advance = t => {
    const i = Math.max(0, Math.floor((t - start) * Number(rate.value) / 1000));
    seek(Math.min(i, trace.length - 1));
    if (i >= trace.length - 1) return pause();
    request = requestAnimationFrame(advance);
  };
  request = requestAnimationFrame(advance);
};
selectTrack(false);
