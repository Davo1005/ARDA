'use strict';
const $ = id => document.getElementById(id);
const current = {seat:'c4',part:'26',mode:'webgl',variant:'90'};
const key = () => current.seat+'-'+current.variant;
const scene = () => passage.cases[key()+'-'+current.part];
const track = () => passage.paths[key()];
const frame = $('frame');
const distance = mm => Number(mm.toFixed(3)).toString().replace('.',',')+' մմ';
const xy = p => [(p[0]-20.25)*100,(17.5-p[1])*100];
const when = (path,i) => path.startTime[i]+path.durations[i];
const corners = {'26':'Բազրիք · 26','20':'Պատ · 20','22':'Պատ · 22'};
const marks = {'26':'M195 0V200H205V0','20':'M0 316H351','22':'M351 0V316'};
let timer=0;

function follow(){
  const path=track(), i=Number(frame.value);
  const [x,y]=xy(path.before[i]), [u,v]=xy(path.after[i]);
  $('oldBox').setAttribute('transform','translate('+x+' '+y+')');
  $('newBox').setAttribute('transform','translate('+u+' '+v+')');
  $('oldDot').setAttribute('cx',x);
  $('oldDot').setAttribute('cy',y);
  $('newDot').setAttribute('transform','translate('+u+' '+v+')');
  const axis=scene().axis, a=path.before[i][axis], b=path.after[i][axis];
  $('first').textContent=distance(a);
  $('last').textContent=distance(b);
  const limit=[1,5,10,20,50,100,200,500,1000,2000,5000].find(mm=>mm>=a&&mm>=b);
  $('oldGauge').style.width=100*a/limit+'%';
  $('newGauge').style.width=100*b/limit+'%';
  $('middle').textContent=distance(limit/2);
  $('limit').textContent=distance(limit);
  $('moment').textContent='Քայլ '+(i+path.start)+' · '+when(path,i)+' մվ';
  frame.setAttribute('aria-valuetext',$('moment').textContent);
}
function pause(){
  clearTimeout(timer);
  timer=0;
  $('play').setAttribute('aria-pressed','false');
  $('play').textContent='Դիտել';
}
function reset(){
  pause();
  frame.value=scene().tick-track().start;
  follow();
}
function advance(){
  if(frame.value===frame.max){pause();return;}
  const delay=track().durations[Number(frame.value)+1];
  timer=setTimeout(()=>{frame.stepUp();follow();advance();},Math.max(50,delay*5));
}
function tabs(){
  const choices=current.variant==='90'?['26','20','22']:['step','wall'];
  const step=current.seat==='c4'?625:329;
  const labels={...corners,step:'Կարճ քայլ · '+step,wall:'Պատ · 22 · քայլ '+(step+2)};
  $('tabs').replaceChildren(...choices.map(part=>{
    const btn=document.createElement('button');
    btn.dataset.part=part;
    btn.textContent=labels[part];
    btn.onclick=()=>{current.part=part;show();reset();};
    return btn;
  }));
}
function show(){
  for(const btn of document.querySelectorAll('[data-choice]')){
    btn.setAttribute('aria-pressed',String(current[btn.parentElement.dataset.key]===btn.dataset.choice));
  }
  for(const btn of $('tabs').children)btn.setAttribute('aria-pressed',String(btn.dataset.part===current.part));
  const row=scene(), path=track(), index=row.tick-path.start;
  const files=row.files[current.mode], seat=current.seat.toUpperCase();
  ['before','after'].forEach((side,i)=>{
    const fig=$(side), url='views/'+files[i];
    fig.querySelector('img').src=url;
    fig.querySelector('img').alt=seat+' · '+corners[row.wall]+' · '+(i?'նոր':'նախկին')+' ընթացք';
    fig.querySelector('a').href=url;
    fig.querySelector('strong').textContent=distance(row.gaps[i]);
    const line=path[side].map(pair=>xy(pair).join(',')).join(' L');
    $(i?'newPath':'oldPath').setAttribute('d','M'+line);
  });
  document.querySelector('.pictures').style.setProperty('--focus',row.focus.join('% ')+'%');
  $('chosen').setAttribute('d',marks[row.wall]);
  $('stamp').textContent=seat+' · Քայլ '+row.tick+' · Տևողությունը՝ '+path.durations[index]+
    ' մվ · Անցած ժամանակը՝ '+when(path,index)+' մվ'+(files[0]===files[1]?' · Նույն կադրը':'');
  $('title').textContent=corners[row.wall]+' · '+seat;
  const step=current.seat==='c4'?625:329;
  const minimum = 'Նոր ուղու ամենափոքր բացը՝ '+distance(row.minima[1])+' · քայլ '+row.near[1];
  $('closest').textContent=minimum+' ↗';
  $('finish').textContent='Ավարտը՝ '+path.arrival[0]+' → '+path.arrival[1]+' մվ';
  $('schedule').textContent=current.variant==='90'?
    'Յուրաքանչյուր 71 մվ տևող քայլը երկարացրել ենք մինչև 90 մվ։ Հին ուղում երեք հպում կար։':
    'Կրճատել ենք միայն '+step+'-րդ քայլը՝ 71-ից '+current.variant+' մվ։ Երկու քայլ անց բոտը դիպչում էր պատին։';
  frame.max=path.before.length-1;
}
$('variant').addEventListener('change',()=>{
  const long=$('variant').value==='90';
  if(long!==(current.variant==='90'))current.part=long?'26':'wall';
  current.variant=$('variant').value;
  tabs();show();reset();
});
for(const btn of document.querySelectorAll('[data-choice]')){
  btn.addEventListener('click',()=>{
    const tag=btn.parentElement.dataset.key;
    current[tag]=btn.dataset.choice;
    if(tag==='seat'){tabs();show();reset();}
    else{show();follow();}
  });
}
$('zoom').addEventListener('click',()=>{
  const zoomed=document.querySelector('.pictures').classList.toggle('zoomed');
  $('zoom').setAttribute('aria-pressed',String(zoomed));
  $('zoom').textContent=zoomed?'Ցույց տալ ամբողջ կադրը':'Մոտեցնել քայլը 3×';
});
$('play').addEventListener('click',()=>{
  if(timer){pause();return;}
  if(frame.value===frame.max||Number(frame.value)===scene().tick-track().start){frame.value=0;follow();}
  $('play').textContent='Դադար';
  $('play').setAttribute('aria-pressed','true');
  advance();
});
frame.addEventListener('input',()=>{pause();follow();});
$('reset').addEventListener('click',reset);
$('closest').addEventListener('click',()=>{pause();frame.value=scene().near[1]-track().start;follow();});
tabs();
show();
reset();
