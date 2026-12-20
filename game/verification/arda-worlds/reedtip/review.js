"use strict";

// Focus boxes are measured in the source frame. The combat replay is 640 × 360.
const street = [
  ["jamb","Խոհանոցի մուտքը","Դռան նեղ կողին փնտրիր եղեգի հինգ տերևները։ Փայտի ծայրը թեք է, իսկ քարե հիմքը ցույց է տալիս հին անկյունը։",[480,294,362],[482,236,129]],
  ["reed","Կտրված լարը","Կարմիր աչքի միջով վեր է խոյանում եղեգը։ Խոհարարներն այս նշանն են թողել սուրհանդակի համար։",[480,292,477],[480,382,158]],
  ["lane","Նրբանցքից ներս","Կապույտ սալիկի կողքին երևում է սպիտակ հովանոցը։ Հետևիր սլաքին ու շրջանցիր վաճառասեղանի ծայրը։",[476,316,435],[479,398,105]],
  ["kitchen","Սուրհանդակի ելքը","Խոհանոցից նայելիս դեպի անցումը տանում է աջ թեքվող սլաքը։ Արույրե ամրակների կողքին երևում է եղեգի նշանը։",[511,301,346],[489,306,136]],
  ["cap","Սալիկի ծայրը","Վերևի սալիկը դռան մոտ թեքվում է փայտի հետ միասին։ Ամրակների ծայրերը ցույց են տալիս, թե մինչև ուր է հասնում պատը։",[480,333,333],[482,265,124]]
];
const details = [
  ["stand","Կանգնած դիրքից","Հովանոցով նկարի ձախ եզրին երևում է սուրհանդակի թիկնոցի ոսկեգույն ծայրը։ Նախկինում փայտե անկյունն ամբողջությամբ ծածկում էր այն։",[483,347,110],[484,350,49]],
  ["crouch","Կծկված դիրքից","Դիտողը կծկվել է, հակառակորդը մնացել է նույն տեղում։ Մեծացրու հատվածը և հետևիր թիկնոցի ծայրին։",[483,310,122],[484,292,60]],
  ["near","Վերևից, մոտիկից","Նույն անկյունն է կրկնակի խոշորացմամբ։ Սուրհանդակի թիկնոցի միայն փոքր մասն է դուրս գալիս ամրակների արանքից։",[488,417,201],[487,421,92]],
  ["low","Ներքևից, մոտիկից","Նայիր թեք փայտի և մուգ պատի միջև եղած բացվածքին։ Դռան եզրն այժմ երևում է թիկնոցի կողքին։",[485,316,170],[485,315,93]]
];
const encounters = [
  ["lane-hidden","Մինչև առաջին քայլը","Հակառակորդը կծկված է նրբանցքում։ Սկզբնական դիրքից սերվերը երկու տարբերակում էլ գրանցում է հարվածը։ Այժմ տեսանելի է նաև ուսի մի մասը։",[322,235,92],[323,235,47]],
  ["low-0","Երկուսն էլ կծկված","Խոհանոցի նույն կետից նայիր ավելի ցածր դիրքով։ Ուսի դեղին հատվածը հայտնվում է դռան ձախ կողմում։",[323,201,88],[323,202,47]],
  ["low-3","Շարժման սկիզբը","Դիտողը կողք է շարժվել վայրկյանի մեկ քսաներորդի ընթացքում։ Նեղ բացվածքը լայնանում է։",[324,200,88],[324,202,47]],
  ["lane-first","Կողք շարժվելիս","Վայրկյանի մեկ տասներորդ անց երկու կադրերում էլ երևում է հակառակորդի թիկնոցը։",[327,234,86],[326,233,48]],
  ["lane-open","Բաց անցումը","Այստեղ արդեն երևում են նաև կապույտ ծալքերը։ Տեսանելի ուսը դեռ չի նշանակում, որ պատի միջով կրակոցը կանցնի։",[332,235,93],[332,235,49]]
];

const el=id=>document.getElementById(id);
let series=0, index=0, mode=0, zoom=0;
const entries=()=>[street,details,encounters][series];
const path=(id,side)=>(series===2?"edges/":"views/")+side+"/"+id+(mode?"-canvas.webp":"-webgl.webp");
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
    const width=series===2?640:960;
    const [x,y,size]=focus[zoom];
    detail.src=path(id,frame);
    detail.style.width=(width*100/size)+"%";
    detail.style.left=(50+(width/2-x)*100/size)+"%";
    detail.style.top=(50+(width*9/32-y)*100/size)+"%";
  }
  el("save").href=el("after").src;
  el("label").textContent=title;
  el("caption").textContent=caption;
  el("foot").textContent=series===2 ? "Խաղացողի տեսադաշտից · 640 × 360" :
    series ? "Նույն կետից · "+(index<2?"1×":"2×") : "Շուկայի ներսից և նրբանցքից · 960 × 540";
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
Array.from(el("series").children).forEach((b,i)=>b.onclick=()=>select(i,0,mode,i===0?0:1));
Array.from(el("renderer").children).forEach((b,i)=>b.onclick=()=>select(series,index,i,zoom));
Array.from(el("zoom").children).forEach((b,i)=>b.onclick=()=>(zoom=i,mark("zoom",i),show(index)));
el("prev").onclick=()=>show(index-1);
el("next").onclick=()=>show(index+1);
el("slider").oninput=e=>split(e.target.value);
el("old").onclick=()=>split(100);
el("fresh").onclick=()=>split(0);
select(series,index,mode,zoom);
