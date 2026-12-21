"use strict";
const views = [
  ["district","Դարպասը","07 դարպասը","Կարմիր ծրարի կողքին գտիր 07 թիվը։ Ձախ հեծանին նամակով թռչունն է, իսկ աջին՝ սկանավորող աչքը։"],
  ["truck","Բեռնատարը","Առաքիչների բեռնատարը","Դռան կնիքն ու թռչունի նամակի կնիքը նույն նշանն ունեն։ Գնացքի վերևում հսկիչ սարքն է։"],
  ["wings","Ծալքերը","Թղթե թռչունը","Փոստային կնիքի ալիքները ձգվում են թռչունի պոչի հետևից։ Կարմիր սկավառակը թևերի հետևում է։"],
  ["reader","Ընթերցիչը","ԱԲ-ի ընթերցիչը","Կապույտ աչքի գիծն անցնում է երկու ընթերցիչների միջով։ Հեծանից կախված է արդեն զննված նամակը։"],
  ["return","Վերադարձը","Նույն կամուրջը հակառակ կողմից","Թռչունն այժմ աջ կողմում է։ Կարմիր սկավառակի տեղում մահիկ կա։ Ոսկե կնիքը կրկնվում է նույն հենասյան վրա։"],
  ["west","Կնիքը","Արևմտյան հենասյունը","Հենասյանը փակցված նամակն ասում է, թե կամրջի որ կողմում են առաքիչներն ընդունում փաթեթները։"],
  ["east","Աչքը","Արևելյան հենասյունը","Մյուս հենասյանը նույն ընթերցիչի նշանն է։ Այս կողմից կամրջի մեծ աչքը կարմիր է։"]
];
const el = id => document.getElementById(id);
const menu = el("menu");
let active = 0;
function select(index) {
  active = (index + views.length) % views.length;
  const [file,, title, detail] = views[active];
  el("name").textContent = title;
  el("clue").textContent = detail;
  for (const side of ["before","after"]) {
    el(side).src = "market/" + file + "-" + side + ".webp";
    el(side).alt = title + (side==="before" ? " · Մինչև" : " · Հետո");
  }
  [...menu.children].forEach((button, i) => button.setAttribute("aria-pressed", String(i === active)));
  const chosen = menu.children[active];
  if (menu.scrollWidth > menu.clientWidth) {
    const dx = chosen.getBoundingClientRect().left - menu.getBoundingClientRect().left;
    menu.scrollLeft += dx + (chosen.offsetWidth - menu.clientWidth)/2;
  }
}
function reveal(value) {
  el("range").value = value;
  el("range").setAttribute("aria-valuetext", value + "% հին կադր");
  el("frame").style.setProperty("--split", value + "%");
  el("divider").hidden = value === 100 || value === 0;
  el("old").setAttribute("aria-pressed", String(value === 100));
  el("now").setAttribute("aria-pressed", String(value === 0));
}
for (const [i, [file, label]] of views.entries()) {
  const button = document.createElement("button");
  const image = new Image();
  image.alt = "";
  image.src = "market/" + file + "-after.webp";
  button.append(image, label);
  button.onclick = () => select(i);
  menu.append(button);
}
el("prev").onclick = () => select(active - 1);
el("next").onclick = () => select(active + 1);
el("old").onclick = () => reveal(100);
el("now").onclick = () => reveal(0);
el("range").oninput = event => reveal(Number(event.target.value));
select(0);
reveal(0);
