"use strict";
const el=id=>document.getElementById(id);
const format=(v,d=2)=>String(Number(v.toFixed(d))).replace(".",",");
const sides=["before","after"];
const labels=["Նախկին","Նոր"];
const {tracks,walls,radius,cells,lines}=window.windlassPath;
const shots=window.windlassViews;
const start=tracks.before[0].t;
const captions=[
  "Մինչև այս պահը բոտերի շարժումները համընկնում են։",
  "Հինգ միլիվայրկյանում բոտերի դիրքերն արդեն մի փոքր տարբերվում են։",
  "Նոր տարբերակում բոտն ավելի մոտ է շրջադարձին ու հիմա է արգելակում։",
  "Նոր տարբերակում C5-ն արդեն շրջվել է։ Նախկինում դեռ մոտենում էր անկյանը։",
  "Երկու բոտերն էլ շրջվել են։ Նոր տարբերակում C5-ն ավելի մոտ է ելքին։",
  "Ուղին տանում է դեպի թեքահարթակ։",
  "Թեքահարթակի վրա բոտերն անցնում են նույն կետերով՝ տարբեր արագությամբ։",
  "Աստիճանների մոտ C5-ն արդեն թեքվել է։ Նախկին դիրքը մոտ 1,46 մ հեռու է։"
];
const quarters=["Մուտք","Անկյուն","Ելք","Վերելքի սկիզբ","Ստորին լանջ","Միջին լանջ","Վերին լանջ","Հարթակ","Թեքում","Անցուղի","Աստիճաններ","Վերջին վերելք"];
lines.forEach((line,i)=>{
  const group=document.createElement("div");
  const label=document.createElement("span"),bar=document.createElement("i"),value=document.createElement("b");
  label.textContent=quarters[i];
  value.textContent=format(line.savedMs,1)+" մվ";
  bar.style.width=(line.savedMs/345*100)+"%";
  group.append(label,bar,value);
  group.title=line.axis.toUpperCase()+" = "+format(line.coordinate)+" մ";
  el("gains").append(group);
});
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
      <text class="east"></text>
    </svg>
    <div class="values">
      <span>Մինչև պատը<b></b></span>
      <span>Մինչև կետը<b></b></span>
      <span>Քայլ<b></b></span>
    </div>
    <div class="velocity"><strong class="${cls}"></strong><span><i class="${cls}"></i></span></div>`;
  document.querySelector(".maps").append(box);
  return box;
});

function draw(t){
  const index=t-start;
  const last=t>=390;
  const zoom=t>=203&&t<=218;
  const points=sides.map(side=>tracks[side][index]);
  const xCentre=(points[0].x+points[1].x)/2;
  const zCentre=(points[0].z+points[1].z)/2;
  const [cx,cz,scale]=zoom?[11.79,3.57,260]:last?[22.22,15.52,94]:[xCentre,zCentre,60];
  const x=v=>240+(v-cx)*scale,z=v=>117-(v-cz)*scale;
  const point=p=>[x(p.x),z(p.z)].join(" ");
  el("frame").value=t;
  el("coords").textContent="Քայլ "+t+" · "+points[0].ms+" մվ";
  el("info").textContent="Գծագրում պատկերված է "+(zoom?"40-րդ պատի անկյունը։ ":last?"աստիճանների մուտքը։ ":"թեքահարթակի ուղին։ ")+
    "Լուսանկարները ցույց են տալիս "+row().tick+"-րդ քայլը։";
  sides.forEach((side,i)=>{
    const box=charts[i],find=s=>box.querySelector(s),f=points[i];
    const wall=Object.values(walls).map(w=>{
      const u=w.w/2+radius,v=w.d/2+radius;
      return "M"+x(w.x-u)+" "+z(w.z+v)+"H"+x(w.x+u)+"V"+z(w.z-v)+"H"+x(w.x-u)+"Z";
    });
    find(".wall").setAttribute("d",wall.join(""));
    find(".east").textContent=zoom?"40":last?"20":"";
    find(".east").setAttribute("x",zoom?20:240);
    find(".east").setAttribute("y",zoom?30:217);
    find(".plot").setAttribute("d","M"+cells.slice(70,154).map(point).join("L"));
    find(".path").setAttribute("d","M"+tracks[side].slice(0,index+1).map(point).join("L"));
    find(".dot").setAttribute("transform","translate("+point(f)+")");
    const measure=mm=>mm<1000?format(mm)+" մմ":format(mm/1000,3)+" մ";
    const destination=cells[f.cursor];
    const values=[measure(Math.min(...f.gap)),measure(1000*Math.hypot(f.x-destination.x,f.z-destination.z)),f.dt+" մվ"];
    box.querySelectorAll(".values b").forEach((b,j)=>b.textContent=values[j]);
    find(".step").textContent="Կետ "+f.cursor;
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
