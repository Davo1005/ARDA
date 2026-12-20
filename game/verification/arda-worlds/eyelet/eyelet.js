"use strict";
const get=id=>document.getElementById(id);
const sides=["before","after"];
const names=["Մուգ հիմք","Ոսկեգույն երիզ","Կապույտ երիզ","Դիմային կտոր","Ամբողջ նշանը"];
const hints=[
  "Նախկին նշանի հիմքը ծածկում է ամբողջ ութանկյունը։ Նոր տարբերակում մնացել է միայն շրջանակը։",
  "Երկրորդ շերտի եզրերը ներս են ընկած։ Արտաքին մուգ շերտը շրջագծում է ոսկեգույնը։",
  "Աջ նշանի կենտրոնի ցանցը ցույց է տալիս բացվածքը։ Ավելացրու հաջորդ շերտը՝ տեսնելու համար, թե ինչն է ծածկում այն։",
  "Դիմային կտորը ծածկում է բոլոր երեք բացվածքները։ Այն նույնն է երկու տարբերակներում։",
  "Վերջում ավելանում են օղակներն ու նկարը։ Ստորև կարող ես տեսնել նշանը խաղի լուսավորությամբ։"
];
const photos=[
  ["eye","Աչք"],["boat","Նավակ"],["drop","Ջրի կաթիլ"],["market","Շուկայի մուտք"],
  ["ramp","Վերելք"],["landing","Հարթակ"],["turn","Շրջադարձ"],["quay","Նավամատույց"],
  ["door","Արհեստանոցի դուռ"],["floor","Աշխատասրահ"],["loft","Վերնահարկ"],["bench","Աշխատասեղան"],
  ["patch","Կարկատան"],["roll","Կտորի գլան"],["market-SS-c1-48","Հանդիպում շուկայում"],
  ["uphill-SS-a1-64","Վերևից մոտեցում"],["quay-CC-a1-52","Ծածկի մոտ"],["quay-SS-c1-64","Բաց անցում"],
  ["gallery-SS-c1-32","Պատշգամբում"]
];
const presses=(attr,key)=>document.querySelectorAll("[data-"+attr+"]").forEach(
  button=>button.setAttribute("aria-pressed",String(button.dataset[attr]===key)));
let sign="boat", layer=3, mode="webgl", photo=1;
function draw(n){
  layer=Math.max(1,Math.min(5,n));
  get("layer").value=layer;
  get("prev").disabled=layer===1;
  get("next").disabled=layer===5;
  get("name").textContent=layer+"/5 · "+names[layer-1];
  get("caption").textContent=hints[layer-1];
  get("full").setAttribute("aria-pressed",String(layer===5));
  get("full").textContent=layer===5?"Տեսնել շերտերը":"Ամբողջ նշանը";
  presses("sign",sign);
  for(const side of sides){
    const svg=get(side);
    const shapes=window.eyeletArt[sign][side].filter(([level])=>level<layer);
    // Paint adjacent parts of one rim together so SVG antialiasing
    // does not leave a thin line where the game's polygons meet.
    const paths=[];
    for(const [level,fill,points] of shapes){
      const previous=paths.at(-1);
      if(level<3&&previous?.level===level)previous.parts.push(points);
      else paths.push({level,fill,parts:[points]});
    }
    svg.replaceChildren(...paths.map(({fill,parts})=>{
      const p=document.createElementNS(svg.namespaceURI,"path");
      p.setAttribute("fill",fill);
      p.setAttribute("d",parts.map(points=>"M"+points+"Z").join(""));
      return p;
    }));
  }
}
function show(index){
  photo=(index+photos.length)%photos.length;
  get("photo").selectedIndex=photo;
  const [key,title]=photos[photo];
  const src="views/"+key+"-"+mode+".webp";
  get("original").href=src;
  const img=get("original").querySelector("img");
  img.width=photo<14?960:360;
  img.height=photo<14?540:204;
  img.src=src;
  img.alt=title+" · "+mode;
  get("counter").textContent=(photo+1)+" / "+photos.length;
  presses("mode",mode);
  if(photo<3){
    sign=key;
    draw(layer);
  }
}
photos.forEach(([key,title])=>get("photo").add(new Option(title,key)));
get("layer").oninput=e=>draw(Number(e.target.value));
get("prev").onclick=()=>draw(layer-1);
get("next").onclick=()=>draw(layer+1);
get("full").onclick=()=>draw(layer===5?3:5);
get("back").onclick=()=>show(photo-1);
get("forward").onclick=()=>show(photo+1);
get("photo").onchange=e=>show(e.target.selectedIndex);
document.querySelectorAll("[data-sign]").forEach(b=>b.onclick=()=>show(photos.findIndex(p=>p[0]===b.dataset.sign)));
document.querySelectorAll("[data-mode]").forEach(b=>b.onclick=()=>{mode=b.dataset.mode;show(photo)});
show(photo);
