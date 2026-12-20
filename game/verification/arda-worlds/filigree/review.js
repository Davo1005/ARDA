"use strict";

// Source-pixel centres and widths for the two inspection windows.
const street = [
  ["northbound","Աստիճաններից ներքև","Լապտերի ձախ կողմում, ոսկեգույն ու կապույտ շերտերի միջև, նոր ձողն է։ Հետնամասի կապույտ աստիճանները տանում են բուժարան։",[470,109,187],[433,109,78]],
  ["wall","Պատի երկայնքով","Մյուս կողմից նայելիս ձողը կենտրոնական սյան աջ կողմում է։ Այն երևում է նաև պատի մոտով քայլելիս։",[489,106,195],[523,104,82]],
  ["westbound","Կողքից","Այս կողմից ձողը բարակ գիծ է։ Լապտերի քարե հիմքի լայնությունը մնացել է 44 սմ։",[461,129,172],[428,129,72]],
  ["corner","Բուժարանի անկյունը","Մոտիկից նոր ձողը մի քանի փիքսել է զբաղեցնում։ Ընտրիր խոշոր պատկերը և փոխիր նկարման եղանակը։",[475,219,124],[455,216,44]],
  ["street","Փողոցի մյուս կողմից","Ձողը ճիշտ նույն տեղում է, ինչ անկյունից նայելիս։ Այստեղ այն մի փոքր ավելի հեռու է։",[473,223,122],[458,222,48]],
  ["return","Ջրի կողմից","Այս անկյունից կենտրոնական սյունը ծածկում է նոր ձողը։ Երկու նկարները նույնն են։",[479,130,196],[485,131,92]]
];
const details = [
  ["end","Կապույտ ձողը","Լապտերի ձախ հենակի կողքին բեռնակիրները 14 մմ լայնությամբ կապույտ էմալապատ ձող են տեղադրել։ Շրջանակի մյուս երեք կապերը տեղում են։",[392,264,265],[357,260,154]],
  ["tie","Երկու ամրակների միջև","Ձողը 168 մմ բարձրություն ունի։ Վերին ծայրը հպվում է կապույտ շերտին, իսկ ստորինը՝ ոսկեգույնին։",[480,259,231],[480,173,92]],
  ["porters","Երեք սլաք","Հիմքի երեք ոսկե սլաքները ցույց են տալիս վերելքի ուղղությունը։ Նախկին և նոր կադրերն այստեղ նույնն են։",[482,301,349],[484,296,156]],
  ["fan","Հովհարի զարդը","Մետաղյա հովհարի ծալքերը պահել են բեռնակիրների ոսկեգույն ու ԱԲ-ի կարմիր եզրերը։ Երկու նկարները համընկնում են։",[480,246,432],[485,246,210]],
  ["half-lit","Լույսը բացվելիս","Գիշերային ազդանշանը վառվելուց 675 միլիվայրկյան հետո։ Հաջորդ կադրում կիսալուսնի շուրջն արդեն ամբողջ օղակն է։",[480,255,393],[476,263,186]],
  ["signal","Գիշերային ազդանշանը","Կիսալուսնի չորս աստղերն ու լույսի օղակը տեղում են։ Լապտերի ապակին ամբողջությամբ բաց է մնում։",[480,255,393],[476,263,186]]
];

const el=id=>document.getElementById(id);
let series=1, index=0, mode=0, zoom=0;
const entries=()=>[street,details][series];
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
  el("foot").textContent=(series?"Դիտման տեսախցիկ · 2×":"Խաղացողի դիրքից · 1×")+" · 960 × 540";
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


let tick=30, timer, pair, side=0, engine=1, request=0;
function pause(){
  clearInterval(timer);
  timer=undefined;
  el("run").textContent="Դիտել";
}
function seek(value){
  tick=Math.max(0,Math.min(60,value));
  el("walk").value=tick+1;
  el("tick").textContent=(tick+1)+" / 61";
  el("back").disabled=tick===0;
  el("forward").disabled=tick===60;
  if(!pair)return;
  Array.from(el("profile").children).forEach((bar,i)=>bar.classList.toggle("current",i===tick));
  el("strength").textContent=pair.counts[tick]+" փիքսել";
  for(const [index,id] of ["first","second"].entries()){
    const ctx=el(id).getContext("2d");
    ctx.drawImage(pair.images[index],tick%8*160,Math.floor(tick/8)*112,160,112,0,0,160,112);
  }
}
async function choose(s,e){
  pause();
  side=s;
  engine=e;
  mark("side",s);
  mark("engine",e);
  const seq=++request;
  const key=["south","across","wall","north"][s]+(e?"-canvas":"-webgl");
  pair=null;
  el("run").disabled=el("least").disabled=true;
  el("status").textContent="Նկարները բեռնվում են…";
  el("strength").textContent="";
  for(const id of ["first","second"])el(id).getContext("2d").clearRect(0,0,160,96);
  const images=motion.names[key].map(file=>{
    const img=new Image();
    img.src="motion/"+file;
    return img;
  });
  try{
    await Promise.all(images.map(img=>img.decode()));
    if(seq!==request)return;
    pair={images,counts:motion.counts[key]};
    const peak=Math.max(1,...pair.counts);
    el("profile").replaceChildren(...pair.counts.map(n=>{
      const bar=document.createElement("span");
      bar.style.height=(n/peak*100)+"%";
      return bar;
    }));
    el("least").disabled=s===3;
    seek(tick);
    el("run").disabled=false;
    el("status").textContent=s===3
      ? "Այս ուղղությամբ սյունը ծածկում է ձողը։ 61 կադրերից ոչ մեկը չի փոխվել։"
      : "Սյունակների բարձրությունը ցույց է տալիս փոխված փիքսելների քանակը տվյալ շարքում։ Հաշվում ենք 255-ից առնվազն 17 միավոր տարբերությունը գունային որևէ ալիքում։";
  }catch{
    if(seq===request)el("status").textContent="Չհաջողվեց բացել նկարաշարը։ Ստուգիր motion պանակը։";
  }
}
Array.from(el("side").children).forEach((b,i)=>b.onclick=()=>choose(i,engine));
Array.from(el("engine").children).forEach((b,i)=>b.onclick=()=>choose(side,i));
el("walk").oninput=e=>{pause();seek(Number(e.target.value)-1)};
for(const [id,value] of Object.entries({far:0,center:30,near:60,back:-1,forward:1})){
  el(id).onclick=()=>{pause();seek(Math.abs(value)===1?tick+value:value)};
}
el("run").onclick=()=>{
  if(timer)return pause();
  if(tick===60)seek(0);
  el("run").textContent="Դադար";
  timer=setInterval(()=>{
    seek(tick+1);
    if(tick===60)pause();
  },140);
};
document.addEventListener("visibilitychange",()=>{if(document.hidden)pause()});
seek(tick);
choose(side,engine);

el("least").onclick=()=>{
  pause();
  if(pair)seek(pair.counts.indexOf(Math.min(...pair.counts)));
};
function barWidth(mm){
  const [count,distance]=gauges[mm];
  const bar=el("upright");
  bar.setAttribute("width",mm);
  bar.setAttribute("x",73-mm/2);
  el("scale").textContent=mm+" մմ";
  el("added").textContent=count;
  el("margin").textContent=String(distance).replace(".",",")+" մմ";
  el("inGame").textContent=mm===14?"Խաղի տարբերակը":"Փորձնական չափ";
  mark("widths",Object.keys(gauges).indexOf(String(mm)));
}
for(const width of Object.keys(gauges)){
  const button=document.createElement("button");
  button.textContent=width;
  button.setAttribute("aria-label",width+" մմ");
  button.onclick=()=>barWidth(Number(width));
  el("widths").append(button);
}
barWidth(14);
