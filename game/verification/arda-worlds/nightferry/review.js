"use strict";
const stops = [
  ["harbour", "Սկիզբ", "Աղի պահոց · հարավային անցում", "Երկու լապտեր", "Դարակների ծայրին վառվող լապտերը կրկնվում է առագաստանավի քթին։ Մարդիկ աղի լճով գաղտնի տեղափոխում են մատյանի կորած էջը։ Սահեցրու գիծը՝ տեսնելու համար, թե որ դարակներին են ամրացրել նկարը։"],
  ["voyage", "Լիճ", "Հարավային նկար", "Ճանապարհը ջրի տակ", "Մուգ ջրի վրա փնտրիր լուսնի անդրադարձը։ Ներքևում կարմիր հանգույցները կապում են նույն ոսկե թելի երկու ծայրերը։"],
  ["sail", "Ծալքեր", "Մատյանի էջը", "Երկու ծալքից մի առագաստ", "Անձնակազմը թղթից ծալել է նավի երկու առագաստները։ Հիշիր կարմիր ու սպիտակ ծալքերը։ Դրանք նորից կտեսնես մյուս ափին։"],
  ["watch", "Հսկիչ", "Լեռնանցք", "Ո՞ւր է նայում մեքենան", "Աչքի կապույտ ճառագայթը կորչում է ձյունածածկ ժայռերի հետևում։ Նավի լապտերը մնում է լեռան ստվերում։"],
  ["lantern", "Պահապան", "Դարակի արևելյան անկյունը", "Հետևիր լապտերին", "Այս կետից միանգամից երեք լապտեր է երևում։ Մեկը նավի վրա է, մյուսը՝ նեղ սյունակին, երրորդը՝ պահապանի ձեռքում։ Անցիր դարակի հակառակ կողմը։"],
  ["shore", "Մյուս ափը", "Հյուսիսային նկար", "Էջը հասավ ափ", "Լուսինն ու մեքենայի աչքը տեղերով փոխվել են։ Թղթե աղվեսը ստացած էջը տեղավորում է բաց մատյանում։ Կքանստիր, որ տեսնես գրքի կարմիր կռնակը։"],
  ["fox", "Աղվես", "Մատյանի պահապանը", "Նույն կարմիր ծալքը", "Առագաստի կարմիր եռանկյունը հիմա աղվեսի ճակատին է։ Սպիտակ ծալքերը դարձել են նրա այտերը։ Աչքերի մեջ երկու սառը կապույտ նշույլ կա։"],
  ["pages", "Մատյան", "Արևմտյան վերադարձ", "Թելի վերջին հանգույցը", "Նայիր աղվեսի տակ՝ կողմնակի անցումից։ Կքանստած դիրքով հետևիր գրքի կռնակից իջնող կարմիր գծին մինչև ոսկե թելը։"]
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



for (const figure of document.querySelectorAll(".pair figure")) {
  const side = figure.dataset.side;
  const img = figure.querySelector("img");
  const box = figure.querySelector("i");
  const context = figure.querySelector("canvas").getContext("2d");
  const buttons = [...figure.querySelectorAll(".bar button")];
  let x, y;
  function focusAt(u, v) {
    x = Math.max(80, Math.min(880, Math.round(u)));
    y = Math.max(40, Math.min(500, Math.round(v)));
    box.style.left = (x / 9.6) + "%";
    box.style.top = (y / 5.4) + "%";
    if (img.complete && img.naturalWidth) context.drawImage(img, x-80, y-40, 160, 80, 0, 0, 160, 80);
  }
  const find = () => side === "crew" ? focusAt(625, 289) : focusAt(400, 266);
  function choose(i) {
    const file = "look/" + side + (i ? "-after.webp" : "-before.webp");
    buttons.forEach((btn, k) => btn.setAttribute("aria-pressed", k === i));
    if (img.getAttribute("src") !== file) img.src = file;
  }
  buttons.forEach((btn, i) => btn.onclick = () => choose(i));
  figure.querySelector(".locate").onclick = () => { choose(1); find(); };
  img.onload = () => focusAt(x,y);
  img.onclick = event => {
    const b = img.getBoundingClientRect();
    focusAt((event.clientX-b.left)*960/b.width, (event.clientY-b.top)*540/b.height);
  };
  img.onkeydown = event => {
    const delta = {ArrowRight:[16,0], ArrowLeft:[-16,0], ArrowDown:[0,16], ArrowUp:[0,-16]}[event.key];
    if (delta) {
      event.preventDefault();
      focusAt(x+delta[0],y+delta[1]);
    }
  };
  choose(1);
  find();
}
