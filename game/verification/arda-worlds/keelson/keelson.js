"use strict";
const el=id=>document.getElementById(id);
const format=(v,d=2)=>String(Number(v.toFixed(d))).replace(".",",");
const sides=["before","after"];
const labels=["Նախկին","Նոր"];
const {clocks,wall,radius,cells}=window.keelsonPath;
const shots=window.keelsonViews;
const captions=[
  "Բոտը դանդաղում է թեքահարթակի մոտ։ Մեկ քայլ հետո տարբերությունն ավելի նկատելի է։",
  "Նոր անցման ամենանեղ տեղում մինչև բախման սահմանը 42,74 մմ կա։",
  "Հին տարբերակում բոտը դիպչում է բազրիքին։ Նոր տարբերակում նույն պահին մնում է 54,46 մմ։",
  "Բոտն անցել է անկյունն ու շարունակում է դեպի աստիճանները։",
  "Շուկայից երևում է անկյան մյուս կողմը։ Հաջորդ քայլը տևում է 99 մվ։",
  "Մինչ հին բոտը դիպչում է բազրիքին, նորի համար դեռ 18,61 մմ տեղ կա։",
  "Այս փորձի ամենանեղ տեղում բոտի ու բախման սահմանի միջև 18,12 մմ կա։",
  "Երկու տարբերակներում էլ բոտն անցավ անկյունը։ Ժամանման ժամանակները համընկան։"
];
let mode="webgl",choice=2,timer;
const row=()=>shots[mode][choice];
const run=()=>clocks[row().clock];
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
      <circle class="impact" r="12"></circle>
      <path class="dot" d="${i?"M0 -7L7 0 0 7 -7 0Z":"M-6 0A6 6 0 1 0 6 0A6 6 0 1 0 -6 0"}"></path>
      <text class="east"></text>
    </svg>
    <div class="values">
      <span>Բացվածք<b></b></span>
      <span>Քայլի սկիզբ<b></b></span>
      <span>Տևողություն<b></b></span>
    </div>
    <div class="velocity"><strong class="${cls}"></strong><span><i class="${cls}"></i></span></div>`;
  document.querySelector(".maps").append(box);
  return box;
});


function draw(t){
  const {series,first}=run();
  const start=first-6;
  const i=t-start;
  const current=sides.map(side=>series[side][i]);
  const edgeX=wall.x+wall.w/2+radius;
  const edgeZ=wall.z-wall.d/2-radius;
  const dx=Math.max(...current.map(p=>Math.abs(p.x-edgeX)));
  const dz=Math.max(...current.map(p=>Math.abs(p.z-edgeZ)));
  const scale=Math.min(1430,206/Math.max(.1,dx),94/Math.max(.05,dz));
  const x=v=>240+(v-edgeX)*scale,z=v=>117-(v-edgeZ)*scale;
  const point=p=>[x(p.x),z(p.z)].join(" ");
  el("frame").min=start;
  el("frame").max=start+16;
  el("frame").value=t;
  el("coords").textContent=row().clock+" մվ · Քայլ "+t+" · "+current[0].ms+" մվ";
  el("info").textContent="Գծագրում "+t+"-րդ քայլի ավարտն է։ Երկու կողմի մասշտաբը նույնն է։ Լուսանկարներում "+row().tick+"-րդ քայլն է։";
  sides.forEach((side,j)=>{
    const box=charts[j],find=s=>box.querySelector(s);
    const f=current[j];
    find(".wall").setAttribute("d","M"+x(wall.x-wall.w/2-radius)+" 117H240V"+z(wall.z+wall.d/2+radius)+"H"+x(wall.x-wall.w/2-radius)+"Z");
    find(".east").textContent=scale>115?"40":"";
    find(".east").setAttribute("x",194);
    find(".east").setAttribute("y",46);
    find(".plot").setAttribute("d","M"+cells.map(point).join("L"));
    find(".path").setAttribute("d","M"+series[side].slice(0,i+1).map(point).join("L"));
    find(".dot").setAttribute("transform","translate("+point(f)+")");
    find(".impact").setAttribute("cx",x(f.x));
    find(".impact").setAttribute("cy",z(f.z));
    find(".impact").style.display=f.hit?"":"none";
    find(".step").textContent=f.hit?"Հպում":f.cursor<=75?"Մոտեցում":f.cursor===76?"Անկյուն":"Ելք";
    const values=[format(f.gap)+" մմ",(f.ms-f.dt)+" մվ",f.dt+" մվ"];
    box.querySelectorAll(".values b").forEach((b,k)=>b.textContent=values[k]);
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
  if(el("frame").value===el("frame").max)draw(Number(el("frame").min));
  el("play").textContent="Կանգնեցնել";
  timer=setInterval(()=>{
    const t=Number(el("frame").value)+1;
    draw(t);
    if(t===Number(el("frame").max))stop();
  },205);
};
document.querySelectorAll("[data-t]").forEach(b=>b.onclick=()=>{
  const t=Number(b.dataset.t),i=shots[mode].findIndex(p=>p.tick===t);
  select(i);
  draw(t);
  el("turn").scrollIntoView({block:"center"});
});
document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
select(choice);
