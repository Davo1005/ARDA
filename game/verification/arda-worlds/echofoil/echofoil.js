"use strict";
const el = id => document.getElementById(id);
const place=el("place"), route=el("route");
const press=(button,chosen)=>button.setAttribute("aria-pressed",String(chosen));
let page, path=[], tab=1, side="both";

function action(text,fn) {
  const b=document.createElement("button");
  b.textContent=text;
  b.onclick=fn;
  return b;
}

function photo(id,src,alt) {
  const img=el(id);
  img.src=src;
  img.alt=page.name+" · "+alt;
}

function compare(value) {
  side=value;
  el("left").hidden=value==="after";
  el("right").hidden=value==="before";
  for(const button of document.querySelectorAll("[data-mode]"))press(button,button.dataset.mode===value);
}

function switchTo(index) {
  tab=index;
  ["play","album","comparison"].forEach((id,i)=>{el(id).hidden=i!==tab;});
  for(const button of document.querySelectorAll("[data-tab]"))press(button,Number(button.dataset.tab)===index);
  const example=page.examples[el("example").selectedIndex];
  photo("before","story/"+example.before,"Մինչև");
  photo("after","story/"+example.after,"Հետո");
  compare(side);
}

function showTrail(focus=false) {
  const rows=page.cases.filter(r=>r.launch===route.value && path.every((v,i)=>r.answers[i]===v));
  const record=rows[0];
  el("steps").replaceChildren(...path.map((pick,i)=>{
    const li=document.createElement("li");
    const button=action(pick,()=>{path=path.slice(0,i);showTrail(true);});
    button.title="Փոխել այս քայլը";
    li.append(button);
    return li;
  }));
  const choices=[...new Set(rows.map(r=>r.answers[path.length]))].filter(Boolean);
  el("options").replaceChildren(...choices.map(choice=>action(choice,()=>{
    path.push(choice);
    showTrail(true);
  })));
  const text=el("result");
  text.replaceChildren();
  if(path.length===4){
    const heading=document.createElement("b");
    const line=document.createElement("p");
    const next=document.createElement("span");
    const kind={new:"Այս ճանապարհին առաջին անգամ",first:"Վերադարձ առաջին հուշմանը",
      second:"Վերադարձ երկրորդ հուշմանը",third:"Վերադարձ երրորդ հուշմանը",repeat:"Չորրորդ հուշումը կրկնվեց"};
    heading.textContent=record.ending?"Պատմության ավարտ":kind[record.outcome];
    line.lang="en";
    line.textContent=record.clue;
    next.textContent="Խաղում հասանելի է նաև "+record.choices.join(" · ");
    text.append(heading,line,next);
    text.dataset.id=record.id;
  }else{
    delete text.dataset.id;
    text.textContent="Ընտրիր "+["առաջին","երկրորդ","երրորդ","չորրորդ"][path.length]+" քայլը։ Նախորդ քայլը փոխելու համար սեղմիր դրա անունը։";
  }
  if(focus)(el("options").firstElementChild??el("reset")).focus({preventScroll:true});
}

function select(index) {
  index=(index+book.length)%book.length;
  page=book[index];
  place.selectedIndex=index;
  el("name").textContent=page.name;
  el("role").textContent=page.role;
  el("note").textContent=page.note;
  el("issue").textContent=String(index+1).padStart(2,"0")+" / "+book.length;
  document.documentElement.style.setProperty("--ink",page.ink);
  [...el("grid").children].forEach((b,i)=>press(b,i===index));
  const grid=el("grid"),tile=grid.children[index];
  if(grid.scrollWidth>grid.clientWidth)grid.scrollLeft=tile.offsetLeft-grid.offsetLeft-(grid.clientWidth-tile.offsetWidth)/2;
  const sample=page.cases.find(r=>r.id===page.example);
  photo("shot","story/after-"+page.slug+".jpg",sample.clue);
  const flight=page.flight;
  photo("old","sky/"+flight.photos.before.file,"Հին տեսք");
  photo("new","sky/"+flight.photos.after.file,flight.craft);
  el("craft").textContent=flight.craft;
  el("launch").href="http://127.0.0.1:5081/?world="+encodeURIComponent(sample.world);
  el("site").textContent=flight.site;
  el("directions").textContent=["Explore world",...flight.route].join(" → ");
  el("example").replaceChildren(...page.examples.map(r=>new Option(r.sequence.join(" → "),r.id)));
  el("caption").textContent="Նկարում՝ "+[sample.launch,...sample.answers].join(" → ");
  route.replaceChildren(...[...new Set(page.cases.map(r=>r.launch))].map(s=>new Option(s,s)));
  route.value=sample.launch;
  path=[];
  showTrail();
  switchTo(tab);
}

for(const [i,item] of book.entries()){
  place.append(new Option(item.name,String(i)));
  const b=action("",()=>select(i));
  b.setAttribute("aria-label",item.name);
  b.title=item.name;
  const img=document.createElement("img");
  img.alt="";
  img.src="data:image/svg+xml;charset=UTF-8,"+encodeURIComponent(item.picture);
  b.append(img);
  el("grid").append(b);
}
el("back").onclick=()=>select(place.selectedIndex-1);
el("forward").onclick=()=>select(place.selectedIndex+1);
el("reset").onclick=()=>{path=[];showTrail(true);};
route.onchange=()=>{path=[];showTrail();};
place.onchange=()=>select(place.selectedIndex);
for(const button of document.querySelectorAll("[data-tab]"))button.onclick=()=>switchTo(Number(button.dataset.tab));
for(const button of document.querySelectorAll("[data-mode]"))button.onclick=()=>compare(button.dataset.mode);
function reveal(value) {
  el("range").value=value;
  el("range").setAttribute("aria-valuetext",value+"% հին տեսք");
  el("lens").style.setProperty("--split",value+"%");
  el("line").hidden=value===0||value===100;
  press(el("now"),value===0);
  press(el("prior"),value===100);
}
el("range").oninput=e=>reveal(Number(e.target.value));
el("prior").onclick=()=>reveal(100);
el("now").onclick=()=>reveal(0);
el("example").onchange=()=>switchTo(2);
reveal(0);
select(23);
