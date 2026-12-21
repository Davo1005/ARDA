'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],'sunletter-320':[320,568],'sunletter-1120':[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const radio={front:'Ռադիոն դիմացից',crest:'Նշանը մոտիկից',dish:'Ալեհավաքի մոտ',west:'Արևմուտքից',east:'Արևելքից',rear:'Հակառակ երես',seal:'Մոմե կնիք',dome:'Գմբեթի մոտից',path:'Արահետից'};
const controls={chart:'Աստղային սանդղակ',array:'Դիտարկման կայան',sensor:'Սենսոր'};
const layouts={'sunletter-1120':'Ստեղնաշար · 1120','sunletter-320':'Հպում · 320'};
const steps={wide:'Ռադիոն · 1×',letter:'Նամակը · 2×',lane:'Հայելիների ուղին',wax:'Կնիքով հայելին',loose:'Կողքի հայելին',sweep:'Սենսորի անցումը',chart:'Աստղային սանդղակ'};
for(const hour of [10,11,12,1,2,3,4,5,6,7,8,9]){
  steps['aim'+hour]='Հայելին · ժամը '+hour;
  if(hour!==1)steps['miss'+hour]='Արգելափակում · ժամը '+hour;
}
steps.sent='Ազդանշանը տեղ հասավ';
steps.clear='Անցումը բաց է';
const choices=(id,data)=>el(id).replaceChildren(...Object.entries(data).map(([key,label])=>new Option(label,key)));
choices('stance',{'s-1':'Կանգնած · 1×','c-1':'Կքանստած · 1×','s-2':'Կանգնած · 2×','c-2':'Կքանստած · 2×'});
let tab,frame,zoomed=false;
const facts=rows=>rows.forEach(([title,value],i)=>{
  text(['firstLabel','secondLabel','thirdLabel'][i],title);
  text(['markers','pixels','pulse'][i],value);
});
function choose(name){
  tab=name;
  const print=name==='signal',letter=name==='mail';
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===name));
  text('kicker','PARALLAX   /   0'+(print?1:letter?3:2));
  text('heading',print?'Նամակ լեռներից':letter?'Հայելային փոստ':'Լույսի ուղին');
  text('caption',print?'Լեռնային ջոկատը նամակ է ուղարկում ԱԲ-ի ստուգումների արանքում։ Գոտիների միջև ասեղնագործված արևը ցույց է տալիս, թե որ ուղղությամբ շրջել հայելին։ Համեմատիր արևի դիրքն ու սլաքը։':
    letter?'Ընտրիր կնիքով հայելին։ Ժամը տասի դիրքից երեք քայլով հասիր մեկին։ Լույսն անցնում է սենսորի կողքով, և ռադիոն հաստատում է, որ դեղերը կարելի է տեղ հասցնել։':
    'Նայիր ոսկե օղակի բացվածքին, հետո գտիր ստուգող սենսորը։ Այստեղ երևում է, թե ինչ ճանապարհ պետք է անցնի ազդանշանը։');
  choices('mode',letter?layouts:screens);
  if(innerWidth<520&&!letter)el('mode').value='narrow';
  if(innerWidth<520&&letter)el('mode').value='sunletter-320';
  el('height').hidden=letter;
  el('quick').hidden=!print;
  el('stance').value='s-1';
  el('divider').value=0;
  zoomed=false;
  if(letter)selectStory();
  else choices('eye',print?radio:controls);
  draw();
}
function selectStory(){
  const old=el('eye').value;
  const keys=Object.entries(steps).filter(([id])=>ledger.photos.includes(el('mode').value+'-'+id+'.jpg'));
  choices('eye',Object.fromEntries(keys));
  if(keys.some(([id])=>id===old))el('eye').value=old;
}
function draw(){
  const mode=el('mode').value,id=el('eye').value,[w,h]=dims[mode];
  const photo=el('photo');
  photo.style.aspectRatio=w+'/'+h;
  photo.classList.toggle('portrait',w<h);
  all('[data-pick]').forEach(b=>pressed(b,b.dataset.pick===id));
  frame={bounds:[],power:tab==='signal'?3:2};
  let path;
  if(tab==='mail'){
    path=side=>'story/'+side+'-'+mode+'-'+id+'.jpg';
    text('context','Համեմատիր «Ռադիոն · 1×» և «Նամակը · 2×» կադրերը։ Խաղում ամբողջ նշանն ու սլաքը տեսնելու համար անջատիր 2× խոշորացումը։');
    facts([['Տեսարան',steps[id]],['Դիրքեր',12],['Էկրան',w+' × '+h]]);
  }else{
    const key=mode+'-'+id+'-'+el('stance').value;
    path=side=>'views/'+side+'-'+key+'.webp';
    const row=ledger.views[key];
    frame.bounds=row.box;
    text('context',row.pixels?'Սեղմիր «Երկուսը» և տեղափոխիր բաժանարարը։ Նշանի ու սլաքի ուղղությունները համեմատելու համար ընտրիր «Ռադիոն դիմացից»։':
      'Այս դիրքից երկու կադրերը համընկնում են։ «Ռադիոն» բաժնում ընտրիր 1× տեսքը։');
    facts([['Տեսարան',radio[id]||controls[id]],['Փոխված պիքսելներ',row.pixels],['Էկրան',w+' × '+h]]);
  }
  for(const side of ['before','after'])el(side).src=path(side);
  adjust();
}
function adjust(){
  const split=Number(el('divider').value), factor=frame.power,zoom=zoomed?factor:1;
  const [width,height]=dims[el('mode').value];
  const [x0,y0,x1,y1]=frame.bounds.length?frame.bounds:[0,0,width,height];
  // Centre the changed region in the enlarged view and keep both captures aligned.
  const anchor=mid=>Math.min(100,Math.max(0,(mid*factor-.5)*100/(factor-1)));
  const cx=anchor((x0+x1)/(2*width)), cy=anchor((y0+y1)/(2*height));
  const css=el('photo').style;
  css.setProperty('--cx',cx+'%');
  css.setProperty('--cy',cy+'%');
  css.setProperty('--scale',zoom);
  css.setProperty('--split',split+'%');
  css.setProperty('--clip',(100-cx-(split-cx)/zoom)+'%');
  el('window').classList.toggle('close',zoomed);
  pressed(el('zoom'),zoomed);
  text('zoom',zoomed?'Վերադառնալ 1×':'Մոտեցնել '+factor+'×');
  el('boundary').hidden=split===0||split===100;
  el('apron').hidden=split<27;
  el('newLabel').hidden=split>73;
  el('divider').setAttribute('aria-valuetext',el('apron').textContent+' '+split+'%, '+el('newLabel').textContent+' '+(100-split)+'%');
  all('[data-position]').forEach(b=>pressed(b,+b.dataset.position===split));
}


for(const b of all('[data-page]'))b.onclick=()=>choose(b.dataset.page);
for(const b of all('[data-position]'))b.onclick=()=>{el('divider').value=b.dataset.position;adjust()};
el('mode').onchange=()=>{if(tab==='mail')selectStory();draw()};
el('stance').onchange=draw;
el('divider').oninput=adjust;
el('zoom').onclick=()=>{zoomed=!zoomed;adjust()};
el('eye').onchange=draw;
for(const button of all('[data-pick]')){
  button.onclick=()=>{
    el('eye').value=button.dataset.pick;
    el('stance').value='s-1';
    zoomed=false;
    draw();
  };
}
choose('signal');
