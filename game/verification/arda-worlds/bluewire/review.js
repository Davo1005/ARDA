"use strict";

// Source-pixel centres and widths for the two inspection windows.
const street = [
  ["northbound","Աստիճանների դիմաց","Լապտերի փիրուզագույն շրջանակի տակ նայիր բարակ կապույտ շերտին։ Աջ կողմում երևում են բուժարան տանող աստիճանները։",[480,88,168],[516,83,68]],
  ["corner","Բուժարանի անկյունը","Բեռնակիրների ոսկե սլաքներն ու ԱԲ-ի կարմիր աչքը նույն հիմքի տարբեր կողմերին են։ Շերտը դրված է սլաքների կողմում։",[479,199,304],[469,207,60]],
  ["street","Փողոցի մյուս կողմից","Հեռվից կապույտ շերտը շատ բարակ է։ Մեծացրու աջ հատվածը և նայիր կանաչ ու ոսկեգույն հորիզոնական ձողերի արանքին։",[473,215,236],[465,213,50]],
  ["return","Վերադարձ դեպի ջուր","Դիմացի կողմից բլուրն ու նավակները երևում են ձողերի արանքից։ Կապույտ շերտը հիմա հեռավոր կողմում է։",[461,113,216],[449,110,84]],
  ["westbound","Կողքից","Շերտի ծայրը միանում է ձախ ուղղաձիգ ձողին։ Լապտերի արտաքին լայնությունը մնացել է 44 սմ։",[431,99,182],[425,101,63]]
];
const details = [
  ["tie","Կապույտ էմալը","Կապույտ շերտն ունի 408 մմ երկարություն և 8 մմ բարձրություն։ Այն ամրացված է հարավային երկու ձողերին։",[486,269,473],[625,270,175]],
  ["end","Ամրացման կետը","Երկու ծայրերն էլ 1 մմ մտնում են հենակների մեջ։ Աջ կողմի նավակով սալիկը երևում է ինչպես առաջ։",[452,269,409],[574,267,156]],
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
  el("impact").textContent=i===0?
    "28-րդ քայլին կրակոցը դիպչում է կանգնած A3-ին։ Նրա ուրվագիծը երկու պատկերում էլ զբաղեցնում է 69 պիքսել։":
    [28,30,31,33][i]+"-րդ քայլին նշանառության գիծն անցնում է կապույտ շերտով։ Լապտերը կանգնեցնում է կրակոցը։ Շարժվող A6-ը դեռ երևում է "+[69,54,54,46][i]+" պիքսելի վրա։";
}
Array.from(el("moments").children).forEach((b,i)=>b.onclick=()=>moment(i));
moment(2);
