'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[640,360],canvas:[640,360],narrow:[360,204],smooth:[360,204]};
const modes={webgl:'WebGL 640',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const eyes={turn:'Դեպի բակ',retrace:'Հետդարձ'};
const steps={'east-ramp':'Թեքահարթակ',deck:'Հարթակ',entry:'Մուտք',corridor:'Միջանցք',
  turn:'Դեպի բակ',edge:'Անկյուն',jar:'Կուժ',inspect:'Սալիկ',return:'Վերադարձ',
  retrace:'Դեպի վառարան',east:'Արևելյան ելք','return-bowl':'Կրակաման'};
const choices=(id,data)=>el(id).replaceChildren(...Object.entries(data).map(([key,label])=>new Option(label,key)));
choices('stance',{'s-1x':'Կանգնած · 1×','c-1x':'Կքանստած · 1×','s-2x':'Կանգնած · 2×','c-2x':'Կքանստած · 2×'});
let play,frame,zoomed=false;
function choose(name){
  play=name==='play';
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===name));
  text('kicker','COALCLAY   /   0'+(play?2:1));
  text('heading',play?'Վառարանից մինչև կուժը':'Բրուտների դարպասը');
  text('caption',play?'Անցիր նույն ճանապարհը երկու ուղղությամբ։ Քաշիր բաժանարարը՝ նույն կետից հին ու նոր տեսարանները համեմատելու համար։':
    'Բրուտները գծել են ԱԲ-ի աչքի վրայով ու պղնձով ամրացրել կոտրված ցուցանակը։ Մի կողմից սլաքը տանում է դեպի բանալին, մյուսից՝ դեպի կրակամանը։');
  choices('eye',play?steps:eyes);
  choices('mode',play?{webgl:modes.webgl}:modes);
  el('mode').disabled=play;
  if(!play&&innerWidth<520)el('mode').value='narrow';
  zoomed=false;
  draw();
}
function draw(){
  const mode=el('mode').value,id=el('eye').value,[w,h]=dims[mode];
  const key=id+'-'+el('stance').value, name=play?key:mode+'-'+key;
  el('photo').style.aspectRatio=w+'/'+h;
  for(const side of ['before','after']){
    el(side).src=(play?'views/':'detail/')+side+'/'+name+'.webp';
  }
  if(play){
    const row=ledger.changes[key];
    frame={bounds:row.boundsLTRB||[]};
    text('context',row.pixels?'Խոշորացնելիս կտեսնես ցուցանակի փոփոխված հատվածը։':'Այս դիրքից երկու կադրերը համընկնում են։');
    text('firstLabel','Կետ');text('markers',(1+Object.keys(steps).indexOf(id))+' / 12');
    text('secondLabel','Փոխված պիքսելներ');text('pixels',row.pixels);
    text('thirdLabel','Էկրան');text('pulse',w+' × '+h);
  }else{
    const [a,b]=ledger.detail[name];
    frame={bounds:b.arrow.box};
    text('context','Թվերը ցույց են տալիս, թե քանի պիքսել է հստակ փոխվում, երբ պատկերի այդ մասը հանում ենք նույն կադրից։ Ձախում հին արժեքն է, աջում՝ նորը։');
    for(const [label,field,title,k] of [['firstLabel','markers','Սլաք','arrow'],['secondLabel','pixels','Կարեր','seam'],['thirdLabel','pulse','Աչք','eye']]){
      text(label,title+' · պք');text(field,a[k].strong+' → '+b[k].strong);
    }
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
for(const id of ['mode','eye','stance'])el(id).onchange=draw;
el('divider').oninput=adjust;
el('zoom').onclick=()=>{zoomed=!zoomed;adjust()};


choose('signal');
