"use strict";

// Each photograph has two square inspection windows in source pixels.
const street = [
  ["signal","Հովանոցի երկու կողմում","Ձկան տակ բանալին է, կարմիր աչքի վրայով անցնում է կտրված լարը։ Մոտիկից տեսնելու համար այս կադրի տեսախցիկը բարձրացրել ենք։",[331,177,172],[315,173,87]],
  ["west","Ձկնաշարքի կողմը","Երբ նայում ես բակի միջով, հեռվում երևում է սպիտակ հովանոցով երկրորդ դարպասը։ Միայն այս մուտքն ունի բանալի։",[342,89,175],[342,35,69]],
  ["east","Բակից դեպի շուկա","Հակառակ կողմից էլ ձուկն ու բանալին ձախ կողմում են։ Աջ կողմում շարունակում է երևալ սուրհանդակի պատկերը։",[614,86,164],[618,39,73]],
  ["red","Արևի առաջ","Ձկան լողակի տակ ոսկե բանալու ատամներն են։ Նայիր ջրի փիրուզե ալիքներին ու ներքևի երեք կարված շեղանկյուններին։",[151,140,262],[137,166,123]],
  ["blue","Կտրված լարը","Անջատված կարմիր աչքի վերևում երևում են երկու լարերի ծայրերը։ Կտորի վերին եզրը ձողից կախված է չորս օղակներով։",[813,139,265],[826,109,164]]
];
const details = [
  ["south","Անձրևի տակ","Ձախում վառվում է թղթե լապտերը։ Մուտքի մյուս կողմում սուրհանդակը նամակ է թաքցնում կարմիր հովանոցի տակ։",[355,72,142],[358,54,94]],
  ["north","Արհեստանոցի մոտ","Ոսկեգույն ձողերով կմախքն ու թղթե հովանոցը տեղում են։ Դռան վերևի կարմիր աչքն այս կողմից երևում է թեքությամբ։",[613,72,139],[621,30,58]],
  ["workshop","Վերադարձը","Հետևիր ձկան նշանին դեպի վաճառասեղան։ Հին ցուցանակն ու նոր բանալին նույն կադրում են։",[331,73,144],[325,22,42]],
  ["foot","Սյան եզրը","Կքանստած դիրքից հետևիր փայտի ձախ եզրին։ Ուղղումն ընդամենը 1,5 մմ է։ Էջի ներքևի գծապատկերում երևում է, թե որտեղով է անցնում կրակոցը։",[484,233,296],[485,192,72]]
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
  el("foot").textContent=(["red","blue"].includes(id)?"2×": "1×")+" · 960 × 540" + (["red","blue","signal"].includes(id)?" · Բարձր դիրքից":"");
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

// 30 actual hits, ordered as in routes/comparison.json. Each row gives
// distance along the post edge (mm), dz/dx and 3D path through the old timber (mm).
const shots = [
  [1.083706,0.325068125,0.437737],
  [0.198953,0.53878097,1.477869],
  [0.097057,0.615992384,1.647754],
  [0.662872,0.408340863,0.904231],
  [0.981564,0.569800668,0.596691],
  [0.56784,0.648585987,1.111056],
  [0.824481,0.569681037,0.777444],
  [0.221976,0.338479796,1.349249],
  [0.711295,0.451015456,0.868403],
  [1.294282,0.480289557,0.229073],
  [0.588852,0.545490238,1.041741],
  [0.981564,0.569800668,0.598891],
  [0.588852,0.545490238,1.041741],
  [1.294282,0.480289557,0.229073],
  [1.48279,0.31617193,0.018119],
  [1.083706,0.325068125,0.43917],
  [0.198953,0.53878097,1.482568],
  [0.097057,0.615992384,1.653263],
  [0.662872,0.408340863,0.907667],
  [0.981564,0.569800668,0.598891],
  [0.56784,0.648585987,1.115403],
  [0.824481,0.569681037,0.780629],
  [0.221976,0.338479796,1.355045],
  [0.711295,0.451015456,0.865212],
  [1.294282,0.480289557,0.228216],
  [0.588852,0.545490238,1.037893],
  [0.981564,0.569800668,0.596691],
  [0.588852,0.545490238,1.037893],
  [1.294282,0.480289557,0.228216],
  [1.48279,0.31617193,0.01805]
];
const measure=n=>n.toFixed(3).replace(".",",")+" մմ";
function segment(id,x1,y1,x2,y2){
  for(const [k,v] of Object.entries({x1,y1,x2,y2}))el(id).setAttribute(k,v);
}
function diagram(old){
  const n=Number(el("case").value);
  const [gap,slope,length]=shots[n-1];
  const x=425-170*gap, y=u=>170-(u-x)*slope;
  const left=Math.max(0,x-166/slope), right=Math.min(680,x+170/slope);
  segment("ray",left,y(left),right,y(right));
  segment("contact",170,y(170),x,170);
  el("crossing").setAttribute("cx",x);
  el("timberOld").setAttribute("aria-pressed",String(old));
  el("timberNew").setAttribute("aria-pressed",String(!old));
  for(const id of ["extra","contact"])el(id).style.display=old?"":"none";
  el("sample").textContent=n+" / "+shots.length;
  el("result").textContent=old?
    "Փայտի միջով անցած ուղին՝ "+measure(length) :
    "Հատման կետից մինչև նոր անկյունը՝ "+measure(gap);
}
el("timberOld").onclick=()=>diagram(true);
el("timberNew").onclick=()=>diagram(false);
el("case").oninput=()=>diagram(el("timberOld").getAttribute("aria-pressed")==="true");
diagram(true);
