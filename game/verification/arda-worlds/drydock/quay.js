'use strict';
const $=id=>document.getElementById(id);
const route=$('route'), slider=$('frame'), photos=document.querySelector('.pictures');
const notes={
  entry:'A2-ն անցնում է սեղանի ու սանդուղքի արանքով։ Դիտակետը դռան շեմից փոքր-ինչ դուրս է։ Նայիր, թե որ կադրում են անձրևի հետքեր անցնում փայտե հատակի վրայով։',
  stairs:'Դիտակետը տանիքի տակ է։ Այս կողմում բաց դուռ կամ պատուհան չկա։ Լուսանկարները երկու տարբերակներում էլ նույնն են։',
  door:'Բաց դռնից երևում են ժամացույցի աշտարակն ու բակը։ Համեմատիր շեմից այն կողմ ընկնող շիթերն ու ներսի պատերը։',
  window:'Վերին հարկում նայիր ժամացույցի շուրջն ու պատուհանի բացվածքին։ Գրքի բաց էջերը մնում են չոր։',
  outside:'Բաց հրապարակից երևում են շուկան ու նավակը։ Դրսի անձրևը նույն պահին երկու կադրում էլ նույն տեղում է։',
  ice:'Սառցատան սալիկապատ պատերից այն կողմ նավամատույցն է։ Ուշադրություն դարձրու դռան երկու կողերին։',
  loft:'Առագաստների նորոգման արհեստանոցից դուրս է տանում ցուցանակի կողքի դուռը։ Տախտակամածին մոտեցնելու համար ընտրիր դուռը։',
  hall:'Շուկայի արևելյան դռան հետևում դեղին արհեստանոցն է։ Դիտիր փողոցը բացվածքի միջով և համեմատիր շուկայի պատերի հետ։'
};
const focus={entry:[345,110],stairs:[300,160],door:[380,105],window:[382,139],outside:[150,100],ice:[323,200],loft:[295,150],hall:[285,165]};
let engine='webgl', timer=0, request=0;
const sides=['before','after'];
const rows=()=>weather.cases[engine+'-'+route.value];
const row=()=>rows()[Number(slider.value)];
const sources=new Map();
function source(path){
  if(!sources.has(path)){
    const img=new Image();
    img.src='views/'+path;
    sources.set(path,img);
  }
  return sources.get(path);
}
function crop(x,y){
  const pct=(v,n)=>100*Math.min(1,Math.max(0,(4*v/n-.5)/3))+'%';
  photos.style.setProperty('--focus',pct(x,640)+' '+pct(y,360));
  photos.dataset.centre=x+','+y;
}
function clear(){
  clearInterval(timer);
  timer=0;
  $('play').textContent='Դիտել';
  $('play').setAttribute('aria-pressed','false');
}
async function show(){
  const token=++request;
  const r=row(), key=route.value, label=route.selectedOptions[0].textContent;
  photos.setAttribute('aria-busy','true');
  await Promise.all(sides.map(side=>source(r[side]).decode()));
  if(token!==request)return;
  sides.forEach((side,i)=>{
    const fig=$(side),img=fig.querySelector('img'), path=r[side];
    const mask=weather.masks[path],canvas=fig.querySelector('canvas'),ctx=canvas.getContext('2d');
    img.src=source(path).src;
    img.alt=label+' · '+(i?'Նոր':'Նախկին')+' · '+r.ms+' մվ';
    fig.querySelector('a').href='views/'+path;
    fig.querySelector('strong').textContent=mask.length+' պիքսել';
    ctx.clearRect(0,0,640,360);
    ctx.fillStyle='#18374e';
    for(const n of mask)ctx.fillRect(n%640-1,Math.floor(n/640)-1,3,3);
    ctx.fillStyle='#ffe345';
    for(const n of mask)ctx.fillRect(n%640,Math.floor(n/640),1,1);
  });
  $('moment').textContent=(key==='entry'?'Քայլ '+r.t+' · ':'')+r.ms+' մվ';
  slider.setAttribute('aria-valuetext',$('moment').textContent);
  $('place').textContent=label;
  $('note').textContent=notes[key];
  photos.setAttribute('aria-busy','false');
}
function refresh(){
  for(const b of document.querySelectorAll('[data-choice]')){
    b.setAttribute('aria-pressed',String(b.dataset.choice===engine));
  }
  for(const r of rows())for(const side of sides)source(r[side]);
  show();
}
route.addEventListener('change',()=>{clear();crop(...focus[route.value]);refresh();});
for(const b of document.querySelectorAll('[data-choice]')){
  b.addEventListener('click',()=>{engine=b.dataset.choice;clear();refresh();});
}
slider.addEventListener('input',()=>{clear();show();});
$('play').addEventListener('click',()=>{
  if(timer){clear();return;}
  $('play').textContent='Դադար';
  $('play').setAttribute('aria-pressed','true');
  timer=setInterval(()=>{slider.value=(Number(slider.value)+1)%3;show();},650);
});
function toggleZoom(){
  const on=photos.classList.toggle('zoomed');
  $('zoom').setAttribute('aria-pressed',String(on));
  $('zoom').textContent=on?'Ամբողջ կադրը':'Մոտեցնել 4×';
  if(!on)crop(...focus[route.value]);
}
$('zoom').addEventListener('click',toggleZoom);
$('mark').addEventListener('click',()=>{
  const on=photos.classList.toggle('marked');
  $('mark').setAttribute('aria-pressed',String(on));
  $('mark').textContent=on?'Հանել ընդգծումը':'Ընդգծել անձրևը';
});
for(const div of document.querySelectorAll('.photo')){
  div.addEventListener('click',e=>{
    const r=div.querySelector('img').getBoundingClientRect();
    crop((e.clientX-r.left)*640/r.width,(e.clientY-r.top)*360/r.height);
    if(!photos.classList.contains('zoomed'))toggleZoom();
  });
}
document.addEventListener('visibilitychange',()=>{if(document.hidden)clear();});
crop(...focus.entry);
refresh();
