"use strict";

// Each photograph has two square inspection windows in source pixels.
const street = [
  ["lantern","Նամակ երկնքում","Կարմիր ու կապույտ ժապավենները թռչունների կողքին են։ Հետևիր բարակ թելին մինչև կամրջի վրա լուսավորված պատուհանը։",[463,148,279],[469,88,110]],
  ["valley","Գծերի ծայրին","Կանգնած դիրքից ծածկի լամպը փակում է օդապարուկի գագաթը։ Կենտրոնում, որտեղ միանում են երկնքի երկու եզրերը, հիմա կամրջի կամարներն են։",[495,195,374],[477,263,123]],
  ["train","Վագոնի մոտ","Շրջվիր դեպի ձախ։ Կամրջի մուտքի մոտ, թռչունների տակ, փոքրիկ տնակի լույսն է վառվում։",[595,184,363],[484,236,83]],
  ["bridge","Աշտարակի աչքը","ԱԲ-ի աչքը երևում է հեռվից։ Աշտարակի երկու կողմերից ձգվող մալուխները հասնում են կամրջի բազրիքին։",[392,183,262],[390,138,87]],
  ["east","Կայարանի պատը","Քարե պատի ուղղությամբ երևում է, թե ինչպես է կամուրջն իջնում դեպի հովտի տները։",[459,245,327],[498,258,128]]
];
const details = [
  ["kite","Փոստատան պատուհանը","Տնակի տանիքից բարձրացող թելն անցնում է հեռագրասյան լարերի վրայով։",[207,195,301],[176,193,139]],
  ["eye","Պողպատե հենարանները","Աշտարակի տակով մեկ շարքով ձգվում են կամարները։ Մեջտեղում երևում է հենարանների խաչաձև ցանցը։",[482,169,333],[489,140,174]],
  ["sunset","Երեկոյան հերթափոխը","Կայարանի սյան հետևում կամրջի առաջին լույսն է։ Աջ կողմում լարը կախ է ընկել մինչև բազրիքը։",[442,190,355],[558,179,137]],
  ["lines","Հեռագրալարերը","Կքանստած դիրքից գծերի վրայով երևում են երկու առանձին լարերը։ Դրանց միջև փոքր պահակատնակներն են։",[784,186,303],[778,179,147]]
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
  el("foot").textContent=(series ? "2×" : "1×")+" · 960 × 540";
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
