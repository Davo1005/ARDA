"use strict";

// Both focus boxes use the original 960 by 540 game frame.
const street = [
  ["corner","Շուկայի անկյունը","Կանաչ ձողերը բարձրանում են քարի չորս անկյուններից։ Երկու բարակ օղակները ցույց են տալիս, թե սյունը որտեղ է կանգնեցնում կրակոցը։", [480,206,402],[480,111,92]],
  ["street","Կամարի մոտ","Ձախից երևում է բուժկետի խաչը, աջից՝ նավի սալիկը։ Դրանց միջև փնտրիր ոսկեգույն կիսալուսինը։", [480,213,395],[480,307,120]],
  ["westbound","Արևելքից","Կարմիրն այստեղ ԱԲ-ի գույնն է։ Սյան վերևի կարմիր գծերը կրկնում են հիմքի վրայի աչքի գույնը։", [480,235,454],[480,145,164]],
  ["northbound","Դեպի աստիճանները","Բեռնակիրները սյան այս կողմում իրենց նշանն են թողել։ Ոսկե գիծն անցնում է կանաչ երկաթի մի եզրից մյուսը։",[480,242,452],[480,144,170]],
  ["return","Վերադարձին","Երբ աստիճաններից հետ ես գալիս, երևում են նաև շրջանակի մյուս երկու եզրերը։ Մեջտեղի բացվածքով դեռ կարելի է տեսնել անցորդին։",[480,240,456],[480,121,165]]
];
const details = [
  ["fan","Երկու գույն, երկու կողմ","Ոսկեգույն գծերը միանում են բեռնակիրների շեղանկյանը, կարմիրները՝ մեքենայինը։ Նույն նշանները կրկնվում են լապտերի հիմքի մոտ։",[480,224,418],[569,216,167]],
  ["controller","Կարմիր աչքը","ԱԲ-ն փակել է անջատիչը։ Լապտերի շուրջը շրջվելիս նայիր ոսկեգույն երեսին։",[480,220,430],[480,128,246]],
  ["porters","Վերև տանող նշանը","Հաշվիր մուգ կապույտ սալիկի սլաքները։ Յուրաքանչյուր սլաք լապտերին մեկ կայծ է տալիս։",[480,220,430],[480,128,246]],
  ["signal","Կիսալուսինը","Լույսը վառելուց հետո կապույտ ապակու մեջ երևում է կիսալուսինը։ Այդ նշանը գործի է դնում սալիկի փոքրիկ տրամվայը։",[480,280,516],[480,424,222]]
];

const encounters = [
  ["hit-28","Աստիճանի եզրին","Սյան ձախ կողմում փնտրիր աստիճաններին կանգնած խաղացողին։ Ընտրիր «Ուրվագիծ»՝ նրա տեսանելի մասը սպիտակով տեսնելու համար։",78,69],
  ["downhill-28","Հակառակ ուղղությամբ","Այստեղ մյուս թիմի անդամը հեռու է։ Փոքր հատված է երևում, իսկ նոր շրջանակը դրանից մեկ պիքսել է ծածկում։",19,18],
  ["overlap-36","Ո՞վ է փակում տեսարանը","Առաջին խաղացողն ամբողջությամբ ծածկում է նրանից հեռու գտնվողին։ Հաջորդ կադրում նույն տեսարանն է՝ առանց առաջին խաղացողի։",0,0],
  ["clear-36","Երբ առաջինը հեռանում է","Նայիր նույն հատվածին։ Այժմ երևում է երկրորդ խաղացողը։ Փորձի համար այստեղ հեռացվել է միայն առաջինը, լապտերը տեղում է։",75,72],
  ["pass-39","Բաց կրակագիծ","Այս պահին կրակողն արդեն տեսնում է հեռու կանգնած խաղացողին։ Նոր շրջանակն այստեղ նրա ուրվագծից ոչ մի պիքսել չի ծածկում։",57,57]
];

const el=id=>document.getElementById(id);
let series=0, index=0, mode=0, zoom=0;
const entries=()=>[street,details,encounters][series];
const path=(id,side)=>series===2 ? "edges/"+side+"/"+id+".webp" : "views/"+side+"/"+id+(mode?"-canvas.webp":"-webgl.webp");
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
    if(series===2){
      detail.src="edges/"+frame+"/"+id+"-crop.png";
      detail.style.width="200%";
      detail.style.left=zoom ? "0%" : "100%";
      detail.style.top="50%";
      continue;
    }
    const [x,y,size]=focus[zoom];
    detail.src=path(id,frame);
    detail.style.width=(96000/size)+"%";
    detail.style.left=(50+(480-x)*100/size)+"%";
    detail.style.top=(50+(270-y)*100/size)+"%";
  }
  el("save").href=el("after").src;
  el("label").textContent=title;
  el("caption").textContent=caption;
  el("foot").textContent=series===2 ?
    "Ուրվագիծը 800 × 450 կադրում՝ "+focus[0]+" → "+focus[1]+" պիքսել" : series?"Մանրամասները խաղի 2× դիտակով":"Տեսախցիկը խաղացողի աչքերի բարձրության վրա է։";
  el("count").textContent="Կադր "+(index+1)+" / "+rows.length;
  mark("shots",index);
}
function select(s,i,m,z){
  series=s;
  mode=m;
  zoom=z;
  el("renderer").hidden=s===2;
  el("zoom").lastElementChild.textContent=s===2?"Ուրվագիծ":"Խոշոր";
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
Array.from(el("series").children).forEach((b,i)=>b.onclick=()=>select(i,0,mode,i===2?1:0));
Array.from(el("renderer").children).forEach((b,i)=>b.onclick=()=>select(series,index,i,zoom));
Array.from(el("zoom").children).forEach((b,i)=>b.onclick=()=>(zoom=i,mark("zoom",i),show(index)));
el("prev").onclick=()=>show(index-1);
el("next").onclick=()=>show(index+1);
el("slider").oninput=e=>split(e.target.value);
el("old").onclick=()=>split(100);
el("fresh").onclick=()=>split(0);
select(series,index,mode,zoom);
