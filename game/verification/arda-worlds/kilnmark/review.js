"use strict";
const stops = [
  ["corner", "Անկյուն", "Թղթե պատերի մոտ", "Ձախ՝ դեպի փուռը", "Մոտեցիր չորանոցի դարակին։ Ոսկեգույն սլաքը ցույց է տալիս, թե որտեղից շրջանցես այն՝ բրուտի արհեստանոց հասնելու համար։"],
  ["close", "Սլաք", "Չորանոցի դարակ", "Հիշիր թասի նախշը", "Կապույտ շեղանկյունների միջև երկու կանաչ տերև կա։ Թասի ճեղքը բրուտը ոսկով է լցրել։"],
  ["shelf", "Դարակ", "Արհեստանոցի ներսում", "Կուժի կողքին", "Անցիր սպիտակ սափորի ու կանաչ ծաղկամանի մոտով։ Թասի վերևում բրուտը կախել է ջնարակի երեք նմուշ։"],
  ["tiles", "Նմուշներ", "Թասի վերևում", "Երեք սալիկ", "Ձախ սալիկին շեղանկյուն է, աջին՝ տերևներ։ Մեջտեղի ոսկե գիծը կրկնում է կոտրված թասի ճեղքը։"],
  ["story", "Պատկեր", "Հարավային պատ", "Վարպետի ձեռքը", "ԱԲ-ն կոտրված թասը կարմիր խաչով է նշել։ Բրուտը կտորները միացնում է ոսկով ու վրձնով ավարտում տերևների նախշը։"],
  ["frontal", "Ոսկե կար", "Փռի կողքին", "Երկրորդ կյանք", "Նայիր վրձնի ծայրին։ Ոսկեգույն կարն անցնում է հենց երկու տերևների միջով։ Նույն նախշը կար դրսի ցուցանակին։"],
  ["yard", "Բակ", "Կապույտ վարագույրներ", "Հայացք բակից", "Դռնից էլ երևում է բրուտի ձեռքը։ Դրա մի կողմում դարակն է, մյուսում՝ աղյուսե փուռը։"]
];
const byId = id => document.getElementById(id);
const choices = [0, 1, 0];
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
  byId("count").textContent = "0" + (current + 1) + " / 07";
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
