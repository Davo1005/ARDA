"use strict";

// Source-pixel centres and widths for the two inspection windows.
const street = [
  ["northbound","Աստիճանների դիմաց","Նայիր լապտերի ստորին մասին։ Երեք ոսկե սլաքների վերևում հիմա երկու կապույտ գիծ կա։ Մոտակա կապն ավելի լայն է։",[480,304,242],[480,304,150]],
  ["return","Ջրի կողմից","Նոր գիծը երևում է հին կապի հետևում և մի փոքր ավելի բարձր։ Կապերի արանքից դեռ երևում են ջուրն ու նավակները։",[458,299,242],[458,299,116]],
  ["corner","Բուժարանի անկյունը","Բեռնակիրների ոսկե սլաքներն ու ԱԲ-ի կարմիր աչքը հիմքի տարբեր կողմերին են։ Նոր շերտը վերևի շրջանակից ցածր է։",[466,282,304],[466,281,60]],
  ["street","Փողոցի մյուս կողմից","Հեռվից կապը հազիվ է երևում։ Նայիր խոշորացված հատվածին, ապա փոխիր պատկերի մշակման եղանակը։",[467,279,236],[467,280,58]],
  ["westbound","Կողքից","Կողքից երևում է կապի միայն կարճ հատվածը։ Լապտերի արտաքին լայնությունը մնացել է 44 սմ։",[429,299,230],[426,301,70]]
];
const details = [
  ["tie","Հարավային կապը","Կապույտ էմալի շերտը 12 մմ բարձրություն ունի։ Այն միացնում է երկու հենակները գետնից 1,212 մ բարձրության վրա։",[480,270,496],[624,270,164]],
  ["end","Ամրացման կետը","Երկու ծայրերն էլ 1 մմ մտնում են հենակների մեջ։ Նայիր աջ եզրին՝ տեսնելու համար, թե ինչպես է շերտը միանում կանաչ ձողին։",[490,270,451],[630,269,156]],
  ["porters","Երեք սլաք","Հիմքի երեք ոսկե սլաքները ցույց են տալիս վերելքի ուղղությունը։ Նախկին և նոր կադրերն այստեղ նույնն են։",[482,301,349],[484,296,156]],
  ["fan","Հովհարի զարդը","Մետաղյա հովհարի ծալքերը պահել են բեռնակիրների ոսկեգույն ու ԱԲ-ի կարմիր եզրերը։ Երկու նկարները համընկնում են։",[480,246,432],[485,246,210]],
  ["half-lit","Լույսը բացվելիս","Գիշերային ազդանշանը վառվելուց 675 միլիվայրկյան հետո։ Հաջորդ կադրում կիսալուսնի շուրջն արդեն ամբողջ օղակն է։",[480,255,393],[476,263,186]],
  ["signal","Գիշերային ազդանշանը","Կիսալուսնի չորս աստղերն ու լույսի օղակը տեղում են։ Լապտերի ապակին ամբողջությամբ բաց է մնում։",[480,255,393],[476,263,186]]
];

const el=id=>document.getElementById(id);
let series=0, index=0, mode=0, zoom=0;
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
  el("strength").textContent=pair.counts[tick]+" փիքսել";
  for(const [index,id] of ["first","second"].entries()){
    const ctx=el(id).getContext("2d");
    ctx.drawImage(pair.images[index],tick%8*160,Math.floor(tick/8)*96,160,96,0,0,160,96);
  }
}
async function choose(s,e){
  pause();
  side=s;
  engine=e;
  mark("side",s);
  mark("engine",e);
  const seq=++request;
  const key=(s?"north":"south")+(e?"-canvas":"-webgl");
  pair=null;
  el("run").disabled=true;
  el("status").textContent="Նկարները բեռնվում են…";
  el("strength").textContent="";
  for(const id of ["first","second"])el(id).getContext("2d").clearRect(0,0,160,96);
  const images=["before","after"].map(suffix=>{
    const img=new Image();
    img.src="motion/"+key+"-"+suffix+".webp";
    return img;
  });
  try{
    await Promise.all(images.map(img=>img.decode()));
    if(seq!==request)return;
    pair={images,counts:motion.counts[key]};
    seek(tick);
    el("run").disabled=false;
    el("status").textContent="Թիվը ցույց է տալիս, թե քանի փիքսելի գույն է փոխվել առնվազն 17 աստիճանով՝ 255-ից, գոնե մեկ գունային ալիքում։";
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
