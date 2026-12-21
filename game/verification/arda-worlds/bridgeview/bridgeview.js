"use strict";
const get=id=>document.getElementById(id);
const tabs=[...document.querySelectorAll("[data-set]")];
const modes=[...document.querySelectorAll("[data-mode]")];
const directions=[...document.querySelectorAll("[data-dir]")];
const list=get("frames"), pictures=get("pictures"), marks=get("sectors");
const names=["Մոտեցում","Վերելք","Կամրջի սկիզբ","Կամրջի կենտրոն","Կամրջի վերջ","Վայրէջք","Մյուս կողմը"];
const steps=names.map((name,i)=>{
  const button=document.createElement("button");
  button.setAttribute("aria-label",name);
  button.title=name;
  const thumb=new Image();
  thumb.alt="";
  button.append(thumb);
  button.onclick=()=>showStep(i);
  button.onkeydown=e=>{
    const target={ArrowLeft:i-1,ArrowRight:i+1,Home:0,End:names.length-1}[e.key];
    if(target===undefined)return;
    e.preventDefault();
    showStep(Math.max(0,Math.min(names.length-1,target)));
    steps[position].focus();
  };
  get("steps").append(button);
  return button;
});
function pressed(b,on){b.setAttribute("aria-pressed",String(on));}
function mode(value){
  pictures.dataset.mode=value;
  modes.forEach(b=>pressed(b,b.dataset.mode===value));
}
const metres=n=>Number(n.toFixed(2)).toString().replace(".",",")+" մ";
let current=0, direction=0, position=0;
function showStep(i){
  const row=scenes[list.selectedIndex], frames=row.route[direction], step=frames[i];
  position=i;
  steps.forEach((b,j)=>pressed(b,j===i));
  get("view").src="walk/"+step.file;
  get("view").alt=row.title+" · "+names[i]+" · "+directions[direction].textContent;
  get("position").textContent=(i+1)+" / 7";
  get("place").textContent=names[i];
  get("distance").textContent=metres(step.distance)+" / "+metres(frames[6].distance);
  get("height").textContent=metres(step.y);
  const x=10+540*step.distance/frames[6].distance,y=65-36*step.y;
  get("stem").setAttribute("d","M"+x+" "+y+"V72");
  get("marker").style.left=x/5.6+"%";
  get("marker").style.top=y/.78+"%";
}
function showWalk(row){
  const frames=row.route[direction];
  directions.forEach((b,j)=>pressed(b,j===direction));
  steps.forEach((b,j)=>b.firstChild.src="walk/"+frames[j].file);
  const path=row.surface[direction].map(([x,h],i)=>
    (i?"L":"M")+(10+540*x/frames[6].distance)+" "+(65-36*h)).join("");
  get("line").setAttribute("d",path);
  get("slope").setAttribute("d",path+"V78H10Z");
  showStep(position);
}
function display(index){
  const i=(index+scenes.length)%scenes.length,row=scenes[i];
  list.selectedIndex=i;
  get("title").textContent=row.title;
  get("number").textContent=String(i+1).padStart(2,"0")+" / "+scenes.length;
  get("series").textContent=["ԵՐԹՈՒՂԻ","ՀԵՌԱԽՈՍ · 320 × 568","ՀԱՄԱԿԱՐԳԻՉ · 1120 × 790"][current];
  get("note").textContent=row.notes[current===0?direction:current-1];
  get("measure").textContent=["ԿԱՄՐՋԻ ԲԱՐՁՐՈՒԹՅՈՒՆԸ","ՏԵՍԱՐԱՆԻ ԲԱՐՁՐՈՒԹՅՈՒՆԸ","ՈԼՈՐՄԱՆ ՉԱՓԸ"][current];
  get("result").textContent=current===0?metres(row.height):row.changes[current-1].join(" → ")+" px";
  get("caption").textContent=[
    "Ընտրիր փոքր նկարներից մեկը կամ դրանց վրա սեղմիր ← և →։ Դիտիր նաև հակառակ ափից։",
    "Համեմատիր տեսարանը կոճակների տակ։ Կողքի պատսպարանը գտնելու համար ընտրիր 1× կամ Cover view։",
    "Հակառակ կողմից նայիր պատկերի ներքևի եզրին։ Շարժման հուշումն ամբողջությամբ երևում է։"
  ][current];
  if(current===0)showWalk(row);
  else{
    pictures.classList.toggle("wide",current===2);
    for(const id of ["before","after"]){
      const image=get(id);
      image.alt=row.title+(id==="before"?" · նախկին տեսք":" · նոր տեսք");
      image.src=(current===1?"touch/":"keys/")+id+"-"+row.slug+".jpg";
    }
  }
  Array.from(marks.children).forEach((b,j)=>pressed(b,j===i));
}
function series(n){
  current=n;
  get("walk").hidden=n!==0;
  get("comparison").hidden=n===0;
  if(n)direction=n-1;
  tabs.forEach((b,j)=>pressed(b,n===j));
  display(list.selectedIndex);
}
directions.forEach((b,i)=>b.onclick=()=>{
  direction=i;
  position=0;
  display(list.selectedIndex);
});
list.replaceChildren(...scenes.map((item,i)=>new Option(item.title,String(i))));
list.selectedIndex=2;
for(const [index,item] of scenes.entries()){
  const b=document.createElement("button");
  b.title=item.title;
  b.setAttribute("aria-label",item.title);
  const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
  svg.setAttribute("viewBox","0 0 32 32");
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
