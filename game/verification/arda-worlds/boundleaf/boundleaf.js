'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],'webgl-320-still':[320,568],'canvas-320-still':[320,568],'webgl-1120-motion':[1120,790],'webgl-1120-still':[1120,790],'canvas-1120-still':[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const north={rack:'Հյուսիսային բակ',join:'Կտորի ժապավեն',back:'Հակառակ երես',post:'Փայտե եզր',leaf:'Դրոշմը մոտիկից',stairs:'Ձախից',wall:'Աջից',entry:'Եզրից',far:'Հեռվից'};
const controls={door:'Արևմտյան դուռ',vat:'Ներկի ավազան',pair:'Զույգ թերթեր'};
const layouts={'webgl-320-still':'WebGL · 320','canvas-320-still':'Canvas · 320','webgl-1120-motion':'Շարժում · 1120','webgl-1120-still':'WebGL · 1120','canvas-1120-still':'Canvas · 1120'};
const steps={fold:'Երեք զույգ թևեր',wrong:'Սխալ ընտրություն',unfold:'Բացվող թևեր',ready:'Երկու աստղ',caught:'ԱԲ-ի ճառագայթը',clear:'Թեքված ապակի',flight:'Թռիչք',lanterns:'Երեք լույս'};
const choices=(id,data)=>el(id).replaceChildren(...Object.entries(data).map(([key,label])=>new Option(label,key)));
choices('stance',{'s-1':'Կանգնած · 1×','c-1':'Կքանստած · 1×','s-2':'Կանգնած · 2×','c-2':'Կքանստած · 2×'});
let tab,frame,zoomed=false;
const facts=rows=>rows.forEach(([title,value],i)=>{
  text(['firstLabel','secondLabel','thirdLabel'][i],title);
  text(['markers','pixels','pulse'][i],value);
});
function choose(name){
  tab=name;
  const print=name==='signal',moth=name==='mail';
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===name));
  text('kicker','CINDER LIBRARY   /   0'+(print?1:moth?3:2));
  text('heading',print?'Հինգ շեղանկյուն':moth?'Թղթե ցեցի թռիչքը':'Կազմարարների բակը');
  text('caption',print?'Կազմարարները կախիչի եզրերն ամրացրել են կաղնու տախտակներով։ Կարմիր ժապավենի հինգ շեղանկյունները հուշում են՝ որ գրքում փնտրել ԱԲ-ից թաքցրած հաղորդումների ժամերը։':
    moth?'Ընտրիր երկու ոսկե աստղով թևերը։ Թեքիր մանուշակագույն ապակին, որ ԱԲ-ի ճառագայթը շեղվի։ Հետո բաց թող ցեցին ու հաշվիր տանիքի լույսերը։':
    'Դռնից գնա ներկի ավազանի մոտ և համեմատիր սանրի հետքերը առաջին փայտե կախիչի թերթերի հետ։ Հյուսիսային կախիչի հակառակ երեսից նշանը չի երևում։');
  choices('mode',moth?layouts:screens);
  if(innerWidth<520&&!moth)el('mode').value='narrow';
  if(innerWidth>=520&&moth)el('mode').value='webgl-1120-motion';
  el('height').hidden=moth;
  el('quick').hidden=!print;
  el('stance').value='s-1';
  el('divider').value=0;
  zoomed=false;
  if(moth)selectStory();
  else choices('eye',print?north:controls);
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
    text('context','Լուսանկարները խաղի երկու տարբերակներից են։ Շարժումը նկարելիս կադրերի պահերը կարող են տարբերվել։ Թևերի բացվելն ու թռիչքը տեսնելու համար ընտրիր «Շարժում · 1120»։');
    facts([['Տեսարան',steps[id]],['Քայլեր',34],['Էկրան',w+' × '+h]]);
  }else{
    const key=mode+'-'+id+'-'+el('stance').value;
    path=side=>'views/'+side+'-'+key+'.webp';
    const row=ledger.views[key];
    frame.bounds=row.box;
    text('context',row.pixels?'Սեղմիր «Երկուսը» և սահեցրու բաժանարարը։ Ամբողջ կախիչը տեսնելու համար «Կախիչը» բաժնում ընտրիր «Հեռվից»։':
      'Այս երկու կադրերը համընկնում են։ Փայտե եզրերը տեսնելու համար անցիր «Կախիչը» բաժին։');
    facts([['Տեսարան',north[id]||controls[id]],['Փոխված պիքսելներ',row.pixels],['Էկրան',w+' × '+h]]);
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
