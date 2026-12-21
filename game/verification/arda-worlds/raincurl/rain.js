"use strict";
const el=id=>document.getElementById(id);
const frame=el("frame"), menu=el("frames"), split=el("split");
const tabs=[...document.querySelectorAll("[data-set]")];
const sets=[
  ["Կտրոնի գաղտնիքը","Շուկայի վարպետները նամակ են ստացել։ Նայիր 07 համարի տակ դրված երեք կնիքներին ու գտիր հասցեատիրոջ տաղավարը։",[]],
  ["Երեք կնիք","Քաշիր գիծը՝ բռնակների ծայրերը համեմատելու համար։ Ձախում նախկին կտրոնն է, աջում՝ նորը։",[]],
  ["Շուկայի փոստը","Բացիր առաքման ընթացքի լուսանկարներն ու խաղում պահված բացիկները։ Նույն ճանապարհը կարող ես անցնել երկու չափի էկրանով։",[]]
];
function add(n,folder,key,caption,label,tall=false){
  sets[n][2].push({name:label,text:caption,a:folder+"/before-"+key,b:folder+"/after-"+key,tall});
}
for(const [mode,label] of [["webgl","WebGL"],["canvas","Canvas"]]){
  for(const [step,text] of [["receipt","Կտրոն"],["send","Առաքում"]])for(const z of [1,2]){
    add(1,"marks",["320",mode,step,z].join("-")+".webp",
      "Կադրի չափը 288 × "+(step==="send"?149:136)+" է։ Մուգ գիծը կորանում է դեպի ձախ։",
      [text,z+"×",label].join(" · "));
  }
  for(const w of [320,1120]){
    for(const [step,name] of [["safe-2","Նամակ"],["sent-2","Առաքում"],["kite-2","Օդապարուկներ"],
      ["check-2","Կտրոն"],["delivered-2","Անձրևանոցներ"],["sent-1","Առաքում"],["check-1","Կտրոն"]]){
      for(const card of (/sent|check/.test(step)?[false,true]:[false])){
        add(2,"story",[mode,w,step].join("-")+(card?".png":".jpg"),
          card?"Բացիկը պահվել է կադրը բացելուն պես։":w===320?"Հպումները նմանակված են Chrome-ում։":"Ստեղնաշարով անցած երթուղին։",
          [name,step.at(-1)+"×",card?"բացիկ":"խաղ",w,label].join(" · "),w===320&&!card);
      }
    }
  }
}
let section=0,near=false,step=0;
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
function draw(index,position=50){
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
function play(next){
  step=next;
  const [image,label,left,right,caption]=[
    ["marks/after-320-webgl-receipt-2.webp","Կտրոն 07","Օդապարուկներ","Անձրևանոցներ","Ո՞ր տաղավարում են պատրաստում կնիքների վրա պատկերված իրերը։"],
    ["story/after-webgl-320-kite-2.jpg","Օդապարուկի տաղավար","Նայել կտրոնը","Անձրևանոցներ","Մեկ օդապարուկը ծածկում է վեց դարակ։ Կտրոնի նշանները երեքն են։ Փնտրիր կեռ բռնակները։"],
    ["story/after-webgl-320-delivered-2.jpg","Նամակը տեղ է հասել","Կրկին խաղալ","Համեմատել","Ճիշտ է։ Կարմիր գմբեթների տակ երեք կեռ բռնակ կա։ Նամակն անձրևանոց պատրաստողներինն էր։"]
  ][step];
  el("before").src=el("after").src=image;
  el("after").alt=label;
  el("before").alt="";
  el("left").textContent=left;
  el("right").textContent=right;
  el("caption").textContent=caption;
  document.querySelector("main").classList.toggle("tall",step!==0);
  frame.classList.toggle("near",step===0);
  adjust(0);
}
function zoom(on){
  near=on;frame.classList.toggle("near",on);
  el("focus").textContent=on?"Ամբողջ կադրը":"Խոշորացնել";
}
function choose(s){
  section=s;
  const [heading,lead,list]=sets[s];
  el("location").textContent="COIL MARKET";
  el("title").textContent=heading;
  el("lead").textContent=lead;
  tabs.forEach((b,i)=>pressed(b,i===s));
  for(const name of ["strip","actions"])document.querySelector("."+name).hidden=s===0;
  document.querySelector(".quiz").hidden=s!==0;
  split.hidden=s===0;
  menu.replaceChildren(...list.map((item,i)=>new Option(item.name,String(i))));
  el("focus").hidden=s!==1;
  zoom(s===1);
  if(s)draw(0);else play(0);
}
tabs.forEach((tab,i)=>tab.onclick=()=>choose(i));
menu.onchange=()=>draw(menu.selectedIndex);
el("prev").onclick=()=>draw(menu.selectedIndex-1);
el("next").onclick=()=>draw(menu.selectedIndex+1);
for(const [id,value] of [["old",100],["half",50],["now",0]])el(id).onclick=()=>adjust(value);
split.oninput=()=>adjust(+split.value);
el("focus").onclick=()=>zoom(!near);
el("left").onclick=()=>play(step?0:1);
el("right").onclick=()=>step===2?choose(1):play(2);
el("reset").onclick=()=>choose(0);
choose(0);
