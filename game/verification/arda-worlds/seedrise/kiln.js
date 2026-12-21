"use strict";
const el=id=>document.getElementById(id);
const frame=el("frame"), menu=el("frames"), split=el("split");
const tabs=[...document.querySelectorAll("[data-set]")];
const sets=[
  ["GLAZE CIRCUIT","Սերմերի թասը","ԱԲ-ն մերժեց ճաքած թասը։ Արհեստավորներն այն նորոգեցին ոսկով։ Շարժիր բաժանարարը՝ ձախում հին տեսքն է, աջում՝ նոր։ Փորձիր ցանել սերմերը։",[]],
  ["GLAZE CIRCUIT","Արհեստանոցի բացիկները","Բացիկները պահվել են հենց խաղից։ Համեմատիր նորոգված թասը ցանքից առաջ ու հետո՝ սովորական կամ ընդլայնված տեսքով։",[]],
  ["DYER’S CUT","Կուժի նշանը","Բաց օրագրում համեմատիր կուժի ներքևի ոսկե օղակն ու պատուհանի եզրը։ Նայիր նաև քայլարշավներին ու պահված բացիկներին։",[]]
];
for(const side of ["repair","grow"])
  for(const [backend,label] of [["webgl","WebGL"],["smooth","288 px"],["canvas","Canvas"]])
    for(const zoom of [1,2])for(const [angle,word] of [["centre","ուղիղ"],["left","ձախ"],["right","աջ"]]){
      const key=[backend,side,zoom,angle].join("-")+".webp";
      sets[0][3].push({name:[side==="repair"?"Դիմացից":"Հետևից",word,zoom+"×",label].join(" · "),
        a:"views/before-"+key,b:"views/joined-"+key,c:"views/grown-"+key,
        text:"Այս համեմատության համար տեսախցիկը պահել ենք տեղում։ Խաղում ցանքից հետո թասը տեսնում ես մյուս կողմից։"});
    }
for(const backend of ["webgl","canvas"])for(const w of [320,1120])for(const side of ["repair","grow"])
  for(const variant of ["","-1","-2","-1-large","-2-large"]){
    const key=[backend,w,side].join("-")+variant+(variant?".png":".jpg");
    const info=variant?variant[1]+"×"+(variant.endsWith("large")?" ընդլայնված":""):"ամբողջ էջը";
    const grown=side==="grow";
    sets[1][3].push({name:[grown?"Ցանքից հետո":"Նորոգում",info,w,backend].join(" · "),
      a:"story/before-"+key,b:"story/after-"+key,tall:w===320,
      text:grown?"Բույսն արդեն աճել է։ Ցանքից հետո պահված բացիկը նույնն է երկու տարբերակներում։":"Հինգ ծիլերը դեռ չկան։ Թասին երևում են նեֆրիտե երկու տերևներն ու ոսկե կարը։"});
  }
for(const w of [1120,1280,320]){
  for(const [id,name] of [["open-2","Կուժը · 2×"],["open-1","Կուժը · 1×"],["walks","Քայլարշավներ"],["pinned","Պահված քարտեր"],["jar","Բացիկ"]]){
    if(w===1280&&!id.startsWith("open"))continue;
    const key=id+"-"+w+(id==="jar"?".png":".jpg");
    sets[2][3].push({name:name+" · "+w+" px",a:"jar/before-"+key,b:"jar/after-"+key,tall:w===320,
      text:w===320?"Հպումները նմանակված են։ Բաց օրագրով 1× տեսքում օղակի ստորին եզրը դեռ փոքր-ինչ կտրվում է։":"Բաց օրագրով կուժի տեսքը կարճացել է։ Կոճակներն ու հուշումը տեղավորվում են առանց ոլորելու։"});
  }
}
let section=0,planted=false;
function state(node,on){node.setAttribute("aria-pressed",String(on))}
function adjust(value){
  split.value=value;
  frame.style.setProperty("--slice",value+"%");
  frame.classList.toggle("single",value===0||value===100);
  state(el("old"),!planted&&value===100);
  state(el("half"),!planted&&value>0&&value<100);
  state(el("now"),!planted&&value===0);
  split.setAttribute("aria-valuetext","Նախկին տեսք՝ "+value+"%");
}
function display(index,position=51){
  const list=sets[section][3];
  const i=(index+list.length)%list.length;
  menu.selectedIndex=i;
  const row=list[i];
  document.querySelector("main").classList.toggle("tall",!!row.tall);
  el("number").textContent=(i+1)+" / "+list.length;
  el("before").src=row.a;
  el("before").alt=row.name+" · նախկին";
  el("after").src=planted?row.c:row.b;
  el("after").alt=row.name+(planted?" · ցանքից հետո":" · ներկա");
  el("plant").hidden=!row.c;
  el("plant").textContent=planted?"Նորից սկսել":"Ցանել սերմերը";
  el("caption").textContent=planted?"Թասից հինգ տերև է բարձրացել։ Երկու քարե ներդիրները մնում են տեղում։":row.text;
  split.disabled=planted;
  adjust(planted?0:position);
}
function choose(s){
  section=s;planted=false;
  const [place,title,lead,list]=sets[s];
  el("location").textContent=place;
  el("title").textContent=title;
  el("lead").textContent=lead;
  tabs.forEach((b,i)=>state(b,i===s));
  menu.replaceChildren(...list.map((item,i)=>new Option(item.name,String(i))));
  display(0);
}
tabs.forEach((tab,i)=>tab.onclick=()=>choose(i));
menu.onchange=()=>display(menu.selectedIndex);
el("prev").onclick=()=>display(menu.selectedIndex-1);
el("next").onclick=()=>display(menu.selectedIndex+1);
el("plant").onclick=()=>{planted=!planted;display(menu.selectedIndex,0)};
split.oninput=()=>adjust(+split.value);
for(const [id,value] of [["old",100],["half",51],["now",0]]){
  el(id).onclick=()=>{planted=false;display(menu.selectedIndex,value)};
}
choose(0);
