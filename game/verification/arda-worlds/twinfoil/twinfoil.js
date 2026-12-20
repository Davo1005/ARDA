'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={'webgl-1280':[1280,720],'webgl-640':[640,360],'canvas-640':[640,360],
  'webgl-360':[360,204],'webgl-360-smooth':[360,204],'canvas-360':[360,204],desk:[1120,790],touch:[320,568]};
const modes={'webgl-1280':'WebGL 1280','webgl-640':'WebGL 640','canvas-640':'Canvas 640',
  'webgl-360':'WebGL 360','webgl-360-smooth':'WebGL 360 AA','canvas-360':'Canvas 360'};
const sections={
  posts:{title:'Կամրջի զույգ նշանը',eyes:{'post-north':'Հյուսիսից','post-south':'Հարավից','ab-a8-aim-42':'A8 · 42','ab-c8-aim-42':'C8 · 42','ab-a8-aim-44':'A8 · 44'},
    description:'ԱԲ-ն կամուրջը դեռ անվտանգ է համարում։ Անձնակազմը ճիշտ ուղին նշել է երկու անցքով։ Քաշիր գիծը սյան վրայով ու նայիր՝ ինչպես է մուգ բաժանարարը լայնանում բաց գույնի ծայրերի մոտ։'},
  play:{title:'Օդապարիկի ուղին',eyes:{bench:'Կոճ',teal:'Մի անցք',gold:'Զույգ անցք',vane:'Հողմացույց',launch:'Մեկնարկ',stall:'Թույլ պարան',soar:'Թռիչք',hint:'Հուշում',safe:'Երկու դրոշ'},
    description:'Դիտիր «Fly signal» ուղին երկու տարբերակներում։ Կոճի անցքերը հուշում են, թե որ սյան մոտից կարելի է բաց թողնել օդապարիկը։'},
  turn:{title:'Կես պիքսել աջ կամ ձախ',description:'Տեղաշարժիր սահիչը։ Յուրաքանչյուր նկար խաղի 360 × 204 կադրից վերցված 17 × 13 պիքսել է։ Գծերը համարում ենք առանձին, երբ անցքերից դուրս առնվազն մեկ շարքում միջին հատվածը երկու եզրերից էլ 32 միավորով մուգ է։'}
};
const hint={bench:'Գտիր կոճի նշանին նման սյունը։',teal:'Մեկ անցքը տանում է գնացքի մոտ։',gold:'Երկու անցքը ցույց են տալիս ճիշտ ճանապարհը։',
  vane:'Հիշիր ոսկեգույն սլաքի ուղղությունը։',launch:'Ո՞ր կողմ քաշել պարանը։',stall:'Պարանը թուլացավ։ Նորից նայիր հողմացույցին։',
  soar:'Ի՞նչ պատկեր կա օդապարիկի վրա։',hint:'Նորից նայիր օդապարիկին։',safe:'ԱԲ-ի տեսախցիկը հետևում է օդապարիկին։ Երկու դրոշները ցույց են տալիս անվտանգ ուղին։'};
const choices=(id,data)=>el(id).replaceChildren(...Object.entries(data).map(([key,label])=>new Option(label,key)));
let section, frame, zoomed=false;
function choose(name){
  const spec=sections[name],game=name==='play',turn=name==='turn';
  section=name;
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===name));
  text('kicker','OPAL VIADUCT   /   0'+(turn?3:game?2:1));
  text('heading',spec.title);
  text('caption',spec.description);
  el('track').hidden=!turn;
  el('cabinet').hidden=turn;
  if(turn)return slide();
  choices('eye',spec.eyes);
  choices('mode',game?{desk:'Ստեղնաշար',touch:'Հպում'}:modes);
  if(innerWidth<520&&game)el('mode').value='touch';
  zoomed=!game;
  draw();
}
function draw(){
  const mode=el('mode').value, id=el('eye').value, [w,h]=dims[mode];
  const play=section==='play';
  el('photo').classList.toggle('portrait',w<h);
  el('photo').style.aspectRatio=w+'/'+h;
  for(const side of ['before','after']){
    el(side).src=play?'tour/'+side+'-'+id+'-'+w+'.jpg':'posts/'+side+'-'+mode+'-'+id+'.png';
  }
  frame={bounds:[]};
  if(play){
    text('context',hint[id]);
    text('firstLabel','Այցեր');text('markers',ledger.visits[w]);
    text('secondLabel','Անցումներ');text('pixels',18);
    text('thirdLabel','Էկրան');text('pulse',w+' × '+h);
  }else{
    const [x,y,d,px,b,a]=ledger.photos[mode][id];
    frame.bounds=[x,y,x,y];
    text('context',d>10?'Ընտրիր «Փոքր շրջադարձեր»՝ նշանը մոտիկից տեսնելու համար։':'Մեջտեղում լայնությունը 78 մմ է։ Երկու ծայրում այն հասնում է 124 մմ-ի։');
    text('firstLabel','Հեռավորություն');text('markers',d.toFixed(2)+' մ');
    text('secondLabel','Նշանի լայնություն');text('pixels',px.toFixed(2)+' պք');
    text('thirdLabel','Բաժանված շարքեր');text('pulse',b+' → '+a);
  }
  adjust();
}
function adjust(){
  const split=Number(el('divider').value), zoom=zoomed?5:1;
  const [width,height]=dims[el('mode').value];
  const [x0,y0,x1,y1]=frame.bounds.length?frame.bounds:[0,0,width,height];
  // Centre the changed region in the enlarged view and keep both captures aligned.
  const anchor=mid=>Math.min(100,Math.max(0,(mid*5-.5)*25));
  const cx=anchor((x0+x1)/(2*width)), cy=anchor((y0+y1)/(2*height));
  const css=el('photo').style;
  css.setProperty('--cx',cx+'%');
  css.setProperty('--cy',cy+'%');
  css.setProperty('--scale',zoom);
  css.setProperty('--split',split+'%');
  css.setProperty('--clip',(100-cx-(split-cx)/zoom)+'%');
  el('window').classList.toggle('close',zoomed);
  pressed(el('zoom'),zoomed);
  text('zoom',zoomed?'Վերադառնալ 1×':'Մոտեցնել 5×');
  el('boundary').hidden=split===0||split===100;
  el('apron').hidden=split<27;
  el('newLabel').hidden=split>73;
  el('divider').setAttribute('aria-valuetext',el('apron').textContent+' '+split+'%, '+el('newLabel').textContent+' '+(100-split)+'%');
  all('[data-position]').forEach(b=>pressed(b,+b.dataset.position===split));
}

for(const b of all('[data-page]'))b.onclick=()=>choose(b.dataset.page);
for(const b of all('[data-position]'))b.onclick=()=>{el('divider').value=b.dataset.position;adjust()};
for(const id of ['mode','eye'])el(id).onchange=draw;
el('divider').oninput=adjust;
el('zoom').onclick=()=>{zoomed=!zoomed;adjust()};

const pictures={};
function slide(){
  const mode=el('surface').value,row=+el('seat').value,n=+el('tick').value;
  const item=ledger.turns[mode][row], count=pair=>pair.filter(Boolean).length;
  for(const [i,canvas] of ['left','right'].entries()){
    const ctx=el(canvas).getContext('2d');
    ctx.clearRect(0,0,17,13);
    const image=pictures[mode][i];
    if(image.naturalWidth)ctx.drawImage(image,(n+8)*17,row*13,17,13,0,0,17,13);
    text(i?'outB':'outA',item[i][n+8]?'Առանձին':'Միաձուլված');
  }
  const gains=item[1].filter((v,i)=>v&&!item[0][i]).length;
  text('time',n/16+' պք');
  text('space',count(item[0])+' → '+count(item[1])+' / 17');
  text('held',gains);
  text('lost',gains+count(item[0])-count(item[1]));
  text('summary','Նույն դիրքից վերցված է 17 կադր։ AB և BA նշումները ցույց են տալիս թիմերի երկու դասավորությունները։');
}
choices('surface',Object.fromEntries(Object.keys(ledger.turns).map(k=>[k,modes[k]])));
choices('seat',ledger.seats);
el('seat').value='3';
for(const mode of Object.keys(ledger.turns)){
  pictures[mode]=['before','after'].map(tag=>{
    const img=new Image();
    img.onload=slide;
    img.src='posts/'+tag+'-'+mode+'-turn.png';
    return img;
  });
}
el('seat').onchange=el('surface').onchange=el('tick').oninput=slide;
choose('posts');
