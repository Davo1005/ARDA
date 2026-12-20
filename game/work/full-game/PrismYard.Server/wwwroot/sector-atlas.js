import {sectors} from "./assets/sector-profiles.js";
import {atlasViews} from "./assets/sector-atlas/views.js";

// The two bookends are recorded at the same camera position. Only the active
// pair is requested, even when the journal opens on a different sector.
export function connectSectorAtlas({openButton, currentWorld, canVisit, travel}) {
  const el=id=>document.getElementById("atlas-"+id);
  const panel=document.getElementById("sector-atlas");
  const select=el("world"), slider=el("range"), photo=el("photo");
  const then=el("old"), now=el("new"), status=el("status");
  const angles=["front","crew","machine"];
  let angle=0, ticket=0;
  for(const key of Object.keys(atlasViews))select.add(new Option(sectors[key].name,key));

  function split(value){
    slider.value=value;
    photo.classList.toggle('atlas-whole',value===0||value===100);
    photo.style.setProperty("--then",value+"%");
    slider.setAttribute("aria-valuetext",value+"% then, "+(100-value)+"% now");
    for(const [id,n] of [["then",100],["split",50],["now",0]]){
      el(id).setAttribute("aria-pressed",String(n===value));
    }
  }
  async function display(){
    const request=++ticket;
    const key=select.value,entry=atlasViews[key],name=sectors[key].name;
    const [title,clue]=entry.views[angle];
    el("count").textContent=entry.number+" / "+select.length;
    angles.forEach((id,i)=>el(id).setAttribute("aria-pressed",String(i===angle)));
    el("visit").hidden=!canVisit(key);
    const label=document.createElement("strong");
    label.textContent=title;
    el("note").replaceChildren(label,document.createTextNode(clue));
    const base="./assets/sector-atlas/"+entry.number+"-"+angles[angle]+"-";
    status.hidden=false;
    status.textContent="Loading photographs…";
    photo.classList.add("atlas-loading");
    then.alt=name+", "+title+" before the front line";
    now.alt=name+", "+title+" today";
    then.src=base+"then.webp";
    now.src=base+"now.webp";
    try{
      await Promise.all([then.decode(),now.decode()]);
      if(ticket!==request)return;
      status.hidden=true;
      photo.classList.remove("atlas-loading");
    }catch{
      if(ticket===request)status.textContent="Photographs unavailable. Try another angle.";
    }
  }
  function step(delta){
    select.selectedIndex=(select.selectedIndex+delta+select.length)%select.length;
    display();
  }
  el("prev").onclick=()=>step(-1);
  el("next").onclick=()=>step(1);
  select.onchange=display;
  angles.forEach((id,i)=>el(id).onclick=()=>{angle=i;display();});
  el("then").onclick=()=>split(100);
  el("now").onclick=()=>split(0);
  el("split").onclick=()=>split(50);
  slider.oninput=()=>split(slider.valueAsNumber);
  openButton.onclick=()=>{
    const key=currentWorld();
    if(!atlasViews[key] || panel.open)return;
    select.value=key;
    angle=0;
    split(50);
    panel.showModal();
    panel.scrollTop=0;
    display();
  };
  panel.addEventListener("keydown",event=>event.stopPropagation());
  panel.addEventListener("cancel",event=>event.stopPropagation());
  el("close").onclick=()=>panel.close();
  el("visit").onclick=()=>{
    if(!canVisit(select.value))return;
    panel.close();
    travel(select.value,"atlas-"+angles[angle]);
  };
  return {dismiss(){if(panel.open)panel.close();}};
}
