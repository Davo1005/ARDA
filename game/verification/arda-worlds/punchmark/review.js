'use strict';
const $ = id => document.getElementById(id);
const scenes = [
  ['west-step','Տոմսը մոտիկից','Երկու աչք, չորս անցք թևի վրա ու երեք կանգառ։ Սուրհանդակը դակել է ԱԲ-ի չեղարկած տոմսը։'],
  ['east-step','Տոմսը մյուս կողմից','Անցիր գծերի մյուս կողմը ու միացրու 2× խոշորացումը։ Այստեղ էլ թռչունը նայում է աջ։'],
  ['stop','Կանաչ տրամվայի կանգառը','Վերջին կանգառում նայիր դեպի արևելք։ Մի քայլ հետ գնա, որ ամբողջ տոմսը տեղավորվի կադրում։'],
  ['opposite','Գծերի հակառակ կողմից','Պղնձագույն շրջանակի մեջ երևում են ոսկեգույն արևն ու թռչունը։'],
  ['west-north','Կանգառի ցուցանակից','Գրքերի կետից իջնելիս այստեղից արդեն երևում է տոմսը։'],
  ['west-south','Արհեստանոցի կողմից','Տրամվայի պատուհանների տակ փնտրիր հորիզոնական կարմիր գծերը։'],
  ['east-north','Հյուսիսարևելյան մոտեցում','Ստվերոտ կողմից տոմսի վրա փնտրիր սպիտակ թևը։'],
  ['east-south','Հարավարևելյան մոտեցում','Վահանակը տեղավորվում է մետաղական հին եզրերի ներսում։'],
  ['flag','Կանգառի նշանը','Ցուցանակն ու վահանակը երկու առանձին ուղենիշ են։'],
  ['workshop','Արհեստանոցի մուտքը','Տրամվայից այն կողմ փնտրիր ցուցանակների արհեստանոցը։'],
  ['exchange','Գրքերի դարակը','Երթուղու երկրորդ կանգառը։ Գրքերի կազմերի տեսքը պահպանվել է։'],
  ['cabinet','Տպարանի պահարանը','Տպիչի պահարանի վրա նույն արևաթռչունն է։']
];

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
  $('canvas').disabled = view.selectedIndex >= 8;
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
$('canvas').onclick = () => { canvas = !canvas; show(view.selectedIndex); };
$('stance').onclick = () => { crouched = !crouched; show(view.selectedIndex); };
$('lens').onclick = () => { zoom = 3 - zoom; show(view.selectedIndex); };
$('past').onclick = () => compare(100);
$('both').onclick = () => compare(50);
$('now').onclick = () => compare(0);
$('split').oninput = e => compare(+e.target.value);
compare(0);
show(0);


// The bars compare temporary bytes in a warmed plan and its first steering call.
function chart(i) {
  const row = costs[i];
  $('detail').textContent = [
    'Բոտը պետք է հասնի երթուղու սկզբին։ Առաջին ուղղությունը լրացուցիչ ստուգում չի պահանջում։',
    'Բոտն արդեն երթուղու սկզբում է։ Դեպի հաջորդ կետ ուղիղ անցումը բաց է։',
    'Ուղիղ ճանապարհը փակ է։ Բոտը շրջանցում է կավե ամաններով մեքենայի անկյունը։'
  ][i];
  for(const [key,bytes] of [['before',row[0]],['after',row[1]]]){
    $(key+'Bytes').textContent = bytes.toLocaleString('en-US').replace(',',' ')+' Բ';
    $(key+'Bar').style.width = (100*bytes/Math.max(...costs.flat())) + '%';
  }
  $('saving').textContent = Math.round(100*(1-row[1]/row[0])) + '%';
}
$('plan').onchange = e => chart(+e.target.value);
chart(2);
