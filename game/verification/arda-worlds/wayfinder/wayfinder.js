"use strict";
const get=id=>document.getElementById(id);
const tabs=[...document.querySelectorAll("[data-set]")];
const modes=[...document.querySelectorAll("[data-mode]")];
const list=get("frames"), pictures=get("pictures"), marks=get("sectors");
const found=new Set();
let current=0, comparing=false;
function pressed(b,on){
  b.setAttribute("aria-pressed",String(on));
}
function mode(value){
  pictures.dataset.mode=value;
  modes.forEach(b=>pressed(b,b.dataset.mode===value));
}
function progress(){
  get("progress").textContent=found.size+" / "+scenes.length;
  for(const [i,b] of [...marks.children].entries())b.classList.toggle("found",found.has(i));
}
function display(index){
  const i=(index+scenes.length)%scenes.length;
  list.selectedIndex=i;
  const row=scenes[i], view=row.views[current];
  get("number").textContent=String(i+1).padStart(2,"0")+" / 24";
  get("series").textContent=tabs[current].textContent;
  get("title").textContent=row.title;
  get("walk").hidden=comparing;
  get("comparison").hidden=!comparing;
  get("compare").textContent=comparing?"Դեպի տեսարան":"Համեմատել կադրերը";
  get("compare").setAttribute("aria-expanded",String(comparing));
  for(const id of ["before","after","view"]){
    const image=get(id);
    image.alt=row.title+" · "+view.name+({before:" · նախկին տեսք",after:" · նոր տեսք",view:""})[id];
    image.src=id==="view"?view.photo:view[id];
  }
  get("place").textContent=view.name;
  get("note").textContent=view.note;
  get("find").hidden=current===1;
  const answers=get("answers");
  answers.hidden=current!==1;
  get("reply").textContent="";
  get("continue").hidden=true;
  answers.replaceChildren();
  if(current===1){
    const showAnswer=()=>{
      get("reply").textContent="Ճիշտ է։ "+row.detail;
      get("continue").hidden=false;
      for(const [n,b] of [...answers.children].entries()){
        pressed(b,n===row.answer);
        b.disabled=true;
      }
    };
    row.options.forEach((option,n)=>{
      const b=document.createElement("button");
      b.textContent=option;
      b.onclick=()=>{
        if(n!==row.answer){
          get("reply").textContent="Մի անգամ էլ նայիր նկարին։";
          return;
        }
        found.add(i);
        showAnswer();
        progress();
      };
      answers.append(b);
    });
    if(found.has(i))showAnswer();
  }
  Array.from(marks.children).forEach((b,j)=>pressed(b,j===i));
  progress();
}
function series(n){
  current=n;
  tabs.forEach((b,j)=>pressed(b,n===j));
  display(list.selectedIndex);
}
get("find").onclick=()=>series(1);
get("continue").onclick=()=>display(list.selectedIndex+1);
get("compare").onclick=()=>{
  comparing=!comparing;
  display(list.selectedIndex);
};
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
