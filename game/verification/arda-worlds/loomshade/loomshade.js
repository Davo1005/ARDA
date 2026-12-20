'use strict';
const el=id=>document.getElementById(id);
const all=selector=>Array.from(document.querySelectorAll(selector));
const text=(id,value)=>{el(id).textContent=value};
const pressed=(button,active)=>button.setAttribute('aria-pressed',String(active));
const dims={webgl:[800,450],canvas:[640,360],narrow:[360,204],smooth:[360,204],desk:[1120,790],touch:[320,568]};
const modes={webgl:'WebGL 800',canvas:'Canvas 640',narrow:'WebGL 360',smooth:'WebGL 360 AA'};
const sections={
  signal:{title:'ԱԲ-ի հայացքը',eyes:{near:'Մոտիկից · 2×',far:'Հեռվից · 1×'},
    description:'Օդապարիկը գրավում է պահակ դրոնի ուշադրությունը։ Երբ ճանաչում ես աստղը, ոսպնյակը շրջվում է դեպի առագաստը, իսկ կամրջի վրա անձնակազմը բացում է երկու դրոշ։ Փոխիր ժամանակը ու համեմատիր նույն պահը երկու տարբերակներում։'},
  play:{title:'Օդապարիկի ուղին',eyes:{bench:'Կոճ',teal:'Մի անցք',gold:'Զույգ անցք',vane:'Հողմացույց',launch:'Մեկնարկ',stall:'Թույլ պարան',soar:'Թռիչք',hint:'Հուշում',safe:'Երկու դրոշ'},
    description:'Հետևիր ազդանշանին կոճից մինչև վերջին դրոշը։ Հաջողության պահին ոսկեգույն աչքն ու երեք փայլերը հուշում են, որ դիտակետն այլևս չի հսկում անցումը։'},
  edge:{title:'Ո՞վ է կանգնած C3-ի հետևում',description:'A3-ը նշան է բռնում C8-ի վրա։ Կրակագիծն անցնում է C3-ի վրայով։ Փոխիր քայլը և համեմատիր խաղի պատը բաց գույնի փորձնական պատի հետ։ Այնուհետև հեռացրու C8-ին։ Հատվածները մեծացված են առանց հարթեցման։'}
};
const hint={bench:'Գտիր կոճի նշանին նման սյունը։',teal:'Մեկ անցքը տանում է գնացքի մոտ։',gold:'Երկու անցքը ցույց են տալիս ճիշտ ճանապարհը։',
  vane:'Հիշիր ոսկեգույն սլաքի ուղղությունը։',launch:'Ո՞ր կողմ քաշել պարանը։',stall:'Պարանը թուլացավ։ Նորից նայիր հողմացույցին։',
  soar:'Ի՞նչ պատկեր կա օդապարիկի վրա։',hint:'Նորից նայիր օդապարիկին։',safe:'ԱԲ-ի տեսախցիկը հետևում է օդապարիկին։ Երկու դրոշները ցույց են տալիս անվտանգ ուղին։'};
const choices=(id,data)=>el(id).replaceChildren(...Object.entries(data).map(([key,label])=>new Option(label,key)));
let section, frame, zoomed=false;
function choose(name){
  const spec=sections[name],game=name==='play',edge=name==='edge';
  section=name;
  all('[data-page]').forEach(b=>pressed(b,b.dataset.page===name));
  text('kicker','OPAL VIADUCT   /   0'+(edge?3:game?2:1));
  text('heading',spec.title);
  text('caption',spec.description);
  el('track').hidden=!edge;
  el('cabinet').hidden=edge;
  el('stage').hidden=game;
  if(edge)return slide();
  choices('eye',spec.eyes);
  choices('mode',game?{desk:'Ստեղնաշար',touch:'Հպում'}:modes);
  if(innerWidth<520&&game)el('mode').value='touch';
  zoomed=false;
  draw();
}
function draw(){
  const mode=el('mode').value,id=el('eye').value,[w,h]=dims[mode],play=section==='play';
  const key=mode+'-'+(id==='near'?2:1),row=play?null:ledger.frames[key][el('phase').value];
  el('photo').classList.toggle('portrait',w<h);
  el('photo').style.aspectRatio=w+'/'+h;
  for(const side of ['before','after']){
    el(side).src=play?'tour/'+side+'-'+id+'-'+w+'.jpg':'signal/'+side+'-'+key+'-'+row.tick+'.png';
  }
  frame={bounds:[]};
  if(play){
    text('context',hint[id]);
    text('firstLabel','Այցեր');text('markers',ledger.visits[w]);
    text('secondLabel','Անցումներ');text('pixels',18);
    text('thirdLabel','Էկրան');text('pulse',w+' × '+h);
  }else{
    frame.bounds=row.box||ledger.frames[key].at(-1).box;
    const moment=row.tick/24;
    text('ms',moment.toFixed(2)+' վ');
    text('context',['Աստղն ընտրված է։ Աչքը դեռ կարմիր է։','Առաջին փայլը հայտնվում է ոսպնյակի մոտ։','Երկրորդ փայլը միանում է։','Երրորդ փայլը երևում է օդապարիկի մոտ։','Երեքն էլ բացվել են։','Երկու դրոշներն էլ բաց են։','Շարժման սահմանափակման դեպքում խաղը ցույց է տալիս այս պահը։'][el('phase').value]);
    text('firstLabel','Կադր · 24 կադր/վ');text('markers',row.tick);
    text('secondLabel','Փոխված պիքսելներ');text('pixels',row.pixels);
    text('thirdLabel','Էկրան');text('pulse',w+' × '+h);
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

el('phase').oninput=draw;
for(const b of all('[data-page]'))b.onclick=()=>choose(b.dataset.page);
for(const b of all('[data-position]'))b.onclick=()=>{el('divider').value=b.dataset.position;adjust()};
for(const id of ['mode','eye'])el(id).onchange=draw;
el('divider').oninput=adjust;
el('zoom').onclick=()=>{zoomed=!zoomed;adjust()};


const pictures={};
function slide(){
  const key=[el('surface').value,el('seat').value,el('angle').value].join('-');
  const index=+el('tick').value-102,j=+el('cast').value;
  const sides=[ledger.edge[key].before,ledger.edge[key].chalk],pixels=[],peak=[];
  for(const [i,id] of ['left','right'].entries()){
    const image=pictures[key][i],ctx=el(id).getContext('2d');
    const row=sides[i][j===0?'filled':'solo'];
    ctx.clearRect(0,0,32,24);
    if(image.naturalWidth)ctx.drawImage(image,index*32,j*24,32,24,0,0,32,24);
    pixels.push(row[index][0]);peak.push(row[index][1]);
    text(i?'outB':'outA',row[index][0]+' պք');
  }
  text('time',index+102);
  text('space',pixels.join(' → '));
  text('held',peak.join(' → '));
  text('lost',ledger.hits[index]?.toUpperCase()||'Վրիպում');
  text('summary','Ցուցանիշները համեմատում են կադրը նույն տեսարանի հետ առանց C3-ի։ Գույնի տարբերությունը մեկ ալիքի առավելագույն փոփոխությունն է։ Կրակոցի արդյունքը միշտ սկզբնական դիրքից է։');
}
choices('surface',{narrow:'WebGL 360',smooth:'WebGL 360 AA'});
choices('seat',{A:'A',B:'B'});
for(const [key,row] of Object.entries(ledger.edge)){
  pictures[key]=[row.before,row.chalk].map(item=>{
    const img=new Image();
    img.onload=slide;
    img.src='edge/'+item.file;
    return img;
  });
}
for(const k of ['surface','seat','angle','cast'])el(k).onchange=slide;
el('tick').oninput=slide;
choose('signal');
