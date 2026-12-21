'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],'trip-320':[320,568],'trip-1120':[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const pages={clinic:'Բուժակների արկղը',strap:'Պոկված կապը',front:'Դիմացից',back:'Հետևից',rear:'Բեռնամբարձիչը',left:'Ձախից',right:'Աջից',gate:'Դարպասից',quay:'Նավամատույցից',latch:'Բաց փականը',aid:'Օգնության կետը',hold:'Կարմիր ճանկը'};
const layouts={'trip-1120':'Ստեղնաշար · 1120','trip-320':'Հպում · 320'};
const steps={
  clinic:'Արկղը',locker:'Առագաստը',badge:'Կրծքանշանը',tracker:'ԱԲ-ի սկաները',cases:'Բեռների շարքը',hold:'Կարմիր ճանկը',winch:'Ձեռնանիվը',vane:'Բացակայող թիակը',latch:'Բաց փականը',
  cargo:'Առաքումը',wrong:'Սխալ բեռը',loaded:'Նավակում',caught:'Նկատված նավակը',clear:'Փակ փեղկը',dock:'Բուժկետը',switches:'Ազդանշանը','wrong-code':'Սխալ կոդը',answer:'Պատասխանը',alarm:'Ահազանգը',return:'Վերադարձը'
};
const devices={
  'wide-740':[740,360],'wide-844':[844,390],'wide-915':[915,412],
  'phone-320':[320,568],'phone-390':[390,844],'desk-1120':[1120,790]
};
Object.assign(dims,devices);
const labels=Object.fromEntries(Object.entries(devices).map(([id,[w,h]])=>[id,w+' × '+h]));
// Each item uses a real pair of captures at the chosen resolution.
const tests={
  'wide-740':[
    ['passage','740-12','Բեռի ընտրությունը'],['passage','740-0','Արկղը'],['passage','740-11','Փականը'],
    ['passage','740-27','Լապտերները'],['passage','740-30','Վերադարձը'],
    ['layout','740-cover','Պատսպարանը'],['layout','740-story','Արահետը'],['layout','send','Էջանիշը · 2×']
  ],
  'wide-844':[['send','844','Էջանիշը · 2×'],['layout','844-story','Արահետը']],
  'wide-915':[['send','915','Էջանիշը · 2×'],['layout','915-story','Արահետը']],
  'phone-320':[['send','320','Էջանիշը · 2×'],['send','1x-320','Էջանիշը · 1×'],['layout','inset-crew','Վերևի եզրը'],['layout','inset-journal','Օրագիրը']],
  'phone-390':[['send','390','Էջանիշը · 2×']],
  'desk-1120':[['send','1120','Էջանիշը · 2×'],['send','1x-1120','Էջանիշը · 1×']]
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
  text('kicker','SAFFRON TIDEWORKS   /   0'+(kit?1:story?3:2));
  text('heading',kit?'Բուժակների արկղը':story?'Դեպի բուժկետ':'Առանց ոլորելու');
  text('caption',kit?'ԱԲ-ն կանգնեցրել է դեղերի առաքումը։ Բուժակները պոկել են արկղի կապն ու բեռն իջեցրել ձեռքով։ Գտիր կարմիր ժապավենի երկու ծայրերն ու սպիտակ զույգ գծերը։':
    story?'Ձեռնանիվին ու բեռի վրա նույն երկու գծերն են։ Հետևիր նշաններին մինչև նավակ։ Փակիր փեղկը, որ ԱԲ-ն չնկատի բեռը։':
    'Համեմատիր խաղի կոճակներն ու տեսարանի չափը հեռախոսի վրա։ Գրադարանում «Send»-ից հետո 2× կադրում այժմ երևում են էջանիշի բոլոր ինը կարերը։');
  choices('mode',story?layouts:kit?screens:labels);
  if(innerWidth<520)el('mode').value=story?'trip-320':kit?'narrow':'phone-320';
  el('height').hidden=!kit;
  el('quick').hidden=!kit;
  el('stance').value='s-1';
  el('divider').value=0;
  zoomed=false;
  if(kit){
    choices('eye',pages);
    el('eye').value='strap';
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
    text('context','Ընտրիր «Free the case»։ Հասնելով նավակին՝ գտիր մեջտեղի արկղը։');
    facts([['Տեսարան',steps[id]],['Կադրեր',Object.keys(steps).length],['Էկրան',w+' × '+h]]);
  }else if(tab==='play'){
    const [folder,file,title]=tests[mode][id];
    path=side=>folder+'/'+side+'-'+file+'.jpg';
    text('context',folder==='send'||file==='send'?'Նայիր ռադիոյի ձախ կողմի էջանիշին։ 1× տեսանկյունը պահպանվել է։':
      folder==='passage'?'Համեմատիր պատկերի բարձրությունն ու շարժման կոճակները։':'Համեմատիր կոճակների դիրքերը և հուշման տեքստը։');
    facts([['Տեսարան',title],['Կադրեր',tests[mode].length],['Էկրան',w+' × '+h]]);
  }else{
    const key=mode+'-'+id+'-'+el('stance').value;
    path=side=>'views/'+side+'-'+key+'.webp';
    const row=ledger.views[key];
    frame.bounds=row.box;
    text('context',row.pixels?'Սեղմիր «Երկուսը» և սահեցրու բաժանարարը։ Գտիր մաշված ծայրերն ու ճարմանդը։':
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
