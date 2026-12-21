'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],'trip-320':[320,568],'trip-1120':[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const pages={original:'Կուժի նշանը',jars:'Երեք կուժ',close:'Մոտիկից',ground:'Գետնից',east:'Արևելքից',west:'Արևմուտքից',flank:'Աջ եզրից',side:'Ձախ եզրից',far:'Հեռվից',seal:'Ջրի սայլը',cloth:'Ներկած կտորը',meter:'Ջրի հաշվիչը',lens:'Աշտարակը',copy:'Մեքենայի պատճենը'};
const layouts={'trip-1120':'Ստեղնաշար · 1120','trip-320':'Հպում · 320'};
const steps={original:'Կուժի փետուրը',copy:'ԱԲ-ի պատճենը',match:'Համեմատությունը',seal:'Կնիքը',jars:'Կուժերը',cloth:'Կտորը',meter:'Հաշվիչը',lens:'Ոսպնյակը'};
for(const key of ['original','copy','match','seal','jars']){
  steps[key+'1']=steps[key]+' · 1×';
  steps[key+'Expanded']=steps[key]+' · մեծ';
}
steps.exit='Վերադարձը';
const devices={
  "wide-520-320": [
    520,
    320
  ],
  "wide-512-320": [
    512,
    320
  ],
  "wide-521-320": [
    521,
    320
  ],
  "wide-568-320": [
    568,
    320
  ],
  "wide-638-320": [
    638,
    320
  ],
  "wide-1024-768": [
    1024,
    768
  ]
};
Object.assign(dims,devices);
const labels=Object.fromEntries(Object.keys(devices).map(id=>[id,devices[id].join(' × ')]));
const tests={
  "wide-520-320": [
    [
      "skiff",
      "520x320",
      "Նավակը"
    ],
    [
      "skiff",
      "520x320-full",
      "Ամբողջ էկրանը"
    ],
    [
      "skiff",
      "520x320-alert",
      "Երկու ծանուցում"
    ],
    [
      "skiff",
      "520x320-return",
      "Վերադարձը"
    ],
    [
      "skiff",
      "520x320-cargo-1",
      "Բեռը · 1×"
    ],
    [
      "skiff",
      "520x320-cargo-2",
      "Բեռը · 2×"
    ],
    [
      "skiff",
      "520x320-answer-1",
      "Պատասխանը · 1×"
    ],
    [
      "skiff",
      "520x320-answer-2",
      "Պատասխանը · 2×"
    ],
    [
      "skiff",
      "520x320-signal-1",
      "Ազդանշանը · 1×"
    ],
    [
      "skiff",
      "520x320-signal-2",
      "Ազդանշանը · 2×"
    ]
  ],
  "wide-512-320": [
    [
      "skiff",
      "512x320",
      "Նավակը"
    ],
    [
      "skiff",
      "512x320-full",
      "Ամբողջ էկրանը"
    ],
    [
      "skiff",
      "512x320-alert",
      "Երկու ծանուցում"
    ],
    [
      "skiff",
      "512x320-return",
      "Վերադարձը"
    ],
    [
      "skiff",
      "512x320-cargo-1",
      "Բեռը · 1×"
    ],
    [
      "skiff",
      "512x320-cargo-2",
      "Բեռը · 2×"
    ],
    [
      "skiff",
      "512x320-inset-1",
      "Եզրերը · 47 · 1×"
    ],
    [
      "skiff",
      "512x320-inset-2",
      "Եզրերը · 47 · 2×"
    ]
  ],
  "wide-521-320": [
    [
      "skiff",
      "521x320",
      "Նավակը"
    ],
    [
      "skiff",
      "521x320-cargo-1",
      "Բեռը · 1×"
    ],
    [
      "skiff",
      "521x320-cargo-2",
      "Բեռը · 2×"
    ],
    [
      "skiff",
      "521x320-inset-1",
      "Եզրերը · 47 · 1×"
    ],
    [
      "skiff",
      "521x320-inset-2",
      "Եզրերը · 47 · 2×"
    ]
  ],
  "wide-568-320": [
    [
      "skiff",
      "568x320",
      "Նավակը"
    ],
    [
      "skiff",
      "568x320-cargo-1",
      "Բեռը · 1×"
    ],
    [
      "skiff",
      "568x320-cargo-2",
      "Բեռը · 2×"
    ]
  ],
  "wide-638-320": [
    [
      "skiff",
      "638x320",
      "Նավակը"
    ],
    [
      "skiff",
      "638x320-cargo-1",
      "Բեռը · 1×"
    ],
    [
      "skiff",
      "638x320-cargo-2",
      "Բեռը · 2×"
    ]
  ],
  "wide-1024-768": [
    [
      "skiff",
      "1024x768",
      "Նավակը"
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
  text('kicker',(name==='play'?'SAFFRON TIDEWORKS':'DYER’S CUT')+'   /   0'+(kit?1:story?3:2));
  text('heading',kit?'Ներկարարի ստորագրությունը':story?'Կեղծ կնիքի հետքերով':'Բեռը նավակի վրա');
  text('caption',kit?'Ներկարարները կուժի վրա փետուր են փորագրել։ Ձախ եզրին երկու ոսկեգույն գծերի միջև խազ կա։ ԱԲ-ն պատճենել է փետուրը, բայց բաց է թողել այդ խազը։':
    story?'Ընտրիր «Find the forgery»։ Սայլի կնիքը համեմատիր կուժի փորագրության հետ, հետո գտիր անխազ փետուրը։':
    'Ընտրիր «Deliver case»։ Փորձիր հպվել միջին բեռին։ Նեղ էկրանին էլ նավակի կողքին տեղ կա կոճակների համար։');
  choices('mode',story?layouts:kit?screens:labels);
  if(innerWidth<520)el('mode').value=story?'trip-320':kit?'narrow':'wide-520-320';
  el('height').hidden=!kit;
  el('quick').hidden=!kit;
  el('stance').value='s-2';
  el('divider').value=0;
  zoomed=false;
  if(kit){
    choices('eye',pages);
    el('eye').value='original';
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
    text('context','Ընտրիր «Կուժի փետուրը», հետո՝ «ԱԲ-ի պատճենը»։');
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
    text('context',row.pixels?'Սեղմիր «Երկուսը» և սահեցրու բաժանարարը։ Նայիր փետուրի ձախ կողմի խազին։':
      'Այս երկու կադրերը նույնն են։ Ընտրիր «Բնօրինակ»։');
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
    el('stance').value=button.dataset.pick==='copy'?'c-2':'s-2';
    zoomed=false;
    draw();
  };
}
choose('signal');
