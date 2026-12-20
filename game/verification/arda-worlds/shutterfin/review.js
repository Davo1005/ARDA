"use strict";
const stops = [
  ["curtain", "Մուտք", "Ինդիգո վարագույրներ", "Լապտերների արանքով", "Սպիտակ թասերով վարագույրների տակ երկու կարմիր լապտեր կա։ Դրանց արանքով արդեն երևում է վաճառասեղանի կապույտ վահանակը։"],
  ["bench", "Նստարան", "Սրահի խորքում", "Ինչ է պատմում վահանակը", "Աջ կողմում ԱԲ-ի կապույտ աչքն է։ Ձուկը նամակը տանում է հակառակ ուղղությամբ՝ դեպի կարկատած հովանոցները։"],
  ["soba", "Ձուկ", "Վաճառասեղանի մոտ", "Նամակն անցավ ճառագայթի տակով", "Երկու թասերի միջև փնտրիր սպիտակ ծրարը։ Նրա ոսկե կնիքի նշանը նորից կտեսնես ձախ ելքի մոտ։"],
  ["seal", "Կնիք", "Քիչ դեպի ձախ", "Ձեռքով կարած հովանոցը", "Հովանոցի աջ փեղկին մի թիզ կապույտ կտոր են կարել։ Հետևիր կողքի սլաքին՝ դեպի բակի ճանապարհը։"],
  ["watch", "Աչք", "Արևմտյան ծայր", "Կիսատ մնացած ազդանշանը", "Ոսպնյակից ձգվող կապույտ գծերը հատվում են կարմիր նշանի մոտ։ Կարող ես ամբողջ վահանակը կարդալ աջից ձախ։"],
  ["trays", "Փայտիկներ", "Արևելյան ծայր", "Երկու ոսկեգույն սլաք", "Բաժակի կողքի սլաքները ձախ են տանում։ Նայիր դեպի սպիտակ լապտերը ու գտիր դրսի նրբանցքը։"],
  ["glance", "Եզր", "Կողային դիտակետ", "Վերջին սյունը", "Պաշտպանիչ վահանակն ավարտվում է վաճառասեղանի եզրից 31 սմ առաջ։ Այդ բացվածքից կարելի է կողքից նայել։"],
  ["rim", "Ելք", "Շեմից հետ նայելիս", "Դեպի հովանոցների բակ", "Դռան մոտից երևում են և՛ կարմիր հովանոցները, և՛ վաճառասեղանի վերջին սյունը։ Դուրս եկ ու շրջանցիր խոհանոցը նրբանցքով։"]
];
const byId = id => document.getElementById(id);
const choices = [0, 0, 0];
let current = 2;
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


const controls = ["end", "pose", "engine"].map(byId);
function showTest() {
  const name = "counter-" + controls.map(el => el.value).join("-") + ".webp";
  for (const side of ["before", "after"]) {
    const image = byId("test-" + side);
    image.src = "edges/photos/" + side + "/" + name;
    image.alt = (side === "before" ? "Առաջ" : "Հիմա") + " · " +
      controls.map(el => el.selectedOptions[0].textContent).join(" · ");
  }
}
for (const control of controls) control.onchange = showTest;
showTest();
