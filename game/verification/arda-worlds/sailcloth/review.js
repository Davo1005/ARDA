"use strict";
const routes=[
  [
    ["door","Կարկատված առագաստը","Մուտքից նայիր կարմիր շերտից վեր։ Մուգ կապույտ կտորի երկու առագաստները ջրի պարկերը կարած վարպետների նշանն են։",547,144,98],
    ["quay","Ջրի կողմից","Բարձրացիր փայտե թեքահարթակով։ Բաց դռան միջից երևում է առագաստը։ Հենց դրա տակ է վարպետի սեղանը։",510,134,114],
    ["loft","Նավահանգստի լույսը","Կանգ առ սրահի կենտրոնում։ Փոքր նշանը կրկնվում է կարի մեքենայի թևին՝ մեծ առագաստից մի քանի քայլ հեռու։",565,113,140],
    ["floor","Արհեստանոցի կենտրոնում","Այստեղով անցնում է Harbour walk երթուղին։ Ձախ պատուհանից երևում է նավահանգիստը, աջ կողմում վարպետը բաց է թողել կտորի գլանը։",590,58,115],
    ["patch","Խոշոր կարերը","Փոքր առագաստների ծալքերը հետևում են կտորի կորությանը։ Հին քսան կարերը դեռ բռնում են կարկատանի բոլոր չորս եզրերը։",474,268,395],
    ["bench","Մեքենայի պիտակը","Ձեռքի անիվից ձախ նայիր արույրե շրջանակին։ Նեղ թիթեղի երկու ծայրերին գամեր են, մեջտեղում՝ նույն նավակը։",248,227,187],
    ["roll","Ձևանմուշը","Փռված կտորի վրա մի օրինակ է մնացել։ Այն տեղավորվում է գլանի ու կտրելու գծի արանքում։",463,396,298]
  ],[
    ["market","Շուկայի մուտքը","Բարձրանալիս նայիր ձախ պատին։ Թեքահարթակին զուգահեռ ոսկեգույն կարը միացնում է երեք պատկեր։",277,121,231],
    ["eye","Զննիչի աչքը","ԱԲ-ի կարմիր աչքը ստուգում է նավամատույց հասած բեռը։ Հաջորդ նկարում կտեսնես, թե ինչ է ցույց տալիս բեռի նշանը։",478,230,500],
    ["boat","Երկու առագաստ","Ջրի պարկերի նշանը հայտնվել է զննիչի շրջանակի մեջ։ Ամենաբարձր առագաստը ձախում է, դեղին կարը՝ նավակի տակ։",481,208,414],
    ["drop","Թաքցրած բեռը","Շարքի վերջին նկարում արդեն ջրի կաթիլն է։ Նույն ալիքները նավակը հասցրել են մինչև այստեղ։",477,234,451],
    ["ramp","Վերջին վերելքը","Տախտակամածի վրա կանգնած հայացքդ շրջիր դեպի ձախ։ Ջրի նշանի տակ բազրիքը տանում է դեպի հարթակ։",173,169,258],
    ["turn","Ձախ շրջադարձը","Ոսկեգույն սլաքները բազրիքի ուղիղ հատվածին են։ Թեքվիր ձախ ու մտիր առագաստագործների արհեստանոց։",480,361,240],
    ["landing","Հայացք հետ","Հարթակից շրջվիր դեպի անցած ճանապարհը։ Բարձրից առաջինը ջրի կաթիլն է երևում, վերջինը՝ զննիչի աչքը։",582,310,276]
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
  mark("paths",route);mark("modes",mode);mark("frames",index);
  all("[data-mark]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.mark===key)));
  id("name").textContent=title;
  id("story").textContent=story;
  id("number").textContent=(index+1)+" / "+entries.length;
  id("view").textContent=["patch","roll"].includes(key)?"Խոշոր պլան · 2×":"Խաղացողի դիրքից · 1×";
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
all("[data-mark]").forEach(b=>b.onclick=()=>{
  divider(15);
  openFrame(1,routes[1].findIndex(r=>r[0]===b.dataset.mark));
});
id("wipe").oninput=e=>divider(e.target.value);
id("old").onclick=()=>divider(100);
id("new").onclick=()=>divider(0);
id("prev").onclick=()=>openFrame(state.route,state.index-1);
id("next").onclick=()=>openFrame(state.route,state.index+1);
openFrame(0,0);
