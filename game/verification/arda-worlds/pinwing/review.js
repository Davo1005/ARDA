"use strict";

const groups = [
  [
    ["kingfisher", "Երկնագույն թևը", "Հովանոցների բակում փնտրիր բաց շերտը փետուրի ծայրին։ Նույն երկնագույնը կա սուրհանդակի կրծքանշանի վրա։", 588, 274, 184],
    ["letter", "Նամակի պատյանը", "Մյուս թիմի ծալքերին սաթագույն եզր կա։ Ուսից կախված պատյանն ու մեջքի եռանկյունին մնացել են իրենց տեղում։", 609, 272, 184],
    ["rain", "Անձրևի տակ", "Կծկվելիս երկու ծալքերն էլ շարժվում են իրանի հետ։ Մուգ աստառը բաժանում է թիկնոցի շերտերը։", 576, 291, 163],
    ["seal", "Սաթագույն եզրը", "Նայիր ձախ ուսին։ Դեղին երիզը շարունակվում է թևի երկայնքով ու երևում է նաև կողքից։", 388, 292, 162],
    ["west", "Բակից դեպի փողոց", "Դիմացի սուրհանդակը թաքնվում է փայտե շրջանակի հետևում։ Դռան աջ եզրից երևում է թևի մի մասը։", 529, 282, 103],
    ["east", "Խոհանոցի կողմից", "Կծկված խաղացողը մոտեցել է բաց անցմանը։ Այստեղ երկու ուսերն էլ տեսանելի են։", 480, 285, 174],
  ],
  [
    ["return-hidden", "Առաջին ակնթարթը", "Դռան ձախ փայտե սյան մոտ երևում է երկնագույն ծալքը։ Նույն դիրքում հին հագուստով խաղացողն ամբողջությամբ թաքնված էր։", 319, 192, 57, 0],
    ["return-first", "Կողային քայլ", "Նախկին հագուստը հենց այս պահին է առաջին անգամ երևում։ Նոր թիկնոցի երկու ծալքերն արդեն դուրս են եկել սյան հետևից։", 317, 180, 75, 7],
    ["return-open", "Քայլի ավարտը", "Նույն ճանապարհով անցնելիս բացվում է մարմնի ավելի մեծ մասը։ Դռան շրջանակն ու կրակելու հնարավորությունը պահպանվել են։", 313, 194, 117, 12],
  ],
  [
    ["lane-hidden", "Թաքնված անկյունը", "Պատի հետևում կծկված խաղացողը դեռ չի երևում։ Այս դիրքում կրակոցը դիպչում է հարվածի գոտու ամենաեզրին։", 323, 234, 62, 0],
    ["lane-first", "Առաջին ծալքը", "Պատի մոտ երևում է սաթագույն ծայրը։ Նախկինում այս կադրում երևում էր ընդամենը մի քանի պիքսել։", 323, 234, 60, 6],
    ["lane-open", "Դեպի բաց տարածք", "Թևի գույնն օգնում է տարբերել կծկված կերպարին սալիկների կողքին։ Դիրքը նույնն է երկու նկարներում։", 333, 252, 108, 12],
  ]
];
const el = id => document.getElementById(id);
let tab = 0, index = 0, mode = 0;

function mark(id, selected) {
  Array.from(el(id).children).forEach((button, i) =>
    button.setAttribute("aria-pressed", String(i === selected)));
}
function path(name, side) {
  return (tab ? "motion" : "views") + "/" + side + "/" + name +
    (mode ? "-canvas.webp" : "-webgl.webp");
}
function split(n) {
  el("slider").value = n;
  document.documentElement.style.setProperty("--split", n+"%");
}
function show(i) {
  const rows = groups[tab];
  index = (i + rows.length) % rows.length;
  const [name, title, caption, x, y, span, tick] = rows[index];
  const width = tab ? 640 : 960;
  for (const [frame, crop] of [["after","cropNew"], ["before","cropOld"]]) {
    el(frame).src = el(crop).src = path(name, frame);
    const style = el(crop).style;
    style.width = (100*width/span)+"%";
    style.left = (50+(width/2-x)*100/span)+"%";
    style.top = (50+(width*9/32-y)*106/span)+"%";
  }
  el("label").textContent = title;
  el("caption").textContent = caption;
  el("step").textContent = tick === undefined ? "COIL MARKET   /   960 × 540" :
    "ՔԱՅԼ " + tick + "   /   " + Math.round(tick*1000/60) + " մվ";
  el("count").textContent = (index+1) + " / " + rows.length;
  mark("shots", index);
}
function select(t, i, m) {
  tab=t;
  mode=m;
  mark("tabs", tab);
  mark("renderer", mode);
  const rows=groups[tab];
  el("shots").style.setProperty("--n", rows.length);
  el("shots").replaceChildren(...rows.map(([name, label], n) => {
    const b=document.createElement("button");
    const img=document.createElement("img");
    img.src=path(name, "after");
    img.alt=label;
    b.append(img);
    b.onclick=()=>show(n);
    return b;
  }));
  show(i);
}
Array.from(el("tabs").children).forEach((b,t)=>b.onclick=()=>select(t,0,mode));
Array.from(el("renderer").children).forEach((b,m)=>b.onclick=()=>select(tab,index,m));
el("prev").onclick=()=>show(index-1);
el("next").onclick=()=>show(index+1);
el("slider").oninput=event=>split(event.target.value);
el("old").onclick=()=>split(100);
el("fresh").onclick=()=>split(0);
select(0,0,0);
