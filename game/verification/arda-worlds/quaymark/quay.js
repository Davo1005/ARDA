"use strict";
const el=id=>document.getElementById(id);
const frame=el("frame"), menu=el("frames"), split=el("split");
const tabs=[...document.querySelectorAll("[data-set]")];
const sets=[
  ["Բեռնիր նավը","ԱԲ-ն փակել է ջրանցքը։ Օգնիր նավի անձնակազմին։ Ընտրիր բեռը, հետո գտիր նույն քանակի սպիտակ գծերով շրջանակը։",[]],
  ["Սպիտակ գծերը","Քաշիր ոսկեգույն գիծը։ Ձախում հին տեսքն է, աջում՝ նոր։ Հետևիր ցուցանակին, երբ կռունկը բարձրացնում է բեռը։",[]],
  ["Նավամատույցից","Խաղի պատուհաններ ու բացիկներ երկու չափով։ Ընտրիր կադրը՝ նույն տեսարանը թարմացումից առաջ և հետո համեմատելու համար։",[]]
];
const words={first:"Դատարկ",sun:"Արևածաղիկներ",fir:"Եղևնիներ",done:"Ազդանշան",cue:"Հուշում"};
function title(step){
  if(words[step])return words[step];
  return words[step.slice(0,3)]+" · "+({Pick:"վերցնել",Miss:"սխալ",Set:"իջեցնել",Full:"զբաղված",Last:"երկրորդ",Both:"երկուսն էլ"})[step.slice(3)];
}
function add(n,folder,key,caption,label,tall=false){
  sets[n][2].push({name:label,text:caption,a:folder+"/before-"+key,b:folder+"/after-"+key,tall});
}
for(const w of [320,1120])for(const mode of ["webgl","canvas"]){
  const spec=mode==="webgl"?"WebGL":"Canvas";
  for(const step of ["first","sunPick","firPick"])for(const z of [2,1]){
    add(1,"marks",[w,mode,step,z].join("-")+".webp","Ձախ ցուցանակն ունի մեկ սպիտակ գիծ, աջը՝ երկու։ Նույն նշաններն են բեռների վրա։",
      [title(step),z+"×",w,spec].join(" · "));
  }
  if(mode==="webgl"&&w===320)for(const type of ["sun","fir"])for(const action of ["Pick","Set","Last","Full","Both","Miss"]){
    add(1,"marks","320-webgl-"+type+action+"-2-188.webp","Շարժումն սկսելուց 188 մվ անց։ Կարմիր խաչը ցույց է տալիս սխալ ընտրությունը։",title(type+action)+" · 188 մվ");
  }
  for(const step of ["sunPick","sunMiss","firPick","firFull","sunBoth","done","first-2","sunPick-2","firPick-2","done-2","sunPick-1","firPick-1"]){
    const [name,z]=step.split("-");
    const label=z?z+"×":"էկրան";
    add(2,"story",[mode,w,step].join("-")+(z?".png":".jpg"),z?"Խաղից պահված բացիկ։":"Հպումները նմանակված են Chrome-ում։",
      [title(name),label,w,spec].join(" · "),w===320&&!z);
  }
}
for(const w of [320,1120])add(2,"story","cue-"+w+".jpg","Հուշումը ցույց է տալիս ցուցանակների նոր տեղը։","Հուշում · "+w,w===320);

let section=0,near=false,held="",loaded="",wrong=false;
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
function play(){
  const done=loaded==="both";
  const stage=held?held+(wrong?(loaded?"Full":"Miss"):(loaded?"Last":"Pick")):"first";
  const url="marks/quiz-"+(done?"done":stage)+".webp";
  el("before").src=el("after").src=url;
  el("after").alt=done?"Երկու բեռներն էլ նավում են":title(stage);
  el("left").textContent=done?"Նորից խաղալ":held?"Ձախ շրջանակ":words.sun;
  el("right").textContent=done?"Համեմատել":held?"Աջ շրջանակ":words.fir;
  let message="Ընտրիր առաջին բեռը։";
  if(held)message=(loaded?"Երկրորդ բեռը":"Առաջին բեռը")+" · "+words[held]+"։ "+(held==="sun"?"Փնտրիր մեկ գիծ։":"Փնտրիր երկու գիծ։");
  if(wrong)message=loaded?"Այդ տեղն արդեն զբաղված է։ Փորձիր ազատ շրջանակը։":"Գծերի քանակը չի համընկնում։ Փորձիր մյուս շրջանակը։";
  if(done)message="Երկու բեռներն էլ տեղում են։ Նավի երեք լույսերը կանաչ են։";
  el("caption").textContent=message;
  frame.classList.toggle("near",!done);
  adjust(0);
}
function lift(side){
  if(loaded==="both"){choose(side==="sun"?0:1);return}
  if(!held)held=side;
  else if(side!==held)wrong=true;
  else {
    loaded=loaded?"both":side;
    held=loaded==="both"?"":side==="sun"?"fir":"sun";
    wrong=false;
  }
  play();
}
function zoom(on){
  near=on;frame.classList.toggle("near",on);
  el("focus").textContent=on?"Ամբողջ կադրը":"Խոշորացնել";
}
function choose(s){
  section=s;
  const [heading,lead,list]=sets[s];
  el("location").textContent="RIME FERRY";
  el("title").textContent=heading;
  el("lead").textContent=lead;
  tabs.forEach((b,i)=>pressed(b,i===s));
  for(const name of ["strip","actions"])document.querySelector("."+name).hidden=s===0;
  document.querySelector(".quiz").hidden=s!==0;
  split.hidden=s===0;
  menu.replaceChildren(...list.map((item,i)=>new Option(item.name,String(i))));
  el("focus").hidden=s!==1;
  zoom(s===1);
  if(!s){held=loaded="";wrong=false;play()}else draw(0);
}
tabs.forEach((tab,i)=>tab.onclick=()=>choose(i));
menu.onchange=()=>draw(menu.selectedIndex);
el("prev").onclick=()=>draw(menu.selectedIndex-1);
el("next").onclick=()=>draw(menu.selectedIndex+1);
for(const [id,value] of [["old",100],["half",50],["now",0]])el(id).onclick=()=>adjust(value);
split.oninput=()=>adjust(+split.value);
el("focus").onclick=()=>zoom(!near);
el("left").onclick=()=>lift("sun");
el("right").onclick=()=>lift("fir");
el("reset").onclick=()=>choose(0);
choose(0);
