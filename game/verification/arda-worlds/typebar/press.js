'use strict';
const $=id=>document.getElementById(id);
const scene=()=>data.cases[$('route').value];
const track=()=>data.tracks[scene().seat];
const deck=()=>scene().seat==='c5';
const frame=$('frame');
const xy=p=>[(p[0]-.65)*70,((deck()?2.5:17.5)-p[1])*70];
const number=(v,k=3)=>Number(v.toFixed(k)).toString().replace('.',',');
const distance=mm=>number(mm)+' մմ';
const time=t=>Math.round((t+1)*1000/60)+' մվ';
const index=()=>scene().tick-track().start;
let mode='webgl', clock=0;
function follow(){
  const path=track(), i=Number(frame.value), tick=path.start+i;
  const [x,y]=xy(path.before[i]), [u,v]=xy(path.after[i]);
  $('oldBox').setAttribute('transform','translate('+x+' '+y+')');
  $('newBox').setAttribute('transform','translate('+u+' '+v+')');
  $('oldDot').setAttribute('cx',x);
  $('oldDot').setAttribute('cy',y);
  $('newDot').setAttribute('transform','translate('+u+' '+v+')');
  $('first').textContent=distance(path.before[i][3]);
  $('last').textContent=distance(path.after[i][3]);
  if(!deck()){
    const start=path.before[i][3], end=path.after[i][3];
    const limit=[10,20,50,100,250,500,1000,2000].find(n=>n>=Math.max(start,end));
    $('limit').textContent='0–'+distance(limit);
    $('oldGap').style.width=start*100/limit+'%';
    $('newGap').style.width=end*100/limit+'%';
  }
  $('moment').textContent='Քայլ '+tick+' · '+time(tick);
  frame.setAttribute('aria-valuetext',$('moment').textContent);
}
function pause(){
  clearInterval(clock);
  clock=0;
  $('play').setAttribute('aria-pressed','false');
  $('play').textContent='Դիտել';
}
function reset(){
  pause();
  frame.value=index();
  follow();
}
function show(){
  for(const b of document.querySelectorAll('[data-choice]')){
    b.setAttribute('aria-pressed',String(mode===b.dataset.choice));
  }
  const row=scene(), path=track(), seat=row.seat.toUpperCase();
  const files=row.files[mode];
  ['before','after'].forEach((side,i)=>{
    const fig=$(side),url='views/'+files[i];
    fig.querySelector('img').src=url;
    fig.querySelector('img').alt=seat+' · '+$('route').selectedOptions[0].textContent+' · '+(i?'նոր':'նախկին')+' ուղի';
    fig.querySelector('a').href=url;
    fig.querySelector('.caption span').textContent=deck()?'Մինչև նպատակը':'Բացը';
    fig.querySelector('strong').textContent=distance(path[side][index()][3]);
    const line=path[side].map(point=>xy(point).join(',')).join(' L');
    $(i?'newPath':'oldPath').setAttribute('d','M'+line);
  });
  document.querySelector('.pictures').style.setProperty('--focus',row.focus.join('% ')+'%');
  $('press').style.display=deck()?'none':'';
  $('detail').hidden=deck();
  $('platform').style.display=deck()?'':'none';
  $('caption').textContent=deck()?'Մոտեցումը հակառակ կողմից':'Բացը մամլիչի և բոտի միջև';
  $('stamp').textContent=seat+' · Քայլ '+row.tick+' · '+time(row.tick)+(files[0]===files[1]?' · Կադրերը նույնն են':'');
  $('explain').textContent=deck()?'C5-ը գալիս է մյուս կողմից։ Թվերը ցույց են տալիս հարթության վրա մնացած ճանապարհը մինչև նպատակի կետը։':
    'Քառակուսին բոտի զբաղեցրած տեղն է։ Մամլիչի շուրջ կետագծով նշված է այն սահմանը, որին բոտի կենտրոնը կարող է հասնել եզրին դիպչելիս։';
  $('legend').textContent='Սահեցրու կամ դիտիր երկու ուղիները միաժամանակ։ Լուսանկարների պահը մնում է անփոփոխ։';
  $('finish').textContent='Նպատակին հասնելու ժամանակը · '+time(path.last[0])+' → '+time(path.last[1]);
  frame.max=path.before.length-1;
}
for(const b of document.querySelectorAll('[data-choice]')){
  b.addEventListener('click',()=>{mode=b.dataset.choice;show();follow();});
}
$('route').addEventListener('change',()=>{show();reset();});
$('play').addEventListener('click',()=>{
  if(clock){pause();return;}
  if(frame.value===frame.max||Number(frame.value)===index()){frame.value=0;follow();}
  $('play').textContent='Դադար';
  $('play').setAttribute('aria-pressed','true');
  clock=setInterval(()=>{
    frame.stepUp();
    follow();
    if(frame.value===frame.max)pause();
  },75);
});
$('zoom').addEventListener('click',()=>{
  const zoomed=document.querySelector('.pictures').classList.toggle('zoomed');
  $('zoom').setAttribute('aria-pressed',String(zoomed));
  $('zoom').textContent=zoomed?'Ցույց տալ ամբողջ կադրը':'Մոտեցնել քայլը 3×';
});
frame.addEventListener('input',()=>{pause();follow();});
$('reset').addEventListener('click',reset);
show();
reset();
