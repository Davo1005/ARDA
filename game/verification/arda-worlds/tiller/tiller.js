"use strict";
const el=id=>document.getElementById(id);
const format=(v,d=2)=>String(Number(v.toFixed(d))).replace(".",",");
const sides=["before","after"];
const labels=["Նախկին","Նոր"];
const {tracks,walls,radius,cells}=window.tillerPath;
const shots=window.tillerViews;
const cornerX=walls[2].x-walls[2].w/2-radius;
const cornerZ=walls[0].z+walls[0].d/2+radius;
const start=tracks.before[0].t;
const captions=[
  "C5-ը մոտենում է շրջադարձին։ Երկու կադրերը նույնն են։",
  "Նույն դիրքից շրջվելու համար մնում է մոտ 91 մմ։",
  "5 մվ տևող քայլի վերջում կետերը բաժանում է ընդամենը կես միլիմետր։",
  "Նախկինում C5-ը կանգ է առել։ Նոր կադրում բոտը շարունակում է քայլել։",
  "Ամենանեղ հատվածում նոր ուղին պատից 5,21 մմ հեռու է։",
  "Շրջադարձն ավարտվել է։ C5-ն արդեն թափ է հավաքում։",
  "Նոր ուղով C5-ը մեկ քայլ շուտ է թեքվում վերին հարթակում։",
  "Նոր ուղով C5-ը տեղ է հասել։ Նախկին ուղով դեռ երկու քայլ է մնացել։"
];
let mode="webgl",choice=3,timer;
const row=()=>shots[mode][choice];

const charts=sides.map((side,i)=>{
  const box=document.createElement("article");
  const cls=i?"new":"old";
  box.className=cls;
  box.innerHTML=`
    <div class="row"><span class="legend ${cls}">${labels[i]}</span><span class="step"></span></div>
    <svg viewBox="0 0 480 234" aria-label="${labels[i]} դիրքը պատերի մոտ" role="img">
      <path class="wall"></path>
      <path class="plot"></path>
      <path class="path"></path>
      <path class="dot" d="${i?"M0 -7L7 0 0 7 -7 0Z":"M-6 0A6 6 0 1 0 6 0A6 6 0 1 0 -6 0"}"></path>
      <text class="east">22</text><text class="south">20</text>
    </svg>
    <div class="values">
      <span>Պատ 20<b></b></span>
      <span>Պատ 22<b></b></span>
      <span>Քայլի տևողություն<b></b></span>
    </div>
    <div class="velocity"><strong class="${cls}"></strong><span><i class="${cls}"></i></span></div>`;
  document.querySelector(".maps").append(box);
  return box;
});

function draw(t){
  const close=t>=427&&t<=432;
  const [x0,y0,scale]=close?[438,200,1550]:[328,201,41];
  const point=p=>[x0+(p.x-cornerX)*scale,y0-(p.z-cornerZ)*scale].join(" ");
  el("frame").value=t;
  el("coords").textContent="Քայլ "+t+" · "+tracks.before[t-start].ms+" մվ";
  el("info").textContent="Գծագիրը ցույց է տալիս "+(close?"շրջադարձը մոտիկից։ ":"վերջին հատվածը։ ")+
    "Գունավոր գիծը բոտի անցած ուղին է։ Լուսանկարները վերևում մնում են "+row().tick+"-րդ քայլի վրա։";
  sides.forEach((side,i)=>{
    const box=charts[i], find=s=>box.querySelector(s);
    const steps=tracks[side],f=steps[t-start];
    find(".wall").setAttribute("d",`M0 ${y0}H${x0}V0H480V234H0Z`);
    for(const [axis,x,y] of [["east",x0+9,22],["south",14,y0+23]]){
      find("."+axis).setAttribute("x",x);
      find("."+axis).setAttribute("y",y);
    }
    find(".plot").setAttribute("d","M"+cells.map(point).join("L"));
    find(".path").setAttribute("d","M"+steps.slice(0,t-start+1).map(point).join("L"));
    find(".dot").setAttribute("transform","translate("+point(f)+")");
    const measure=mm=>mm<1000?format(mm)+" մմ":format(mm/1000,3)+" մ";
    const values=[...f.gap.map(measure),f.dt+" մվ"];
    box.querySelectorAll(".values b").forEach((b,j)=>b.textContent=values[j]);
    find(".step").textContent=f.cursor===163?"Հասել է":f.speed===0?"Կանգնել է":"Շարժվում է";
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
    pic.alt=labels[i]+" · C5 · "+row().tick+"-րդ քայլ";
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
document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
select(choice);
