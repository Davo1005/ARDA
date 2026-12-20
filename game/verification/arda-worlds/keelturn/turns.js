"use strict";
const scenes = [
  ["c2-south","Ստորին շրջադարձ","Հին տարբերակում բոտը դիպչում է պատին։ Նորում նա դանդաղում է ու թեքվում դեպի աստիճանները։"],
  ["c2-entry","Սեղանի կողքով","Բոտն անցնում է սեղանի և աստիճանների միջև։ Դանդաղումը սկսվում է մինչև պատին հասնելը։"],
  ["a1-south","Մյուս թիմը ներքևում","Հակառակ թիմից եկող բոտը նույն նեղ անկյունն է մտնում։ Նա այլևս չի դիպչում հարավային պատին։"],
  ["a1-ramp","Դեպի աստիճանները","Աստիճաններին մոտենալիս երկու տարբերակներում էլ բոտն արդեն թեքվում է։ Դիտիր, թե ոտքերն ինչպես են հեռանում պատից։"],
  ["c2-landing","Վերևի հարթակը","Երկրորդ հարկում պատին մոտենալուց առաջ բոտը մի փոքր դանդաղում է։"],
  ["c2-north","Վերին շրջադարձ","Երկրորդ շրջադարձին բոտն անցնում է հյուսիսային պատի երկայնքով։ Նոր տարբերակում բոտը պատին ամենից շատ մոտենում է մի քանի քայլ հետո։"],
  ["a1-north","Մյուս թիմը վերևում","Վերևում բոտը դանդաղում է, որպեսզի թեքվելիս չդիպչի պատին։"],
  ["a1-return","Դեպի սենյակ","Հարթակի վերևում բացվածքն ազատ է մնում։ Այստեղից բոտը գնում է դեպի սենյակի կենտրոնը։"],
  ["c1-control","Լայն շրջադարձ","Այս բոտն ավելի շուտ է թեքվում։ Նա վերին պատին չէր դիպչում նաև նախորդ տարբերակում։"],
  ["c2-station","Rosevault · Կայարան","Կայարանի սպասասրահ տանող անցուղում բոտը շրջանցում է սյան անկյունը։"],
  ["a6-spawn","Dyer’s Cut · Անցուղի","Հակառակ թիմի մեկնարկային կետ գնալիս բոտը նույն ձևով է շրջանցում պատսպարանը։"]
];
const el=id=>document.getElementById(id);
const place=el("place"), slider=el("time"), modes=Array.from(el("modes").children);
let index=0,renderer="webgl",active;
const mm=value=>value.toFixed(2).replace(".",",")+" մմ";
function measure(){
  const n=Number(slider.value), t=n+active.start;
  el("step").textContent="Կադր "+t;
  slider.setAttribute("aria-valuetext",el("step").textContent);
  el("oldValue").textContent=mm(active.before[n]);
  el("newValue").textContent=mm(active.after[n]);
  el("cursor").setAttribute("transform","translate("+800*n/(active.before.length-1)+",0)");
}
function reset(){
  slider.value=active.tick-active.start;
  measure();
}
function selectScene(next){
  index=(next+scenes.length)%scenes.length;
  place.selectedIndex=index;
  const [tag,,note]=scenes[index];
  active=turns[tag];
  slider.max=active.before.length-1;
  modes.forEach((b,i)=>b.setAttribute("aria-pressed",String(i===Number(renderer==="canvas"))));
  const upper=50*Math.ceil(Math.max(...active.before,...active.after)/50);
  el("top").textContent=upper+" մմ";
  el("text").textContent=note;
  el("stamp").textContent=active.seat+"  ·  Կադր "+active.tick;
  for(const [side,which] of [["before","Old"],["after","New"]]){
    const photo="views/"+side+"/"+renderer+"-"+tag+".webp";
    el(side).src=photo;
    el(which.toLowerCase()).href=photo;
    const values=active[side], gap=values[active.tick-active.start];
    el("gap"+which).textContent=gap===0?"Հպում":mm(gap);
    const d=values.map((v,i)=>(i?"L":"M")+(800*i/(values.length-1))+","+(158-156*v/upper)).join("");
    el("trace"+which).setAttribute("d",d);
  }
  el("minimum").textContent="Ամենափոքր բացը ամբողջ ճանապարհին՝ "+mm(Math.min(...active.before))+" → "+mm(Math.min(...active.after));
  reset();
}
for(const [tag,label] of scenes)place.add(new Option(label+" · "+turns[tag].seat,tag));
place.onchange=()=>selectScene(place.selectedIndex);
el("prev").onclick=()=>selectScene(index-1);
el("next").onclick=()=>selectScene(index+1);
modes.forEach((b,i)=>b.onclick=()=>{renderer=i?"canvas":"webgl";selectScene(index)});
slider.oninput=measure;
el("reset").onclick=reset;
selectScene(0);
