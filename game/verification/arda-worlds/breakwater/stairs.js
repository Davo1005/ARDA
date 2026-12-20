'use strict';
const $ = id => document.getElementById(id);
const current = {seat:'c4',part:'rail',mode:'webgl'};
const scene = () => passage.cases[current.seat+'-'+current.part];
const track = () => passage.seat[current.seat];
const frame = $('frame');
const distance = mm => (mm===0 ? '0' : mm.toFixed(2).replace('.',','))+' մմ';
const xy = p => [(p[0]-20.25)*100,(17.5-p[1])*100];

function follow(){
  const path=track(), i=Number(frame.value);
  const [x,y]=xy(path.before[i]), [u,v]=xy(path.after[i]);
  $('oldBox').setAttribute('transform','translate('+x+' '+y+')');
  $('newBox').setAttribute('transform','translate('+u+' '+v+')');
  $('oldDot').setAttribute('cx',x);
  $('oldDot').setAttribute('cy',y);
  $('newDot').setAttribute('transform','translate('+u+' '+v+')');
  const axis=scene().wall===26 ? 2 : 3;
  $('first').textContent=distance(path.before[i][axis]);
  $('last').textContent=distance(path.after[i][axis]);
  $('moment').textContent='Քայլ '+(i+path.start)+' · '+path.time[i]+' մվ';
  frame.setAttribute('aria-valuetext',$('moment').textContent);
}
function reset(){
  frame.value=scene().tick-track().start;
  follow();
}
function show(){
  for(const btn of document.querySelectorAll('[data-choice]')){
    btn.setAttribute('aria-pressed',String(current[btn.parentElement.dataset.key]===btn.dataset.choice));
  }
  const row=scene(), path=track();
  const seat=current.seat.toUpperCase(), where=current.part==='rail'?'բազրիքի մոտ':'պատի մոտ';
  ['before','after'].forEach((side,i)=>{
    const fig=$(side),url='views/'+side+'/'+current.mode+'-'+current.seat+'-'+current.part+'.webp';
    fig.querySelector('img').src=url;
    fig.querySelector('img').alt=seat+' '+where+' · '+(i?'նոր':'նախկին')+' ընթացք';
    fig.querySelector('a').href=url;
    fig.querySelector('strong').textContent=distance(row.gaps[i]);
    const line=path[side].map(pair=>xy(pair).join(',')).join(' L');
    $(i?'newPath':'oldPath').setAttribute('d','M'+line);
  });
  document.querySelector('.pictures').style.setProperty('--focus',row.focus.join('% ')+'%');
  $('chosen').setAttribute('d',row.wall===26?'M195 0V200H205V0':'M351 0V316');
  $('stamp').textContent=seat+' · Քայլ '+row.tick+' · Տևողությունը՝ '+row.dt+' մվ · Անցած ժամանակը՝ '+row.ms+' մվ';
  frame.max=path.before.length-1;
  reset();
}
for(const btn of document.querySelectorAll('[data-choice]')){
  btn.addEventListener('click',()=>{
    const key=btn.parentElement.dataset.key;
    current[key]=btn.dataset.choice;
    const i=frame.value;
    show();
    if(key==='mode'){frame.value=i;follow();}
  });
}
$('zoom').addEventListener('click',()=>{
  const zoomed=document.querySelector('.pictures').classList.toggle('zoomed');
  $('zoom').setAttribute('aria-pressed',String(zoomed));
  $('zoom').textContent=zoomed?'Ցույց տալ ամբողջ կադրը':'Մոտեցնել քայլը 3×';
});
frame.addEventListener('input',follow);
$('reset').addEventListener('click',reset);
show();
