'use strict';
const $ = id => document.getElementById(id);
const scenes = [
  ['approach', 'Դեպի գրքերը', 'Սպիտակ փետուրի կողքի երկու սլաքները ցույց են տալիս աջ շրջադարձը։'],
  ['return', 'Դեպի արհեստանոց', 'Վերադարձին ոսկեգույն փետուրի մոտ թեքվիր ձախ։'],
  ['white', 'Սպիտակ փետուրը հեռվից', 'Ավելի հեռվից երկու գույները տարբերելու համար միացրու 2× խոշորացումը։'],
  ['gold', 'Ոսկեգույն փետուրը հեռվից', 'Քայլիր դեպի նշանը։ Սլաքները քեզ կտանեն դեպի դուռը։'],
  ['fascia', 'Պատշգամբի եզրը', 'Փայտե հեծանի վրա նույն փետուրն է։ Վանդակաճաղերի արանքները բաց են։'],
  ['deck', 'Պատշգամբը մոտիկից', 'Երեք կողմից էլ ներկված բարակ եզրը ցույց է տալիս պատշգամբի ձևը։'],
  ['timed', 'Շրջադարձի առաջին քայլը', '60 Հց հաճախականությամբ այս դիրքից խաղացողը նոր է շրջվել դեպի հարավ։'],
  ['door', 'Խոհանոցի դռնից', 'Դուրս արի խոհանոցից։ Առաջին նշանն ընկնում է հենց հաջորդ շրջադարձի մոտ։'],
  ['tram', 'Տրամվայի նրբանցքից', 'Նրբանցքից երևում է առաջին շրջադարձի դիմացի նշանը։'],
  ['exchange', 'Գրքերի դարակը', 'Դարակի մոտ այս տեսարանը չի փոխվել։'],
  ['cabinet', 'Տպարանի պահարանը', 'Հետնապատկերում երևում է նոր ներկը։ Պահարանի կենտրոնը նույնն է։'],
  ['streetcar', 'Կանաչ տրամվայը', 'Կանգառից դեպի արևելք նայելիս երևում են տրամվայի պղնձագույն վահանակն ու պատուհանները։'],
  ['signal', 'ԱԲ-ի ազդանշանը', 'Աշտարակի ազդանշանը երկու տարբերակներում նույնն է։']
];

let crouched = false, zoom = 1;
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
  const name = tag + '-' + (crouched ? 'c' : 's') + '-' + zoom + 'x';
  $('count').textContent = String(view.selectedIndex+1).padStart(2,'0') + ' / ' + scenes.length;
  for (const [id, phase] of [['old','before'],['new','after']]) {
    $(id).src = 'views/' + phase + '/' + name + '.webp';
    $(id).alt = title + (id === 'old' ? ' · առաջ' : ' · հիմա');
  }
  $('caption').textContent = traces.offscreen.includes(name)
    ? 'Կանգնած դիրքից 2× խոշորացմամբ նշանը կադրից դուրս է։ Կքանստիր կամ վերադարձիր 1× տեսքին։' : caption;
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
$('stance').onclick = () => { crouched = !crouched; show(view.selectedIndex); };
$('lens').onclick = () => { zoom = 3 - zoom; show(view.selectedIndex); };
$('past').onclick = () => compare(100);
$('both').onclick = () => compare(50);
$('now').onclick = () => compare(0);
$('split').oninput = e => compare(+e.target.value);
compare(0);
show(0);

// North is up. One metre equals 48 SVG units. The east rail is centred at
// (-14.50,17.25). The dashed edge is the player centre's clearance boundary.
function point([x,z]) { return [139.2 + (x+14.5)*48, 160 - (z-17.25)*48]; }
let playing, data, hz;
const clock = $('clock'), play = $('play');
function paint(tick) {
  clock.value = tick;
  $('t').textContent = (tick/hz).toFixed(2).replace('.',',') + ' վ';
  for (const [key,id] of [['Before','hit'],['After','clear']]) {
    const points = data[key].path.slice(0,tick+1).map(point);
    const [x,y] = points[points.length-1];
    $(id).setAttribute('cx',x);
    $(id).setAttribute('cy',y);
    $('path'+key).setAttribute('points',points.join(' '));
  }
}
function pause() {
  cancelAnimationFrame(playing);
  playing = 0;
  play.textContent = 'Դիտել';
}
function reset() {
  pause();
  hz = +$('rate').value;
  data = traces[hz];
  clock.max = data.After.path.length - 1;
  paint(+clock.max);
  for (const key of ['Before','After']) {
    const scores = data[key].starts;
    const bars = scores.map(ok => {
      const b = document.createElement('b');
      if (!ok) b.className = 'fail';
      return b;
    });
    $('bar'+key).replaceChildren(...bars);
    $('score'+key).textContent = scores.filter(Boolean).length + '/' + scores.length;
  }
}
$('rate').onchange = reset;
clock.oninput = () => { pause(); paint(+clock.value); };
play.onclick = () => {
  if (playing) return pause();
  if (+clock.value === +clock.max) paint(0);
  const start = performance.now(), first = +clock.value;
  // Quarter speed so it is possible to see the first eastward step.
  function frame(now) {
    const n = Math.min(+clock.max,first + Math.floor(Math.max(0,now-start)*hz/4000));
    paint(n);
    if (n < +clock.max) playing = requestAnimationFrame(frame);
    else pause();
  }
  play.textContent = 'Դադար';
  playing = requestAnimationFrame(frame);
};
reset();
