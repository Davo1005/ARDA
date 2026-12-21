"use strict";
const get=id=>document.getElementById(id);
const tabs=[...document.querySelectorAll("[data-set]")];
const modes=[...document.querySelectorAll("[data-mode]")];
const list=get("frames"), pictures=get("pictures"), marks=get("sectors");
const tugNotes=[
  "Ուշադրություն դարձրու ավազե ժամացույցներին։ Մեկը փոքր պատուհանի մոտ է, մյուսը՝ նավի նշանի կողքին։",
  "Անջատիր խոշորացումը։ Կարմիր սլաքն ու ցուցիչի կապույտ հատվածն ամբողջությամբ երևում են։",
  "Հեռախոսը շրջելուց հետո մատյանը բացվում է նկարի կողքին։ Շարժման սլաքները մնում են ներքևում։",
  "Տեսարանը տեղափոխվել է աջ։ Ձախ կողմում կարող ես ընտրել գուլպանը կամ ազդանշան տալ քարշակին։",
  "Փնտրիր երկու ժամացույցները։ Եթե ուզում ես տեսնել նաև ամբողջ ցուցիչը, ընտրիր 1×։",
  "Ցուցիչի տակ կապույտ կաթիլ է։ Գտիր երկրորդը գուլպանի միացման տեղում։",
  "Երկու ժամացույցները տեսանելի են նաև Canvas շարժիչով։ Երկրորդը փնտրիր սպիտակ նավի աջ կողմում։",
  "Ազդանշան տուր քարշակին, ընտրիր ձուկը, ապա նայիր ժամացույցին։"
];
function pressed(button,yes){button.setAttribute("aria-pressed",String(yes));}
function mode(value){
  pictures.dataset.mode=value;
  modes.forEach(b=>pressed(b,b.dataset.mode===value));
}
function display(index){
  const rows=scenes[current];
  const i=(index+rows.length)%rows.length;
  const row=rows[i];
  list.selectedIndex=i;
  get("title").textContent=row.title;
  get("number").textContent=String(i+1).padStart(2,"0")+" / "+rows.length;
  get("series").textContent=["ԱՌԱՋԻՆ ԿԱՆԳԱՌ","BREAKWATER","BREAKWATER"][current];
  get("note").textContent=current===0?row.note:current===1?tugNotes[i]:
    "Փարոսի ճանապարհին կապը 172 մվ ընդհատվեց։ Համեմատիր քայլող բոտի ուղղությունը նույն պահին։";
  get("measure").textContent=current===2?"ԴԻՐՔԻ ԱՆԿՅՈՒՆԸ · ԱՍՏԻՃԱՆ":row.size?"ՊԱՏԿԵՐԻ ԲԱՐՁՐՈՒԹՅՈՒՆԸ · ՊԻՔՍԵԼ":"ԷԿՐԱՆԻ ՉԱՓԸ";
  get("result").textContent=row.size?row.size.join(" → "):row.screen;
  get("caption").textContent=current===2?
    "60 Հց հաճախությամբ ամենամեծ քայլը 21,21°-ից իջավ 18°-ի։ Շրջադարձը տևեց մինչև 8,93 մվ ավելի երկար։":
    current===1?"Էկրան "+row.screen+" · հպման նմանակում":
    "320 × 568 · "+row.zoom+"× · տեսախցիկի դիրքը նույնն է։";
  pictures.classList.toggle("wide",!!row.wide);
  for(const id of ["before","after"]){
    const image=get(id);
    image.alt=row.title+(id==="before"?" · նախկին տեսք":" · նոր տեսք");
    image.src=row.file.replace(/[^/]+$/,id+"-$&");
  }
  Array.from(marks.children).forEach((b,j)=>pressed(b,j===i));
}
let current=0;
function series(n){
  current=n;
  marks.hidden=n!==0;
  tabs.forEach((b,j)=>pressed(b,n===j));
  list.replaceChildren(...scenes[n].map((item,i)=>new Option(item.title,String(i))));
  display(n===0?2:0);
}
for(const [index,item] of scenes[0].entries()){
  const b=document.createElement("button");
  b.title=item.title;
  b.setAttribute("aria-label",item.title);
  const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
  svg.setAttribute("viewBox","0 0 44 44");
  svg.setAttribute("aria-hidden","true");
  for(const [i,d] of item.paths.entries()){
    const path=document.createElementNS(svg.namespaceURI,"path");
    path.setAttribute("d",d);
    path.setAttribute("stroke",i?item.color:"#fff5e1");
    path.setAttribute("fill","none");
    path.setAttribute("stroke-width","2");
    path.setAttribute("stroke-linejoin","round");
    svg.append(path);
  }
  b.append(svg);
  b.onclick=()=>display(index);
  marks.append(b);
}
get("prev").onclick=()=>display(list.selectedIndex-1);
get("next").onclick=()=>display(list.selectedIndex+1);
list.onchange=()=>display(list.selectedIndex);
tabs.forEach((b,i)=>b.onclick=()=>series(i));
modes.forEach(b=>b.onclick=()=>mode(b.dataset.mode));
mode("both");
series(0);
