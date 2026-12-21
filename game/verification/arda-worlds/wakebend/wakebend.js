"use strict";
const el=id=>document.getElementById(id);
const frame=el("frame"), menu=el("frames"), split=el("split");
const tabs=[...document.querySelectorAll("[data-set]")];
const sets=[
  ["Շրջադարձը փարոսի մոտ","Նայիր բոտի ուսերին։ Ընտրիր «Մինչև» ու «Հետո» կամ քաշիր բաժանարար գիծը։ Թիրախ գտնելուն պես բոտը նախկինի պես անմիջապես նշան է բռնում։",[]],
  ["Պատնեշի եզրը","Սպիտակով նշված է թիրախի տեսանելի մասը։ Համեմատիր C2-ի տեսադաշտը 12-րդ ու 15-րդ քայլերին։ Ծածկի բոլոր զույգերը նույնն են։",[]],
  ["Ջրատար քարշակը","Նույն պատմությունը ստեղնաշարով ու հպումով։ Երկու տարբերակներում էլ ստուգել ենք ճանապարհի բոլոր 19 կանգառները։",[]]
];
function add(n,folder,key,caption,label,tall=false){
  sets[n][2].push({name:label,text:caption,a:folder+"/before-"+key,b:folder+"/after-"+key,tall});
}
for(const mode of ["WebGL","Canvas"]){
  for(const t of [149,148,153,158,164,174,191,216,246]){
    const [a,b]=angles[t];
    const tip=t===149?"Մեկ քայլում բոտը շրջվում էր 87°։ Հիմա այն շրջվում է 6°։":a===b?
      "Այս պահին դիրքն ու ուղղությունը համընկնում են։":"Միևնույն պահին բոտը նույն կետում է։ Տարբերվում է միայն մարմնի ուղղությունը։";
    add(0,"turns",mode.toLowerCase()+"-"+t+".webp","Մինչև՝ "+a+"° · Հետո՝ "+b+"°։ "+tip,mode+" · A6 · "+t+" · "+(t/60).toFixed(2)+" վ");
  }
}
for(const key of covers){
  const [from,to,step,pose,t,edge]=key.split(".")[0].split("-");
  const detail=key.endsWith(".png");
  const view=pose==="ss"?"Կանգնած":step==="low"?"Կքանստած քայլք":"Կքանստած";
  const tip=from==="c2"&&pose==="ss"&&t==="15"?
    "Թիրախն ավելի շատ է երևում, բայց ուղիղ կրակոցը դիպչում է պատնեշին։":
    detail?"Ձախից հենց խաղի կադրն է, աջից՝ թիրախի տեսանելի մասը։":"Նույն տեսադաշտն է երկու թողարկումներում։";
  const label=(from+" → "+to).toUpperCase()+" · "+view+" · "+(edge?.startsWith("edge")?edge.slice(4)+" px":t)+(detail?" · 4×":"");
  add(1,"cover",key,tip,label);
}
const stops={locker:"Փրկօղակը",snare:"Կեռիկը",hoist:"Վերամբարձը",trap:"Թակարդը",pump:"Պոմպը",water:"Ջուրը",clear:"Ավարտը"};
for(const w of [1120,320]){
  for(const [id,name] of Object.entries(stops)){
    add(2,"story","sounding-"+w+"-"+id+".jpg","Խաղում ընտրիր «Follow the sand»։ Փորձիր երկու ուղղություններով անցնել քարշակի ու պահարանի միջև։",
        w+" · "+(w===320?"Հպում":"Ստեղնաշար")+" · "+name,w===320);
  }
}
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
  el("location").textContent="BREAKWATER";
  el("title").textContent=heading;
  el("lead").textContent=lead;
  tabs.forEach((b,i)=>pressed(b,i===s));
  menu.replaceChildren(...list.map((item,i)=>new Option(item.name,String(i))));
  el("focus").hidden=s!==0;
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
