"use strict";
const el=id=>document.getElementById(id);
const canvases=["old","fresh"].map(el);
const labels=["oldInfo","newInfo"].map(el);
const versions=["before","after"];
const stills=[
  ["end","Երկու ձողերը",475,251,580,"Աջ կողմի ուղղահայաց կապույտ ձողն է ավելացել։ Ձախ կողմինն արդեն կար։"],
  ["tie","Աջ եզրը մոտիկից",480,260,350,"Կապույտ ձողը միացնում է վերին կապույտ գոտին ու փողային հորիզոնական ձողը։"],
  ["northbound","Աստիճաններից",480,128,260,"Ապակու աջ եզրի մոտ նոր ձողը տեսանելի է կապույտ աստիճանների ֆոնին։"],
  ["wall","Բուժարանի պատի մոտ",472,119,262,"Հակառակ կողմից նայելիս նոր նշումը երևում է կենտրոնական սյան ձախ կողմում։"],
  ["return","Ջրից վերադառնալիս",449,126,298,"Բազրիքի կողմի նեղ հատվածը կարելի է տեսնել նաև ջրից վերադառնալիս։"],
  ["westbound","Կողքից",452,120,224,"Այստեղ նշումը կողքից է երևում։ Canvas-ի այս կադրում փոփոխություն չկա։"],
  ["corner","Անկյունից",479,217,164,"Հեռվից ձողը մի քանի փիքսել է զբաղեցնում։"],
  ["street","Փողոցի մյուս կողմից",479,228,192,"Խոշորացումը ցույց է տալիս կադրում արդեն եղած մանրամասները։"],
  ["porters","Բեռնակիրների նշանը",480,251,574,"Ներքևի նշանի տեսքը պահպանվել է։"],
  ["fan","Վերին հովհարը",480,232,520,"Վերևի զարդը նախկին տեսքն ունի։"],
  ["half-lit","Ազդանշանը վառվելիս",480,238,520,"Ազդանշանի լույսը միանալուց 675 մվ անց։"],
  ["signal","Ազդանշանը վառված",480,238,520,"Միացումից չորս վայրկյան անց լույսը երկու տարբերակներում էլ նույնն է։"]
];
const walks=[["south","Աստիճանների կողմից"],["across","Ապակու առջևով"],["wall","Պատի երկայնքով"],["north","Ջրի կողմից"]];
const modes=["webgl","canvas"];
const indices={lamp:0,actors:6,walk:0};
let tab="lamp",mode=modes[0],zoom=true,tick=30,timer,pending=0,ready=0,images,counts;
const gallery=()=>window.glasswingLamp[mode];
const scene=()=>tab==="actors"?gallery():tab==="walk"?walks:stills;
const index=()=>indices[tab];
const fullTitle=r=>r.observer.toUpperCase()+" → "+r.target.toUpperCase()+" · "+r.tick+"-րդ քայլ";
const press=(attr,key)=>document.querySelectorAll("[data-"+attr+"]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset[attr]===key)));
function stop(){
  clearInterval(timer);timer=undefined;
  el("play").textContent="Դիտել";
}
function draw(c,img,x,y,w,h){
  c.width=w;c.height=h;
  c.getContext("2d").drawImage(img,x,y,w,h,0,0,w,h);
}
function seek(n){
  tick=n;
  el("frame").value=n;
  el("number").textContent=(n+1)+" / 61";
  [...el("levels").children].forEach((item,i)=>item.classList.toggle("on",n===i));
  const [left,top,right,bottom]=motion.crop;
  const w=right-left,h=bottom-top;
  canvases.forEach((c,i)=>draw(c,images[i],(n%8)*w,Math.floor(n/8)*h,w,h));
  labels[0].textContent=(n+1)+"-րդ կադր";
  labels[1].textContent=counts[n]+" փոխված փիքսել";
  el("caption").textContent="Նույն դիրքից արվել է երկու նկար՝ 360 × 204 չափով։ Այստեղ լապտերի հատվածն է։ Սյունակները ցույց են տալիս, թե յուրաքանչյուր կադրում քանի փիքսելի գույնն է փոխվել ավելի քան 16 միավորով։";
}
async function loadImage(src){
  const pic=new Image();
  pic.src=src;await pic.decode();
  return pic;
}
async function show(){
  stop();
  const seq=++pending;
  const row=scene()[index()];
  const walking=tab==="walk",duel=tab==="actors";
  el("scene").selectedIndex=index();
  el("count").textContent=(index()+1)+" / "+scene().length;
  el("reverse").hidden=!duel;
  el("zoom").hidden=walking;
  el("zoom").textContent=zoom?"Ամբողջ կադրը":"Խոշորացնել";
  el("zoom").setAttribute("aria-pressed",String(zoom));
  el("walkBar").hidden=!walking;
  const key=walking?row[0]+"-"+mode:"";
  el("frame").disabled=el("play").disabled=el("weak").disabled=true;
  const src=walking?motion.names[key].map(f=>"motion/"+f):versions.map(v=>duel?row[v].path:"views/"+v+"/"+row[0]+"-"+mode+".webp");
  try{
    const pics=await Promise.all(src.map(loadImage));
    if(seq!==pending)return;
    if(walking){
      images=pics;
      counts=motion.counts[key];
      const peak=Math.max(...counts);
      el("levels").replaceChildren(...counts.map(value=>{
        const b=document.createElement("i");
        b.style.height=100*value/peak+"%";return b;
      }));
      el("frame").disabled=el("play").disabled=el("weak").disabled=false;
      seek(tick);
    }else{
      let x=0,y=0,w=pics[0].naturalWidth,h=pics[0].naturalHeight;
      if(zoom){
        const [px,py,bw,bh]=duel?row.before.box:[row[2],row[3],0,0];
        const width=duel?Math.max(72,Math.ceil(Math.max(bw,bh)*3.6)):row[4];
        const height=Math.round(width*9/16);
        x=Math.max(0,Math.min(w-width,Math.round(px+bw/2-width/2)));
        y=Math.max(0,Math.min(h-height,Math.round(py+bh/2-height/2)));
        w=width;h=height;
      }
      canvases.forEach((c,i)=>{
        draw(c,pics[i],x,y,w,h);
        labels[i].textContent=duel?row[versions[i]].body+" փիքսել":w+" × "+h;
      });
      if(duel){
        const msg=row.tick===130?"Աջ ձողն այժմ նշում է կրակոցի ճանապարհին եղած ապակին։":row.tick===126?"Ձախ ձողը երկու տարբերակներում էլ կար։":row.pair==="c6-a1"?"Այստեղ ստուգեցինք նաև հետևի ապակին։ Լրացուցիչ երկար ձողը ծածկում էր խաղացողի մի մասը, ուստի այն հանեցինք փորձից հետո։":"Համեմատիր լապտերի մոտ երևացող ուրվագիծը։";
        el("caption").textContent=msg+" Թվերը ցույց են տալիս, թե կադրում քանի փիքսել է զբաղեցնում կերպարը՝ հանդերձանքով։";
      }else el("caption").textContent=row[5];
    }
    ready=seq;
  }catch(error){
    if(seq===pending)el("caption").textContent="Կադրը չբացվեց։ Ստուգիր նկարների պանակը։";
    throw error;
  }
}
function openTab(name,engine=mode){
  tab=name;mode=engine;
  press("mode",mode);press("tab",tab);
  el("scene").replaceChildren(...scene().map((r,i)=>new Option(tab==="actors"?fullTitle(r):r[1],i)));
  return show();
}
function move(d){
  indices[tab]=(index()+d+scene().length)%scene().length;
  return show();
}
document.querySelectorAll("[data-tab]").forEach(b=>b.onclick=()=>openTab(b.dataset.tab));
document.querySelectorAll("[data-mode]").forEach(b=>b.onclick=()=>openTab(tab,b.dataset.mode));
el("scene").onchange=e=>{indices[tab]=e.target.selectedIndex;show()};
el("prev").onclick=()=>move(-1);
el("next").onclick=()=>move(1);
el("reverse").onclick=()=>move(index()%2?-1:1);
el("zoom").onclick=()=>{zoom=!zoom;show()};
el("frame").oninput=e=>{stop();seek(Number(e.target.value))};
el("weak").onclick=()=>{stop();seek(counts.indexOf(Math.min(...counts)))};
el("compare").onclick=async()=>{
  indices.walk=2;
  await openTab("walk","canvas");
  if(tab==="walk"&&ready===pending){
    el("weak").click();
    el("tabs").scrollIntoView({block:"start"});
  }
};
el("play").onclick=()=>{
  if(timer!==undefined)return stop();
  if(tick===60)seek(0);
  el("play").textContent="Կանգնեցնել";
  timer=setInterval(()=>{seek(tick+1);if(tick===60)stop()},130);
};
document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
openTab(tab);
