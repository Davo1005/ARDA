'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],narrow:[360,204],canvas:[640,360]};
const sections={
  pass:['RIME FERRY  /  01','Փակ ջրանցքը',
    'ԱԲ-ն փակել է ջրանցքը։ Բազրիքի նոր կողպեքը երևում է նաև թեքահարթակից։ Քաշիր բաժանարար գիծը և փոխիր քայլը՝ տեսնելու, թե երբ է բացվում կրակագիծը։','routes'],
  banks:['RIME FERRY  /  02','Երկու ափերից',
    'Հետևիր կարմիր գծին մինչև հարավային անցումը։ Ոսկեգույն զույգ շերտերը ցույց են տալիս պատնեշի եզրը։ Որոշ դիրքերից նոր նշանը տեսադաշտից դուրս է։','views'],
  trials:['RIME FERRY  /  03','Որտեղ ամրացնել կողպեքը',
    'Հինգ դիրք նույն բազրիքի վրա։ Ընտրիր հեռավորությունը կենտրոնից։ A8-ի դիրքից համեմատիր կողպեքը, իսկ C7-ի դիրքից՝ հակառակորդի ոտքերը։','routes'],
  salt:['SALT ARCHIVE  /  04   ·   ՓՈՐՁ','Երկու բոտ մեկ միջանցքում',
    'Փորձնական կողային քայլից հետո A1-ը շուտ է հասնում դարակին, բայց ավելի երկար է անցնում A2-ի կողքով։ Ընտրիր A2-ի մեկնարկի պահը և շարժիր ժամանակի ցուցիչը։','salt']
};
const pilots={
  pilot:'Առաջին դիրքում նշանը մոտ է, բայց մասամբ ծածկում է A8-ի ոտքերը։',
  under:'Բազրիքը ծածկում է ցածր ամրացված կողպեքի մի մասը։',
  underb:'Ուրվագիծը պահպանվում է, բայց աղեղի մեծ մասը մնում է ձողի տակ։',
  bridgeb:'Կենտրոնին մոտ նշանն ավելի փոքր է երևում։',
  after:'Խաղում ընտրվել է այս դիրքը։ Կողպեքը տեսանելի է, իսկ հակառակորդի ուրվագիծը պահպանվել է։'
};
const banks={'corner':'Անկյուն','apron':'Սալահատակ','across':'Դիմացի ափ','upstream':'Հոսանքին հակառակ','downstream':'Հոսանքի ուղղությամբ'};
let section, tick, frame, passage, zoomed=false;
function choose(key){
  section=key;
  const [area,heading,caption,folder]=sections[key];
  text('kicker',area); text('heading',heading); text('caption',caption);
  el('evidence').href=folder+'/README.md';
  el('game').href='http://127.0.0.1:5081/?world='+(key==='salt'?'salt-archive':'stockholm');
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===key));
  el('aisle').hidden=key!=='salt';
  el('canal').hidden=key==='salt';
  if(key==='salt')return selectCase(1);
  for(const id of ['assignmentLabel','pathLabel','clock'])el(id).hidden=key!=='pass';
  el('modelLabel').hidden=key!=='trials';
  const eyes=key==='banks' ? Object.entries({'east':'Արևելք','west':'Արևմուտք'}).flatMap(
    ([side,label])=>Object.entries(banks).map(([name,title])=>new Option(label+' · '+title,side+'-'+name))
  ) : [new Option('A8 → C7','a8'),new Option('C7 → A8','c7')];
  el('eye').replaceChildren(...eyes);
  tick=320;
  el('assignment').value='ab';
  el('path').value='aim';
  el('model').value=key==='trials'?'pilot':'after';
  el('divider').value=key==='trials'?0:40;
  zoomed=false;
  render();
}

function render(){
  const mode=el('mode').value, eye=el('eye').value;
  const route=el('path').value, assignment=el('assignment').value;
  const trial=section==='trials', street=section==='banks';
  const tag=trial?el('model').value:'after';
  const ticks=route==='parked'?[320,321,322]:[320,321];
  if(!ticks.includes(tick))tick=321;
  for(const button of el('ticks').children){
    button.hidden=!ticks.includes(+button.value);
    pressed(button,tick===+button.value);
  }
  const key=street?eye:[assignment,eye,route,tick].join('-');
  const name=mode+'-'+key+'.webp';
  frame=ledger.pictures[tag][name];
  el('before').src='views/before/'+name;
  el('after').src='views/'+tag+'/'+name;
  text('newLabel',tag==='after'?'Հետո':'Փորձ');
  el('photo').style.aspectRatio=dims[mode].join(' / ');
  text('arch',frame.before+' → '+frame.after+' պիքսել');
  if(street){
    text('bodyLabel','Փոխված պիքսելներ');
    text('bodyCount',frame.changed);
    text('pulseLabel','Ուժեղ տարբերություն');
    text('pulse',frame.strong+' պիքսել');
    el('pulse').classList.remove('blocked');
    text('context',frame.changed?'Ուժեղ տարբերության դեպքում գույնի գոնե մեկ բաղադրիչը փոխվել է 32 կամ ավելի միավորով։':'Այս դիտակետից երկու նկարները համընկնում են պիքսել առ պիքսել։');
  }else{
    const actor=window.latchmarkRoutes[mode][key];
    const count=frame.body??actor.after;
    text('bodyLabel','Թիրախի ուրվագիծը');
    text('bodyCount',actor.before+' → '+count+' պիքսել');
    text('pulseLabel',trial?'Ուրվագծի կորուստ':'Կրակագիծ');
    text('pulse',trial?(actor.before-count)+' պիքսել':(actor.clear?'Բաց է':'Փակ է'));
    el('pulse').classList.toggle('blocked',trial?actor.before!==count:!actor.clear);
    const margin=actor.clearanceMm;
    text('context',trial?pilots[tag]:
      'Առաջին բաց քայլը '+actor.first+'-ն է։ Այժմ կրակագիծը '+Math.abs(margin).toFixed(1)+' մմ '+(margin<0?'մտնում է պատնեշի սահմանը։':'անցնում է պատնեշի եզրից դուրս։'));
  }
  el('zoom').disabled=!frame.bounds;
  if(!frame.bounds)zoomed=false;
  adjust();
}

function adjust(){
  const split=Number(el('divider').value), zoom=zoomed?3:1;
  const [width,height]=dims[el('mode').value];
  const [x0,y0,x1,y1]=frame.bounds||[0,0,width,height];
  // Centre the changed region in the enlarged view and keep both captures aligned.
  const anchor=mid=>Math.min(100,Math.max(0,(mid*3-.5)*50));
  const cx=anchor((x0+x1)/(2*width)), cy=anchor((y0+y1)/(2*height));
  const css=el('photo').style;
  css.setProperty('--cx',cx+'%');
  css.setProperty('--cy',cy+'%');
  css.setProperty('--scale',zoom);
  css.setProperty('--split',split+'%');
  css.setProperty('--clip',(100-cx-(split-cx)/zoom)+'%');
  el('window').classList.toggle('close',zoomed);
  pressed(el('zoom'),zoomed);
  text('zoom',zoomed?'Վերադառնալ 1×':'Մոտեցնել 3×');
  el('boundary').hidden=split===0||split===100;
  el('apron').hidden=split<27;
  el('newLabel').hidden=split>73;
  el('divider').setAttribute('aria-valuetext','Մինչև '+split+'%, հետո '+(100-split)+'%');
  all('[data-position]').forEach(b=>pressed(b,+b.dataset.position===split));
}

const ns='http://www.w3.org/2000/svg';
let xAt,yAt;
function add(kind,properties,label=''){
  const node=document.createElementNS(ns,kind);
  for(const [key,value] of Object.entries(properties))node.setAttribute(key,value);
  node.textContent=label;
  el('plot').append(node);
  return node;
}
function plot(){
  if(section!=='salt')return;
  const canvas=el('plot'), width=canvas.clientWidth, height=canvas.clientHeight;
  canvas.replaceChildren();
  canvas.setAttribute('viewBox','0 0 '+width+' '+height);
  const left=48, right=width-26, top=23, bottom=height-36;
  xAt=ms=>left+(ms-2550)*(right-left)/550;
  yAt=d=>bottom-(d-.55)*(bottom-top)/1.9;
  add('rect',{x:left,y:yAt(.9),width:right-left,height:bottom-yAt(.9),fill:'#f9e2cf'});
  for(const distance of [.6,.9,1.2,1.5,1.8,2.1,2.4]){
    add('line',{x1:left,y1:yAt(distance),x2:right,y2:yAt(distance),stroke:distance===.9?'#b55d3b':'#e3e6e1'});
    add('text',{x:left-7,y:yAt(distance)+4,'text-anchor':'end'},Math.round(distance*100));
  }
  add('text',{x:6,y:14},'սմ');
  for(let ms=2600;ms<=3100;ms+=width<515?200:100){
    add('text',{x:xAt(ms),y:height-12,'text-anchor':'middle'},ms);
  }
  add('line',{x1:xAt(2800),x2:xAt(2800),y1:top,y2:bottom,stroke:'#776e61','stroke-dasharray':'4 4'});
  add('text',{x:xAt(2800),y:top-4,'text-anchor':'middle'},'2 800 մվ');
  for(const index of [1,2]){
    const d=passage.values.map(([time,...gaps],i)=>
      (i?'L':'M')+xAt(time).toFixed(2)+' '+yAt(gaps[index-1]).toFixed(2)).join(' ');
    add('path',{d,fill:'none',stroke:index===1?'#026864':'#b03d21','stroke-width':2.6,
      'stroke-dasharray':index===1?'none':'7 4'});
  }
  add('line',{id:'needle',y1:top,y2:bottom,stroke:'#102733','stroke-width':1.5});
  for(const n of [1,2])add('circle',{id:'pt'+n,r:n===1?6:3.5,
    fill:n===1?'#026864':'#b03d21',stroke:'white','stroke-width':1.5});
  readTime();
}
function readTime(){
  const point=passage.values[el('time').value], x=xAt(point[0]);
  for(const side of ['x1','x2'])el('needle').setAttribute(side,x);
  for(const n of [1,2]){
    el('pt'+n).setAttribute('cx',x);
    el('pt'+n).setAttribute('cy',yAt(point[n]));
  }
  el('now').value=point[0].toFixed(2)+' մվ';
  el('time').setAttribute('aria-valuetext',el('now').value);
  text('gap',(100*point[1]).toFixed(2)+' → '+(100*point[2]).toFixed(2)+' սմ');
}
function selectCase(index){
  passage=ledger.focus[index];
  all('[data-case]').forEach(b=>pressed(b,+b.dataset.case===index));
  const {original,side,values}=passage;
  el('time').max=values.length-1;
  el('time').value=values.findIndex(v=>v[0]>=side.atMs);
  text('minimum',(original.minimum*100).toFixed(2)+' → '+(side.minimum*100).toFixed(2)+' սմ');
  text('duration',original.totalMs.toFixed(2)+' → '+side.totalMs.toFixed(2)+' մվ');
  text('notes','2 800 մվ պահին A1-ը նորից շարժվում է դեպի դարակը։ Նարնջագույն գոտում կենտրոնների միջև 90 սմ-ից քիչ է։ Մոտ անցնելու տևողությունն աճում է '+(side.totalMs-original.totalMs).toFixed(3)+' մվ-ով։ Այս երկու անցումներում արդյունքը նույնն է՝ անկախ նրանից, թե որ բոտն է առաջինը ընտրում ուղին։');
  plot();
}

for(const button of all('[data-page]'))button.onclick=()=>choose(button.dataset.page);
for(const button of all('[data-position]'))button.onclick=()=>{el('divider').value=button.dataset.position;adjust()};
for(const button of all('[data-case]'))button.onclick=()=>selectCase(+button.dataset.case);
for(const value of [320,321,322]){
  const b=document.createElement('button');
  b.value=b.textContent=value;
  b.onclick=()=>{tick=value;render()};
  el('ticks').append(b);
}
for(const select of all('select'))select.onchange=render;
el('divider').oninput=adjust;
el('zoom').onclick=()=>{zoomed=!zoomed;adjust()};
el('time').oninput=readTime;
window.addEventListener('resize',plot);
function slip(){
  for(const id of ['current','trial'])el(id).src='slip/'+id+'-'+el('slip').value+'.webp';
}
el('slip').onchange=slip;
slip();
choose('pass');
