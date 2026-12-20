'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={wide:[1920,1200],phone:[360,740],desk:[1120,790],touch:[320,568]};
const sections={
  glass:{title:'Նավի պատասխանը',eyes:{two:'Նավակամուրջ · 2×',one:'Նավահանգիստ · 1×'},
    description:'Ջուրը հասել է անձնակազմին։ Քաշիր բաժանարարը ձկան ձախ կողմի ապակու վրայով։ Երկու կադրերն էլ առաքումից հետո են։ Կաթիլը հայտնվում է դրոշը բարձրացնելիս ու անհետանում, երբ այն իջեցնում ես։'},
  play:{title:'Երկու դրոշ, երկու ժամացույց',eyes:{locker:'Փրկօղակ',snare:'Սխալ դրոշ',hoist:'Ձուկ',trap:'Սխալ ժամացույց',pump:'Պոմպ',water:'Ջրի առաքում',clear:'Վերադարձ'},
    description:'Դիտիր խաղի ամբողջ էկրանը։ Սկսիր պահարանից և փորձիր երկու խաբկանքն էլ։ Ճիշտ ընտրությունը ձկան դրոշն ու նավի ավազի ժամացույցն են։'},
  salt:{title:'Երբ ուղիները հատվում են',description:'Աղի պահոցի առանձին փորձն է։ Հետևիր բոտերի շարժմանը փորձի 2,5-րդ վայրկյանից։ Տեղաշարժիր ժամանակի ցուցիչը։ Երբ շրջանները հատվում են, կենտրոնների միջև 90 սմ-ից քիչ է մնում։'}
};
const hint={locker:'Նայիր փրկօղակին։ Դրա կողքի ձուկը նավավարների նշանն է։',
  snare:'Կարթը տանում է ԱԲ-ի լիցքավորման կետ։ Վերադարձիր պահարան։',
  hoist:'Ձկան կողքի ապակին դեռ դատարկ է։ Գտիր նավի ժամացույցը։',
  trap:'Պահեստի ժամացույցով ջուրը գնում է դեպի ԱԲ-ի մարտկոցները։',
  pump:'Ավազն այստեղ ազատ է թափվում։ Ժամանակն է բարձրացնել դրոշը։',
  water:'Ձկան կողքին կաթիլ ու երկու ալիք են երևում։ Այժմ կարելի է իջեցնել դրոշը։',
  clear:'Դրոշը տեղում է։ Կարող ես նորից անցնել առաջադրանքը։'};
const choices=(id,data)=>el(id).replaceChildren(...Object.entries(data).map(([key,label])=>new Option(label,key)));
let section, frame, zoomed=false;
function choose(name){
  const spec=sections[name], game=name==='play', salt=name==='salt';
  section=name;
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===name));
  text('kicker',salt?'SALT ARCHIVE   /   03':game?'BREAKWATER   /   02':'BREAKWATER   /   01');
  text('heading',spec.title);
  text('caption',spec.description);
  el('track').hidden=!salt;
  el('cabinet').hidden=salt;
  if(salt)return plot();
  choices('eye',spec.eyes);
  choices('mode',game?{desk:'Ստեղնաշար',touch:'Հպում'}:{wide:'1920 × 1200',phone:'360 × 740'});
  if(innerWidth<520)el('mode').value=game?'touch':'phone';
  zoomed=false;
  draw();
}
function draw(){
  const mode=el('mode').value, id=el('eye').value, [w,h]=dims[mode];
  const play=section==='play', z=id==='two'?2:1;
  const row=ledger.water[w+'-'+z];
  el('photo').classList.toggle('portrait',w<h);
  el('photo').style.aspectRatio=w+'/'+h;
  for(const side of ['before','after']){
    const base=side==='before'?'../goldtrace/tug/':'water/';
    el(side).src=play?'tour/'+side+'-sounding-'+w+'-'+id+'.jpg':base+w+'-water-'+z+'x.webp';
  }
  frame={bounds:[]};
  if(play){
    text('context',hint[id]);
    text('firstLabel','Այցեր');text('markers',ledger.visits[w]);
    text('secondLabel','Կադր');text('pixels',w+' × '+h);
    text('thirdLabel','Նշանն ապակուն');text('pulse',id==='water'?'Երևում է':'Չկա');
  }else{
    frame.bounds=row.box;
    text('context','Թվերը ցույց են տալիս, թե կաթիլն ու ալիքները քանի պիքսել են փոխել խաղում։ Բացիկի վրա էլ նույն նշանն է։');
    text('firstLabel','WebGL');text('markers',row.webgl+' պիքսել');
    text('secondLabel','Canvas');text('pixels',row.canvas+' պիքսել');
    text('thirdLabel','Ապակուց դուրս');text('pulse','0 պիքսել');
  }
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

for(const b of all('[data-page]'))b.onclick=()=>choose(b.dataset.page);
for(const b of all('[data-position]'))b.onclick=()=>{el('divider').value=b.dataset.position;adjust()};
for(const id of ['mode','eye'])el(id).onchange=draw;
el('divider').oninput=adjust;
el('zoom').onclick=()=>{zoomed=!zoomed;adjust()};
function plot(){
  const r=ledger.tracks.filter(t=>t.order===el('order').value)[+el('clock').value];
  const i=+el('tick').value;
  const point=([t,x,z,u,v],b)=>[290+130*((b?u:x)-21.7),160+130*((b?v:z)-5.4)];
  for(const [k,id] of ['A','B'].entries()){
    el('path'+id).setAttribute('d','M'+r.actual.map(p=>point(p,k).join(',')).join('L'));
    const [x,y]=point(r.actual[i],k);
    el(id).setAttribute('transform','translate('+x+' '+y+')');
    el('gap').setAttribute('x'+(k+1),x);
    el('gap').setAttribute('y'+(k+1),y);
  }
  const distance=([t,x,z,u,v])=>(Math.hypot(x-u,z-v)*100).toFixed(1)+' սմ';
  text('time',10*i+' մվ');
  text('space',distance(r.actual[i]));
  text('held',i<=15?distance(r.held[i]):'Մինչև 150 մվ');
  text('turn',r.turn+' մվ');
  text('summary','Փորձում A1-ը կողք է թեքվում։ Առաջին 150 մվ-ի համար կա նաև նույն հրամանները պահելու չափում։ Այս տարբերակը խաղում անջատված է։');
}
choices('clock',ledger.tracks.slice(0,5).map(t=>t.burst.join(' · ')||'Հավասար քայլեր'));
el('clock').value='2';
el('order').onchange=el('clock').onchange=el('tick').oninput=plot;
choose('glass');
