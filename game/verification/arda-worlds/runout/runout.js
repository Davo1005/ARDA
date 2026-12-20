"use strict";
const el=id=>document.getElementById(id);
const format=(v,d=2)=>String(Number(v.toFixed(d))).replace(".",",");
const sides=["before","after"];
const labels=["Նախկին","Նոր"];
const tracks=window.runoutPath;
const shots=window.runoutViews;
const captions=[
  "Նոր տարբերակում A2-ն արդեն սկսել է արգելակել։ Քայլը տևում է ընդամենը 2 մվ։",
  "60 մվ հետո նախկին բոտը գոտուց դուրս է։ Նորը կենտրոնից 30,6 մմ հեռու է։",
  "Նոր ժամանումը գրանցված է։ Նախկին բոտը շրջվում է, բայց դեռ առաջ է սահում։",
  "Նոր բոտը կանգ է առել։ Նախկինը նշանակետից գրեթե 20 սմ հեռու է։",
  "Նախկին բոտը հետ է շարժվում։ Նորը մնում է իր տեղում։",
  "Նախկին բոտին մոտ 8 մմ է մնում գոտի մտնելու համար։",
  "Նախկին բոտը սահմանից դեռ 2,34 մմ դուրս է։",
  "Նախկին բոտը վերադարձավ գոտի։ Ժամանումը կգրանցվի հաջորդ քայլում՝ 2 մվ հետո։"
];
let mode="webgl",choice=3,timer;
const row=()=>shots[mode][choice];

const charts=sides.map((side,i)=>{
  const box=document.createElement("article");
  const cls=i?"new":"old";
  box.className=cls;
  box.innerHTML=`
    <div class="row"><span class="legend ${cls}">${labels[i]}</span><span class="step"></span></div>
    <svg viewBox="0 0 480 166" aria-label="${labels[i]} դիրքը նշանակետի մոտ" role="img">
      <rect class="zone" x="165" y="0" width="150" height="166"/>
      <path class="axis" d="M14 125H466 M240 0V130 M165 118V130 M315 118V130"/>
      <text x="165" y="150">−75</text><text x="240" y="150">0</text><text x="315" y="150">+75</text>
      <text x="445" y="150">մմ</text>
      <path class="path"></path><g class="mark"></g>
      <path class="dot" d="${i?"M0 -8L8 0 0 8 -8 0Z":"M-7 0A7 7 0 1 0 7 0A7 7 0 1 0 -7 0"}"></path>
    </svg>
    <div class="values">
      <span>Հեռավորություն<b></b></span>
      <span>Գոտի<b></b></span>
      <span>Քայլ<b></b></span>
    </div>
    <div class="velocity"><strong class="${cls}"></strong><span><i class="${cls}"></i></span></div>`;
  document.querySelector(".maps").append(box);
  return box;
});

function draw(t){
  el("frame").value=t;
  el("coords").textContent="Քայլ "+t+" · "+row().ms+" մվ";
  sides.forEach((side,i)=>{
    const box=charts[i], find=s=>box.querySelector(s);
    const steps=tracks[side].filter(p=>p.tick<=t),f=steps.at(-1);
    const x=p=>240+p.signedMm;
    const y=p=>p.tick>281&&!p.arrived?89:52;
    const point=p=>[x(p),y(p)].join(" ");
    find(".path").setAttribute("d","M"+steps.map(point).join("L"));
    find(".mark").innerHTML=steps.map(p=>`<circle cx="${x(p)}" cy="${y(p)}" r="3.5"/>`).join("");
    find(".dot").setAttribute("transform","translate("+point(f)+")");
    const values=[format(f.mm)+" մմ",f.mm<=75?"Ներսում":"Դրսում",f.dt+" մվ"];
    box.querySelectorAll(".values b").forEach((b,j)=>b.textContent=values[j]);
    find(".step").textContent=f.arrived?(f.speed?"Հասել է":"Կանգնել է"):
      f.mm<=75?"Մտել է գոտի":t>281?"Վերադառնում է":f.signedMm>0?"Անցել է":f.braking?"Արգելակում է":"Մոտենում է";
    find(".velocity strong").textContent=format(f.speed,3)+" մ/վ";
    find(".velocity i").style.width=(f.speed/6*100)+"%";
  });
}
function stop(){
  clearInterval(timer);
  timer=undefined;
  el("play").textContent="Դիտել դանդաղ";
}
function select(index,engine=mode,playing=false){
  if(!playing)stop();
  choice=(index+shots[engine].length)%shots[engine].length;
  mode=engine;
  el("route").selectedIndex=choice;
  document.querySelectorAll("[data-mode]").forEach(b=>b.setAttribute("aria-pressed",String(mode===b.dataset.mode)));
  sides.forEach((side,i)=>{
    const pic=el(side).querySelector("img"),f=row()[side];
    pic.src=f.path;
    pic.alt=labels[i]+" · A2 · "+row().tick+"-րդ քայլ";
    pic.parentNode.href=f.path;
    el(side).querySelector(".stamp").textContent=row().ms+" մվ · "+format(f.speed,3)+" մ/վ";
  });
  el("stamp").textContent=captions[choice];
  draw(row().tick);
}
el("route").onchange=e=>select(e.target.selectedIndex);
el("prev").onclick=()=>select(choice-1);
el("next").onclick=()=>select(choice+1);
document.querySelectorAll("[data-mode]").forEach(b=>b.onclick=()=>select(choice,b.dataset.mode));
el("zoom").onclick=()=>{
  const on=document.querySelector(".pictures").classList.toggle("zoomed");
  el("zoom").textContent=on?"Ամբողջ կադրը":"Խոշորացնել 2×";
  el("zoom").setAttribute("aria-pressed",String(on));
};
el("frame").oninput=e=>select(Number(e.target.value)-278);
el("reset").onclick=()=>select(0);
el("play").onclick=()=>{
  if(timer!==undefined)return stop();
  if(choice===shots[mode].length-1)select(0);
  el("play").textContent="Կանգնեցնել";
  timer=setInterval(()=>{
    select(choice+1,mode,true);
    if(choice===shots[mode].length-1)stop();
  },650);
};
document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
select(choice);
