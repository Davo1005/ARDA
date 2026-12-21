'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],'trip-320':[320,568],'trip-1120':[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const pages={stamp:'Կազմարարների կնիքը',centre:'Ռադիոկապը',seam:'Կարերը',back:'Հակառակ կողմից',rear:'Թիկունքից',west:'Արևմուտքից',east:'Արևելքից',gate:'Դարպասից',wall:'Պատի մոտից',step:'Աստիճանից'};
const controls={relay:'Կապի հանգույցը',index:'ԱԲ-ի գրացուցակը'};
const layouts={'trip-1120':'Ստեղնաշար · 1120','trip-320':'Հպում · 320'};
const steps={
  crewWide:'Կնիքը · 1×',crew:'Կնիքը · 2×',crewExpandedWide:'Լայն կադր · 1×',crewExpanded:'Լայն կադր · 2×',
  manual:'Ձեռքով շրջված · 2×',manualExpanded:'Շրջված և լայնացված · 2×',safe:'Հաջորդ հաճախականությունը',index:'Գրացուցակի սխալը',shelf:'Դատարկ դարակը',gap:'Չորս գիրք',bird:'Սարյակի բանալին',trap:'Շեղանկյունը',key:'Կլոր բանալին',moth:'Թղթե ցեցը',page:'Թաքնված գիրքը',fold:'Գիշերային հերթափոխը',sent:'Լապտերները'
};
function storyPhoto(mode,id){
  return id+'-'+mode.split('-')[1]+'.jpg';
}
const choices=(id,data)=>el(id).replaceChildren(...Object.entries(data).map(([key,label])=>new Option(label,key)));
choices('stance',{'s-1':'Կանգնած · 1×','c-1':'Կքանստած · 1×','s-2':'Կանգնած · 2×','c-2':'Կքանստած · 2×'});
let tab,frame,zoomed=false;
const facts=rows=>rows.forEach(([title,value],i)=>{
  text(['firstLabel','secondLabel','thirdLabel'][i],title);
  text(['markers','pixels','pulse'][i],value);
});
function choose(name){
  tab=name;
  const kit=name==='signal',story=name==='mail';
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===name));
  text('kicker','CINDER LIBRARY   /   0'+(kit?1:story?3:2));
  text('heading',kit?'Հինգերորդ գիրքը':story?'Ո՞ւր կորավ գիրքը':'Լուռ կապը');
  text('caption',kit?'ԱԲ-ն դարակում չորս գիրք է հաշվել։ Հինգերորդի մեջ կազմարարները թաքցրել են կապի ժամանակացույցը։ Ռադիոյի պատյանի վրա գտիր ինը կարով կարմիր էջանիշը։':
    story?'Սարյակի մոտ գտիր կլոր բանալին։ Թղթե ցեցը ցույց կտա, թե որ պատուհանի մոտ է թաքնված գիրքը։':
    'Գրացուցակում գիրքը բացակայում է։ Համեմատիր կապի հանգույցի և գրացուցակի կադրերը։ Այս երկու կետից կարմիր ժապավենը չի երևում։');
  choices('mode',story?layouts:screens);
  if(innerWidth<520&&!story)el('mode').value='narrow';
  if(innerWidth<520&&story)el('mode').value='trip-320';
  el('height').hidden=story;
  el('quick').hidden=!kit;
  el('stance').value='s-1';
  el('divider').value=0;
  zoomed=false;
  if(story)selectStory();
  else {
    choices('eye',kit?pages:controls);
    if(kit)el('eye').value='rear';
  }
  draw();
}
function selectStory(){
  const old=el('eye').value;
  const keys=Object.entries(steps).filter(([id])=>ledger.photos.includes(storyPhoto(el('mode').value,id)));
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
    path=side=>'story/'+side+'-'+storyPhoto(mode,id);
    text('context','Սկսիր «Find book five» կոճակից։ «Send»-ից հետո վերադարձիր 1× տեսքին կամ ձեռքով շրջիր կադրը դեպի էջանիշը։');
    facts([['Տեսարան',steps[id]],['Կադրեր',Object.keys(steps).length],['Էկրան',w+' × '+h]]);
  }else{
    const key=mode+'-'+id+'-'+el('stance').value;
    path=side=>'views/'+side+'-'+key+'.webp';
    const row=ledger.views[key];
    frame.bounds=row.box;
    text('context',row.pixels?'Սեղմիր «Երկուսը» և սահեցրու բաժանարարը։ Նայիր ժապավենի ծալքին և բաց գույնի կարերին։':
      'Այս երկու կադրերը նույնն են։ Ընտրիր «Էջանիշը», հետո «Մոտիկից»։');
    facts([['Տեսարան',pages[id]||controls[id]],['Փոխված պիքսելներ',row.pixels],['Էկրան',w+' × '+h]]);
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
