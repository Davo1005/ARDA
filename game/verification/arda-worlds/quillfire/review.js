"use strict";

const tiles = [
  ["cold", "Ձմռան լռությունը", "Ձյունը ծածկել է երեք ծխնելույզները։ Առաջին սալիկի մուգ դռները հիշեցնում են այն առավոտը, երբ թաղամասում բոլոր վառարանները մարեցին։"],
  ["watch", "Հսկող աչքը", "ԱԲ-ի երկնագույն աչքը հսկում է արտադրամասը։ Վերևի անցուղու վրա նույն գույնով են նշված մեքենայի հոսանքագծերը։"],
  ["cutter", "Կտրված գիծը", "Կտրիչն անջատել է վառարանների սնուցումը։ Վերև նայիր։ Լարերի պղնձե ծայրերը կախված են իրարից հեռու։"],
  ["bowl", "Ոսկե կարը", "Բրուտները պահեցին ճաքած թասը։ Ոսկե կարով միացրին երկու կեսն ու թասի վրա թողեցին վերանորոգման հետքը։"],
  ["hoopoe", "Կրակ տանող հոպոպը", "Հոպոպը կտուցով մի կայծ է տանում բրուտներին։ Նրա կատարի երեք փետուրներն են հուշում, թե որ վառարանը կարելի է նորից վառել։"],
  ["stitch", "Երեք կար", "Կաթնագույն սափորի կապույտ գոտու վրա երեք ոսկե կար կա։ Հիշիր դրանց թիվը, երբ ջնարակի առաջադրանքում ընտրես ճիշտ կավե բեկորը։"],
  ["dawn", "Առաջին լույսը", "Սառած երկու ճյուղերի միջև երևում է ոսկե լույսը։ Կրակի շուրջը երկնագույն ջնարակը դեռ պահում է ձյան գույնը։"],
  ["ember", "Պահված կայծը", "Բրուտները հուրն են պահել փոքրիկ թասի մեջ։ Հենց այդ կայծից էլ նորից տաքանում է վառարանը։"],
  ["lit", "Տաք տունը", "Վերջին սալիկի լուսավոր դռները ցույց են տալիս բրուտների երազանքը։ Խաղում դու կարող ես վառել աջ վառարանը։"],
];
const kiln = [
  ["return","Վերադարձի ճանապարհը","Այստեղ էր կորչում փետուրի բարակ գիծը։ Ընտրիր Canvas և 1×։ Թեքահարթակի վերևում տեսանելի են երեք փետուրներն էլ։",[[526,186,53],[650,146,88]]],
  ["kilns","Երեք վառարան","Կանգնիր հարթակին ու նայիր վառարանների դռներին։ Աջ դռան վերևում փնտրիր պղնձե օղակով մուգ նշանը։",[[546,206,62],[688,187,99]]],
  ["right","Փետուրի բանալին","Բրուտները երեք լայն ակոս են արել պղնձե փետուրների վրա։ Բաց գույնի միջուկը մուգ ջնարակի ֆոնին կարդացվում է նաև հեռվից։",[[367,207,61],[331,191,109]]],
  ["fired","Վառված հնոցը","Բանալին պտտելուց հետո կրակը երևում է մետաղե դռան բացվածքից։ Նշանը մնում է կամարի կողքին։",[[391,236,106],[382,241,199]]],
  ["jars","Կավե սափորը","Նույն երեք փետուրներն են բրուտների սափորի վրա։ Այստեղ պահպանվել են հին նուրբ գծերը։",[[516,248,83],[631,263,156]]]
];

const el=id=>document.getElementById(id);
let series=0, index=4, mode=0, zoom=0;
const entries=()=>series ? kiln : tiles;
const nameFor=id=>series ? id+"-"+(zoom+1)+"x" : id;
const path=(id,side)=>(series?"edges":"views")+"/"+side+"/"+nameFor(id)+(mode?"-canvas.webp":"-webgl.webp");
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
  const [id,title,caption,focus]=rows[index];
  for(const [frame,crop] of [["after","cropNew"],["before","cropOld"]]){
    el(frame).src=path(id,frame);
    if(series){
      const [x,y,side]=focus[zoom];
      const detail=el(crop);
      detail.src=el(frame).src;
      detail.style.width=(80000/side)+"%";
      detail.style.left=(50+(400-x)*100/side)+"%";
      detail.style.top=(50+(225-y)*100/side)+"%";
    }
  }
  if(!series){
    const file="tiles/"+id+".svg";
    el("tile").src=file;
    el("tile").alt=title;
    el("one").href=file;
    el("one").download="Coalclay-"+id+".svg";
    el("one").title="Ներբեռնել սալիկը";
  }
  el("label").textContent=title;
  el("caption").textContent=caption;
  el("foot").textContent=series ? "Նույն դիտակետը երկու տարբերակներում" : "Սեղմիր մեծ սալիկին՝ ներբեռնելու համար";
  el("count").textContent=(series?"Տեսարան ":"Սալիկ ")+(index+1)+" / "+rows.length;
  mark("shots",index);
}
function select(s,i,m,z){
  series=s;
  mode=m;
  zoom=z;
  el("object").hidden=!!series;
  el("details").hidden=!series;
  mark("series",s);
  mark("renderer",m);
  mark("zoom",z);
  const shots=el("shots");
  shots.classList.toggle("edges",!!s);
  shots.style.setProperty("--n",entries().length);
  shots.replaceChildren(...entries().map(([id,title],j)=>{
    const b=document.createElement("button");
    const img=document.createElement("img");
    if(s)img.className="photo";
    img.src=s ? path(id,"after") : "tiles/"+id+".svg";
    img.alt=title;
    b.title=title;
    b.append(img);
    b.onclick=()=>show(j);
    return b;
  }));
  show(i);
}
Array.from(el("series").children).forEach((b,i)=>b.onclick=()=>select(i,i?0:4,mode,zoom));
Array.from(el("renderer").children).forEach((b,i)=>b.onclick=()=>select(series,index,i,zoom));
Array.from(el("zoom").children).forEach((b,i)=>b.onclick=()=>select(series,index,mode,i));
el("prev").onclick=()=>show(index-1);
el("next").onclick=()=>show(index+1);
el("slider").oninput=e=>split(e.target.value);
el("old").onclick=()=>split(100);
el("fresh").onclick=()=>split(0);
select(series,index,mode,zoom);

// Local file downloads need a same-page URL in Chromium.
for(const source of [el("one"), document.querySelector(".save")]){
  source.addEventListener("click", event=>{
    event.preventDefault();
    const name=source.getAttribute("href").split("/").pop().slice(0,-4);
    const link=document.createElement("a");
    link.href=URL.createObjectURL(new Blob([prints[name]],{type:"image/svg+xml"}));
    link.download=source.download;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(link.href),30000);
  });
}
