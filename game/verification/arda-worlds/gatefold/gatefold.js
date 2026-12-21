"use strict";
const get=id=>document.getElementById(id);
const tabs=[...document.querySelectorAll("[data-set]")];
const modes=[...document.querySelectorAll("[data-mode]")];
const list=get("frames"), pictures=get("pictures"), marks=get("sectors");
let current=0, stop=0;
function pressed(b,on){
  b.setAttribute("aria-pressed",String(on));
}
function mode(value){
  pictures.dataset.mode=value;
  modes.forEach(b=>pressed(b,b.dataset.mode===value));
}
const stops=[...document.querySelectorAll("[data-stop]")];
const slider=get("distance");
const pathText=points=>"M"+points.map(p=>p.join(",")).join("L");
const at=([x,y])=>"translate("+x+" "+y+")";
function draw(row){
  const route=row.routes[stop],points=route.points;
  const xs=points.map(p=>p[0]),zs=points.map(p=>p[1]);
  const x0=Math.min(...xs),x1=Math.max(...xs),z0=Math.min(...zs),z1=Math.max(...zs);
  const factor=Math.min(342/Math.max(3,x1-x0),236/Math.max(3,z1-z0));
  const plot=([x,z])=>[220+(x-(x0+x1)/2)*factor,160-(z-(z0+z1)/2)*factor];
  const walls=get("walls");
  walls.replaceChildren();
  for(const [x,z,w,d] of row.obstacles){
    const [left,top]=plot([x-w/2,z+d/2]);
    if(left>440 || top>320 || left+w*factor<0 || top+d*factor<0)continue;
    const r=document.createElementNS(walls.namespaceURI,"rect");
    for(const [k,v] of Object.entries({x:left,y:top,width:w*factor,height:d*factor,rx:1.5}))r.setAttribute(k,v);
    walls.append(r);
  }
  const line=points.map(plot);
  get("path").setAttribute("d",pathText(line));
  get("start").setAttribute("transform",at(line[0]));
  get("target").setAttribute("transform",at(line.at(-1)));
  get("place").textContent=route.name;
  get("view").src=route.photo;
  get("view").alt=row.name+" · "+route.name;
  get("description").textContent=route.note;
  stops.forEach((b,j)=>pressed(b,j===stop));
  slider.value="0";
  const lengths=line.slice(1).map(([x,y],i)=>Math.hypot(x-line[i][0],y-line[i][1]));
  const total=lengths.reduce((a,b)=>a+b);
  slider.oninput=()=>{
    const fraction=Number(slider.value)/Number(slider.max);
    let remaining=total*fraction, i=0;
    while(i<lengths.length-1 && remaining>=lengths[i])remaining-=lengths[i++];
    const [x,y]=line[i],dx=line[i+1][0]-x,dy=line[i+1][1]-y;
    const f=remaining/lengths[i];
    const pos=[x+dx*f,y+dy*f];
    const angle=(Math.atan2(dx,-dy)*180/Math.PI+360)%360;
    const heading=["N","NE","E","SE","S","SW","W","NW"][Math.round(angle/45)%8];
    get("track").setAttribute("d",pathText([...line.slice(0,i+1),pos]));
    get("marker").setAttribute("transform",at(pos)+" rotate("+angle+")");
    get("heading").textContent=fraction===1?"Հասար տեղ":heading+" · "+Math.round(angle)%360+"°";
    const reading=(fraction*route.metres).toFixed(1)+" / "+route.metres.toFixed(1)+" մ";
    get("reading").textContent=reading;
    slider.setAttribute("aria-valuetext",reading);
  };
  slider.oninput();
}
function display(index){
  const i=(index+scenes.length)%scenes.length;
  list.selectedIndex=i;
  const row=scenes[i];
  get("number").textContent=String(i+1).padStart(2,"0")+" / 24";
  get("series").textContent=tabs[current].textContent;
  get("title").textContent=row.name;
  get("note").textContent=row.note;
  get("walk").hidden=current!==0;
  get("comparison").hidden=current===0;
  if(current===0)draw(row);
  else{
    pictures.classList.toggle("desktop",current===2);
    for(const side of ["before","after"]){
      const img=get(side);
      img.alt=row.name+(side==="before"?" · նախկին մուտք":" · նոր մուտք");
      img.src=(current===1?"touch/":"story/")+side+"-"+row.slug+".jpg";
    }
  }
  Array.from(marks.children).forEach((b,j)=>pressed(b,j===i));
}
function series(n){
  current=n;
  tabs.forEach((b,j)=>pressed(b,n===j));
  display(list.selectedIndex);
}
stops.forEach((b,j)=>b.onclick=()=>{
  stop=j;
  draw(scenes[list.selectedIndex]);
});
get("home").onclick=()=>{slider.value=0;slider.oninput();};
get("end").onclick=()=>{slider.value=slider.max;slider.oninput();};
list.replaceChildren(...scenes.map((item,i)=>new Option(item.name,String(i))));
list.selectedIndex=18;
for(const [index,item] of scenes.entries()){
  const b=document.createElement("button");
  b.title=item.name;
  b.setAttribute("aria-label",item.name);
  const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
  svg.setAttribute("viewBox","0 0 44 44");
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
