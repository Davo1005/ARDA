"use strict";
const routes=[
  [
    [
      "port",
      "Արգելված նավամատույցը",
      "Նայիր երկու բազրիքներին։ Ինչ-որ մեկը սպիտակ ներկով ջնջել է ԱԲ-ի աչքը, իսկ ոսկեգույն եզրի տակ բացվում է խմելու ջուրը տեղափոխող նավի պատմությունը։",
      525,
      341,
      380
    ],
    [
      "quay",
      "Երկու պաշտպանիչ եզր",
      "Առջևում առագաստագործների բաց դուռն է։ Երկու վահանակները թեքահարթակի հետ բարձրանում են, հետո իջնում հին բազրիքի մակարդակից ցածր։",
      291,
      322,
      201
    ],
    [
      "west",
      "Անջատված աչքը",
      "Փողոցից բաց նշանառություն էր թվում։ Նոր մուգ վահանակը ցույց է տալիս, թե մարմնի որ մասն է բազրիքի հետևում։",
      480,
      312,
      400
    ],
    [
      "beacon",
      "Փարոսի լույսը",
      "Արևմտյան եզրին լույսի ոսկեգույն շողը ձգվում է թռչունների ուղղությամբ։ Ափին հասնելու համար նավին մնում է անցնել վերջին ալիքները։",
      650,
      172,
      330
    ],
    [
      "stern",
      "Մյուս ափը",
      "Մյուս կողմից երևում է արևելյան բազրիքի նկարազարդումը։ Ոսկեգույն եզրը շարունակվում է մինչև շեմը։",
      404,
      319,
      325
    ],
    [
      "low",
      "Ալիքների վրայով",
      "Ձախ եզրին երևացող նավը ջուր է տանում դեպի երկու ջրաշտարակները։ Ներքևում կարող ես բացել ամբողջ վահանակն ու գտնել դրանք։",
      111,
      133,
      270
    ],
    [
      "lantern",
      "Թեքահարթակից",
      "Բարձրանալիս ձախ նայիր։ Նույն փարոսը երևում է նաև ներսից։ Վահանակը չի նեղացրել ճանապարհը։",
      359,
      368,
      317
    ]
  ],
  [
    [
      "east",
      "Շուկայի շրջադարձը",
      "Ձախ պատի երեք պատկերն ավարտվում է ջրի կաթիլով։ Աջ բազրիքը նույն ճանապարհը նշում է երկու սպիտակ առագաստով։",
      467,
      282,
      261
    ],
    [
      "street",
      "Փողոցից",
      "Շենքի անկյունից երևում է միայն վահանակի մի մասը։ Ոսկեգույն եզրը հուշում է, թե որտեղ է սկսվում պատսպարումը։",
      222,
      281,
      277
    ],
    [
      "market",
      "Թեքահարթակի ստորոտին",
      "Անցիր երկու բազրիքների արանքով։ Ոսկեգույն կարը ձախ պատին է, աջում՝ առագաստների նշանը։",
      777,
      301,
      202
    ],
    [
      "gallery",
      "Առագաստների նշանը",
      "Նույն նախշը կգտնես արհեստանոցում՝ կարկատած առագաստին, կարի մեքենային ու կտորի ձևանմուշին։",
      492,
      291,
      375
    ],
    [
      "back",
      "Վերադարձի տեսքը",
      "Վերևից հատկապես լավ է երևում, թե մինչև որ կետն է հասնում վահանակը։ Բազրիքի կողքով անցնող ճանապարհը բաց է։",
      395,
      414,
      236
    ],
    [
      "lane",
      "Ջրի մակարդակը",
      "Նրբանցքից նայիր պատուհանի ներքևին։ Մուգ սանդղակի մեջտեղում փոքր կաթիլ կա։ Դրա երկու կողմերում արույրագույն գծերը նշում են սահմանները։",
      480,
      99,
      150
    ],
    [
      "sill",
      "Ներսից դեպի նրբանցք",
      "Սանդղակը մեկ բացվածքում է։ Վերևի ձողերն ու կողքի բացվածքները մնացել են իրենց տեղում։",
      479,
      383,
      250
    ]
  ]
];
const id=name=>document.getElementById(name);
const all=query=>Array.from(document.querySelectorAll(query));
const state={route:0,index:0,mode:0};
const url=(name,side)=>"views/"+side+"/"+name+(state.mode?"-canvas.webp":"-webgl.webp");
const mark=(key,i)=>all("#"+key+" button").forEach((b,j)=>b.setAttribute("aria-pressed",String(i===j)));
let generation=0;
function divider(v){
  id("wipe").value=v;
  document.documentElement.style.setProperty("--wipe",v+"%");
}
async function openFrame(route,index,mode=state.mode){
  const request=++generation;
  const entries=routes[route];
  index=(index+entries.length)%entries.length;
  Object.assign(state,{route,index,mode});
  const [key,title,story,x,y,size]=entries[index];
  id("frames").replaceChildren(...entries.map(([name,caption],i)=>{
    const b=document.createElement("button"),photo=new Image();
    photo.src=url(name,"after");photo.alt=caption;
    b.title=caption;b.onclick=()=>openFrame(route,i);b.append(photo);
    return b;
  }));
  updateSight();mark("paths",route);mark("modes",mode);mark("frames",index);
  id("name").textContent=title;
  id("story").textContent=story;
  id("number").textContent=(index+1)+" / "+entries.length;
  id("view").textContent="Խաղացողի դիրքից · 1×";
  id("full").href=url(key,"after");
  id("after").src=url(key,"after");id("before").src=url(key,"before");
  const root=document.querySelector(".pictures");
  root.dataset.ready="";
  try{
    await Promise.all([id("before").decode(),id("after").decode()]);
  }catch(error){
    if(request!==generation)return;
    throw error;
  }
  if(request!==generation)return;
  for(const [source,dest] of [["before","left"],["after","right"]]){
    const ctx=id(dest).getContext("2d"),height=size*300/320;
    ctx.imageSmoothingEnabled=size>320;
    ctx.drawImage(id(source),Math.max(0,Math.min(x-size/2,960-size)),Math.max(0,Math.min(y-height/2,540-height)),
      size,height,0,0,320,300);
  }
  root.dataset.ready=key;
}
all("#paths button").forEach((b,i)=>b.onclick=()=>{divider(20);openFrame(i,0)});
all("#modes button").forEach((b,i)=>b.onclick=()=>openFrame(state.route,state.index,i));
id("wipe").oninput=e=>divider(e.target.value);
id("old").onclick=()=>divider(100);
id("new").onclick=()=>divider(0);
id("prev").onclick=()=>openFrame(state.route,state.index-1);
id("next").onclick=()=>openFrame(state.route,state.index+1);
function updateSight(){
  const [where,side,you,rival]=["where","side","you","rival"].map(key=>id(key).value);
  const file=(state.mode?"canvas":"360-off")+"-"+where+"-rail-"+side+"-"+you+rival+".webp";
  id("first").src="sight/before/"+file;
  id("last").src="sight/after/"+file;
}
all("#choices select").forEach(s=>s.onchange=updateSight);
openFrame(0,0);
