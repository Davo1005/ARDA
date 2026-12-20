"use strict";

// Source-pixel centres and widths for the two inspection windows.
const street = [
  ["return","Վերադարձ դեպի ջուր","Լապտերի ստորին կեսում նայիր բարակ կապույտ գծին։ Բլուրն ու նավակները դեռ երևում են հենակների արանքում։",[501,302,245],[513,304,103]],
  ["northbound","Աստիճանների դիմաց","Առաջին կապը վերևում է, իսկ նոր շերտը երևում է ավելի ցածր՝ լապտերի միջով։",[480,298,241],[480,299,109]],
  ["corner","Բուժարանի անկյունը","Բեռնակիրների ոսկե սլաքներն ու ԱԲ-ի կարմիր աչքը հիմքի տարբեր կողմերին են։ Նոր շերտը վերևի շրջանակից ցածր է։",[479,282,304],[499,281,60]],
  ["street","Փողոցի մյուս կողմից","Հեռվից կապը հազիվ է երևում։ Նայիր խոշորացված հատվածին, ապա փոխիր պատկերի մշակման եղանակը։",[483,279,236],[495,280,58]],
  ["westbound","Կողքից","Կողքից երևում է կապի միայն կարճ հատվածը։ Լապտերի արտաքին լայնությունը մնացել է 44 սմ։",[490,299,212],[535,301,70]]
];
const details = [
  ["tie","Երկրորդ կապը","Կապույտ էմալի շերտը 8 մմ բարձրություն ունի։ Այն միացնում է երկու հենակները գետնից 1,21 մ բարձրության վրա։",[480,270,496],[624,270,164]],
  ["end","Ամրացման կետը","Երկու ծայրերն էլ 1 մմ մտնում են հենակների մեջ։ Նայիր աջ եզրին՝ տեսնելու համար, թե ինչպես է շերտը միանում կանաչ ձողին։",[466,270,451],[625,269,156]],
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

function moment(i){
  mark("moments",i);
  document.querySelector(".targets").style.setProperty("--shift",(-25*i)+"%");
  const pairs=["A6 → C6","C6 → A6","A8 → C6","C6 → A8"];
  const tick=i<2?413:426;
  el("impact").textContent=tick+"-րդ քայլ · "+pairs[i]+"։ Լապտերը կանգնեցնում է կրակոցը։ Թիրախը դեռ երևում է շերտի երկու կողմերում։";
}
Array.from(el("moments").children).forEach((b,i)=>b.onclick=()=>moment(i));
moment(0);

const film=Array.from(document.querySelectorAll(".triptych canvas"));
const walk=el("walk");
const engines=["webgl","canvas"];
let engine=1, timer=null, loaded=false;
const sheets={};
function pause(){
  clearInterval(timer);
  timer=null;
  el("run").textContent="Դիտել";
}
function step(t){
  walk.value=t;
  el("tick").textContent=t+" / 60";
  document.querySelectorAll(".jump button").forEach(b=>b.setAttribute("aria-pressed",String(+b.textContent===t)));
  if(!loaded)return;
  const mode=engines[engine];
  const current=approach.modes[mode].samples[t];
  const [l,u,r,b]=current.box;
  const x=t%8*360,y=Math.floor(t/8)*204;
  const left=Math.round((l+r)/2)-60,top=Math.round((u+b)/2)-18;
  film.forEach((canvas,i)=>{
    const strip=sheets[mode][i],ctx=canvas.getContext("2d");
    ctx.imageSmoothingEnabled=false;
    ctx.fillStyle="#102c43";
    ctx.fillRect(0,0,360,318);
    ctx.drawImage(strip,x,y,360,204,0,0,360,204);
    ctx.drawImage(strip,x+left,y+top,120,36,0,210,360,108);
    ctx.strokeStyle="#ffc45a";
    ctx.strokeRect(left-.5,top-.5,121,37);
    // Keep the three crops registered. Mark the height outside the strip.
    ctx.fillStyle="#ffd46f";
    ctx.strokeStyle="#102c43";
    for(const [x0,dir] of [[3,1],[357,-1]]){
      ctx.beginPath();
      ctx.moveTo(x0,257);ctx.lineTo(x0+dir*14,264);ctx.lineTo(x0,271);
      ctx.closePath();ctx.fill();ctx.stroke();
    }
    if(i){
      const sample=i===1?thin.modes[mode].samples[t]:current;
      canvas.nextElementSibling.textContent=sample.strong+" պիքսել";
    }
  });
}
el("run").onclick=()=>{
  if(timer){pause();return}
  if(+walk.value===60)step(0);
  el("run").textContent="Կանգնել";
  timer=setInterval(()=>{
    step(+walk.value+1);
    if(+walk.value===60)pause();
  },110);
};
walk.oninput=()=>{pause();step(+walk.value)};
document.querySelectorAll(".jump button").forEach(b=>b.onclick=()=>{pause();step(+b.textContent)});
Array.from(el("engine").children).forEach((b,i)=>b.onclick=()=>{
  engine=i;mark("engine",i);step(+walk.value);
});
document.addEventListener("visibilitychange",()=>{if(document.hidden)pause()});
Promise.all(engines.map(async m=>{
  sheets[m]=await Promise.all(["before","thin","after"].map(async name=>{
    const img=new Image();
    img.src="return/"+m+"-"+name+".webp";
    await img.decode();
    return img;
  }));
})).then(()=>{loaded=true;step(+walk.value);el("motion").dataset.ready="yes"});
