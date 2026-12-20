'use strict';

const get = id => document.getElementById(id);
const write = (id, value) => { get(id).textContent = value; };
const number = (n, digits = 0) => n.toFixed(digits).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
let samples, index, view = 'webgl', interval = 38;
const steps = [208,209,210,212,215,217];

function pressed(field, key) {
  for (const b of document.querySelectorAll('[data-' + field + ']')) {
    b.setAttribute('aria-pressed', String(b.dataset[field] === String(key)));
  }
}

function draw(at) {
  index = Math.max(0, Math.min(at, steps.length - 1));
  const p = samples[index];
  for (const side of ['before','after']) {
    const clearance = p[side+'RailMm'];
    const figure = get(side);
    const image = figure.querySelector('img');
    image.src = p[side];
    const label = clearance === 0 ? 'Հպում · 0 մմ' : number(clearance, 2) + ' մմ';
    figure.querySelector('b').textContent = label;
    image.alt = figure.querySelector('span').textContent + ' · C5 · քայլ ' + p.step + ' · ' + label;
  }
  pressed('step', p.step);
  get('back').disabled = index === 0;
  get('next').disabled = index === steps.length - 1;
  write('index', 'Քայլ ' + p.step);
  write('time', number(p.ms / 1000, 3) + ' վ');
  write('gap', 'Հպումներ՝ ' + p.beforeContacts + ' → ' + p.afterContacts);
  const contact = samples.find(t => t.beforeRailMm === 0);
  const f = railForecasts[interval];
  const timing = number(f.arrival / 1000, 3);
  for (const id of ['left','axis','joint','stop']) write(id, number(f[id], 3) + ' մմ');
  write('reason', f.margin > 0
    ? '209-րդ քայլից առաջ հին հաշվարկով դեռ ' + number(f.margin,3) + ' մմ տեղ կար։ Կողային շարժման պատճառով բոտին ավելի երկար ճանապարհ էր պետք կանգ առնելու համար։'
    : 'Այս դեպքում արդեն հին հաշվարկով անհրաժեշտ էր դանդաղել։ Բոտը երկու անգամ էլ կանգնում է նույն տեղում։');
  const detail = contact
    ? '209-րդ քայլին նախկին հպման փոխարեն բազրիքի մոտ մնում է ' + number(contact.afterRailMm, 2) + ' մմ ազատ տեղ։'
    : 'Ստուգիչ անցում է։ Կերպարի դիրքը և հեռավորությունը բազրիքից երկու տարբերակում նույնն են։';
  write('detail', detail + ' Երկու դեպքում էլ բոտը հասնում է ' + timing + ' վայրկյանում։');
}

function load(at) {
  samples = loftPhotographs.filter(p => p.view === view && p.replacement === interval)
    .sort((a,b) => a.step - b.step);
  pressed('view', view);
  pressed('ms', interval);
  draw(at);
}

for (const [i,step] of steps.entries()) {
  const button = document.createElement('button');
  button.textContent = step;
  button.dataset.step = step;
  button.setAttribute('aria-label', 'Քայլ ' + step);
  button.onclick = () => draw(i);
  get('steps').append(button);
}
for (const b of document.querySelectorAll('[data-view]')) {
  b.onclick = () => { view = b.dataset.view; load(index); };
}
for (const b of document.querySelectorAll('[data-ms]')) {
  b.onclick = () => { interval = Number(b.dataset.ms); load(index); };
}
get('back').onclick = () => draw(index - 1);
get('next').onclick = () => draw(index + 1);
get('zoom').onclick = () => {
  const zoomed = document.querySelector('#loft .photos').classList.toggle('zoom');
  get('zoom').setAttribute('aria-pressed', String(zoomed));
  write('zoom', zoomed ? 'Վերադառնալ 1×' : 'Մոտեցնել 2×');
};
document.addEventListener('keydown', e => {
  if (e.altKey || e.ctrlKey || e.metaKey || get('loft').hidden) return;
  if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    e.preventDefault();
    draw(index + (e.key === 'ArrowLeft' ? -1 : 1));
  }
});

function displayClock() {
  const step = Number(get('trial').value);
  const slider = get('duration');
  slider.disabled = step === 0;
  slider.max = step === 168 ? 33 : 100;
  const ms = step ? Number(slider.value) : 0;
  write('durationText', step ? ms + ' մվ' : '16,67 մվ');
  const results = shelfTrials[step][ms];
  const gain = (results[0][0] - results[2][0]) / 3000;
  write('saved', number(gain,3) + ' վ');
  const labels = ['Սկզբնական ընթացք','Մեկ քայլ դանդաղեցում','Կողային ուղղում'];
  get('results').replaceChildren(...results.map(([duration,contacts,plans], i) => {
    const article = document.createElement('article');
    if (!contacts.length) article.className = 'clear';
    const title = document.createElement('strong');
    title.textContent = labels[i] + ' · ' + number(duration / 3000,3) + ' վ';
    const track = document.createElement('div');
    track.className = 'track';
    const bar = document.createElement('span');
    bar.style.width = (100 * duration / results[0][0]) + '%';
    track.append(bar);
    const detail = document.createElement('p');
    detail.textContent = contacts.length ? 'Երկրորդ հպումը՝ ' + contacts[0] + '-րդ քայլին։' : 'Երկրորդ հպում չկա։';
    if (plans.length) detail.textContent += ' Երթուղին վերահաշվարկվում է ' + plans[0] + ' քայլից հետո։';
    article.append(title, track, detail);
    return article;
  }));
  write('clockHint', step === 168 ?
    '167-րդ քայլը տևում է ' + number(100/3-ms,2) + ' մվ, որ երկու քայլի ընդհանուր տևողությունը պահպանվի։' :
    '169-րդ քայլի համար համեմատիր 35 և 36 մվ տևողությունները։ 36 մվ-ից սկսած մեկ քայլ դանդաղելը նույնպես կանխում է երկրորդ հպումը։');
}
for (const b of document.querySelectorAll('[data-place]')) {
  b.onclick = () => {
    pressed('place',b.dataset.place);
    for (const section of ['loft','salt','lift']) get(section).hidden = section !== b.dataset.place;
  };
}
get('trial').onchange = displayClock;
get('duration').oninput = displayClock;
load(1);
displayClock();

let eye = 'c6';
const changes = {bands:{c6:553,a1:6}, amber:{c6:486,a1:2}, trial:{c6:1654,a1:66}};
function lamp() {
  const paint = get('paint').value;
  const large = paint === 'trial';
  const path = tag => large ? 'lift/' + tag + '-webgl-' + eye + '-340-occupied.webp' :
    'lift/paint/' + tag + '-narrow-' + eye + '-338.webp';
  pressed('eye',eye);
  get('liveLamp').src = path('live');
  get('testLamp').src = path(paint);
  write('pose', large ? 'Քայլ 340 · 800 × 450 · WebGL' : 'Քայլ 338 · 360 × 204 · WebGL');
  write('strong',number(changes[paint][eye]));
}
for (const button of document.querySelectorAll('[data-eye]')) {
  button.onclick = () => { eye = button.dataset.eye; lamp(); };
}
get('enlarge').onclick = () => {
  const zoomed = document.querySelector('#lift .photos').classList.toggle('close');
  get('enlarge').setAttribute('aria-pressed',String(zoomed));
  write('enlarge', zoomed ? 'Վերադառնալ 1×' : 'Մոտեցնել 4×');
};
get('paint').onchange = lamp;
lamp();
