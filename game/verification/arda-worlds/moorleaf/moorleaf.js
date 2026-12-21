"use strict";
const get=id=>document.getElementById(id);
const tabs=[...document.querySelectorAll("[data-set]")];
const modes=[...document.querySelectorAll("[data-mode]")];
const list=get("frames"), pictures=get("pictures"), marks=get("sectors");
function pressed(button,yes){button.setAttribute("aria-pressed",String(yes));}
function mode(value){
  const card=value==="original";
  pictures.hidden=card;
  get("note").hidden=card;
  get("postcard").hidden=!card;
  pressed(get("original"),card);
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
  get("series").textContent=["ԲԱՑԻԿՆԵՐ","ՃԱՄՓՈՐԴՈՒԹՅՈՒՆ","BREAKWATER"][current];
  get("note").textContent=row.note??
    "Շարժվելիս հետևիր առաջին շրջադարձին։ Փոխիր կադրերը՝ բոտի շարժումը համեմատելու համար։";
  get("measure").textContent=["ՄԱՏՅԱՆԻ ՈԼՈՐՈՒՄԸ · ՊԻՔՍԵԼ","ԱՄՐԱՑՎԱԾ ԲԱՑԻԿՆԵՐ","ՈՒՂՂՈՒԹՅՈՒՆԸ · ԱՍՏԻՃԱՆ"][current];
  get("result").textContent=row.size?row.size.join(" → "):"2 + 1";
  get("caption").textContent=current===2?
    "60 Հց հաճախությամբ ամենակտրուկ շրջադարձը մեկ կադրում 59,96°-ից իջավ 40°-ի։":
    current===1?"Breakwater → Switchyard":
    "320 × 568 · "+row.zoom+"× · "+row.stamp;
  get("original").hidden=current!==0;
  if(current===0){
    const src="collection/"+row.png;
    get("original-png").src=src;
    get("original-png").alt=row.stamp;
    get("download").href=src;
    get("seal").replaceChildren(marks.children[i].querySelector("svg").cloneNode(true));
    document.querySelector(".postmark h2").textContent=row.stamp;
    get("message").textContent=row.note;
  }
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
  if(n!==0 && pictures.hidden)mode("both");
  current=n;
  marks.hidden=n!==0;
  tabs.forEach((b,j)=>pressed(b,n===j));
  list.replaceChildren(...scenes[n].map((item,i)=>new Option(item.title,String(i))));
  display(n===0?2:0);
}
for(const [index,item] of scenes[0].entries()){
  const b=document.createElement("button");
  b.title=item.title+" · "+item.motif;
  b.setAttribute("aria-label",item.title);
  const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
  svg.setAttribute("viewBox","0 0 32 32");
  svg.setAttribute("aria-hidden","true");
  for(const [i,d] of item.paths.entries()){
    const path=document.createElementNS(svg.namespaceURI,"path");
    path.setAttribute("d",d);
    path.setAttribute("stroke",i?item.ink:"#fff5e1");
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
get("original").onclick=()=>mode("original");
mode("both");
series(0);
