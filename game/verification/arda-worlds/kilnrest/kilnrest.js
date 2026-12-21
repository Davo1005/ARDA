"use strict";
const el=id=>document.getElementById(id);
const frame=el("frame"), menu=el("frames"), split=el("split");
const tabs=[...document.querySelectorAll("[data-set]")];
const sets=[
  ["Թասի ոսկե կարը","Համեմատիր թասի եզրն ու սլաքների տեղը։ Նեղ էկրանին պատկերը մեծացնելու կոճակը տեղափոխվել է ներքև։ Ընտրիր «Մինչև» կամ «Հետո», կամ քաշիր բաժանարար գիծը։",[]],
  ["Սերմից մինչև ծիլ","Բացիկները պահվել են հենց խաղից։ Նայիր թասի կապույտ եզրին ու ոսկե կարին։ Տեսարանն ավելի լավ զննելու համար սեղմիր «Խոշորացնել»։",[]],
  ["Շարժման հուշումը","Կարդա պատմության հաջորդ քայլն ու պատուհանի ներքևի հուշումը։ Ընտրիր «Մինչև» ու «Հետո»՝ համեմատելու համար։",[]]
];
const add=(section,folder,key,name,text,tall=false)=>sets[section][2].push({
  a:folder+"/before-"+key,b:folder+"/after-"+key,name,text,tall
});

const names={shard:"Բեկոր",paint:"Ոսկի",stamp:"Կնիք",repair:"Վերականգնում",grow:"Ծիլեր"};
const journals={closed:"Փակ",all:"Մատյան",walks:"Արահետներ",expanded:"Մեծ տեսք"};
for(const key of pictures){
  const parts=key.split(".")[0].split("-");
  if(parts[0]==="rotate"){
    const [,w,edge,j,z,state]=parts;
    const tip=j==="closed"?"Այժմ շարժման կոճակները երևում են պատկերի տակ։":
      w==="568"?"Մատյանն ու տեսարանը կողք կողքի են։":"Մեծացնելու կոճակը տեղավորվում է սլաքների երկու զույգերի միջև։";
    add(0,"story",key,w+" × 320 · "+journals[j]+" · "+names[state],tip+(edge==="1"?" Էկրանի աջ ու ձախ եզրերից ազատ է 44-ական պիքսել։":""));
  }else if(parts[0]==="fit"){
    const [,mode,w,j,z,state]=parts;
    add(0,"story",key,w+" · "+names[state]+" · "+journals[j]+" · "+mode+" "+z+"×",
      j==="expanded"?"Մեծ տեսքում կադրն անփոփոխ է։":"Նայիր հուշմանն ու կոճակներին։ Մատյանը կարելի է առանձին ոլորել։",w==="320");
  }else{
    const [mode,w,state,z,large]=parts;
    const label=mode+" · "+w+" · "+names[state];
    if(z){
      const tip=state==="repair"&&w==="1120"&&!large?"Պատկերը 61 պիքսելով կարճացել է։ Բացիկը պահել է ամբողջ նոր կադրը։":"Երկու տարբերակների բացիկներն այստեղ նույնն են։";
      add(1,"story",key,label+" · "+z+"×"+(large?" · Մեծ":""),tip,w==="320"&&!!large);
    }else add(0,"story",key,label,"Համեմատիր պատմության տեսարանը, կոճակները և շարժման հուշումը։",w==="320");
  }
}
for(const [key,name] of [["switchyard","Switchyard"],["cinder-library","Cinder Library"],["breakwater","Breakwater"]]){
  for(const w of key==="breakwater"?[1120]:[1120,320]){
    add(2,"panels",key+"-"+w+".jpg",name+" · "+w,
        w===320?"Հեռախոսի ուղղահայաց դասավորությունը պահպանվել է։":"Կադրի ու կոճակների տակ երևում է շարժման հուշումը։",w===320);
  }
}
for(const w of [1120,900])add(2,"checks",w+"-tray.jpg","Glaze Circuit · "+w,
    "Հուշումը տեսնելու համար այլևս պետք չէ պատուհանը "+(w===900?104:61)+" պիքսել ոլորել։");
function timing(){
  const engine=el("engine").value, phase=el("visit").value;
  const data=times[engine][phase];
  el("method").textContent=(engine==="canvas"?12:8)+" զույգ փորձերի միջնարժեքները մեկ համակարգչում։ Բոլոր թվերը միլիվայրկյաններով են։";
  const list=el("metrics");
  list.replaceChildren();
  for(const [i,label] of ["Մինչև հարցումը","Կադրի նկարում","Ընդհանուր ժամանակը"].entries()){
    const block=document.createElement("div");
    block.className="result";
    const name=document.createElement("strong");
    name.textContent=label;block.append(name);
    data[i].forEach((v,j)=>{
      const row=document.createElement("div"),bar=document.createElement("span"),value=document.createElement("b");
      row.className="time";
      bar.style.width=100*v/Math.max(...data[i])+"%";
      value.textContent=v.toFixed(2)+" մվ";
      row.append(j?"Հետո":"Մինչև",bar,value);
      block.append(row);
    });
    list.append(block);
  }
}
el("engine").onchange=el("visit").onchange=timing;
timing();
let section=0, near=false;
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
function draw(index,position=0){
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
function zoom(on){
  near=on;
  frame.classList.toggle("near",on);
  el("focus").textContent=on?"Ամբողջ կադրը":"Խոշորացնել";
}
function choose(s){
  section=s;
  const [heading,lead,list]=sets[s];
  el("location").textContent=s===2?"ARDA":"GLAZE CIRCUIT";
  el("title").textContent=heading;
  el("lead").textContent=lead;
  tabs.forEach((b,i)=>pressed(b,i===s));
  menu.replaceChildren(...list.map((item,i)=>new Option(item.name,String(i))));
  el("focus").hidden=s!==1;
  zoom(false);
  draw(0);
}
tabs.forEach((tab,i)=>tab.onclick=()=>choose(i));
menu.onchange=()=>draw(menu.selectedIndex,+split.value);
el("prev").onclick=()=>draw(menu.selectedIndex-1,+split.value);
el("next").onclick=()=>draw(menu.selectedIndex+1,+split.value);
for(const [id,value] of [["old",100],["half",50],["now",0]])el(id).onclick=()=>adjust(value);
split.oninput=()=>adjust(+split.value);
el("focus").onclick=()=>zoom(!near);
choose(0);
