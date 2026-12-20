const $ = id => document.getElementById(id);
const proofs = [
  ["Աչքը", "Պահակ մեքենան ստուգում է ամեն նամակի կնիքը։ Տպարանի վարպետը վերջին ծրարը պահում է թղթերի տակ։"],
  ["Վերջին լույսը", "Երբ արևն իջնում է լեռների հետևը, գետի վրա վառվում է նավավարի լապտերը։"],
  ["Կապույտ սուրհանդակը", "Թռչունի կտուցից ոսկեթելով կախված է կնքված նամակը։ Ընտրիր մյուս թերթերն ու հետևիր նրա ճանապարհին։"],
  ["Անձրևը", "Նորոգված հովանոցը ծածկում է նամակը։ Մեքենայի ճառագայթը ջրի վրա այլևս չի գտնում կնիքը։"],
  ["Մյուս ափը", "Կարմիր առագաստի մոտ նամակն արդեն սպասում է հասցեատիրոջը։ Հինգ թերթերի պատմությունն ամբողջությամբ տպված է դիմացի պատին։"]
];
const scenes = [
  ["loom", "Գետը", "Գետի երկու ափերը", "Կանգնիր մամլիչի առաջ ու շրջվիր դեպի պատուհանները։ Նավավարի լույսն ու պահակի ճառագայթը հասնում են նույն նամակին։"],
  ["pilot", "Նավակ", "Լապտերի ազդանշանը", "Նավավարի ձեռքի ձողի ծայրին լապտեր է կախված։ Նրա երեք շողերի օգնությամբ թռչունը գտնում է նավակը։"],
  ["fold", "Թևեր", "Ոսկե թելը", "Նայիր կտուցի ծայրին։ Ոսկեթելը միանում է ծրարի երկու անկյուններին։"],
  ["sentry", "Պահակ", "Մեքենայի աչքը", "Կապույտ լույսն անցնում է նամակի կողքով։ Ջրում երեք կարճ գծիկ է մնացել։"],
  ["bend", "Դուռ", "Արևմտյան դուռը", "Փողոցից ներս մտիր ու թեքվիր աջ։ Պատի ամբողջ երկարությամբ ձգվող պատկերը հասնում է մինչև պատուհանների գոգը։"],
  ["table", "Մամլիչ", "Հինգ տպված թերթ", "Ձկան տաղավարից դուրս արի շուկայի փողոց։ Անցիր վարագույրների դիմացի տպարանի կողքի դռնով ու նայիր մամլիչի վերևը։"],
  ["west", "Մուտք", "Առաջին կնիքը", "Մուտքի մոտից երևում է առաջին թերթը։ Փորձիր խոշորացնել այն՝ աչքի տակ թաքնված ծրարը գտնելու համար։"],
  ["east", "Ելք", "Թերթերի հակառակ ծայրը", "Մյուս դռան մոտից հաշվի՛ր վերևի փոքր նշանները։ Դրանց թիվը հուշում է թերթերի հերթականությունը։"]
];
function choose(group,index) {
  [...group.children].forEach((button,n) => button.setAttribute("aria-pressed", n === index));
}
const number = n => String(n+1).padStart(2,"0");
function showProof(i) {
  choose($("proofs"),i);
  $("number").textContent = "ԹԵՐԹ " + number(i) + " / 05";
  [$("storyName").textContent,$("storyText").textContent] = proofs[i];
}
for (const [i,[title]] of proofs.entries()) {
  const btn = document.createElement("button");
  btn.setAttribute("aria-label", number(i) + " · " + title);
  const box = document.createElement("span");
  box.className = "crop";
  const img = new Image();
  img.src = "plates/after/"+(i+1)+".webp";
  img.alt = "";
  box.append(img);
  const id = document.createElement("b");
  id.textContent = number(i);
  btn.append(box,id);
  btn.onclick = () => showProof(i);
  $("proofs").append(btn);
}
const slider = $("reveal");
function compare(n) {
  slider.value = n;
  $("spread").style.setProperty("--hidden",(100-n)+"%");
  $("rule").hidden = n === 0 || n === 100;
  $("old").setAttribute("aria-pressed",n === 0);
  $("new").setAttribute("aria-pressed",n === 100);
}
slider.oninput = () => compare(slider.valueAsNumber);
$("old").onclick = () => compare(0);
$("new").onclick = () => compare(100);
const nav = document.querySelector("nav");
let current = 5;
const state = {edition:1,posture:0,zoom:0,renderer:0};
function show() {
  const [key,,title,copy] = scenes[current];
  const suffix = ["","-low","-close","-near"][state.posture + state.zoom*2];
  const side = state.edition ? "after" : "before";
  const mode = state.renderer ? "canvas" : "webgl";
  $("view").src = ["views",side,mode,key+suffix+".webp"].join("/");
  $("view").alt = title + (state.edition ? " · հիմա" : " · առաջ");
  $("place").textContent = title;
  $("hint").textContent = copy;
  $("stop").textContent = "ՏՊԱՐԱՆ / " + number(current) + " · 08";
  choose(nav,current);
}
for (const [i,[key,label]] of scenes.entries()) {
  const button = document.createElement("button");
  const img = new Image();
  img.src = "views/after/webgl/"+key+".webp";
  img.alt = "";
  const name = document.createElement("span");
  name.textContent = (i+1)+" "+label;
  button.append(img,name);
  button.onclick = () => { current=i; show(); };
  nav.append(button);
}
for (const key of Object.keys(state)) {
  const group = $(key);
  choose(group,state[key]);
  [...group.children].forEach((button,n) => {
    button.onclick = () => {
      choose(group,n);
      state[key] = n;
      show();
    };
  });
}
compare(100);
showProof(2);
show();
