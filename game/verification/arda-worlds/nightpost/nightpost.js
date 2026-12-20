'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],mobile:[320,568],desk:[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const smooth={smooth:'Հարթեցմամբ',narrow:'Առանց հարթեցման'};
const locations={lanterns:'Լապտերներ',drones:'Սկաներներ',west:'Արևմտյան պատ',east:'Արևելյան պատ',shelter:'Պատի մոտ',gate:'Դարպաս',return:'Հետդարձ',south:'Անցուղի',soba:'Խոհանոց',lantern:'Լապտեր'};
const story={gate:'Ֆուրգոն',sign:'Ցուցանակ',stamp:'Կնիք',mark:'Նշան',pair:'Երկու ուղի',square:'Կապույտ կարկատան',route:'Սուրհանդակի ուղի',
  scan:'Սկաներ',safe:'Թևեր',sent:'Ուղարկում',check:'Ստացական',kite:'Օդապարիկ',delivered:'Հովանոցներ'};
const choices=(id,data)=>el(id).replaceChildren(...Object.entries(data).map(([key,label])=>new Option(label,key)));
choices('stance',{'s-1':'Կանգնած · 1×','c-1':'Կքանստած · 1×','s-2':'Կանգնած · 2×','c-2':'Կքանստած · 2×'});
let tab,frame,zoomed=false;
const facts=rows=>rows.forEach(([title,value],i)=>{
  text(['firstLabel','secondLabel','thirdLabel'][i],title);
  text(['markers','pixels','pulse'][i],value);
});
const offsets={'475-0-2':'475 · +2','475-1-5':'475 · +5','475-1-7':'475 · +7','475-1-0':'475 · 0','474-1-4':'474 · +4'};
const tip=ok=>ok?'Հստակ է':'Ձուլվում է';
function choose(name){
  tab=name;
  const roof=tab==='signal',mail=tab==='mail';
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===tab));
  text('kicker','COIL MARKET   /   0'+(roof?1:mail?3:2));
  text('heading',roof?'Գիշերային փոստ':mail?'Նամակը հասցրու բակ':'Կնիքի սուր ծայրը');
  text('caption',roof?'Արևելքում ԱԲ-ն սկանավորում է ամեն նամակ։ Արևմուտքում տպագրիչները թուղթը թռչուն են դարձնում։ Վեց լապտերները միացնում են նրանց տների կտուրները։':
    mail?'Դարպասի համարը, նամակի դրոշմն ու հովանոցի կապույտ կարկատանը հուշում են, թե որ ճանապարհով գնալ։':
    '475-րդ քայլում կնիքի V-ն ավելի պարզ է երեք լրացուցիչ դիտանկյունից։ Փոխիր կադրը և համեմատիր 474-րդ քայլի հետ։');
  choices('eye',roof?locations:mail?story:offsets);
  choices('mode',mail?{desk:'Ստեղնաշար',mobile:'Հպում'}:screens);
  if(innerWidth<520)el('mode').value=mail?'mobile':'narrow';
  el('height').hidden=el('quick').hidden=!roof;
  el('mode').parentElement.hidden=tab==='play';
  el('stance').value='s-1';
  zoomed=tab==='play';
  el('divider').value=0;
  draw();
}
function draw(){
  const id=el('eye').value, marker=tab==='play';
  if(marker)el('mode').value=ledger.point[id].shot.aa?'smooth':'narrow';
  const mode=el('mode').value,[w,h]=dims[mode];
  const photo=el('photo');
  photo.style.aspectRatio=w+'/'+h;
  photo.classList.toggle('portrait',w<h);
  all('[data-pick]').forEach(b=>pressed(b,b.dataset.pick===id));
  frame={bounds:[],power:5};
  let path;
  if(tab==='mail'){
    path=side=>'story/'+side+'-'+id+'-'+w+'.jpg';
    text('context','Անցիր նամակի առաքման 13 կանգառներով։ Երկու տարբերակներում ընտրանքներն ու կանգառները համընկան։ Անձրևի կաթիլները շարժվում են խաղի ժամանակով։');
    facts([['Կանգառ',Object.keys(story).indexOf(id)+1+' / 13'],['Այցեր',43],['Էկրան',w+' × '+h]]);
  }else if(marker){
    const row=ledger.point[id],metric=row.readings;
    frame={bounds:[177,119,181,125],power:14};
    path=side=>'point/'+row[side];
    text('context','Թիվը ցույց է տալիս շրջման չափը պիքսելի 1/16 մասերով։ '+(metric.after.v?
      'Հիմա երկու թևերի միջև ծայրը առանձին է երևում։':'Այս դիրքից երկու թևերն էլ երևում են, բայց կնիքի ստորին ծայրը հարթ է։'));
    facts([['Մինչև',tip(metric.before.v)],['Հետո',tip(metric.after.v)],['Պատկեր',smooth[mode]]]);
  }else{
    const key=mode+'-'+id+'-'+el('stance').value;
    path=side=>'views/'+side+'-'+key+'.webp';
    const row=ledger.views[key];
    frame.bounds=row.box;
    text('context',id==='shelter'&&el('stance').value==='s-2'?'Նամակը դուրս է կադրից։ Փորձիր կքանստել կամ վերադառնալ 1×։':
      !row.pixels?'Այս դիրքում կադրերը համընկան։':
      'Ընտրիր «Երկուսը» և սահեցրու բաժանարարը։ Որմնանկարն ամբողջ բարձրությամբ դիտելու համար ընտրիր կանգնած 1× դիրքը։');
    facts([['Տեսարան',locations[id]],['Փոխված պիքսելներ',row.pixels],['Էկրան',w+' × '+h]]);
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
for(const id of ['mode','stance'])el(id).onchange=draw;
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
