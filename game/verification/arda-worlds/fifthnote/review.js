"use strict";
const stops = [
  ["gate", "Դարպաս", "Երրորդ կանգառ", "Թեքվիր աջ", "ԱԲ-ի չորս հավասար ազդակներից հետո երաժիշտն ավելացրել է իր նոտան։ Նրա նկարած ոսկեգույն սլաքով գնա դեպի արհեստանոց։"],
  ["bench", "Արհեստանոց", "Գործիքագործի սեղան", "Չորս լարից մինչև ռադիո", "Գործիքագործը պղնձե լարը փաթաթել է կոճի շուրջը։ Տախտակի գծագիրը ցույց է տալիս՝ ինչպես է նվագը հասնում փոքրիկ ռադիոյին։"],
  ["exit", "Երկրորդ ելք", "Արհեստանոցից դուրս", "Փնտրիր առագաստը", "Դռնից երևում է դիմացի պատին նկարված առագաստանավը։ Երաժիշտների հինգերորդ նոտան այս անգամ ձախ է ցույց տալիս։"],
  ["street", "Փողոց", "Անցում դեպի բակ", "Նավակի հինգ պատուհանները", "Անցիր փողոցը և նավակի մոտ թեքվիր ձախ։ Պատի երկայնքով ճանապարհը տանում է դեպի բակի արևմտյան մուտքը։"],
  ["return", "Վերադարձ", "Բակից դեպի փողոց", "Գործիքի նշանը", "Բակից վերադառնալիս փնտրիր պատին նկարված լարային գործիքը։ Դրա ձախ կողմում գործիքագործի դուռն է։"],
  ["maker", "Մուտք", "Արհեստանոցի պատը", "Երկու նշան, մեկ ճանապարհ", "Նոր նկարի կողքին մնացել է արհեստանոցի փոքր ցուցանակը։ Մտիր դռնով ու սեղանի մոտ գտիր նույն չորս լարերը։"]
];
const byId = id => document.getElementById(id);
const choices = [0, 0, 0];
let current = 0;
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
  byId("count").textContent = "0" + (current + 1) + " / 06";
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
  byId("photos").style.setProperty("--split", value + "%");
  byId("edge").hidden = value === 0 || value === 100;
  byId("old").setAttribute("aria-pressed", value === 0);
  byId("new").setAttribute("aria-pressed", value === 100);
}
slider.oninput = () => split(slider.valueAsNumber);
byId("old").onclick = () => split(0);
byId("new").onclick = () => split(100);
display();
split(100);
