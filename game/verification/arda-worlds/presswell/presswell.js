'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],'trip-320':[320,568],'trip-1120':[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const pages={wheel:'Անիվը',van:'Ֆուրգոնը',back:'Հետևի դուռը',rack:'Ներկերը դիմացից',delivery:'Առաքումը',west:'Արևմուտքից',east:'Արևելքից',proof:'Տպված թերթը',north:'Հյուսիսից',case:'Ներկերը հետևից',relay:'Կապի կետը',tower:'Աշտարակը',embargo:'Արգելապատնեշը',type:'Տառերը'};
const layouts={'trip-1120':'Ստեղնաշար · 1120','trip-320':'Հպում · 320'};
const steps={choose:'Երեք ներկ',wrong:'Կարմիր ներկ',handle:'Բռնակը',stroke:'Տպագրությունը',proof:'Արևահավը',canvasChoose:'Ներկեր · Canvas',canvasWrong:'Սխալ · Canvas',canvasHandle:'Բռնակ · Canvas',canvasProof:'Թերթ · Canvas'};
const devices={
  "ink-568-320": [
    568,
    320
  ],
  "ink-320-568": [
    320,
    568
  ],
  "ink-390-844": [
    390,
    844
  ],
  "ink-720-360": [
    720,
    360
  ],
  "jar-320-568": [
    320,
    568
  ],
  "jar-360-640": [
    360,
    640
  ],
  "jar-1120-790": [
    1120,
    790
  ]
};
Object.assign(dims,devices);
const labels=Object.fromEntries(Object.keys(devices).map(id=>[id,(id.startsWith('jar')?'Կուժ':'Ներկ')+' · '+devices[id].join(' × ')]));
const tests={
  "ink-568-320": [
    [
      "ink",
      "568-full-1",
      "Մեծ պատուհան · 1×"
    ],
    [
      "ink",
      "568-full-2",
      "Մեծ պատուհան · 2×"
    ],
    [
      "ink",
      "568-tray-1",
      "Վահանակ · 1×"
    ],
    [
      "ink",
      "568-tray-2",
      "Վահանակ · 2×"
    ],
    [
      "ink",
      "568-tray-1-red",
      "Կարմիր ներկ · 1×"
    ],
    [
      "ink",
      "568-tray-2-proof",
      "Տպված թերթ · 2×"
    ],
    [
      "ink",
      "568-tray-2-handle",
      "Բռնակ · 2×"
    ]
  ],
  "ink-320-568": [
    [
      "ink",
      "320-full-1",
      "Մեծ պատուհան · 1×"
    ],
    [
      "ink",
      "320-full-2",
      "Մեծ պատուհան · 2×"
    ],
    [
      "ink",
      "320-tray-1",
      "Վահանակ · 1×"
    ],
    [
      "ink",
      "320-tray-2",
      "Վահանակ · 2×"
    ],
    [
      "ink",
      "320-tray-1-red",
      "Կարմիր ներկ · 1×"
    ],
    [
      "ink",
      "320-tray-2-proof",
      "Տպված թերթ · 2×"
    ],
    [
      "ink",
      "320-tray-2-handle",
      "Բռնակ · 2×"
    ]
  ],
  "ink-390-844": [
    [
      "ink",
      "390-full-1",
      "Մեծ պատուհան · 1×"
    ],
    [
      "ink",
      "390-full-2",
      "Մեծ պատուհան · 2×"
    ],
    [
      "ink",
      "390-tray-1",
      "Վահանակ · 1×"
    ],
    [
      "ink",
      "390-tray-2",
      "Վահանակ · 2×"
    ],
    [
      "ink",
      "390-tray-1-red",
      "Կարմիր ներկ · 1×"
    ]
  ],
  "ink-720-360": [
    [
      "ink",
      "720-full-1",
      "Մեծ պատուհան · 1×"
    ],
    [
      "ink",
      "720-full-2",
      "Մեծ պատուհան · 2×"
    ],
    [
      "ink",
      "720-tray-1",
      "Վահանակ · 1×"
    ],
    [
      "ink",
      "720-tray-2",
      "Վահանակ · 2×"
    ],
    [
      "ink",
      "720-tray-1-red",
      "Կարմիր ներկ · 1×"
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
      "Համեմատում · մեծ"
    ],
    [
      "jar",
      "originalExpanded-320",
      "Խազը · մեծ"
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
      "Համեմատում · մեծ"
    ],
    [
      "jar",
      "originalExpanded-360",
      "Խազը · մեծ"
    ]
  ],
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
      "matchExpanded-1120",
      "Համեմատում · մեծ"
    ],
    [
      "jar",
      "originalExpanded-1120",
      "Խազը · մեծ"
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
  text('kicker',(name==='play'?'INK JUNCTION  +  DYER’S CUT':'INK JUNCTION')+'   /   0'+(kit?1:story?3:2));
  text('heading',kit?'Վերջին տպաքանակը':story?'Արևահավի հետքերով':'Հպում փոքր էկրանին');
  text('caption',kit?'Տպագրողները ֆուրգոնի երկու կողմում նույն հուշումն են թողել։ Գտիր տերևը, աչքն ու արևը։ Ո՞ր ներկով է տպվում արևահավը։':
    story?'Ընտրիր «Hand press»։ Կարմիր ներկը ցույց է տալիս ԱԲ-ի աչքը։ Նորից փորձիր ոսկեգույնով ու քաշիր բռնակը։':
    '«Էկրան» ցանկում ընտրիր ներկերը կամ կուժը։ Համեմատիր ներկերի հեռավորությունն ու կուժի փետուրի ներքևի եզրը։');
  choices('mode',story?layouts:kit?screens:labels);
  if(innerWidth<520)el('mode').value=story?'trip-320':kit?'narrow':'ink-320-568';
  el('height').hidden=!kit;
  el('quick').hidden=!kit;
  el('stance').value='s-2';
  el('divider').value=0;
  zoomed=false;
  if(kit){
    choices('eye',pages);
    el('eye').value='wheel';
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
    text('context','Ընտրիր «Երեք ներկ», հետո անցիր բռնակին։');
    facts([['Տեսարան',steps[id]],['Կադրեր',Object.keys(steps).length],['Էկրան',w+' × '+h]]);
  }else if(tab==='play'){
    const [folder,file,title]=tests[mode][id];
    path=side=>folder+'/'+side+'-'+file+'.jpg';
    text('context',''+(folder==='jar'?'Նայիր փետուրի ծայրին։':'Գտիր կարմիր ներկը տերևի ու արևի միջև։')+'');
    facts([['Տեսարան',title],['Կադրեր',tests[mode].length],['Էկրան',w+' × '+h]]);
  }else{
    const key=mode+'-'+id+'-'+el('stance').value;
    path=side=>'views/'+side+'-'+key+'.webp';
    const row=ledger.views[key];
    frame.bounds=row.box;
    text('context',row.pixels?'Սեղմիր «Երկուսը» և սահեցրու բաժանարարը։ Գտիր երեք ներկերի նշանները։':
      'Այս երկու կադրերը նույնն են։ Ընտրիր «Դիմացից»։');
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
    el('stance').value='c-2';
    zoomed=false;
    draw();
  };
}
choose('signal');
