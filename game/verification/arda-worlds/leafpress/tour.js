const byId = (id) => document.getElementById(id);
const scene = byId("scene");
const slider = document.querySelector("input");
const turn = (i) => {
  index = (i + 24) % 24;
  slider.value = index;
  scene.src = "turn/" + side + "/" + String(index).padStart(2, "0") + ".webp";
  byId("angle").textContent = index * 15 + "°";
  slider.setAttribute("aria-valuetext", byId("angle").textContent);
  [...byId("pins").children].forEach((pin, n) => pin.setAttribute("aria-pressed", index === n * 6));
};
let side = "after", index = 0, site = "entry", mode = "webgl";
function visit() {
  byId("stop").src = "views/" + side + "/" + mode + "/" + site + ".webp";
}
function options(id, active, onSelect) {
  const buttons = [...byId(id).querySelectorAll("button")];
  buttons.forEach((btn, i) => {
    btn.setAttribute("aria-pressed", active === i);
    btn.onclick = () => {
      for (const other of buttons) other.setAttribute("aria-pressed", other === btn);
      onSelect(i);
    };
  });
}
for (const i of [0, 6, 12, 18]) {
  const pin = document.createElement("button");
  const photo = new Image();
  photo.src = "turn/after/" + String(i).padStart(2, "0") + ".webp";
  photo.alt = "";
  const label = document.createElement("span");
  label.textContent = i * 15 + "°";
  pin.onclick = () => turn(i);
  pin.append(photo, label);
  byId("pins").append(pin);
}
options("edition", 1, (i) => {
  side = i ? "after" : "before";
  turn(index);
  visit();
});
options("places", 1, (i) => {
  site = ["bench", "entry", "north", "pots"][i];
  byId("stop").alt = byId("places").children[i].textContent;
  visit();
});
options("mode", 0, (i) => { mode = i ? "canvas" : "webgl"; visit(); });
slider.oninput = () => turn(slider.valueAsNumber);
byId("prev").onclick = () => turn(index - 1);
byId("next").onclick = () => turn(index + 1);
let drag;
scene.onpointerdown = (event) => {
  scene.setPointerCapture(event.pointerId);
  drag = {x:event.clientX, from:index};
};
scene.onpointermove = (event) => {
  if (!drag || !scene.hasPointerCapture(event.pointerId)) return;
  const delta = Math.round((drag.x - event.clientX) / (scene.clientWidth / 9));
  turn(drag.from + delta);
};
scene.onlostpointercapture = () => { drag = null; };
visit();
turn(index);
