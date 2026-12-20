"use strict";
const byId = id => document.getElementById(id);
const slider = byId("time");
const play = byId("play");
const stops = [
  [19, "Մեկնարկ", "Հպումից հետո", "Ազատ շարժում", "Նախկինում բոտն առաջին քայլերին շեղվում էր դեպի հարթակի եզրը։ Այժմ այն պահում է իր ուղիղ գիծը։"],
  [49, "Եզրի մոտ", "Եզրի երկայնքով", "Եզրի երկայնքով", "Նույն պահին երկրորդ բոտն ավելի մոտ է անցուղու ծայրին։"],
  [79, "Շրջադարձ", "Դեռ ուղիղ է գնում", "Շրջվում է", "Նոր տարբերակում բոտն արդեն դեմքով դեպի ելքն է։ Նախորդ տարբերակում շրջադարձը սկսվում էր 217 մվ հետո։"],
  [96, "Ելք", "Դեպի ելք", "Հասել է", "Նոր տարբերակում բոտը հասել է ելքին։ Նախորդ տարբերակում նույն կետին հասնելու համար պահանջվում էր ևս 217 մվ։"]
];
const seconds = step => (step / 60).toFixed(2).replace(".", ",") + " վ";
let selected, frame, resume = false;
const buttons = stops.map(([step, label]) => {
  const button = document.createElement("button");
  button.append(label, " ");
  const time = document.createElement("span");
  time.textContent = seconds(step);
  button.append(time);
  button.onclick = () => { pause(); resume = true; show(step); };
  document.querySelector("nav").append(button);
  return button;
});
function show(step) {
  slider.value = step;
  slider.setAttribute("aria-valuetext", seconds(step));
  byId("clock").textContent = seconds(step);
  const nearest = stops.reduce((a, b) => Math.abs(a[0] - step) <= Math.abs(b[0] - step) ? a : b);
  for (const [i, side] of ["before", "after"].entries()) {
    const series = track[side];
    const distance = series[Math.min(step, series.length - 1)];
    byId(side + "M").textContent = distance.toFixed(2).replace(".", ",") + " մ";
    byId(side + "Line").style.width = 100 * (1 - distance / series[0]) + "%";
    if (selected !== nearest) {
      byId(side).src = "views/" + side + "/" + (nearest[0] - 1) + ".webp";
      byId(side + "State").textContent = nearest[i + 2];
    }
  }
  if (selected === nearest) return;
  selected = nearest;
  buttons.forEach((b, i) => b.setAttribute("aria-pressed", stops[i] === nearest));
  byId("note").textContent = nearest[4];
}
function pause() {
  cancelAnimationFrame(frame);
  frame = null;
  play.textContent = "Դիտել ¼×";
}
slider.oninput = () => { pause(); resume = true; show(slider.valueAsNumber); };
play.onclick = () => {
  if (frame) { resume = true; return pause(); }
  const start = resume && slider.valueAsNumber < +slider.max ? slider.valueAsNumber : 0;
  resume = false;
  const since = performance.now();
  play.textContent = "Դադար";
  function advance(now) {
    const step = Math.min(+slider.max, start + Math.max(0, Math.floor((now - since) * 0.015)));
    show(step);
    if (step === +slider.max) return pause();
    frame = requestAnimationFrame(advance);
  }
  frame = requestAnimationFrame(advance);
};
show(slider.valueAsNumber);
