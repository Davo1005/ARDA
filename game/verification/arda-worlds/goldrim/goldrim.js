"use strict";
const el=id=>document.getElementById(id);
const frame=el("frame"), menu=el("frames"), split=el("split");
const tabs=[...document.querySelectorAll("[data-set]")];
const sets=[
  ["Սափորն ու մատյանը","Նայիր ձախ սափորի փետուրին։ Բաց մատյանի կողքին հիմա երևում է նաև փետուրի ոսկեգույն ծայրը։ Քաշիր գիծը կամ ընտրիր «Մինչև» ու «Հետո»։",[]],
  ["Երկու դիտակետ","Պտտիր էկրանը խաղում կամ այստեղ ընտրիր էկրանի չափը։ Մեկ անգամ համեմատիր ամբողջ դարակը, հետո բացիր խոշոր տեսքը։",[]],
  ["Փետուրը բացիկի վրա","1× բացիկում փետուրը հասնում էր նկարի եզրին։ Համեմատիր նույն կադրը 2× խոշորացմամբ։ Բոլոր բացիկները ներբեռնվել են խաղից։",[]]
];
function add(n,folder,key,caption,label,tall=false){
  sets[n][2].push({name:label,text:caption,a:folder+"/before-"+key,b:folder+"/after-"+key,tall});
}
for(const [w,h] of [[568,320],[480,320],[699,390]]){
  for(const n of [0,1]){
    for(const [tab,title] of [["all","Բոլորը"],["closed","Փակ մատյան"],["walks","Քայլարշավներ"]]){
      if(w!==568&&tab==="walks")continue;
      const cut=n?"Կողքերից ազատ է 44-ական պիքսել, ներքևից՝ 21։":"Պատկերն ընդգրկում է էկրանի ամբողջ լայնությունը։";
      const tip=tab==="closed"?"Փակ մատյանով կառավարման կոճակները մնում են կադրի տակ։":"Մատյանը կարելի է առանձին ոլորել։ Սափորը կմնա տեղում։";
      add(0,"compact",[w,n,tab].join("-")+".jpg",cut+" "+tip,
          w+" × "+h+" · "+title+(n?" · Եզրերով":""));
    }
  }
}
for(const [mode,width] of [["webgl",320],["canvas",320],["webgl",1120]]){
  const renderer=mode==="webgl"?"WebGL":"Canvas";
  const prefix=mode+"-"+width+"-";
  for(const z of [1,2]){
    const changed=z===1&&width===320;
    add(2,"story",prefix+(z===1?"jar.png":"jar-2.png"),
        changed?"Փետուրի տակ մի քիչ տեղ է ավելացել։ Նայիր նկարի և բացիկի մուգ մասի սահմանին։":"Այս երկու բացիկները նույնն են։",
        renderer+" · "+width+" · "+z+"×");
  }
  const items=width===1120?["match-1-1120","match-2-1120"]:
    mode==="canvas"?["match-1-320","match-1-568","match-1-expanded-wide"]:
    ["match-1-320","match-2-320","match-1-568","match-2-568","match-1-closed",
     "match-1-expanded-wide","match-1-640","match-1-667","match-1-844","filter-walks","rotate-walks"];
  for(const key of items){
    const [stage,z,size]=key.split("-");
    const name=stage==="match"?(size==="closed"?"Փակ մատյան":size==="expanded"?"Ամբողջ էկրան":size)+" · "+z+"×":
        stage==="filter"?"Քայլարշավներ":"Պտտում";
    const tip=width===1120?"Համակարգչի էկրանին կադրի սահմանները նույնն են։":
      z==="2"?"Փնտրիր մինչև առանցքը հասնող կտրվածքը։":"Ձախ սափորի ոսկեգույն նշանը պետք է ամբողջությամբ երևա։";
    add(1,"story",prefix+key+".jpg",tip,renderer+" · "+name,["320","closed"].includes(size)||stage==="filter");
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
  el("location").textContent="DYER’S CUT";
  el("title").textContent=heading;
  el("lead").textContent=lead;
  tabs.forEach((b,i)=>pressed(b,i===s));
  menu.replaceChildren(...list.map((item,i)=>new Option(item.name,String(i))));
  el("focus").hidden=s!==2;
  zoom(false);
  draw(0);
}
tabs.forEach((tab,i)=>tab.onclick=()=>choose(i));
menu.onchange=()=>draw(menu.selectedIndex);
el("prev").onclick=()=>draw(menu.selectedIndex-1);
el("next").onclick=()=>draw(menu.selectedIndex+1);
for(const [id,value] of [["old",100],["half",50],["now",0]])el(id).onclick=()=>adjust(value);
split.oninput=()=>adjust(+split.value);
el("focus").onclick=()=>zoom(!near);
choose(0);
