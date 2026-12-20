'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],narrow:[360,204],canvas:[640,360]};
const scenes={
  slip:['01','Կորած գրառումը','ԱԲ-ն ջնջել է ջրհորի գրառումը։ Բեռնակիրները պատճենը թաքցրել են 19-րդ պահարանի ծայրին։ Բյուրեղի վեց նիստերի տակ կարմիր գիծը կիսվում է։ Քաշիր սպիտակ բաժանարարը՝ կադրերը համեմատելու համար։'],
  tabs:['02','Երբ թուղթը կողքից է երևում','Դիմացի թուղթը կողքից շատ նեղ է երևում։ Կողքի նեղ շերտին կրկնեցինք ծալված անկյունը, բյուրեղն ու ընդհատվող գիծը։ Համեմատիր հատկապես երկու կողային դիտակետերը։'],
  salt:['03 · ՓՈՐՁ','Երկու բոտ մեկ միջանցքում','Փորձում A1-ը կողք է քայլում, եթե հաջորդ 100 մվ ընթացքում բոտերի միջև կանխատեսվող հեռավորությունն առնվազն 90 սմ է։ Փոխիր A2-ի մեկնարկի պահը։ Փորձը խաղում անջատված է։']
};
const cameras={front:'Դիմացից',south:'A2-ի մեկնարկից',west:'Արևմուտքից',east:'Արևելքից',
  near:'Անկյան մոտ',left:'Ձախ կողքից',right:'Աջ կողքից'};
let section, frame, zoomed=false;
function choose(key){
  section=key;
  const [number,title,description]=scenes[key];
  text('kicker','ԱՂԻ ՊԱՀՈՑ  /  '+number);
  text('heading',title);
  text('caption',description);
  const demo=key==='salt', side=key==='tabs';
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===key));
  el('cabinet').hidden=demo;
  el('aisle').hidden=!demo;
  el('evidence').href=(demo?'salt/':'views/')+'README.md';
  if(demo)return plot();
  el('eye').replaceChildren(...Object.entries(cameras).map(([key,title])=>new Option(title,key)));
  el('eye').value=side?'west':'front';
  text('apron',side?'Միայն թուղթը':'Մինչև');
  text('newLabel',side?'Երկու նշանով':'Հետո');
  const buttons=all('[data-position]');
  buttons[0].textContent=side?'Փորձ':'Մինչև';
  buttons[2].textContent=side?'Խաղ':'Հետո';
  el('divider').value=side?'46':'40';
  zoomed=false;
  draw();
}
function draw(){
  const key=el('eye').value,mode=el('mode').value;
  const row=ledger.views[mode+'-'+key],side=section==='tabs';
  frame=side?row.tabs:row.all;
  const file=tag=>'views/'+mode+'-'+tag+'-'+key+'.webp';
  el('before').src=file(side?'paper':'before');
  el('after').src=file('after');
  el('photo').style.aspectRatio=dims[mode].join(' / ');
  text('pixels',frame.pixels);
  text('strong',frame.strong+' պիքսել');
  text('context',!frame.pixels?'Այս դիրքից կողային նշանները չեն երևում։ Երկու կադրերը նույնն են։':
    (side?'Ձախ կադրում կողային նշանները հանված են։ ':'Ձախ կադրում նախկին պահարանն է։ ')+
    'Մեծ տարբերություն ենք հաշվել, երբ գույնի որևէ բաղադրիչը փոխվել է առնվազն 32 միավորով։');
  el('zoom').disabled=!frame.pixels;
  if(!frame.pixels)zoomed=false;
  adjust();
}
function adjust(){
  const split=Number(el('divider').value), zoom=zoomed?3:1;
  const [width,height]=dims[el('mode').value];
  const [x0,y0,x1,y1]=frame.bounds.length?frame.bounds:[0,0,width,height];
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
  el('divider').setAttribute('aria-valuetext',el('apron').textContent+' '+split+'%, '+el('newLabel').textContent+' '+(100-split)+'%');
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
  xAt=ms=>left+(ms-2100)*(right-left)/200;
  yAt=cm=>bottom-(cm-55)*(bottom-top)/25;
  const rows=ledger.trials[el('order').selectedIndex][el('burst').selectedIndex];
  add('rect',{x:xAt(2251),y:top,width:right-xAt(2251),height:bottom-top,fill:'#fae6d4'});
  for(let cm=55;cm<=80;cm+=5){
    add('line',{x1:left,x2:right,y1:yAt(cm),y2:yAt(cm),stroke:'#d1d9d7'});
    add('text',{x:left-9,y:yAt(cm)+4,'text-anchor':'end'},cm);
  }
  for(let t=2100;t<=2300;t+=50){
    add('text',{x:xAt(t),y:bottom+20,'text-anchor':'middle'},t);
  }
  add('text',{x:8,y:15},'սմ');
  for(const [col,color] of ['#006961','#b03d21'].entries()){
    const points=rows.map((row,i)=>[xAt(2100+i),yAt(row[col])].join(',')).join(' ');
    add('polyline',{points,stroke:color,'stroke-width':col?2:3,'stroke-dasharray':col?'6 5':'none',fill:'none'});
    add('circle',{id:'dot'+col,r:col?4:6,fill:color});
  }
  add('line',{id:'needle',y1:top,y2:bottom,stroke:'#1b2941','stroke-dasharray':'3 3'});
  update();
}
function update(){
  const t=Number(el('time').value),k=t-2100;
  const [a,b,c,d,saved,predicted,applied]=ledger.trials[el('order').selectedIndex][el('burst').selectedIndex][k];
  el('now').value=t+' մվ';
  for(const key of ['x1','x2'])el('needle').setAttribute(key,xAt(t));
  [a,b].forEach((v,i)=>{
    el('dot'+i).setAttribute('cx',xAt(t));
    el('dot'+i).setAttribute('cy',yAt(v));
  });
  text('gap',a.toFixed(2)+' → '+b.toFixed(2)+' սմ');
  text('duration',c.toFixed(1)+' → '+d.toFixed(1)+' մվ');
  text('gain',saved.toFixed(1)+' մվ');
  text('notes','Առաջիկա 100 մվ-ի կանխատեսումը՝ '+predicted.toFixed(2)+' սմ։ '+
    (applied?'A1-ը կողք է քայլում։ '+(b<a?'Բոտերը ավելի մոտ են անցնում իրար կողքով։':'Այս անցման նվազագույն հեռավորությունը չի փոքրանում։'):
      'A1-ը պահպանում է սկզբնական ուղին։')+' Գունավորված հատվածում կողային քայլը թույլատրվել է։');
}
all('[data-page]').forEach(b=>b.onclick=()=>choose(b.dataset.page));
all('[data-position]').forEach(b=>b.onclick=()=>{el('divider').value=b.dataset.position;adjust()});
for(const id of ['eye','mode'])el(id).onchange=draw;
for(const id of ['order','burst'])el(id).onchange=plot;
el('divider').oninput=adjust;
el('zoom').onclick=()=>{zoomed=!zoomed;adjust()};
el('time').oninput=update;
el('edge').onclick=()=>{el('burst').selectedIndex=2;el('time').value=2251;plot()};
window.addEventListener('resize',plot);
choose('slip');
