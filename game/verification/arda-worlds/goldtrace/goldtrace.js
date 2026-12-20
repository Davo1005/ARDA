'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],narrow:[360,204],canvas:[640,360],desk:[1120,790],touch:[320,568]};
const surfaces={webgl:'WebGL · 800 × 450',narrow:'WebGL · 360 × 204',canvas:'Canvas · 640 × 360'};
const sections={
  tour:{title:'Ոսկե հետքը',eyes:{lane2:'Արահետ · 2×',lane1:'Արահետ · 1×',wax1:'Հայելիներ · 1×',wax2:'Հայելիներ · 2×'},
    description:'ԱԲ-ի հսկողության տակ լեռնային կայանի խումբը փորձում է նամակ ուղարկել։ Ձյան վրայի ոսկեգույն եռանկյունները տանում են դեպի երեք հայելիները։ Երբ խոշորացնում ես պատկերը, նոր նշանը մնում է տեսադաշտում։'},
  ends:{title:'Հայելիների երկու կողմերում',eyes:{south:'Հարավային ծայր',north:'Հյուսիսային ծայր'},
    description:'Շարժիր դիրքի ցուցիչը կամ օգտվիր սլաքներից՝ պահարանի կողքով անցնելու համար։ Նայիր մուգ վահանակին։ Նախկին տարբերակում մետաղն ու ռետինը նույն հարթության մեջ էին, և որոշ անկյուններից շերտեր էին հայտնվում։'},
  play:{title:'Նամակի ճանապարհը',eyes:{lane:'Ոսկե հետքը',wax:'Կարմիր կնիքը',aim1:'Ժամացույցը',clear:'Պատասխանը'},
    description:'Խաղի կադրերն ամբողջ էկրանով։ Գտիր կարմիր կնիքը, ուղղիր հայելին և ստուգիր ռադիոյի պատասխանը։'}
};
const hint={lane:'Ձյան վրայի նշաններն այստեղ գրեթե չեն երևում։ Փնտրիր երեք փոքր հայելիները պահարանի ծայրին։',
  wax:'Նամակը ճանաչվում է կարմիր մոմակնիքով։ Ցուցանակի երեք պատկերներն էլ նույնն են։',
  aim1:'Ժամացույցը սկսում է տասից։ Երեք քայլ հետո հայելին ուղղվում է դեպի ժամը մեկը։',
  clear:'Ուղարկելուց հետո վերադարձիր ռադիոյի մոտ՝ պատասխանը ստուգելու համար։'};
const choices=(id,data)=>el(id).replaceChildren(...Object.entries(data).map(([key,label])=>new Option(label,key)));
let section, frame, zoomed=false;
function choose(name){
  const keep=el('mode').value, spec=sections[name], game=name==='play';
  section=name;
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===name));
  text('kicker','PARALLAX   /   0'+(Object.keys(sections).indexOf(name)+1));
  text('heading',spec.title);
  text('caption',spec.description);
  choices('eye',spec.eyes);
  choices('mode',game?{desk:'Ստեղնաշար',touch:'Հպում'}:surfaces);
  if(!game&&keep in surfaces)el('mode').value=keep;
  if(game&&innerWidth<520)el('mode').value='touch';
  el('trail').hidden=name!=='ends';
  el('icons').hidden=game;
  el('evidence').href=(game?'tour/':'views/')+'README.md';
  el('divider').value=name==='tour'?45:0;
  el('stop').value=3;
  zoomed=false;
  draw();
}
function draw(){
  const eye=el('eye').value,mode=el('mode').value;
  const game=section==='play', moving=section==='ends';
  const [w,h]=dims[mode], step=+el('stop').value;
  const key=mode+'-'+eye+(moving?step:'');
  const file=tag=>game?'tour/'+tag+'-sunletter-'+w+'-'+eye+'.jpg':
    'views/'+mode+'-'+tag+'-'+eye+(moving?step:'')+'.webp';
  el('photo').style.aspectRatio=w+' / '+h;
  el('photo').classList.toggle('portrait',mode==='touch');
  for(const id of ['before','after'])el(id).src=file(id);
  el('zoom').hidden=game;
  text('place',(step+1)+' / 7');
  el('west').disabled=step===0;
  el('east').disabled=step===6;
  if(game){
    frame={bounds:[]};
    text('context',hint[eye]);
    text('firstLabel','Էկրանի չափը'); text('markers',w+' × '+h);
    text('secondLabel','Ստուգված գործողություններ'); text('pixels',ledger.loops[+(mode==='touch')].visits);
    text('thirdLabel','Ժամացույցի դիրքեր'); text('pulse','12 / 12');
  }else{
    const row=ledger.views[key];
    frame={bounds:row.focus||row.bounds};
    el('icons').replaceChildren(...row.markers.map(n=>{
      const icon=document.createElement('span');
      icon.classList.toggle('off',!n);
      return icon;
    }));
    const count=row.markers.filter(x=>x>0).length;
    text('context',eye==='wax2'?'Կադրը կենտրոնացած է նամակի վրա։ Ձախ եզրին երևում է ցուցանակի մի մասը։ Ընտրիր 1×՝ երեք նշաններն էլ տեսնելու համար։':
      'Շարժիր սպիտակ բաժանարարը կամ ընտրիր «Երկուսը»։ Պիքսելների թվերը վերաբերում են ցուցանակի երեք եռանկյուններին՝ ձախից աջ։');
    text('firstLabel','Տեսանելի եռանկյուններ'); text('markers',count+' / 3');
    text('secondLabel','Պիքսելներ ըստ նշանի'); text('pixels',row.markers.join('  ·  '));
    text('thirdLabel','Փոխված կրակոցի արդյունք'); text('pulse','0 / 392');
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
el('stop').oninput=draw;
el('west').onclick=()=>{el('stop').stepDown();draw()};
el('east').onclick=()=>{el('stop').stepUp();draw()};
el('zoom').onclick=()=>{zoomed=!zoomed;adjust()};
function readPoint(){
  const i=+el('sample').value;
  const row=ledger.sweep[el('screen').value+'-'+el('lens').value][i];
  text('counter',(i+1)+' / 61');
  text('reading','Եռանկյուններ՝ '+row.slice(0,3).filter(n=>n>0).length+' / 3, մոմակնիք՝ '+row[4]+' պիքսել։');
  el('strips').style.setProperty('--point',((i+.5)*100/61)+'%');
}
function plot(){
  const rows=ledger.sweep[el('screen').value+'-'+el('lens').value];
  el('strips').replaceChildren(...['Եռանկյուններ','Մոմակնիք'].map((label,k)=>{
    const line=document.createElement('div'), name=document.createElement('span');
    name.textContent=label;
    for(const row of rows){
      const n=k?Number(row[4]>0):row.slice(0,3).filter(n=>n>0).length;
      const bit=document.createElement('i');
      if(n)bit.style.background=k?'#b5321f':['','#ffe4a7','#ffc85e','#d58b05'][n];
      line.append(bit);
    }
    line.prepend(name);
    return line;
  }));
  readPoint();
}
choices('screen',surfaces);
el('screen').onchange=el('lens').onchange=plot;
el('sample').oninput=readPoint;
plot();
choose('tour');
