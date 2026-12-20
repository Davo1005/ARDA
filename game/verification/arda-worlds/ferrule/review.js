'use strict';
const $ = id => document.getElementById(id);
const scenes = [
  ['rim','Առջևի եզրը · ծածկ','Դեղին օղակը հենակի առջևի մետաղական եզրին է։ Երկու կադրում էլ կրակոցը կանգնում է նույն կետում։'],
  ['rim-open','Առջևի եզրը · բաց','Նշանառությունը մի փոքր աջ է։ Հենակի ու թիրախի միջև բաց գիծ կա։'],
  ['lip','Սեղանի անկյունը · ծածկ','Նայիր սեղանի հեռավոր ծայրին։ Նոր գործիքակալը ցույց է տալիս, թե որտեղ է փակվում կրակագիծը։'],
  ['lip-open','Սեղանի անկյունը · բաց','Ձախ թեքված կրակագիծն անցնում է գործիքակալի կողքով։ Փոխիր դիրքը՝ երկու խաղացողին էլ կքանստեցնելու համար։'],
  ['back','Հենակը հետևից · ծածկ','Թիմերը փոխվել են տեղերով։ Կապույտ խաղացողի աջ կողմում երևում է հենակի հակառակ անկյունը։'],
  ['back-open','Հենակը հետևից · բաց','Այս կողմից դեպի ձախ ուղղված կրակոցը թիրախին է հասնում։'],
  ['turn','Երրորդ կանգառը','Հենակի բաց ճաղերի միջով տեսանելի են անիվն ու սուրհանդակի որմնանկարը։'],
  ['entry','Մուտքը','Նայիր անիվի կողքին ու հեռվում երևացող գործիքների սեղանին։'],
  ['straight','Հեծանիվը դիմացից','Հենակի ցածր թիթեղի վրա պահպանվել է ոսկե ատամնանիվը։'],
  ['rear','Հեծանիվը հետևից','Անիվի աջ ծայրին փնտրիր մետաղական սեղմակը։'],
  ['side','Գործիքների տուփը','Սպիտակ խաչի երկու կողմում հայտնվել են արույրե եզրաշերտեր։'],
  ['bench','Աշխատասեղանը','Անիվի երկու կողմերը դիտիր 1× չափով։ Տուփերն այժմ ցույց են տալիս սեղանի երկու ծայրերը։'],
  ['other','Չափիչների կողքից','Առաջին պլանում գործիքակալն է։ Մուտքի դուռը երևում է սեղանից այն կողմ։'],
  ['exit','Բակի դուռը','Այս դռնից բակի նշանները երկու տարբերակում էլ նույն տեսքն ունեն։']
];
const view=$('view');
let low=false, lens=1, software=false, showSpot=true;
const mark=(id,yes)=>$(id).setAttribute('aria-pressed',String(yes));

function split(x) {
  $('split').value=x;
  $('stage').style.setProperty('--clip',x+'%');
  $('seam').hidden=!x||x===100;
  mark('past',x===100);
  mark('now',!x);
  mark('both',x>0&&x<100);
}

function show(index) {
  const n=scenes.length;
  view.selectedIndex=(index+n)%n;
  const [key,title,caption]=scenes[view.selectedIndex];
  $('count').textContent=String(view.selectedIndex+1).padStart(2,'0')+' / '+n;
  $('caption').textContent=caption;
  const name=key+(low?'-c-':'-s-')+lens+'x';
  const ray=impacts[name];
  const file=(software?'canvas/':'')+name+'.webp';
  for(const [picture,detail,phase] of [['old','prior','before'],['nowImg','fresh','after']]){
    $(picture).src=$(detail).src='views/'+phase+'/'+file;
    $(picture).alt=title+(phase==='before'?' · առաջ':' · հիմա');
  }
  for(const [i,b] of [...$('strip').children].entries())b.setAttribute('aria-pressed',String(i===view.selectedIndex));
  mark('stance',low);
  mark('lens',lens===2);
  mark('canvas',software);
  mark('near',ray?.offset===108);
  mark('far',ray?.offset===162);
  $('spot').disabled=!ray;
  $('halo').hidden=!ray||!showSpot;
  mark('spot',!!ray&&showSpot);
  $('spot').textContent=$('halo').hidden?'Ցույց տալ կետը':'Թաքցնել կետը';
  document.documentElement.style.setProperty('--signal',ray?.clear?'#68f2c7':'#ffbf47');
  $('stage').style.setProperty('--impact',(ray?.height??50)+'%');
  // The comparison windows are 1.34 wide, each photo 5 panel widths.
  const top=ray?.height??50;
  document.documentElement.style.setProperty('--crop',top*5*1.34*9/16+'%');
  $('test').value=ray?key.split('-')[0]:'';
  $('tag').textContent=ray?(ray.clear?'Հասնում է թիրախին':'Կանգնում է ծածկին'):'Ընդհանուր տեսարան';
  $('asideCopy').textContent=ray?
    ('Հպումը՝ '+ray.metres.toFixed(2)+' մ հեռավորության վրա։ '+(ray.clear?
      'Փոխիր միլիմետրերի արժեքը՝ հարևան փակ գիծը տեսնելու համար։':
      ray.repaired?'Նախկինում այս ուղղությամբ ծածկը չէր երևում։':'Այս ուղղությամբ նախկինում էլ տուփը տեսանելի էր։')):
      'Կրակագիծը տեսնելու համար վերևից ընտրիր փորձի դիրքը։';
  document.querySelectorAll('.zoom').forEach(el=>el.classList.toggle('plain',!ray));
}

scenes.forEach(([key,title],i)=>{
  view.add(new Option(title,key));
  const button=document.createElement('button'),img=new Image(),label=document.createElement('span');
  button.title=title;
  button.setAttribute('aria-label',title);
  label.textContent=i+1;
  img.alt='';
  img.src='views/after/'+key+'-s-1x.webp';
  button.append(img,label);
  button.onclick=()=>show(i);
  $('strip').append(button);
});
function choose(offset) {
  const test=$('test').value||'rim';
  show(scenes.findIndex(([key])=>key.split('-')[0]===test&&impacts[key+'-s-1x'].offset===offset));
}
$('test').onchange=()=>choose($('test').value==='rim'?108:162);
$('near').onclick=()=>choose(108);
$('far').onclick=()=>choose(162);
$('spot').onclick=()=>{showSpot=!showSpot;show(view.selectedIndex)};
$('prev').onclick=()=>show(view.selectedIndex-1);
$('next').onclick=()=>show(view.selectedIndex+1);
view.onchange=()=>show(view.selectedIndex);
$('stance').onclick=()=>{low=!low;if(software)lens=low?2:1;show(view.selectedIndex)};
$('lens').onclick=()=>{lens=3-lens;if(software)low=lens===2;show(view.selectedIndex)};
$('canvas').onclick=()=>{software=!software;if(software)lens=low?2:1;show(view.selectedIndex)};
$('past').onclick=()=>split(100);
$('both').onclick=()=>split(50);
$('now').onclick=()=>split(0);
$('split').oninput=e=>split(+e.target.value);
split(0);
show(0);
