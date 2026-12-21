"use strict";
const el=id=>document.getElementById(id);
const frame=el("frame"), menu=el("frames"), split=el("split");
const tabs=[...document.querySelectorAll("[data-set]")];
const sets=[
  ["Թասի նոր ծիլը","Արհեստավորները ոսկով միացրել են կոտրված թասը։ Ընտրիր «Ցանել» և նայիր տերևների ստվերին։ Գիծը քաշելով՝ համեմատիր թասը ցանելուց առաջ ու հետո։",[]],
  ["Լույսն ու ստվերը","Համեմատիր նույն տեսարանը խաղի երկու տարբերակներում։ Բոլոր 32 բացիկներն անփոփոխ են։ Ամբողջ էկրանի նկարներում կարող ես տեսնել նաև խաղի կոճակները։",[]],
  ["Մատյանը փոքր էկրանին","Համեմատիր մատյանի և փետուրի դիրքը հեռախոսը շրջելիս։ Փորձիր նաև բացիկի կոճակն ու քայլարշավների ընտրացանկը։",[]]
];
const add=(section,folder,key,name,text,tall=false)=>sets[section][2].push({
  a:folder+"/before-"+key,b:folder+"/after-"+key,name,text,tall
});
for(const [renderer,mode] of [["WebGL","webgl"],["Canvas","canvas"]]){
  for(const w of [1120,320]){
    const prefix=mode+"-"+w+"-";
    const first=renderer+" · "+w;
    for(const z of ["2-large","2","1-large","1"]){
      const label=first+" · "+z[0]+"×"+(z.includes("-")?" · Մեծ":"");
      sets[0][2].push({a:"story/after-"+prefix+"repair-"+z+".png",
        b:"story/after-"+prefix+"grow-"+z+".png",name:label,tall:z.includes("-")&&w===320,
        text:"Համեմատելիս ձախում կտեսնես նորոգված թասը, աջում՝ կանաչ ծիլերը մյուս դիտակետից։"});
      for(const [step,name] of [["repair","Թաս"],["grow","Ծիլեր"]])
        add(1,"story",prefix+step+"-"+z+".png",name+" · "+label,
          "Այս բացիկի երկու ֆայլերը նույնն են՝ մինչև վերջին բայթը։",w===320&&z.includes("-"));
    }
    for(const [step,name] of [["repair","Թաս"],["grow","Ծիլեր"]])
      add(1,"story",prefix+step+".jpg",name+" · "+first+" · Էկրան",
        "Խաղի տեսարանն ու կառավարումը միասին։ Եզրերին երևում է նախասրահը։",w===320);
  }
}
for(const [file,name] of [
  ["match-1-0-400-all","400 · Մատյան"],
  ["match-1-1-400-all","400 · Եզրերով"],
  ["match-2-1-400-all","400 · Եզրերով · 2×"],
  ["original-1-0-421-landmarks","421 · Տեսարժան վայրեր"],
  ["original-2-1-421-walks","421 · Քայլարշավներ"],
  ["original-2-1-469-closed","469 · Փակ մատյան"],
  ["original-1-1-568-expanded","568 · Մեծ պատկեր"]
])add(2,"jar",file+".jpg",name,"Փոքր էկրանին սափորն ու մատյանն առանձին տեղ ունեն։");
for(const [id,mode] of [["webgl-320","WebGL"],["canvas-320","Canvas"]]){
  add(2,"jar",id+"-before-walk.jpg",mode+" · Ցանկ","Քայլարշավից առաջ ֆիլտրն այժմ երևում է։",true);
  add(2,"jar",id+"-match-1-expanded-wide.jpg",mode+" · Մեծ պատկեր",
    "Բացիկ պահելու կոճակի բարձրությունը 38-ից դարձել է 44 պիքսել։");
}
for(const [id,mode] of [["webgl-320","WebGL · 320"],["canvas-320","Canvas · 320"],["webgl-1120","WebGL · 1120"]])
  for(const z of [1,2])add(2,"jar",id+"-jar"+(z===2?"-2":"")+".png",mode+" · "+z+"×","Փետուրի ոսկեգույն եզրն անփոփոխ է։");
function timing(){
  const engine=el("engine").value, phase=el("visit").value;
  const data=times[engine][phase];
  el("method").textContent=(engine==="canvas"?16:8)+" զույգ փորձերի միջնարժեքները մեկ համակարգչում։ Բոլոր թվերը միլիվայրկյաններով են։";
  const list=el("metrics");
  list.replaceChildren();
  for(const [i,label] of ["Բացել","Միացնել բեկորները","Ցանել"].entries()){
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
function draw(index,position=section===0?100:0){
  const list=sets[section][2];
  const i=(index+list.length)%list.length;
  menu.selectedIndex=i;
  const row=list[i];
  document.querySelector("main").classList.toggle("tall",row.tall);
  el("number").textContent=(i+1)+" / "+list.length;
  el("before").src=row.a;
  el("after").src=row.b;
  el("before").alt=row.name+(section?" · նախկին":" · Դատարկ թաս");
  el("after").alt=row.name+(section?" · նոր":" · Թասը ծիլերով");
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
  el("location").textContent=s===2?"DYER’S CUT":"GLAZE CIRCUIT";
  el("old").textContent=s===0?"Դատարկ":"Մինչև";
  el("now").textContent=s===0?"Ցանել":"Հետո";
  el("title").textContent=heading;
  el("lead").textContent=lead;
  tabs.forEach((b,i)=>pressed(b,i===s));
  menu.replaceChildren(...list.map((item,i)=>new Option(item.name,String(i))));
  el("focus").hidden=s!==0;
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
