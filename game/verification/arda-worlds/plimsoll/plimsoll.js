'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],'trip-320':[320,568],'trip-1120':[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const pages={dome:'Ապակե գմբեթը',face:'Ապակու մոտ',cork:'Լողանը',left:'Ձախից',right:'Աջից',rear:'Հակառակ կողմից',back:'Հետևից',south:'Հարավից',north:'Հյուսիսից',relay:'Ազդանշանի կայանը',gauges:'Ճնշաչափերը',spike:'Ճնշման կետը'};
const layouts={'trip-1120':'Ստեղնաշար · 1120','trip-320':'Հպում · 320'};
const steps={
  spike:'Ճնշման աճը',trace:'Ստուգման գրաֆիկը',portal:'Արևելյան դարպասը',one:'Ստուգման գրառումը',gauges:'Երկու ճնշաչափերը',panel:'Այգեպանների գիծը',red:'Կարմիր սանդղակը',hand:'Անկյունաքարը',wheel:'Անիվը',pair:'Ապակե գմբեթը',stay:'Տանիքի օդանցքը',wing:'Առաջին թռիչքը',
  idle:'Փուքսը',wide:'Բացված փուքսը',over:'Բարձր ճնշում',gold:'Ոսկեգույն նշանը',bloom:'Ծաղկումը'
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
  ]
};
Object.assign(dims,devices);
const labels=Object.fromEntries(['wide-740','phone-320','desk-1120'].map(id=>[id,devices[id].join(' × ')]));
const tests={
  "wide-740": [
    [
      "glass",
      "detail-740",
      "Գմբեթը · 2×"
    ],
    [
      "glass",
      "back-740",
      "Վերադարձը"
    ],
    [
      "glass",
      "dome-740",
      "Ապակե գմբեթը"
    ],
    [
      "glass",
      "full-740",
      "Գմբեթը · ամբողջ էկրանով"
    ],
    [
      "glass",
      "gauges-740",
      "Երկու ճնշաչափերը"
    ],
    [
      "glass",
      "wide-740",
      "Գմբեթը · լայն 2×"
    ],
    [
      "controls",
      "answer-normal",
      "Պատասխանը"
    ],
    [
      "controls",
      "cargo-normal",
      "Բեռը"
    ],
    [
      "controls",
      "signal-expanded",
      "Ազդանշանը · լայն"
    ],
    [
      "controls",
      "signal-normal",
      "Ազդանշանը"
    ]
  ],
  "phone-320": [
    [
      "glass",
      "detail-320",
      "Գմբեթը · 2×"
    ],
    [
      "glass",
      "back-320",
      "Վերադարձը"
    ],
    [
      "glass",
      "dome-320",
      "Ապակե գմբեթը"
    ],
    [
      "glass",
      "full-320",
      "Գմբեթը · ամբողջ էկրանով"
    ],
    [
      "glass",
      "gauges-320",
      "Երկու ճնշաչափերը"
    ],
    [
      "glass",
      "wide-320",
      "Գմբեթը · լայն 2×"
    ],
    [
      "layout",
      "inset-crew",
      "Անվտանգ եզրերը"
    ],
    [
      "layout",
      "inset-journal",
      "Օրագիրը եզրերով"
    ],
    [
      "layout",
      "tray-arrival",
      "Սկուտեղը · ժամանում"
    ],
    [
      "layout",
      "tray-enlarged",
      "Սկուտեղը · մեծ տառեր"
    ],
    [
      "layout",
      "tray-journal",
      "Սկուտեղը · օրագիր"
    ],
    [
      "layout",
      "tray-message",
      "Սկուտեղը · հաղորդում"
    ],
    [
      "layout",
      "wheel-arrival",
      "Անիվը · ժամանում"
    ],
    [
      "layout",
      "wheel-enlarged",
      "Անիվը · մեծ տառեր"
    ],
    [
      "layout",
      "wheel-journal",
      "Անիվը · օրագիր"
    ],
    [
      "layout",
      "wheel-message",
      "Անիվը · հաղորդում"
    ]
  ],
  "desk-1120": [
    [
      "glass",
      "detail-1120",
      "Գմբեթը · 2×"
    ],
    [
      "glass",
      "back-1120",
      "Վերադարձը"
    ],
    [
      "glass",
      "dome-1120",
      "Ապակե գմբեթը"
    ],
    [
      "glass",
      "full-1120",
      "Գմբեթը · ամբողջ էկրանով"
    ],
    [
      "glass",
      "gauges-1120",
      "Երկու ճնշաչափերը"
    ],
    [
      "glass",
      "wide-1120",
      "Գմբեթը · լայն 2×"
    ],
    [
      "controls",
      "turn",
      "Շարժման պահին շրջվելը"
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
  text('kicker','CLOUDBELL CONSERVATORY   /   0'+(kit?1:story?3:2));
  text('heading',kit?'Ջրի մակարդակը':story?'Բացիր օդանցքը':'Հուշումը հեռախոսում');
  text('caption',kit?'ԱԲ-ն փակել է ջերմոցի տանիքը։ Այգեպանները ջրի մակարդակը նշում են կարմիր լողաններով։ Գտիր ոսկեգույն սահմանագծին ամենամոտ լողանը։':
    story?'Հետևիր այգեպանների ձեռքի նշանին։ Գտիր անիվը և հաշվիր ճաղերը, որ բացես օդանցքը։':
    'Նայիր աջ լողանին 2× մեծացմամբ։ Փոխիր էկրանի չափը և ստուգիր՝ արդյոք կոճակները ծածկում են սանդղակը։');
  choices('mode',story?layouts:kit?screens:labels);
  if(innerWidth<520)el('mode').value=story?'trip-320':kit?'narrow':'phone-320';
  el('height').hidden=!kit;
  el('quick').hidden=!kit;
  el('stance').value='s-1';
  el('divider').value=0;
  zoomed=false;
  if(kit){
    choices('eye',pages);
    el('eye').value='face';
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
    text('context','Սկսիր «Pressure spike»-ից ու հասիր թիթեռի առաջին թռիչքին։');
    facts([['Տեսարան',steps[id]],['Կադրեր',Object.keys(steps).length],['Էկրան',w+' × '+h]]);
  }else if(tab==='play'){
    const [folder,file,title]=tests[mode][id];
    path=side=>folder+'/'+side+'-'+file+'.jpg';
    text('context',folder==='glass'?'Համեմատիր լողանների և կոճակների դիրքերը։':
      folder==='controls'?'Համեմատիր շրջադարձն ու հպման կոճակները։':'Համեմատիր հուշման տեքստի և քարտեզի համար մնացած տարածքը։');
    facts([['Տեսարան',title],['Կադրեր',tests[mode].length],['Էկրան',w+' × '+h]]);
  }else{
    const key=mode+'-'+id+'-'+el('stance').value;
    path=side=>'views/'+side+'-'+key+'.webp';
    const row=ledger.views[key];
    frame.bounds=row.box;
    text('context',row.pixels?'Սեղմիր «Երկուսը» և սահեցրու բաժանարարը։ Համեմատիր ջրի երեք մակարդակները։':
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
