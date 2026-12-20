"use strict";

// Centres and widths in source pixels for the crop controls.
const street = [
  ["east","Շուկայի մուտքը","Նայիր ոսկեգույն եզրի վրայով։ Մյուս կողմում երևում են ԱԲ-ի աչքն ու ջրակիրների առագաստները։ Ստորին եզրը մնացել է տեղում։",[480,228,432],[372,197,120]],
  ["street","Նրբանցքից","Վահանակի վերին ձախ անկյունն իջել է։ Նրա հետևում ավելի լավ է երևում կարմիր նշանը։",[304,214,235],[291,204,106]],
  ["market","Վերելքը","Փայտե թեքահարթակից երևում է վահանակի մյուս երեսը։ Երկու առագաստն էլ պահպանել են իրենց չափը։",[776,259,290],[730,176,132]],
  ["back","Հետադարձ հայացք","Արհեստանոցի կողմից ներքև նայելիս ոսկեգույն եզրի փոփոխությունը նկատելի է բաց գույնի պատի ֆոնին։",[391,393,280],[306,393,120]],
  ["gallery","Առագաստների մոտ","Առագաստներն ու դրոշակը 2,75 սմ իջեցրինք, որպեսզի մնան վահանակի կենտրոնում։",[450,228,436],[461,202,184]]
];
const details = [
  ["market-detail","Վահանակի ծալքը","Վահանակի վերին եզրը 5,5 սմ ցածր է։ Վերջին ծալքը դեռ ծածկում է երկու ամենաբարձր կերպարների միջև ստուգված կրակագիծը։",[478,185,338],[577,189,152]],
  ["east-detail","Դեպի նավահանգիստ","Մուգ կապույտ մակերեսի վրայի բաց առագաստները կրկնում են պատի նշանը։ Ոսկեգույն եզրի թեքությունը նույնն է։",[460,206,397],[312,142,163]],
  ["back-detail","Հակառակ երեսը","Այս տեսախցիկն իջեցրել ենք, որ մոտիկից համեմատես դրոշակը, առագաստներն ու ստորին գոտին։",[485,281,455],[484,137,201]],
  ["street-detail","Անկյան հետևից","Կապույտ բռնակի երկու կլոր ամրակները գծագրի հետ միասին իջել են 2,75 սմ։",[136,211,254],[100,150,107]]
];
const quay = [
  ["port","Նավամատույցից","Նավամատույցի վահանակները մնացել են նույնը։ Այս շարքի բոլոր զույգերում նախկին ու նոր պատկերները համընկնում են։",[478,258,405],[483,255,191]],
  ["quay","Փայտե ուղին","Երկու վահանակների միջև անցումը նույն լայնությունն ունի։",[480,270,486],[425,282,247]],
  ["west","Արևմտյան կողմը","Նավամատույցի պաշտպանիչ վահանակի եզրերը մնացել են տեղում։",[480,273,424],[478,247,184]],
  ["beacon","Նշանը մոտիկից","Վերին եզրը պահել է իր նախկին բարձրությունը։",[480,231,389],[485,244,175]],
  ["low","Մյուս կողմից","Համեմատիր հակառակ ուղղությունից երևացող գծերը։",[489,268,450],[480,273,212]],
  ["lantern","Լույսի մոտ","Այս դիրքից ևս պահպանվել են նախշն ու պատնեշի ուրվագիծը։",[480,260,433],[481,257,180]],
  ["stern","Մուտքի դիմաց","Ջրի կողմից դեպի արհեստանոց ճանապարհը չի փոխվել։",[490,268,442],[473,267,200]],
  ["sill","Պատուհանից","Արտադրամասի պատուհանից բացվող տեսարանն անփոփոխ է։",[470,265,405],[473,247,177]],
  ["lane","Պողոտայից","Փողոցից նայելիս շուկայի նոր եզրը կադրից դուրս է։",[480,270,456],[479,259,173]]
];

const el=id=>document.getElementById(id);
let series=0, index=0, mode=0, zoom=0;
const entries=()=>[street,details,quay][series];
const path=(id,side)=>"views/"+side+"/"+id+(mode?"-canvas.webp":"-webgl.webp");
function mark(id,chosen){
  Array.from(el(id).children).forEach((b,i)=>b.setAttribute("aria-pressed",String(i===chosen)));
}
function split(n){
  el("slider").value=n;
  document.documentElement.style.setProperty("--split",n+"%");
}
function show(i){
  const rows=entries();
  index=(i+rows.length)%rows.length;
  const [id,title,caption,...focus]=rows[index];
  for(const [frame,crop] of [["after","cropNew"],["before","cropOld"]]){
    el(frame).src=path(id,frame);
    const detail=el(crop);
    const width=960;
    const [x,y,size]=focus[zoom];
    detail.src=path(id,frame);
    detail.style.width=(width*100/size)+"%";
    detail.style.left=(50+(width/2-x)*100/size)+"%";
    detail.style.top=(50+(width*9/32-y)*100/size)+"%";
  }
  el("save").href=el("after").src;
  el("label").textContent=title;
  el("caption").textContent=caption;
  el("foot").textContent=(series===1?"Մոտիկից · 2×":"Խաղացողի դիրքից · 1×")+" · 960 × 540";
  el("count").textContent="Կադր "+(index+1)+" / "+rows.length;
  mark("shots",index);
}
function select(s,i,m,z){
  series=s;
  mode=m;
  zoom=z;
  mark("series",s);
  mark("renderer",m);
  mark("zoom",z);
  const shots=el("shots");
  shots.style.setProperty("--n",entries().length);
  shots.replaceChildren(...entries().map(([id,title],j)=>{
    const b=document.createElement("button");
    const img=document.createElement("img");
    img.className="photo";
    img.src=path(id,"after");
    img.alt=title;
    b.title=title;
    b.append(img);
    b.onclick=()=>show(j);
    return b;
  }));
  show(i);
}
Array.from(el("series").children).forEach((b,i)=>b.onclick=()=>select(i,0,mode,0));
Array.from(el("renderer").children).forEach((b,i)=>b.onclick=()=>select(series,index,i,zoom));
Array.from(el("zoom").children).forEach((b,i)=>b.onclick=()=>(zoom=i,mark("zoom",i),show(index)));
el("prev").onclick=()=>show(index-1);
el("next").onclick=()=>show(index+1);
el("slider").oninput=e=>split(e.target.value);
el("old").onclick=()=>split(100);
el("fresh").onclick=()=>split(0);
select(series,index,mode,zoom);

// Each observation is a pair of real captures at the same instant.
const kinds=["walk","still","clear","blocked","fragment"];
const stamps=["","Կանգնած · 11-րդ դիրք","Եզրից առաջ · 1 195 մմ","Եզրից հետո · 1 196 մմ","Կքանստած · հակառակ կողմ"];
let engine=0, lens=1, sample=0, tick=11, timer;
function paint(){
  const device=engine?"canvas":"webgl";
  const row=sample?starboardStills[device][lens+1][kinds[sample]]:starboardSight[device][lens+1][tick-1];
  const open=sample?sample<=2:row.open;
  for(const [id,side] of [["first","before"],["last","after"]]){
    const data=row[side];
    el(id).src=data.path;
    el(id+"Link").href=data.path;
    el(id+"Num").textContent=data.onBody+" պիքսել";
  }
  const delta=row.after.onBody-row.before.onBody;
  el("gain").textContent=delta?("Տարբերություն "+(delta>0?"+":"")+delta+" պիքսել"):"Նույն քանակը";
  el("when").textContent=sample?stamps[sample]:"Կադր "+tick+" / 17 · "+row.ms+" մվ";
  el("line").textContent=open?"Բաց կրակագիծ":"Փակ կրակագիծ";
  el("line").classList.toggle("shut",!open);
  el("walk").value=tick;
  el("walk").disabled=!!sample;
  el("left").disabled=!!sample||tick===1;
  el("right").disabled=!!sample||tick===17;
  el("notes").textContent=[
    "Կադրերի միջև խաղացողը շարժվում է 10 սմ։ 11-րդ դիրքում կրակագիծը դեռ բաց է։ 12-րդից արդեն պատնեշը կանգնեցնում է կրակոցը։",
    "Դիտորդը կանգնել է 11-րդ կետի վրա։ Շարժման ու կանգնած դիրքերի նկարները վերցվել են խաղի տարբեր պահերի։",
    "Դիտորդը թեքահարթակի սկզբից անցել է 1 195 մմ։ Կրակագիծը հենց վահանակի կողքով է անցնում։",
    "Ընդամենը 1 մմ առաջ շարժվելուց հետո կրակագիծը փակվում է։ Գլուխը մասամբ երևում է նաև այս դիրքից։",
    lens?"Խոշորացնելիս գլխարկը գրեթե ամբողջությամբ դուրս է մնում կադրից։ Ընտրիր 1×՝ վերևի եզրը տեսնելու համար։":"Նայիր նոր կադրի ամենավերևում՝ մեջտեղում։ Գլխի ու գլխարկի եզրի փոքր մասը երևում է, իսկ կրակագիծը մնում է փակ։"
  ][sample];
  mark("engine",engine);
  mark("lens",lens);
  mark("samples",sample);
}
function stop(){
  clearInterval(timer);
  timer=undefined;
  el("run").textContent="Դիտել դանդաղ";
}
function choose(s,e,z,n){
  stop();
  sample=s;engine=e;lens=z;tick=n;
  paint();
}
for(const id of ["samples","engine","lens"]){
  Array.from(el(id).children).forEach((b,i)=>b.onclick=()=>choose(
    id==="samples"?i:sample,id==="engine"?i:engine,id==="lens"?i:lens,tick));
}
el("walk").oninput=e=>choose(0,engine,lens,Number(e.target.value));
el("left").onclick=()=>choose(0,engine,lens,tick-1);
el("right").onclick=()=>choose(0,engine,lens,tick+1);
el("center").onclick=()=>choose(0,engine,lens,11);
el("run").onclick=()=>{
  if(timer!==undefined)return stop();
  choose(0,engine,lens,tick===17||sample?1:tick);
  el("run").textContent="Կանգնեցնել";
  timer=setInterval(()=>{
    tick++;
    paint();
    if(tick===17)stop();
  },310);
};
document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
choose(0,0,1,11);
