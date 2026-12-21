'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],'trip-320':[320,568],'trip-1120':[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const pages={jar:'Նորոգված կուժը',van:'Բեռնատարը',face:'Կողքից',stamp:'Բրուտների դրոշմը',west:'Արևմուտքից',wheel:'Անիվը',rear:'Հակառակ կողմից',back:'Անիվի հետևում',east:'Արևելքից',south:'Բակի կողմից',corner:'Փողոցի անկյունը',gate:'Դարպասի մոտ',power:'Մալուխի կոճը',bank:'Մարտկոցները'};
const layouts={'trip-1120':'Ստեղնաշար · 1120','trip-320':'Հպում · 320'};
const steps={
  jar:'Երեք կար',jar1:'Երկու կուժ',jarExpanded:'Ամբողջ էկրանը',rack:'Չորանոցը',bank:'Մարտկոցները',reel:'Կոճը',clamp:'Աքցանը',doors:'Երեք վառարան',left:'Ձախ դուռը',right:'Աջ դուռը',lit:'Կրակը',yard:'Բակը',cold:'Փակ փականները',seal:'Կարմիր աչքը',choose:'Կորած փետուրը',one:'Մեկ կար',two:'Երկու կար',whole:'Երեք կարով փետուրը',front:'Կուժը · 2×',kiln:'Սառը վառարանները'
};
const devices={
  "wide-700-320": [
    700,
    320
  ],
  "wide-915-440": [
    915,
    440
  ],
  "wide-915-441": [
    915,
    441
  ],
  "wide-1024-768": [
    1024,
    768
  ]
};
Object.assign(dims,devices);
const labels=Object.fromEntries(Object.keys(devices).map(id=>[id,devices[id].join(' × ')]));
const tests={
  "wide-700-320": [
    [
      "skiff",
      "700x320",
      "Բեռը"
    ],
    [
      "skiff",
      "full-notice",
      "Ծանուցում ամբողջ էկրանին"
    ],
    [
      "skiff",
      "700x320-full",
      "Ամբողջ էկրանը"
    ],
    [
      "skiff",
      "700x320-alert",
      "Երկու ծանուցում"
    ],
    [
      "skiff",
      "700x320-return",
      "Վերադարձը"
    ]
  ],
  "wide-915-440": [
    [
      "skiff",
      "915x440",
      "Ցածր էկրան"
    ]
  ],
  "wide-915-441": [
    [
      "skiff",
      "915x441",
      "Բեռը"
    ],
    [
      "skiff",
      "915-cargo-1",
      "Բեռը · 1×"
    ],
    [
      "skiff",
      "915x441-full",
      "Ամբողջ էկրանը"
    ],
    [
      "skiff",
      "915x441-alert",
      "Երկու ծանուցում"
    ],
    [
      "skiff",
      "915x441-return",
      "Վերադարձը"
    ]
  ],
  "wide-1024-768": [
    [
      "skiff",
      "1024x768",
      "Պլանշետը"
    ]
  ]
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
  text('kicker',(name==='play'?'SAFFRON TIDEWORKS':'COALCLAY')+'   /   0'+(kit?1:story?3:2));
  text('heading',kit?'Բրուտների բանալին':story?'Նորից վառիր կրակը':'Բեռը նավակի վրա');
  text('caption',kit?'ԱԲ-ն վառարանների հոսանքով լիցքավորում է իր մարտկոցները։ Բրուտների բանալին երեք փետուր ունի։ Գտիր դրա դրոշմը հետևի անիվի մոտ ու փիրուզագույն կուժի վրա։':
    story?'Ընտրիր «Light a kiln»։ Հետևիր պղնձե թելին մինչև կոճը, հետո փնտրիր երեք փետուրով դուռը։':
    'Ընտրիր «Deliver case»։ Երկու սպիտակ գծով բեռը մեջտեղում է։ Փորձիր համեմատել 440 և 441 պիքսել բարձրությամբ էկրանները։');
  choices('mode',story?layouts:kit?screens:labels);
  if(innerWidth<520)el('mode').value=story?'trip-320':kit?'narrow':'wide-700-320';
  el('height').hidden=!kit;
  el('quick').hidden=!kit;
  el('stance').value='s-1';
  el('divider').value=0;
  zoomed=false;
  if(kit){
    choices('eye',pages);
    el('eye').value='jar';
  }else selectStory();
  draw();
}
function selectStory(){
  if(tab==='play'){
    choices('eye',Object.fromEntries(tests[el('mode').value].map((item,i)=>[i,item[2]])));
    return;
  }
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
    text('context','Փոքր էկրանին «Կրակը» կադրում համեմատիր վերևի երկու կոճակների լայնությունը։');
    facts([['Տեսարան',steps[id]],['Կադրեր',Object.keys(steps).length],['Էկրան',w+' × '+h]]);
  }else if(tab==='play'){
    const [folder,file,title]=tests[mode][id];
    path=side=>folder+'/'+side+'-'+file+'.jpg';
    text('context','Համեմատիր միջին բեռի չափն ու կողքի կոճակները երկու ծանուցում ստանալուց հետո։');
    facts([['Տեսարան',title],['Կադրեր',tests[mode].length],['Էկրան',w+' × '+h]]);
  }else{
    const key=mode+'-'+id+'-'+el('stance').value;
    path=side=>'views/'+side+'-'+key+'.webp';
    const row=ledger.views[key];
    frame.bounds=row.box;
    text('context',row.pixels?'Սեղմիր «Երկուսը» և սահեցրու բաժանարարը։ Համեմատիր երեք փետուրն ու ներքևի օղակը։':
      'Այս երկու կադրերը նույնն են։ Ընտրիր «Մոտիկից»։');
    facts([['Տեսարան',pages[id]],['Փոխված պիքսելներ',row.pixels],['Էկրան',w+' × '+h]]);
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
el('mode').onchange=()=>{if(tab!=='signal')selectStory();draw()};
el('stance').onchange=draw;
el('divider').oninput=adjust;
el('zoom').onclick=()=>{zoomed=!zoomed;adjust()};
el('eye').onchange=draw;
for(const button of all('[data-pick]')){
  button.onclick=()=>{
    el('eye').value=button.dataset.pick;
    el('stance').value='c-1';
    zoomed=false;
    draw();
  };
}
choose('signal');
