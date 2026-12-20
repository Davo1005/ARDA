"use strict";
const el=id=>document.getElementById(id);
const format=(v,d=2)=>String(Number(v.toFixed(d))).replace(".",",");
const sides=["before","after"];
const labels=["Նախկին","Նոր"];
const {tracks,points,radius}=window.fallboardPath;
const shots=window.fallboardViews;
const start=tracks.before[0].t;
const captions=[
  "Մուտքի պահին ուղիները համընկնում են։",
  "Նոր տարբերակում A2-ն արդեն ընտրել է վերջնական կետը։ Նախկին տարբերակում դեռ մոտենում է շրջադարձին։",
  "Նոր տարբերակում A2-ը նայում է դեպի վերջնագիծ։",
  "Նախկին տարբերակում A2-ը հենց հիմա է ընտրում վերջին ուղիղը։",
  "Բոտերի դիրքերն արդեն մոտ 75 սմ հեռու են իրարից։",
  "Նոր ժամանումը գրանցվեց։ A2-ը շարժումը դադարեցրեց կենտրոնից 30,24 մմ հեռու։",
  "Նախկին բոտը կենտրոնից ընդամենը 9,2 մմ հեռու է։ Ժամանումը դեռ չի գրանցվել։",
  "Նախկին տարբերակն էլ ավարտեց անցումը։ Աջ կադրում A2-ն արդեն 105 մվ է՝ կանգնած է։"
];
let mode="webgl",choice=1,timer;
const row=()=>shots[mode][choice];

const charts=sides.map((side,i)=>{
  const box=document.createElement("article");
  const cls=i?"new":"old";
  box.className=cls;
  box.innerHTML=`
    <div class="row"><span class="legend ${cls}">${labels[i]}</span><span class="step"></span></div>
    <svg viewBox="0 0 480 234" aria-label="${labels[i]} դիրքը շրջադարձի կամ ավարտի մոտ" role="img">
      <circle class="zone"></circle><path class="cross"></path>
      <path class="plot"></path>
      <path class="path"></path>
      <path class="dot" d="${i?"M0 -7L7 0 0 7 -7 0Z":"M-6 0A6 6 0 1 0 6 0A6 6 0 1 0 -6 0"}"></path>

    </svg>
    <div class="values">
      <span>Կենտրոնից<b></b></span>
      <span>Քայլի սկիզբ<b></b></span>
      <span>Քայլի տևողություն<b></b></span>
    </div>
    <div class="velocity"><strong class="${cls}"></strong><span><i class="${cls}"></i></span></div>`;
  document.querySelector(".maps").append(box);
  return box;
});

function draw(t){
  const ix=t-start;
  const current=sides.map(side=>tracks[side][ix]);
  const centre=points[t<117?0:t<215?1:2];
  const label=t<117?"Մուտք":t<215?"Ելք":"Վերջնագիծ";
  const dx=Math.max(...current.map(p=>Math.abs(p.x-centre.x)));
  const dz=Math.max(...current.map(p=>Math.abs(p.z-centre.z)));
  const scale=Math.min(t>=267?450:260,209/Math.max(.12,dx),96/Math.max(.12,dz));
  const point=p=>[240+(p.x-centre.x)*scale,117-(p.z-centre.z)*scale].join(" ");
  el("frame").value=t;
  el("coords").textContent=label+" · "+t+" · "+current[0].ms+" մվ";
  el("info").textContent="Այստեղ ավարտվում է "+t+"-րդ քայլը։ Գծագրի մասշտաբը երկու կողմում նույնն է։ Լուսանկարները վերևում ցույց են տալիս "+row().tick+"-րդ քայլը։";
  sides.forEach((side,i)=>{
    const box=charts[i],find=s=>box.querySelector(s);
    const f=current[i];
    find(".zone").setAttribute("cx",240);
    find(".zone").setAttribute("cy",117);
    find(".zone").setAttribute("r",scale*radius);
    find(".cross").setAttribute("d","M235 117H245M240 112V122");
    find(".plot").setAttribute("d","M"+points.map(point).join("L"));
    find(".path").setAttribute("d","M"+tracks[side].slice(0,ix+1).map(point).join("L"));
    find(".dot").setAttribute("transform","translate("+point(f)+")");
    const gap=Math.hypot(f.x-centre.x,f.z-centre.z);
    const values=[gap<1?format(1000*gap)+" մմ":format(gap,3)+" մ",(f.ms-f.dt)+" մվ",f.dt+" մվ"];
    box.querySelectorAll(".values b").forEach((b,j)=>b.textContent=values[j]);
    find(".step").textContent=f.arrived?"Հասել է":f.cursor===136?"Վերջին ուղիղ":f.cursor===69?"Եզրի մոտ":"Մոտենում է";
    find(".velocity strong").textContent=format(f.speed,3)+" մ/վ";
    find(".velocity i").style.width=(f.speed/6*100)+"%";
  });
}
function stop(){
  clearInterval(timer);
  timer=undefined;
  el("play").textContent="Դիտել դանդաղ";
}
function select(index,engine=mode){
  stop();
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
el("frame").oninput=e=>{stop();draw(Number(e.target.value))};
el("reset").onclick=()=>{stop();draw(row().tick)};
el("play").onclick=()=>{
  if(timer!==undefined)return stop();
  if(el("frame").value===el("frame").max)draw(start);
  el("play").textContent="Կանգնեցնել";
  timer=setInterval(()=>{
    const t=Number(el("frame").value)+1;
    draw(t);
    if(t===Number(el("frame").max))stop();
  },205);
};
document.querySelectorAll("[data-t]").forEach(b=>b.onclick=()=>{
  const t=Number(b.dataset.t),i=shots[mode].findIndex(p=>p.tick===t);
  select(i===-1?0:i);
  draw(t);
  el("turn").scrollIntoView({block:"center"});
});
document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
select(choice);
