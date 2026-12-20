'use strict';
const $ = id => document.getElementById(id);
const scene = () => replay[$('route').value];
const frame = $('frame');
const display = v => v.toFixed(3).replace('.',',').replace(/,?0+$/,'') || '0';
const distance = mm => display(mm)+' մմ';
const xy = p => [(scene().surface===5?140:265)+p[0]/10,66+p[1]/10];
let mode='webgl', clock=0;

function follow(){
  const path=scene(), i=Number(frame.value), tick=path.tick+i-18;
  const [x,y]=xy(path.before[i]), [u,v]=xy(path.after[i]);
  $('oldBox').setAttribute('transform','translate('+x+' '+y+')');
  $('newBox').setAttribute('transform','translate('+u+' '+v+')');
  $('oldDot').setAttribute('cx',x);
  $('oldDot').setAttribute('cy',y);
  $('newDot').setAttribute('transform','translate('+u+' '+v+')');
  $('oldStep').textContent='Կասեցվել է '+distance(path.before[i][2]);
  $('newStep').textContent='Կասեցվել է '+distance(path.after[i][2]);
  $('first').textContent=distance(path.before[i][1]);
  $('last').textContent=distance(path.after[i][1]);
  $('moment').textContent='Քայլ '+tick+' · '+Math.round((tick+1)*1000/60)+' մվ';
  frame.setAttribute('aria-valuetext',$('moment').textContent);
}
function stop(){
  clearInterval(clock);
  clock=0;
  $('play').setAttribute('aria-pressed','false');
  $('play').textContent='Դիտել';
}
function reset(){
  stop();
  frame.value=18;
  follow();
}
function show(){
  for(const btn of document.querySelectorAll('[data-choice]')){
    btn.setAttribute('aria-pressed',String(mode===btn.dataset.choice));
  }
  const row=scene(), west=row.surface===5;
  const where=west?'սանդուղքի մոտ':'հարթակի մոտ';
  ['before','after'].forEach((side,i)=>{
    const fig=$(side),url='views/'+side+'/'+mode+'-'+$('route').value+'.webp';
    fig.querySelector('img').src=url;
    fig.querySelector('img').alt=row.seat+' '+where+' · '+(i?'նոր':'նախկին')+' ընթացք';
    fig.querySelector('a').href=url;
    fig.querySelector('strong').textContent=distance(row.clip[i]);
    const line=row[side].map(pair=>xy(pair).join(',')).join(' L');
    $(i?'newPath':'oldPath').setAttribute('d','M'+line);
  });
  document.querySelector('.pictures').style.setProperty('--focus',row.focus.join('% ')+'%');
  $('east').style.display=west?'none':'';
  $('west').style.display=west?'':'none';
  $('edge').setAttribute('d',west?'M0 66H140':'M265 66H490');
  $('count').textContent='Այս ուղու վրա շարժումը սահմանափակվել է '+row.steps[0]+' քայլում՝ նախկինում, '+row.steps[1]+' քայլում՝ հիմա։';
  $('stamp').textContent=row.seat+' '+where+' · Քայլ '+row.tick+' · '+Math.round((row.tick+1)*1000/60)+' մվ';
  frame.max=row.before.length-1;
}
for(const btn of document.querySelectorAll('[data-choice]')){
  btn.addEventListener('click',()=>{mode=btn.dataset.choice;show();});
}
$('route').addEventListener('change',()=>{show();reset();});
$('play').addEventListener('click',()=>{
  if(clock){stop();return;}
  if(frame.value===frame.max || frame.value==='18'){frame.value=0;follow();}
  $('play').textContent='Դադար';
  $('play').setAttribute('aria-pressed','true');
  clock=setInterval(()=>{
    frame.stepUp();
    follow();
    if(frame.value===frame.max) stop();
  },100);
});
$('zoom').addEventListener('click',()=>{
  const zoomed=document.querySelector('.pictures').classList.toggle('zoomed');
  $('zoom').setAttribute('aria-pressed',String(zoomed));
  $('zoom').textContent=zoomed?'Ցույց տալ ամբողջ կադրը':'Մոտեցնել քայլը 3×';
});
frame.addEventListener('input',()=>{stop();follow();});
$('reset').addEventListener('click',reset);
show();
reset();
