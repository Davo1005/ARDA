'use strict';
const $ = id => document.getElementById(id);
const scenes = [
  ['rear','Հենակը հետևից','Առջևի անիվի կողքին երեք հորիզոնական ձող կա։ Ներքևի թիթեղի վրա փնտրիր անվաճաղերով դեղին անիվը։'],
  ['entry','Մուտքից','Կքանստիր 1× չափով։ Այստեղից միաժամանակ երևում են հենակն ու բակի դուռը։'],
  ['straight','Կարմիր հեծանիվը','Անիվների արանքից նայիր հորիզոնական ձողերին։ Դրանք ցույց են տալիս, թե որտեղ է կանգնում կրակոցը։'],
  ['turn','Որմնանկարը','Հենակի եզրը տեսանելի է նաև երրորդ կանգառից։ Աջ կողմում սուրհանդակն է, ձախում՝ ԱԲ-ի մամլիչը։'],
  ['side','Տուփը կողքից','Անիվի մոտ զույգ նշան կա։ Դիմացից նայելիս երևում է ատամնանիվը, կողքից՝ սպիտակ խաչը։'],
  ['caddy','Գործիքների տուփը','Համադրիր կադրերը։ Բաց երևացող դատարկ մակերեսին այժմ գործիքների տուփն է։'],
  ['bench','Աշխատասեղանը','Կանգնած նայիր 1× չափով։ Ծայրի սպիտակ խաչը տեսնելու համար աջ եզրին նայիր։'],
  ['tool','Սեղանի անիվը','Մոտեցիր մինչև 2×։ Նոր տուփը մնում է կադրից դուրս, իսկ անիվը նույն տեղում է։'],
  ['other','Սեղանը հակառակ կողմից','Նայիր սեղանի երկայնքով։ Անիվից այն կողմ երևում են գործիքների պոչերը։'],
  ['exit','Բեռնաբակը','Դռան միջով նայիր ոսկե անիվին։ Դեպի արվեստանոց տանող նշանները նույն տեղում են։']
];

const jumps = [...document.querySelectorAll('[data-go]')];
for(const b of jumps)b.onclick = () => show(scenes.findIndex(([tag]) => tag === b.dataset.go));
for(const [x,z,w,d] of route.walls){
  const block = document.createElementNS('http://www.w3.org/2000/svg','rect');
  for(const [name,value] of Object.entries({x:x-w/2,y:z-d/2,width:w,height:d}))block.setAttribute(name,value);
  $('walls').append(block);
}
for (const [x,z] of route.hits) {
  const p = document.createElementNS('http://www.w3.org/2000/svg','circle');
  p.setAttribute('cx',x);
  p.setAttribute('cy',z);
  p.setAttribute('r','.126');
  $('hits').append(p);
}

let crouched=false, zoom=1, canvas=false;
function pressed(id, yes) { $(id).setAttribute('aria-pressed', String(yes)); }
function compare(value) {
  $('split').value = value;
  $('stage').style.setProperty('--clip', value + '%');
  $('stage').dataset.edge = value === 0 || value === 100;
  pressed('past',value === 100);
  pressed('now',value === 0);
  pressed('both',value > 0 && value < 100);
}
const view = $('view');
function show(i) {
  view.selectedIndex = (i + scenes.length) % scenes.length;
  const [tag, title, caption] = scenes[view.selectedIndex];
  const [x,z,angle,hasCanvas] = route.views[tag];
  $('marker').setAttribute('transform', 'translate('+x+' '+z+') rotate('+angle+')');
  for(const b of jumps)b.setAttribute('aria-pressed',String(b.dataset.go===tag));
  $('canvas').disabled = !hasCanvas;
  if ($('canvas').disabled) canvas = false;
  pressed('canvas', canvas);
  const name = (canvas ? 'canvas/' : '') + tag + '-' + (crouched ? 'c' : 's') + '-' + zoom + 'x';
  $('count').textContent = String(view.selectedIndex+1).padStart(2,'0') + ' / ' + scenes.length;
  for (const [id, phase] of [['old','before'],['new','after']]) {
    $(id).src = 'views/' + phase + '/' + name + '.webp';
    $(id).alt = title + (id === 'old' ? ' · առաջ' : ' · հիմա');
  }
  $('caption').textContent = caption;
  [...$('strip').children].forEach((button,j) => button.setAttribute('aria-pressed', String(j === view.selectedIndex)));
  pressed('stance', crouched);
  pressed('lens', zoom === 2);
}
scenes.forEach(([tag,title],i) => {
  view.add(new Option(title,tag));
  const b = document.createElement('button');
  b.title = title;
  b.setAttribute('aria-label',title);
  const img = new Image();
  img.src = 'views/after/' + tag + '-s-1x.webp';
  img.alt = '';
  const label = document.createElement('span');
  label.textContent = i+1;
  b.append(img,label);
  b.onclick = () => show(i);
  $('strip').append(b);
});
view.onchange = () => show(view.selectedIndex);
$('prev').onclick = () => show(view.selectedIndex - 1);
$('next').onclick = () => show(view.selectedIndex + 1);
$('canvas').onclick = () => { canvas = !canvas; if(canvas)zoom=crouched?2:1; show(view.selectedIndex); };
function toggleView(stance){
  if (canvas || stance) crouched = !crouched;
  if (canvas || !stance) zoom = 3 - zoom;
  show(view.selectedIndex);
}
$('stance').onclick = () => toggleView(true);
$('lens').onclick = () => toggleView(false);
$('past').onclick = () => compare(100);
$('both').onclick = () => compare(50);
$('now').onclick = () => compare(0);
$('split').oninput = e => compare(+e.target.value);
compare(0);
show(0);
