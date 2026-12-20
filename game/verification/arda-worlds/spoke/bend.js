'use strict';
const $=id=>document.getElementById(id);
const scene=()=>data.cases[$('route').value];
const track=()=>data.tracks[scene().route];
const sides=['before','after'];
const frame=$('frame');
const number=(v,k=2)=>Number(v.toFixed(k)).toString().replace('.',',');
const time=ms=>ms+' մվ';
const drift=()=>scene().ticks[1]-scene().ticks[0];
const index=()=>scene().ticks[0]-track().before.start+Math.min(0,drift());
const position=i=>Number(frame.value)-Math.min(0,drift())+i*drift();
const sample=i=>track()[sides[i]].steps[position(i)];
const stamp=f=>'Քայլ '+f.t+' · վերջը՝ '+time(f.ms);
const pairs=[['entry','ledge'],['start','push'],['approach','cross'],['change','coast'],['recover','pivot'],
  ['turn','aligned'],['exit','leave'],['away','lane'],['last','together'],['control','control-exit']];
const switches=new Map(pairs.flatMap(([a,b])=>[[a,b],[b,a]]));
switches.set('finish','together');
switches.set('together','finish');
const summary=(key,id)=>{
  const p=data.tracks[key];
  const at=s=>key==='finish'?p[s].arrival:p[s].turnMs;
  $(id).textContent=at('before')+' → '+time(at('after'));
};
summary('entry','begin');
summary('exit','depart');
summary('finish','goal');
let mode='webgl',clock=0;

function follow(){
  const states=[sample(0),sample(1)];
  // A single physical scale for both plans. Leave room for the direction arrow.
  const scale=Math.min(.94,...states.map(({points:[x,z,u,v]})=>
    Math.min(175/Math.max(Math.abs(x),Math.abs(u)),88/Math.max(Math.abs(z),Math.abs(v)))));
  const at=(x,z)=>(200+x*scale)+' '+(114-z*scale);
  const panels=document.querySelectorAll('article');
  states.forEach((state,i)=>{
    const p=selector=>panels[i].querySelector('.'+selector);
    const [x,z,u,v]=state.points;
    const route=track()[sides[i]];
    const tail=route.steps.slice(Math.max(0,position(i)-4),position(i)+1);
    p('trail').setAttribute('d','M'+tail.map(f=>at(...f.points)).join(' L'));
    p('ring').setAttribute('r',75*scale);
    p('stepLine').setAttribute('d','M'+at(x,z)+' L'+at(u,v));
    p('origin').setAttribute('cx',200+x*scale);
    p('origin').setAttribute('cy',114-z*scale);
    p('direction').setAttribute('transform','translate('+at(u,v)+') rotate('+state.heading+')');
    p('step').textContent=stamp(state)+' · Δ '+time(state.dt);
    state.gap.forEach((d,j)=>p('d'+j).textContent=number(d));
    p('velocity strong').textContent=number(state.speed,3)+' մ/վ';
    p('velocity i').style.width=Math.min(100,state.speed*100/6)+'%';
    let label=state.cursor>track().cursor?(scene().route==='finish'?'Ավարտեց ուղին':'Անցավ հաջորդ կետին'):
      state.t===route.passage?'Հասավ գոտուն':
      state.t<route.passage?'Մոտենում է':'Դեռ նույն կետն է ընտրված';
    p('phase').textContent=label+' · № '+state.cursor;
  });
  frame.setAttribute('aria-valuetext',states.map(stamp).join(' / '));
}
function pause(){
  clearTimeout(clock);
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
  sides.forEach((side,i)=>{
    const fig=$(side),url='views/'+files[i];
    const photo=path[side].steps[row.ticks[i]-path[side].start];
    fig.querySelector('img').src=url;
    fig.querySelector('img').alt=seat+' · '+stamp(photo)+' · '+(i?'նոր':'նախկին')+' ուղի';
    fig.querySelector('a').href=url;
    fig.querySelector('.stamp').textContent=stamp(photo);
  });
  document.querySelector('.pictures').style.setProperty('--focus',row.focus.join('% ')+'%');
  const pairing=row.route==='finish'?'Երկու ավարտները՝ տարբեր պահերի':'Ելքի ուղղությունն ընտրելու քայլը՝ տարբեր պահերի';
  $('stamp').textContent=seat+' · '+(drift()?pairing:'Մեկնարկից անցել է հավասար ժամանակ')+
      (files[0]===files[1]?' · Կադրերը նույնն են':'');
  const alt=switches.get($('route').value);
  $('pair').textContent='Կից կադր · '+[...new Set(data.cases[alt].ticks)].join(' / ');
  $('coords').textContent='X '+number(path.x)+' մ · Z '+number(path.z)+' մ';
  const times=key=>sides.map(side=>time(path[side][key])).join(' → ');
  $('exit').textContent=(row.route==='finish'?'Վերջին քայլի սկիզբը':'Շրջադարձի քայլի սկիզբը')+' · '+times('turnMs');
  $('arrival').textContent='Հասնում է նպատակին · '+times('arrival');
  frame.max=Math.min(path.before.steps.length-1+Math.min(0,drift()),path.after.steps.length-1-Math.max(0,drift()));
}
for(const b of document.querySelectorAll('[data-choice]')){
  b.addEventListener('click',()=>{mode=b.dataset.choice;show();});
}
$('pair').addEventListener('click',()=>{
  $('route').value=switches.get($('route').value);
  show();
  reset();
});
$('route').addEventListener('change',()=>{show();reset();});
function advance(){
  if(frame.value===frame.max){pause();return;}
  const next=track().before.steps[position(0)+1];
  clock=setTimeout(()=>{frame.stepUp();follow();advance();},Math.max(45,6*next.dt));
}
$('play').addEventListener('click',()=>{
  if(clock){pause();return;}
  if(frame.value===frame.max||Number(frame.value)===index()){frame.value=0;follow();}
  $('play').textContent='Դադար';
  $('play').setAttribute('aria-pressed','true');
  advance();
});
$('zoom').addEventListener('click',()=>{
  const zoomed=document.querySelector('.pictures').classList.toggle('zoomed');
  $('zoom').setAttribute('aria-pressed',String(zoomed));
  $('zoom').textContent=zoomed?'Ցույց տալ ամբողջ կադրը':'Մոտեցնել 3×';
});
frame.addEventListener('input',()=>{pause();follow();});
$('reset').addEventListener('click',reset);
show();
reset();
