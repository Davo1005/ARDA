const el=id=>document.getElementById(id);
const shots=[
  ["door","Դռնից դեպի ժամացույցը"],["entry","Արվեստանոցի շեմին"],["stairs","Աստիճանների մոտ"],
  ["outside","Նավամատույցի բակը"],["return","Բազրիքի մոտ"],["amber","Սաթագույն թիմը կամրջին"],["cyan","Փիրուզագույն թիմը կամրջին"]
];
let current=0, series, point;
const pick=field=>document.querySelector('input[name='+field+']:checked').value;
const data=i=>measurements[[pick("mode"),pick("size"),shots[i][0]].join("-")];
const file=i=>"views/"+data(i).file;
const fmt=x=>x.toFixed(2);
const x=i=>i*360/71;
function cursor(){
  const i=Number(el("frame").value)-1;
  point.setAttribute("x1",x(i));
  point.setAttribute("x2",x(i));
  el("readout").textContent="Փորձ "+(1+Math.floor(i/36))+" · կադր "+(1+i%36)+" · "+fmt(series[0][i])+" → "+fmt(series[1][i])+" մվ";
}
function plot(){
  const row=data(current), key=Number(el("kind").value);
  el("portrait").hidden=!!row.before;
  el("timings").hidden=!row.before;
  if(!row.before)return;
  const chart=el("plot");
  chart.replaceChildren();
  series=[row.before[key],row.after[key]];
  const max=Math.ceil(Math.max(...series.flat())/5)*5;
  el("peak").textContent=max;
  function add(name,attrs){
    const node=document.createElementNS(chart.namespaceURI,name);
    for(const [k,v] of Object.entries(attrs))node.setAttribute(k,v);
    chart.append(node);
    return node;
  }
  add("line",{x1:180,y1:0,x2:180,y2:108,stroke:"#94a6aa","stroke-dasharray":"3 3"});
  series.forEach((values,k)=>{
    const sorted=[...values].sort((a,b)=>a-b), id=k?"a":"b";
    el(id+"50").textContent=fmt((sorted[35]+sorted[36])/2);
    el(id+"95").textContent=fmt(sorted[Math.ceil(.95*72)-1]);
    for(const first of [0,36]){
      const points=values.slice(first,first+36).map((v,i)=>x(first+i)+","+(107-106*v/max));
      add("polyline",{points:points.join(" "),stroke:k?"var(--new)":"var(--old)"});
    }
  });
  point=add("line",{y1:0,y2:108,stroke:"#142e37"});
  el("hint").textContent=key?
    "Միջակայքը ներառում է նաև բրաուզերի սպասումը։ Գծապատկերի կեսերը առանձին փորձեր են։":
    "Չափել ենք նկարման հրամանի տևողությունը՝ երկու փորձով, ամեն մեկում 36 կադր։ Փոքր թիվն ավելի արագ է։";
  cursor();
}
function show(i){
  current=(i+shots.length)%shots.length;
  const row=data(current);
  el("photo").src=file(current);
  el("photo").alt=el("place").textContent=shots[current][1];
  el("full").href=file(current);
  el("number").textContent="0"+(current+1)+" / 07";
  el("detail").textContent=(row.rain?"Անձրևը տեսանելի է "+row.rain+" պիքսելում։":"Կադրում անձրև չի երևում։")+
    (row.actor?" Խաղացողի ուրվագծի "+row.actor+" հստակ պիքսելները պահպանվել են։":"");
  [...el("views").children].forEach((button,n)=>{
    button.setAttribute("aria-pressed",String(n===current));
    button.firstChild.src=file(n);
  });
  plot();
}
shots.forEach(([,name],i)=>{
  const button=document.createElement("button"), picture=new Image();
  button.setAttribute("aria-label",name);
  button.title=name;
  picture.alt="";
  button.append(picture);
  button.onclick=()=>show(i);
  el("views").append(button);
});
el("frame").oninput=cursor;
el("kind").onchange=plot;
el("prev").onclick=()=>show(current-1);
el("next").onclick=()=>show(current+1);
document.querySelectorAll("input[type=radio]").forEach(input=>input.onchange=()=>show(current));
show(0);
