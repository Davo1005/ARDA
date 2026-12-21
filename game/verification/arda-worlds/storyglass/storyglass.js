"use strict";
const get=id=>document.getElementById(id);
const tabs=[...document.querySelectorAll("[data-set]")];
const modes=[...document.querySelectorAll("[data-mode]")];
const list=get("frames"), pictures=get("pictures"), marks=get("sectors");
let current=0, old=false, chosen=null;
function pressed(b,on){
  b.setAttribute("aria-pressed",String(on));
}
function mode(value){
  pictures.dataset.mode=value;
  modes.forEach(b=>pressed(b,b.dataset.mode===value));
}
const branch=get("branch"), visits=new Set();
const entrances=scenes.map((r,i)=>r.doors?i:-1).filter(i=>i>=0);
let building=entrances[0],step=1,previous=8;

function action(parent,label,fn,sub){
  const button=document.createElement("button");
  button.textContent=label;
  if(sub && sub!==label){
    const span=document.createElement("span");
    span.textContent=sub;
    button.append(span);
  }
  button.onclick=fn;
  parent.append(button);
  return button;
}

function story(focus=false){
  const sector=scenes[list.selectedIndex], route=sector.stories[branch.selectedIndex];
  const panel=chosen===null?route.start:route.options[chosen];
  const title=sector.name+" · "+panel.title;
  get("panel").src=old?panel.before:panel.after;
  get("panel").alt=title+(old?" · նախկին տեսք":" · նոր տեսք");
  pressed(get("swap"),old);
  get("swap").textContent=old?"Հետո":"Մինչև";
  get("launch").textContent=(old?"Մինչև":"Հետո")+"  /  "+route.label+"  /  "+panel.title;
  get("chapter").textContent=chosen===null?"01  /  Ընտրիր քայլը":"02  /  "+panel.hy;
  get("count").textContent=visits.size+" / 66";
  get("clue").textContent=panel.body;
  const choices=get("actions");
  choices.replaceChildren();
  if(chosen===null){
    route.options.forEach((value,i)=>action(choices,value.hy,()=>{
      chosen=i;
      visits.add([sector.slug,route.branch,i].join("/"));
      story(true);
    },value.label));
  }else{
    action(choices,"← Կրկին ընտրել",()=>{chosen=null;story(true);});
    action(choices,"Հաջորդ պատմությունը →",()=>{
      chosen=null;
      if(branch.selectedIndex+1<sector.stories.length){
        branch.selectedIndex++;
        story(true);
      }else{
        display(list.selectedIndex+1);
        choices.firstElementChild.focus({preventScroll:true});
      }
    });
  }
  if(focus)choices.firstElementChild.focus({preventScroll:true});
}
get("swap").onclick=()=>{old=!old;story();};
branch.onchange=()=>{chosen=null;story();};

function doors(){
  const scene=scenes[building];
  get("title").textContent=scene.name;
  get("number").textContent=(entrances.indexOf(building)+1)+" / 2";
  get("note").textContent=scene.note;
  get("door").src=scene.doors[step];
  get("door").alt=scene.name+" · "+get("steps").children[step].textContent;
  get("direction").textContent=step===0?"Նույն դիրքից նախկինում պատն էր երևում։":
    (building===entrances[0]?"Արևելք նայիր ու քայլիր ուղիղ։ Դուռը 12 մետր հեռու է։":
      "Նայիր հարավ-արևմուտք։ Մոտ 10,8 մետր ուղիղ քայլելուց հետո կհասնես դռանը։");
  [...get("steps").children].forEach((b,j)=>pressed(b,j===step));
  [...get("buildings").children].forEach((b,j)=>pressed(b,building===entrances[j]));
}
for(const i of entrances)action(get("buildings"),scenes[i].name,()=>{building=i;doors();});
["Նախկինում","Մուտք","Ճանապարհին","Շեմին","Դրսում"].forEach((label,i)=>{
  action(get("steps"),label,()=>{step=i;doors();});
});

function display(index){
  const i=(index+scenes.length)%scenes.length;
  list.selectedIndex=i;
  const sector=scenes[i];
  get("number").textContent=String(i+1).padStart(2,"0")+" / 24";
  get("title").textContent=sector.name;
  get("note").textContent=sector.note;
  if(i!==previous || branch.options.length===0){
    chosen=null;
    branch.replaceChildren(...sector.stories.map((r,j)=>new Option(r.hy,String(j))));
    branch.selectedIndex=0;
  }
  previous=i;
  if(current===0)story();
  if(current===1){
    for(const side of ["before","after"]){
      const img=get(side);
      img.alt=sector.name+(side==="before"?" · նախկին մատյան":" · նոր մատյան");
      img.src=sector.journal[side];
    }
  }
  [...marks.children].forEach((b,j)=>pressed(b,j===i));
}
function series(n){
  current=n;
  tabs.forEach((b,j)=>pressed(b,n===j));
  get("series").textContent=tabs[n].textContent;
  get("story").hidden=n!==0;
  get("comparison").hidden=n!==1;
  get("doors").hidden=n!==2;
  list.parentElement.hidden=marks.hidden=n===2;
  if(n===2)doors();
  else display(list.selectedIndex);
}
list.replaceChildren(...scenes.map((item,i)=>new Option(item.name,String(i))));
list.selectedIndex=8;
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
