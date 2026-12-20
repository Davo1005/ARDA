'use strict';
const $ = id => document.getElementById(id);
const scenes = [
  ['turn','Հեծանիվն ու պատկերը','Երրորդ կանգառում նայիր կարմիր հեծանվի հետևը։ Հեծանվի ղեկը կիսում է նկարը։'],
  ['entry','Մուտքը','Առջևի դռնից հետևիր մամլիչից դեպի անիվ գնացող ոսկե ձողին։'],
  ['salvage','Մամլիչի աչքը','2× խոշորացմամբ նայիր ձեռնոցին։ Բանվորը ձող է դուրս քաշում ԱԲ-ի մամլիչից։'],
  ['courier','Սուրհանդակը','Ուշադրություն դարձրու պայուսակի ու անիվի սպիտակ խաչերին։ Նույն նշանը բակում էլ կա։'],
  ['bench','Անիվների սեղանը','Կանգնած նայիր բանալիների վերևը 1× չափով։ Ոսկե ձողերն այստեղ շարվել են անիվի շուրջը։'],
  ['rear','Հեծանիվը մյուս կողմից','Ետ նայիր հենց անցուղուց։ Կարմիր հեծանիվը նույն հենակին է։'],
  ['exit','Դռնից երևացող անիվը','Դռան մեջ երևում է դեղին անիվը։ Ձախ թեքվելու առաջին հուշումը դեռ ներսից է երևում։'],
  ['gate','Երկու պահեստները','Կանաչ ծածկի տակ անիվն է, կարմիրի տակ՝ սուրհանդակի ծանրոցը։'],
  ['turn-left','Բակի շրջադարձը','Անվից դեպի ծանրոց, հետո էլի ձախ։ Դարպասները խաղադաշտի եզրից այն կողմ են։'],
  ['freight','Ծանրոցը','Բակում նայիր հյուսիս։ Կարմիր դարպասի մեջտեղի շերտը հիշեցնում է կապած տուփի ժապավենը։'],
  ['rail','Դեպի արվեստանոց','Հետևիր գետնին նկարված ոսկե զույգ սլաքներին։ Աջ կողմում ապակեգործի մուտքն է։'],
  ['delivery','Թխկին դռան մեջ','Կանգնած նայիր 1× չափով։ Երկրորդ նշանը ցույց է տալիս դեպի թխկու տերևով ապակին։'],
  ['studio','Ապակեգործի սեղանը','Հին թխկին նույն տեղում է։ Համադրիր երկու կադրերը և ստուգիր երկու մուտքերի միջև բաց անցուղին։'],
  ['home','Վերադարձը','Արհեստանոցը գտնելու համար փնտրիր կանաչ ծածկը։ Ճանապարհի ներկը երևում է ձախ եզրում՝ 1× չափով։']
];

const jumps = [...document.querySelectorAll('[data-go]')];
for(const b of jumps)b.onclick = () => show(scenes.findIndex(([tag]) => tag === b.dataset.go));
for(const [x,z,w,d] of route.walls){
  const block = document.createElementNS('http://www.w3.org/2000/svg','rect');
  for(const [name,value] of Object.entries({x:x-w/2,y:z-d/2,width:w,height:d}))block.setAttribute(name,value);
  $('walls').append(block);
}
$('trace').setAttribute('points', route.track.join(' '));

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
