'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={wide:[1328,898],mid:[1044,552],phone:[288,141],desk:[1120,790],touch:[320,568]};
const sizes={wide:1920,mid:1120,phone:320,desk:1120,touch:320};
const sections={
  glass:{title:'Երրորդ կնիքը',eyes:{two:'Մոտիկից · 2×',one:'Ափից · 1×'},
    description:'ԱԲ-ն քանդում է ջրարգելակը։ Անձնակազմը երկու տափաշիշ է ուղարկում մյուս ափ։ Երրորդը դարպասի տակ է։ «Check seals» ընտրելուց հետո նրա կնիքն էլ է ոսկեգույն փայլում։ Շարժիր բաժանարարը կենտրոնի կաթիլի վրայով։'},
  play:{title:'Ջրի ճանապարհը',eyes:{pump:'Պոմպ',cord:'Պարան',wheel:'Անիվ',clamp:'Բռնիչ',jam:'Սխալ շարժում',gate:'Կիսաբաց դարպաս',blocked:'Փակ դարպաս',ready:'Սպասում',sail:'Քարշակում',safe:'Ստուգում'},
    description:'Անցիր ճանապարհը պոմպից մինչև դարպաս։ Խաղի երկու տարբերակներում էլ ստիպված կլինես տարբերել անձնակազմի նշաններն ԱԲ-ի թողած հետքերից։'},
  salt:{title:'Բոտերի միջև տարածությունը',description:'Աղի պահոցի փորձը խաղում անջատված է։ Փոխիր A2-ի մեկնարկի պահը կամ հրամանների հերթը։ Գծերը ցույց են տալիս բոտերի կենտրոնների միջև ամենափոքր հեռավորությունը՝ սանտիմետրերով։'}
};
const hint={pump:'Պոմպի մոտ գտիր ջրի երեք տափաշիշը։',cord:'Բաց գույնի պարանը տանում է դեպի ջրարգելակի անիվը։',
  wheel:'Փնտրիր արույրե սլաքը։',clamp:'ԱԲ-ի բռնիչը կտրել է պարանը։',
  jam:'Բռնիչը խցանվեց։ Վերադարձիր պարանին։',gate:'Փնտրիր անձնակազմի երեք կաթիլները։',
  blocked:'Կանաչ շերտերով դուռը փակ է։',ready:'Երկու նավակները դեռ ճանապարհ չեն ընկել։',
  sail:'Երկու նավակների հետևում ալիքներ են մնում։ Կադրերը վերցված են շարժման տարբեր պահերին։',
  safe:'Կենտրոնի տափաշշի կնիքն արձագանքում է միայն ստուգելուց հետո։'};
const choices=(id,data)=>el(id).replaceChildren(...Object.entries(data).map(([key,label])=>new Option(label,key)));
let section, frame, zoomed=false;
function choose(name){
  const spec=sections[name], game=name==='play', salt=name==='salt';
  section=name;
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===name));
  text('kicker',salt?'SALT ARCHIVE   /   03':game?'TIDEGLASS WORKS   /   02':'TIDEGLASS WORKS   /   01');
  text('heading',spec.title);
  text('caption',spec.description);
  el('track').hidden=!salt;
  el('cabinet').hidden=salt;
  if(salt)return plot();
  choices('eye',spec.eyes);
  choices('mode',game?{desk:'Ստեղնաշար',touch:'Հպում'}:{wide:'1920 × 1200',mid:'1120 × 790',phone:'320 × 568'});
  if(innerWidth<520)el('mode').value=game?'touch':'phone';
  zoomed=!game;
  draw();
}
function draw(){
  const mode=el('mode').value, id=el('eye').value, [w,h]=dims[mode],width=sizes[mode];
  const play=section==='play', z=id==='two'?2:1;
  const row=ledger.seals[width+'-'+z];
  el('photo').classList.toggle('portrait',w<h);
  el('photo').style.aspectRatio=w+'/'+h;
  for(const side of ['before','after']){
    el(side).src=play?'tour/'+side+'-ferryman-'+w+'-'+id+'.jpg':'glass/'+side+'-'+width+'-'+z+'.png';
  }
  frame={bounds:[]};
  if(play){
    text('context',hint[id]);
    text('firstLabel','Այցեր');text('markers',ledger.visits[w]);
    text('secondLabel','Կադր');text('pixels',w+' × '+h);
    text('thirdLabel','Կնիքի փայլը');text('pulse',id==='safe'?'Երևում է':'Չկա');
  }else{
    frame.bounds=row.box;
    text('context','Ձախում հին տարբերակն է, աջում՝ նորը։ Չափվել են միայն կնիքի փոփոխված պիքսելները։ Բացիկն էլ պահում է երեք ոսկեգույն կաթիլները։');
    text('firstLabel','WebGL');text('markers',row.webgl+' պիքսել');
    text('secondLabel','Canvas');text('pixels',row.canvas+' պիքսել');
    text('thirdLabel','Շրջանակից դուրս');text('pulse','0 պիքսել');
  }
  adjust();
}
function adjust(){
  const split=Number(el('divider').value), zoom=zoomed?5:1;
  const [width,height]=dims[el('mode').value];
  const [x0,y0,x1,y1]=frame.bounds.length?frame.bounds:[0,0,width,height];
  // Centre the changed region in the enlarged view and keep both captures aligned.
  const anchor=mid=>Math.min(100,Math.max(0,(mid*5-.5)*25));
  const cx=anchor((x0+x1)/(2*width)), cy=anchor((y0+y1)/(2*height));
  const css=el('photo').style;
  css.setProperty('--cx',cx+'%');
  css.setProperty('--cy',cy+'%');
  css.setProperty('--scale',zoom);
  css.setProperty('--split',split+'%');
  css.setProperty('--clip',(100-cx-(split-cx)/zoom)+'%');
  el('window').classList.toggle('close',zoomed);
  pressed(el('zoom'),zoomed);
  text('zoom',zoomed?'Վերադառնալ 1×':'Մոտեցնել 5×');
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
const x=i=>65+i*3.05, y=n=>244-(n-65)*7;
let rows;
function slide(){
  const ms=+el('tick').value,i=ms-2400, [a,b,c]=rows[i];
  el('needle').setAttribute('x1',x(i));el('needle').setAttribute('x2',x(i));
  for(const [key,n] of [['A',a],['B',b]]){
    el(key).setAttribute('cx',x(i));el(key).setAttribute('cy',y(n));
  }
  text('time',ms+' մվ');
  text('space',a.toFixed(1)+' սմ');
  text('held',b.toFixed(1)+' սմ');
  text('turn',c.toFixed(1)+' սմ');
}
function plot(){
  const key=el('rule').value;
  const trial=ledger.orders[el('order').value][+el('clock').value];
  const source=['updated','combined'].includes(key)?'current':'available';
  rows=trial.original.map((v,i)=>[v,trial[key][i],trial.forecast[source][i]]);
  for(const [j,name] of ['pathA','pathB'].entries()){
    el(name).setAttribute('d','M'+rows.map((r,i)=>x(i)+','+y(r[j])).join('L'));
  }
  const worse=rows.filter(([a,b])=>b<a).length;
  text('summary',(worse?'201 մեկնարկից '+worse+' դեպքում հեռավորությունը փոքրացավ։':'Բոլոր 201 մեկնարկերում հեռավորությունը պահպանվեց կամ մեծացավ։')+' Կանխատեսումը վերաբերում է առաջին 100 մվ-ին։');
  slide();
}
for(let v=65;v<=95;v+=10){
  el('grid').innerHTML+='<line x1="65" x2="675" y1="'+y(v)+'" y2="'+y(v)+'"/><text x="20" y="'+y(v)+'">'+v+'</text>';
}
for(const i of [0,50,100,150,200])el('grid').innerHTML+='<text x="'+x(i)+'" y="271" text-anchor="middle">'+(2400+i)+'</text>';
choices('clock',ledger.bursts);
el('clock').value='2';
el('order').onchange=el('clock').onchange=el('rule').onchange=plot;
el('tick').oninput=slide;
choose('glass');
