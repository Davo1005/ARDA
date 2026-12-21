'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],'trip-320':[320,568],'trip-1120':[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const pages={drum:'Նշանները',reverse:'Դարձերեսը',wide:'Դիմացից · գետնից',rear:'Հետևից · գետնից',crew:'Հինգ նոտա',right:'Աջից',left:'Ձախից',corner:'Անկյունից',side:'Կողքից',lane:'Նրբանցքը',bank:'Բարձրախոսները',comb:'Չորս ատամ',strip:'Միջին շարքը',loop:'ԱԲ-ի ազդակը'};
const layouts={'trip-1120':'Ստեղնաշար · 1120','trip-320':'Հպում · 320'};
const steps={crew:'Նշանները · 2×',wide:'Նշանները · 1×',lane:'Ռադիոյի նրբանցքը',bank:'Բարձրախոսները',machine:'ԱԲ-ի կրկնվող ազդակը',strip:'Միջին շարքը',pin2:'Երկրորդ նոտան',miss2:'Կրկին փորձել',pin5:'Հինգերորդ նոտան',sent:'Արձագանքը',canvasCrew:'Canvas · 2×',canvasWide:'Canvas · 1×'};
const devices={
  "jar-1120-790": [
    1120,
    790
  ],
  "jar-320-568": [
    320,
    568
  ],
  "jar-360-640": [
    360,
    640
  ],
  "jar-900-700": [
    900,
    700
  ],
  "jar-960-800": [
    960,
    800
  ],
  "jar-1280-720": [
    1280,
    720
  ],
  "jar-1440-900": [
    1440,
    900
  ]
};
Object.assign(dims,devices);
const labels=Object.fromEntries(Object.keys(devices).map(id=>[id,devices[id].join(' × ')]));
const tests={
  "jar-1120-790": [
    [
      "jar",
      "match-1120",
      "Համեմատում · 2×"
    ],
    [
      "jar",
      "match1-1120",
      "Համեմատում · 1×"
    ],
    [
      "jar",
      "original-1120",
      "Խազը · 2×"
    ],
    [
      "jar",
      "original1-1120",
      "Խազը · 1×"
    ],
    [
      "jar",
      "matchJournal-1120",
      "Համեմատում · օրագիր"
    ],
    [
      "jar",
      "matchExpanded-1120",
      "Համեմատում · մեծ · 1×"
    ],
    [
      "jar",
      "matchExpanded2-1120",
      "Համեմատում · մեծ · 2×"
    ],
    [
      "jar",
      "originalJournal-1120",
      "Խազը · օրագիր"
    ],
    [
      "jar",
      "originalExpanded-1120",
      "Խազը · մեծ · 1×"
    ],
    [
      "jar",
      "originalExpanded2-1120",
      "Խազը · մեծ · 2×"
    ]
  ],
  "jar-320-568": [
    [
      "jar",
      "match-320",
      "Համեմատում · 2×"
    ],
    [
      "jar",
      "match1-320",
      "Համեմատում · 1×"
    ],
    [
      "jar",
      "original-320",
      "Խազը · 2×"
    ],
    [
      "jar",
      "original1-320",
      "Խազը · 1×"
    ],
    [
      "jar",
      "matchExpanded-320",
      "Համեմատում · մեծ · 1×"
    ],
    [
      "jar",
      "matchExpanded2-320",
      "Համեմատում · մեծ · 2×"
    ],
    [
      "jar",
      "originalExpanded-320",
      "Խազը · մեծ · 1×"
    ],
    [
      "jar",
      "originalExpanded2-320",
      "Խազը · մեծ · 2×"
    ]
  ],
  "jar-360-640": [
    [
      "jar",
      "match-360",
      "Համեմատում · 2×"
    ],
    [
      "jar",
      "match1-360",
      "Համեմատում · 1×"
    ],
    [
      "jar",
      "original-360",
      "Խազը · 2×"
    ],
    [
      "jar",
      "original1-360",
      "Խազը · 1×"
    ],
    [
      "jar",
      "matchExpanded-360",
      "Համեմատում · մեծ · 1×"
    ],
    [
      "jar",
      "originalExpanded-360",
      "Խազը · մեծ · 1×"
    ]
  ],
  "jar-900-700": [
    [
      "jar",
      "match-900",
      "Համեմատում · 2×"
    ]
  ],
  "jar-960-800": [
    [
      "jar",
      "match-960",
      "Համեմատում · 2×"
    ]
  ],
  "jar-1280-720": [
    [
      "jar",
      "match-1280",
      "Համեմատում · 2×"
    ],
    [
      "jar",
      "match1-1280",
      "Համեմատում · 1×"
    ],
    [
      "jar",
      "original1-1280",
      "Խազը · 1×"
    ]
  ],
  "jar-1440-900": [
    [
      "jar",
      "match-1440",
      "Համեմատում · 2×"
    ],
    [
      "jar",
      "match1-1440",
      "Համեմատում · 1×"
    ],
    [
      "jar",
      "original1-1440",
      "Խազը · 1×"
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
  text('kicker',(name==='play'?'DYER’S CUT':'RESONANCE')+'   /   0'+(kit?1:story?3:2));
  text('heading',kit?'Հինգ նոտա':story?'Երաժիշտների կանչը':'Կուժը մոտիկից');
  text('caption',kit?'ԱԲ-ն անընդհատ կրկնում է չորս միանման ազդակ։ Երաժիշտները հինգ նոտա են թողել ռադիոյի գլանի վրա։ Կարդա նշանները ձախից աջ՝ մինչև կարմիր բռնակը։':
    story?'Ընտրիր «Beat the loop»։ Ամեն անգամ համեմատիր հաջորդ նոտան նախորդի հետ։ Սխալվելու դեպքում «Retry pin» կոճակով շարունակիր նույն տեղից։':
    'Ընտրիր «Համեմատում · 2×»։ Լայն էկրանին ներքևի կոճակներն այժմ տեղավորվում են առանց ոլորելու, երբ օրագիրը փակ է։');
  choices('mode',story?layouts:kit?screens:labels);
  if(innerWidth<520)el('mode').value=story?'trip-320':kit?'narrow':'jar-320-568';
  el('height').hidden=!kit;
  el('quick').hidden=!kit;
  el('stance').value='s-2';
  el('divider').value=0;
  zoomed=false;
  if(kit){
    choices('eye',pages);
    el('eye').value='drum';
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
    text('context','Հետևիր հինգերորդ նոտային մինչև հրապարակ։');
    facts([['Տեսարան',steps[id]],['Կադրեր',Object.keys(steps).length],['Էկրան',w+' × '+h]]);
  }else if(tab==='play'){
    const [folder,file,title]=tests[mode][id];
    path=side=>folder+'/'+side+'-'+file+'.jpg';
    text('context','Համեմատիր ներքևի կոճակների դիրքը։');
    facts([['Տեսարան',title],['Կադրեր',tests[mode].length],['Էկրան',w+' × '+h]]);
  }else{
    const key=mode+'-'+id+'-'+el('stance').value;
    path=side=>'views/'+side+'-'+key+'.webp';
    const row=ledger.views[key];
    frame.bounds=row.box;
    text('context',row.pixels?'Սեղմիր «Երկուսը» և սահեցրու բաժանարարը։ Դիտիր հինգերորդ նշանն ու կարմիր բռնակը։':
      'Այս երկու կադրերը նույնն են։ Ընտրիր «Հետևից»։');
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
    el('stance').value='s-2';
    zoomed=false;
    draw();
  };
}
el('mono').onclick=()=>pressed(el('mono'),el('window').classList.toggle('mono'));
choose('signal');
