"use strict";
const el=id=>document.getElementById(id);
const frame=el("frame"), menu=el("frames"), split=el("split");
const tabs=[...document.querySelectorAll("[data-set]")];
const dispatches=[
  "Հասցնենք ևս մի տրամվայ անցկացնել, մինչև մամլիչը քանդի ռելսերը։",
  "Օգնության կանչն ուղարկիր, երբ ապակե աչքը շրջվի։",
  "Մեքենաները տարան մարտկոցները։ Քարշակում դեռ խմելու ջուր կա։",
  "Վառարաններում պողպատե վերջույթներ են ձուլում։ Մեզ մի արկղ բեկակալ է մնացել։",
  "Երբ սկաները շրջվի, ծածկիր սածիլները բրեզենտով։",
  "Մարտկոցների բզզոցի տակ լսիր մեր հին հաղորդիչը։",
  "Ջուր հասցրու աշխատողներին, քանի դեռ մեքենաները քանդում են փականները։",
  "Երբ լույսերը մարեցին, վերջին կտրոնները տարաներով դուրս բերեցինք։",
  "Պահակի աչքից հեռու մնա։ Մեր մեքենան կանգնած է անվտանգ հենասյան մոտ։",
  "Կապը խլացնում են։ Հաջորդ գրությունը փոխանցիր գրքի մեջ։",
  "Վերամբարձի հոսանքը լիցքավորիչն է վերցնում։ Դեղատուփը նավամատույց տար։",
  "Ջրի ամեն կաթիլը հաշվում ենք, ինչ ռելեն կառավարում է անձրևը։",
  "Մեր փարոսով գտիր կանգնած խցիկը, մինչև պահակը շրջվի։",
  "Գրավված ռադիոկայանի տակ մեր ծորակից դեռ ջուր է գալիս։",
  "Վերջին տաք կճուճները փաթեթավորեցինք, մինչև մեքենաներն անջատեցին հոսանքը։",
  "Վերելակը կանգնեցրել են։ Մեր բժիշկները հերթը առաջ են տանում։",
  "Աշտարակները հետևում են լվացքապարանին։ Ջուրը կապույտ կտորի տակ է։",
  "Եթերն իրենց ձեռքում է։ Մեզ դեռ թանաք ու ձեռքի մամլիչ է մնացել։",
  "Մամլիչի դիմաց վիրավորներին ենք բուժում։",
  "Աղմուկի երկու ալիքի արանքում երեք նոտա նվագիր։",
  "Մեքենաներն այս թասը խոտան համարեցին։ Մեր առաջին ծիլերին հերիք է։",
  "Դարպասը փակ է։ Մինչև լաստանավը հասնի, սածիլները տաք պահիր։",
  "Պահակը ստուգում է բոլոր փաթեթները։ Մեր առաքիչը վերամբարձի տակ է։",
  "Ձուլարանը տեսակավորում է մեր մետաղը։ Կայարանի ժամացույցը դեռ ուղարկում է մեր ազդանշանը։"
];
const sets=[
  ["","Ընտրիր վայրի նշանը։ Համեմատիր հին ու նոր տեսքերը՝ գիծը քաշելով կամ կոճակներով։",[]],
  ["Վերադարձի բացիկները","Պատմությունից վերադառնալու պահին պահված բացիկներ՝ երկու խոշորացմամբ։ Նշանն ու կոճակները կադրից դուրս են։",[]],
  ["Թիրախը նավամատույցում","Համեմատիր բոտի ուսերն ու զենքի ուղղությունը թիրախ ընտրելու պահին։ Քայլքի արագությունն ու երթուղին նույնն են։",[]]
];
function add(n,folder,file,name,text,sign){
  sets[n][2].push({name,text,sign,a:folder+"/before-"+file,b:folder+"/after-"+file});
}
const strip=el("sectors");
function emblem(svg,item){
  const [main,detail]=svg.querySelectorAll("path");
  main.setAttribute("d",item.paths[0]);
  detail.setAttribute("d",item.paths[1]);
  detail.setAttribute("stroke",item.color);
}
for(const [i,sign] of badges.entries()){
  add(0,"panels",sign.slug+".jpg",sign.title,dispatches[i],i);
  const b=document.createElement("button"),icon=el("crest").cloneNode(true);
  icon.removeAttribute("id");
  emblem(icon,sign);
  b.append(icon);
  b.title=sign.title;
  b.setAttribute("aria-label",sign.title);
  b.onclick=()=>draw(i);
  strip.append(b);
  if(["switchyard","breakwater","glaze-circuit","rosevault"].includes(sign.slug)){
    for(const z of [1,2])add(1,"cards",sign.slug+"-"+z+".png",sign.title+" · "+z+"×",dispatches[i],i);
  }
}
for(const mode of ["WebGL","Canvas"]){
  for(const [id,label,info] of [
    ["lock","Առաջին պահը","Բոտի տեսանելի ուղղության շեղումը 109.6° էր։ Այժմ այն 0° է։"],
    ["first","Հաջորդ կադրը","Նախկին տարբերակում բոտը դեռ շրջվում էր։ Նոր տարբերակում նա արդեն նայում է թիրախին։"],
    ["track","Երկրորդ դիտակետը","Այս դեպքում շեղումը հասնում էր 121.5°-ի։"],
    ["pier","Քայլք","Թիրախ չկա։ Նույն քայլքն է երկու տարբերակներում։"],
    ["spawn","Վերածնունդ","Նոր դիրքն ու ուղղությունը նույնն են երկու տարբերակներում։"]
  ])add(2,"delivery",mode.toLowerCase()+"-"+id+".webp",mode+" · "+label,info,2);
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
  el("number").textContent=(i+1)+" / "+list.length;
  el("before").src=row.a;
  el("after").src=row.b;
  el("before").alt=row.name+" · նախկին";
  el("after").alt=row.name+" · նոր";
  el("caption").textContent=row.text;
  emblem(el("crest"),badges[row.sign]);
  if(section===0)el("title").textContent=row.name;
  Array.from(strip.children).forEach((b,j)=>pressed(b,j===row.sign));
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
  el("location").textContent=["ԱՇԽԱՐՀՆԵՐ","ՍՐԱՀ","BREAKWATER"][s];
  strip.hidden=s!==0;
  frame.classList.toggle("cards",s===1);
  frame.classList.toggle("bots",s===2);
  el("title").textContent=heading;
  el("lead").textContent=lead;
  tabs.forEach((b,i)=>pressed(b,i===s));
  menu.replaceChildren(...list.map((item,i)=>new Option(item.name,String(i))));
  el("focus").hidden=s!==2;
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
