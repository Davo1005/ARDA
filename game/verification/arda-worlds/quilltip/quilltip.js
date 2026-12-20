'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],mobile:[320,568],desk:[1120,790]};
const screens={webgl:'WebGL 800',narrow:'WebGL 360',smooth:'WebGL 360 AA',canvas:'Canvas 640'};
const smooth={smooth:'Հարթեցմամբ',narrow:'Առանց հարթեցման'};
const locations={shelter:'Պատի մոտ',gate:'Դարպաս',return:'Հետդարձ',south:'Անցուղի',soba:'Խոհանոց',lantern:'Լապտեր'};
const story={gate:'Ֆուրգոն',sign:'Ցուցանակ',stamp:'Կնիք',mark:'Նշան',pair:'Երկու ուղի',square:'Կապույտ կարկատան',route:'Սուրհանդակի ուղի',
  scan:'Սկաներ',safe:'Թևեր',sent:'Ուղարկում',check:'Ստացական',kite:'Օդապարիկ',delivered:'Հովանոցներ'};
const choices=(id,data)=>el(id).replaceChildren(...Object.entries(data).map(([key,label])=>new Option(label,key)));
choices('stance',{'s-1':'Կանգնած · 1×','c-1':'Կքանստած · 1×','s-2':'Կանգնած · 2×','c-2':'Կքանստած · 2×'});
let tab,frame,zoomed=false;
const facts=rows=>rows.forEach(([title,value],i)=>{
  text(['firstLabel','secondLabel','thirdLabel'][i],title);
  text(['markers','pixels','pulse'][i],value);
});
function choose(name){
  tab=name;
  const walk=tab==='play',mail=tab==='mail';
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===tab));
  text('kicker','COIL MARKET   /   0'+(mail?3:walk?2:1));
  text('heading',mail?'Փակ նամակի ճանապարհը':walk?'Դեպի պատը և հետ':'Կնիքի սուր ծայրը');
  text('caption',mail?'ԱԲ-ն բացում է նամակները։ Դարպասի համարը, մոմի վրա դրոշմված նշանն ու կապույտ կարկատանը հուշում են, թե ում վստահել նամակը։':
    walk?'Դիտիր 475-րդ ու 477-րդ քայլերը և հետդարձի 83-րդ քայլը։ Ներքևի գծապատկերներում երևում են կնիքի մուգ նշանի ամենահստակ պիքսելները։':
    'Պատի վրա սուրհանդակը նամակը տանում է հովանոցի տակով։ Մոմե կնիքի մուգ V-ն կրկնում է որմնանկարի երկու ծայրերի թևավոր նշանը։ Սահեցրու բաժանարարը՝ հին ու նոր կնիքները համեմատելու համար։');
  choices('eye',mail?story:walk?{walk:'Դեպի պատը',back:'Հետդարձ',gate:'Դիտանկյուններ'}:locations);
  choices('mode',mail?{desk:'Ստեղնաշար',mobile:'Հպում'}:walk?smooth:screens);
  if(innerWidth<520&&!walk)el('mode').value=mail?'mobile':'narrow';
  el('height').hidden=mail||walk;
  el('steps').hidden=el('masks').hidden=!walk;
  el('stance').value='s-1';
  zoomed=false;
  reset();
}
function reset(){
  const gate=el('eye').value==='gate';
  el('phase').max=gate?16:44;
  el('phase').value=gate?8:0;
  draw();
}
function draw(){
  const mode=el('mode').value,id=el('eye').value,[w,h]=dims[mode];
  const photo=el('photo');
  photo.style.aspectRatio=w+'/'+h;
  photo.classList.toggle('portrait',w<h);
  frame={bounds:[],power:5};
  let path;
  if(tab==='mail'){
    path=side=>'story/'+side+'-'+id+'-'+w+'.jpg';
    text('context','Սրանք խաղի առաջին այցի կադրերն են։ Լուսավորությունն ու շարժումը կախված են նկարման պահից։ Երկու փորձերում ընտրանքներն ու կանգառները համընկան։');
    facts([['Կանգառ',Object.keys(story).indexOf(id)+1+' / 13'],['Այցեր',43],['Էկրան',w+' × '+h]]);
  }else if(tab==='play'){
    const gate=id==='gate',n=Number(el('phase').value),pos=gate?n-8:n+(id==='back'?41:474);
    const key=id+'-'+Number(mode==='smooth')+'-'+pos;
    const {box,old,current,masks}=ledger.cut[key];
    const [x,y,right,bottom]=box;
    const size=Math.min(22,Math.floor(144/(right-x)),Math.floor(78/(bottom-y)));
    for(const [i,id] of ['old','new'].entries()){
      const ctx=el(id+'Mask').getContext('2d');
      ctx.fillStyle='#ffcc69';
      ctx.fillRect(0,0,170,100);
      ctx.fillStyle='#182c46';
      for(const [dx,dy] of masks[i]){
        ctx.fillRect(85+size*(dx-(right-x)/2),50+size*(dy-(bottom-y)/2),size-1,size-1);
      }
      text(id+'Tip',(i?'Հետո':'Մինչև')+' · '+([old,current][i].v?'հստակ է':'ձուլվում է'));
    }
    path=side=>'cut/'+side+'-'+key+'.webp';
    frame={bounds:box,power:10};
    text('tick',gate?pos+' / 16 պք':pos+' · '+(n+1)+' / 45');
    el('back').disabled=n===0;
    el('next').disabled=n===Number(el('phase').max);
    text('context','Մուգ նշանի ամենացածր կետը պետք է երկու թևերից առնվազն մեկ պիքսելով ներքև լինի։ Համեմատիր նույն կադրը հարթեցմամբ ու առանց դրա։');
    facts([['Նախկինում',old.pixels+' պք'],['Հիմա',current.pixels+' պք'],['V-ի ծայրը',current.v?'Հստակ է':'Ձուլվում է']]);
  }else{
    const key=mode+'-'+id+'-'+el('stance').value;
    path=side=>'views/'+side+'-'+key+'.webp';
    const row=ledger.views[key];
    frame.bounds=row.box||[];
    text('context',id==='shelter'&&el('stance').value==='s-2'?'Կանգնած 2× դիրքից կնիքը դուրս է գալիս կադրից։ Փորձիր կքանստել կամ վերադառնալ 1×։':
      !row.pixels?'Այս կետից տեսարանը չի փոխվել։':
      'Երկու նկարում էլ տեսախցիկը նույն դիրքում է։ Մոտեցրու պատկերը՝ մոմի վրայի դրոշմը զննելու համար։');
    facts([['Փոխված պիքսելներ',row.pixels],['Մեծ տարբերությամբ',row.strong],['Էկրան',w+' × '+h]]);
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


el('eye').onchange=reset;
el('phase').oninput=draw;
el('back').onclick=()=>{el('phase').stepDown();draw()};
el('next').onclick=()=>{el('phase').stepUp();draw()};
for(const [shortcut,eye,offset] of [['miss','walk',1],['later','walk',3],['homeward','back',42]]){
  el(shortcut).onclick=()=>{
    el('eye').value=eye;
    el('mode').value='smooth';
    el('phase').max=44;
    el('phase').value=offset;
    zoomed=true;
    draw();
  };
}
choose('signal');
