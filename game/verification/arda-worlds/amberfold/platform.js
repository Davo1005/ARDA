"use strict";
const el=id=>document.getElementById(id);
const frame=el("frame"), menu=el("frames"), split=el("split");
const tabs=[...document.querySelectorAll("[data-set]")];
const sets=[
 ["Չորրորդ ծաղկաթերթը","ԱԲ-ն ջնջել է վերջին գնացքի ժամը։ Կայարանի աշխատողները բանալու վրա ծաղիկ են փորագրել։ Ո՞ր գույնի ծաղկաթերթն է մնացել սարքի ճանկերում։",[]],
 ["Բանալու գույնը","Քաշիր գիծը և համեմատիր թուլացած թերթիկը սարքի կողքի լույսերի հետ։ Նախկին պատկերը ձախում է։",[]],
 ["Մինչև վերջին գնացքը","Կադրերն ու բացիկները պահվել են խաղում՝ հեռախոսի և համակարգչի էկրանների չափերով։",[]]
];
function add(n,folder,key,caption,label,tall=false){
  sets[n][2].push({name:label,text:caption,a:folder+"/before-"+key,b:folder+"/after-"+key,tall});
}
for(const [mode,label] of [["webgl","WebGL"],["canvas","Canvas"],["smooth","Հարթեցում"]]){
  for(const w of mode==="smooth"?[320]:[320,1120]){
    for(const z of [2,1])add(1,"marks",[w,mode,z].join("-")+".webp",
      "Ճանկերի մեջ մնացած թերթիկը նարնջագույն է։ Կապույտ ատամները սարքինն են։",[label,z+"×",w].join(" · "));
    if(mode==="smooth")continue;
    for(const [step,name] of [["captive-2","Բանալին"],["teeth-2","Հուշում"],["ticket-2","Տոմս"],["sent-2","Ազդանշան"],["captive-1","Բանալին"],["teeth-1","Հուշում"]]){
      for(const card of (/captive|teeth/.test(step)?[false,true]:[false])){
        add(2,"story",[mode,w,step].join("-")+(card?".png":".jpg"),
          card?"Պահված բացիկը։":w===320?"Հպումները նմանակված են Chrome-ում։":"Ստեղնաշարով անցած երթուղին։",
          [name,step.at(-1)+"×",card?"բացիկ":"խաղ",w,label].join(" · "),w===320&&!card);
      }
    }
  }
}
["Սարքի թևը","Կայարանի ժամացույցը","Ժամացույցի արձագանքը"].forEach((label,i)=>
  add(1,"marks","atlas-"+i+".webp",i===1?"Կայարանի ժամացույցի պատկերը պահպանվել է։":"Ատլասի նույն դիտակետը՝ առաջ և հետո։","Ատլաս · "+label));
let section=0,near=false,step=0;
const pressed=(b,on)=>b.setAttribute("aria-pressed",String(on));
function adjust(value){
  split.value=value;
  frame.style.setProperty("--slice",value+"%");
  frame.classList.toggle("single",value===0||value===100);
  pressed(el("old"),value===100);
  pressed(el("half"),value>0&&value<100);
  pressed(el("now"),value===0);
  split.setAttribute("aria-valuetext","Նախկին տեսք՝ "+value+"%");
}
function draw(index,position=50){
  const list=sets[section][2];
  const i=(index+list.length)%list.length;
  menu.selectedIndex=i;
  const row=list[i];
  document.querySelector("main").classList.toggle("tall",row.tall);
  el("number").textContent=(i+1)+" / "+list.length;
  el("before").src=row.a;
  el("after").src=row.b;
  el("before").alt=row.name+" · նախկին";
  el("after").alt=row.name+" · նոր";
  el("caption").textContent=row.text;
  adjust(position);
}
function play(next){
  step=next;
  const [image,label,left,right,caption]=[
    ["marks/after-320-webgl-2.webp","Փորագրված ծաղիկը","Կապույտ","Նարնջագույն","Փնտրիր մյուս երեքից անջատված թերթիկը։"],
    ["story/after-webgl-320-teeth-2.jpg","Տեսարան սարքից","Նորից նայել","Նարնջագույն","Կապույտ գծերը սարքի ատամներն են։ Նորից նայիր ծաղկին։"],
    ["story/after-webgl-320-ticket-2.jpg","Տոմս","Նորից խաղալ","Համեմատել","Ճիշտ է։ Կայարանի աշխատողները նույն ծաղիկը դաջել են տոմսի վրա։"]
  ][step];
  el("before").src=el("after").src=image;
  el("after").alt=label;
  el("before").alt="";
  el("left").textContent=left;
  el("right").textContent=right;
  el("caption").textContent=caption;
  document.querySelector("main").classList.toggle("tall",step!==0);
  frame.classList.toggle("near",step===0);
  adjust(0);
}
function zoom(on){
  near=on;frame.classList.toggle("near",on);
  el("focus").textContent=on?"Ամբողջ կադրը":"Խոշորացնել";
}
function choose(s){
  section=s;
  const [heading,lead,list]=sets[s];
  el("location").textContent="ROSEVAULT";
  el("title").textContent=heading;
  el("lead").textContent=lead;
  tabs.forEach((b,i)=>pressed(b,i===s));
  for(const name of ["strip","actions"])document.querySelector("."+name).hidden=s===0;
  document.querySelector(".quiz").hidden=s!==0;
  split.hidden=s===0;
  menu.replaceChildren(...list.map((item,i)=>new Option(item.name,String(i))));
  el("focus").hidden=s!==1;
  zoom(s===1);
  if(s)draw(0);else play(0);
}
tabs.forEach((tab,i)=>tab.onclick=()=>choose(i));
menu.onchange=()=>draw(menu.selectedIndex);
el("prev").onclick=()=>draw(menu.selectedIndex-1);
el("next").onclick=()=>draw(menu.selectedIndex+1);
for(const [id,value] of [["old",100],["half",50],["now",0]])el(id).onclick=()=>adjust(value);
split.oninput=()=>adjust(+split.value);
el("focus").onclick=()=>zoom(!near);
el("left").onclick=()=>play(step?0:1);
el("right").onclick=()=>step===2?choose(1):play(2);
el("reset").onclick=()=>choose(0);
choose(0);
const cyan=el("cyan"),amber=el("amber"),leg=el("leg");
for(let n=1;n<=8;n++){
  cyan.add(new Option("C"+n,n-1));
  amber.add(new Option("A"+n,n-1));
}
amber.value=6;
function race(){
  const c=+cyan.value,a=+amber.value,l=+leg.value;
  const pane=el("race");
  pane.replaceChildren();
  for(const [label,get] of [
    ["Առաջին տեսանելիություն",r=>r.contacts[l][c][a]],
    ["C"+(c+1)+" · հարթակ",r=>r.deck[0][c][l]],
    ["A"+(a+1)+" · հարթակ",r=>r.deck[1][a][1-l]]
  ]){
    const [x,y]=races.map(get);
    const scale=100/Math.max(480,x,y);
    const line=document.createElement("div");
    line.className="measure";
    line.textContent=label+" · "+(x/60).toFixed(3)+" → "+(y/60).toFixed(3)+" վ";
    const track=document.createElement("div");
    track.className="track";
    track.style.setProperty("--prior",x*scale+"%");
    track.style.setProperty("--new",y*scale+"%");
    track.setAttribute("aria-hidden","true");
    line.appendChild(track);pane.appendChild(line);
  }
}
for(const picker of [cyan,amber,leg])picker.onchange=race;
race();
