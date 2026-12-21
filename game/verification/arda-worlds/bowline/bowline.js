'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],'trip-320':[320,568],'trip-1120':[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const pages={sails:'Ջրի պարկերը',face:'Դիմացից',seam:'Կարերը',left:'Ձախից',right:'Աջից',rear:'Հակառակ կողմից',back:'Հետևից',east:'Արևելքից',west:'Արևմուտքից',patch:'Կտավը',first:'Առաջին պարկը',third:'Երրորդ պարկը',relay:'Ստուգիչը',dock:'Կռունկը'};
const layouts={'trip-1120':'Ստեղնաշար · 1120','trip-320':'Հպում · 320'};
const steps={
  load:'Երկու առագաստ',wrongMark:'Կաթիլները',label:'Պիտակը',denied:'Արգելքը',hoist:'Կռունկը',hull:'Նավակը',wrongCount:'Կրկին հաշվիր',
  route:'Ճամփաբաժանը',north:'Հյուսիս',wrongNorth:'Ձախ շրջադարձ',market:'Շուկան',stitch:'Կտորը',bowl:'Ջուրը',log:'Գրանցամատյանը',
  south:'Հարավ',wrongSouth:'Աջ շրջադարձ',watch:'Արևմտյան նավամատույց',ring:'Կանչը',count:'Հաշվարկը',reel:'Պարանը',
  lock:'Թիրախը',hook:'Կեռը',aim:'Կեղծ ազդանշանը',run:'Քարշակը',flag:'Դրոշը',home:'Վերադարձը'
};
const devices={
  "desk-1120": [
    1120,
    790
  ],
  "phone-320": [
    320,
    568
  ],
  "wide-740": [
    740,
    360
  ],
  "wide-844": [
    844,
    390
  ],
  "wide-915": [
    915,
    412
  ]
};
Object.assign(dims,devices);
const labels=Object.fromEntries(Object.keys(devices).map(id=>[id,devices[id].join(' × ')]));
const tests={
  "wide-740": [
    [
      "watch",
      "story-740",
      "Ստուգումը · 2×"
    ],
    [
      "watch",
      "album-740",
      "Ատլասը"
    ],
    [
      "watch",
      "crew-740",
      "Մարկեր · 1×"
    ],
    [
      "watch",
      "patch-740",
      "Կտավը"
    ],
    [
      "watch",
      "return-740",
      "Վերադարձը"
    ],
    [
      "watch",
      "zoom-740",
      "Մարկեր · 2×"
    ],
    [
      "skiff",
      "740-answer-1",
      "Պատասխանը"
    ],
    [
      "skiff",
      "740-cargo-1",
      "Բեռը"
    ],
    [
      "skiff",
      "740-cargo-2",
      "Երկրորդ բեռը"
    ],
    [
      "skiff",
      "740-signal-1",
      "Ազդանշանը"
    ],
    [
      "skiff",
      "alerts",
      "Երկու ծանուցում"
    ],
    [
      "skiff",
      "dismissed",
      "Փակելուց հետո"
    ],
    [
      "skiff",
      "fallback",
      "Canvas"
    ],
    [
      "skiff",
      "offset",
      "Շեղ հպում"
    ],
    [
      "skiff",
      "return",
      "Վերադարձը նավակին"
    ]
  ],
  "phone-320": [
    [
      "watch",
      "story-320",
      "Ստուգումը · 2×"
    ],
    [
      "watch",
      "album-320",
      "Ատլասը"
    ],
    [
      "watch",
      "crew-320",
      "Մարկեր · 1×"
    ],
    [
      "watch",
      "patch-320",
      "Կտավը"
    ],
    [
      "watch",
      "return-320",
      "Վերադարձը"
    ],
    [
      "watch",
      "zoom-320",
      "Մարկեր · 2×"
    ]
  ],
  "desk-1120": [
    [
      "watch",
      "story-1120",
      "Ստուգումը · 2×"
    ],
    [
      "watch",
      "album-1120",
      "Ատլասը"
    ],
    [
      "watch",
      "crew-1120",
      "Մարկեր · 1×"
    ],
    [
      "watch",
      "patch-1120",
      "Կտավը"
    ],
    [
      "watch",
      "return-1120",
      "Վերադարձը"
    ],
    [
      "watch",
      "zoom-1120",
      "Մարկեր · 2×"
    ]
  ],
  "wide-844": [
    [
      "skiff",
      "844-cargo-1",
      "Բեռը"
    ]
  ],
  "wide-915": [
    [
      "skiff",
      "915-cargo-1",
      "Բեռը"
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
  text('kicker','SPINDLE QUAY   /   0'+(kit?1:story?3:2));
  text('heading',kit?'Երկու առագաստ':story?'Ջուրը հասցրու շուկա':'Նավամատույցի հուշումները');
  text('caption',kit?'ԱԲ-ն չափաբաժնով է ջուր բաց թողնում։ Նավաստիները ջրի պարկերին առագաստներ են կարել, որ սկաները դրանք կտավի տեղ ընդունի։':
    story?'Ընտրիր «Pass the scan»։ Հյուսիսային ճանապարհին աջ թեքվիր, հարավայինին՝ ձախ։ Արևմտյան նավամատույցում օգնի՛ր քարշակի անձնակազմին։':
    'Համեմատիր առագաստների գագաթները 2× խոշորացմամբ։ 740 պիքսել լայնությամբ էկրանին ստուգիր նաև Saffron-ի նավակի կոճակները։');
  choices('mode',story?layouts:kit?screens:labels);
  if(innerWidth<520)el('mode').value=story?'trip-320':kit?'narrow':'phone-320';
  el('height').hidden=!kit;
  el('quick').hidden=!kit;
  el('stance').value='s-1';
  el('divider').value=0;
  zoomed=false;
  if(kit){
    choices('eye',pages);
    el('eye').value='sails';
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
    text('context','Համեմատիր պատկերը նախքան ու հետո։ Ընտրիր «Guide tug»՝ քարշակին օգնելու համար։');
    facts([['Տեսարան',steps[id]],['Կադրեր',Object.keys(steps).length],['Էկրան',w+' × '+h]]);
  }else if(tab==='play'){
    const [folder,file,title]=tests[mode][id];
    path=side=>folder+'/'+side+'-'+file+'.jpg';
    text('context',folder==='watch'?'Յուրաքանչյուր պարկի վրա մի բարձր ու մի ցածր առագաստ կա։':'Համեմատիր կոճակների չափն ու նավակի շուրջ մնացած տարածքը։');
    facts([['Տեսարան',title],['Կադրեր',tests[mode].length],['Էկրան',w+' × '+h]]);
  }else{
    const key=mode+'-'+id+'-'+el('stance').value;
    path=side=>'views/'+side+'-'+key+'.webp';
    const row=ledger.views[key];
    frame.bounds=row.box;
    text('context',row.pixels?'Սեղմիր «Երկուսը» և սահեցրու բաժանարարը։ Ուշադրություն դարձրու կարերին ու առագաստների եզրերին։':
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
    el('stance').value='s-1';
    zoomed=false;
    draw();
  };
}
choose('signal');
