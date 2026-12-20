'use strict';
const byId = id => document.getElementById(id);
const write = (id, text) => { byId(id).textContent = text; };
const number = (n, places = 0) => n.toFixed(places).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
const clocks = [
  {clock:99, reference:199, replacement:33, start:21204, end:20860},
  {clock:99, reference:201, replacement:70, start:21198, end:20854},
  {clock:100, reference:199, replacement:33, start:21161, end:21161},
  {clock:100, reference:201, replacement:70, start:21154, end:20809}
];
const salt = [{hz:60, start:593, end:572}, {hz:20, start:141, end:141}];
let trial, samples, index, view = 'webgl';

function pressed(field, selected) {
  for (const button of document.querySelectorAll('[data-' + field + ']')) {
    button.setAttribute('aria-pressed', String(button.dataset[field] === selected));
  }
}

function draw(at) {
  index = Math.max(0, Math.min(at, samples.length - 1));
  const shot = samples[index];
  for (const id of ['before','after']) {
    const image = byId(id);
    image.src = image.parentElement.href = shot[id];
    image.alt = byId(id === 'before' ? 'left' : 'right').textContent +
      ' · ' + byId('title').textContent + ' · քայլ ' + shot.step + ' · ' + shot.view;
  }
  pressed('step', String(shot.step));
  byId('back').disabled = index === 0;
  byId('next').disabled = index === samples.length - 1;
  write('index', 'Քայլ ' + shot.step);
  write('time', number(shot.ms / 1000, 3) + ' վ');
  write('gap', shot.separationMm ? 'Դիրքերի տարբերությունը՝ ' + number(shot.separationMm, 1) + ' մմ' : 'Դիրքերը համընկնում են');
}

function selectTrial(item, at = 2) {
  trial = item;
  const archive = Boolean(item.hz);
  const gain = archive ? Math.round((item.start - item.end) * 1000 / item.hz) : item.start - item.end;
  write('saved', gain ? number(gain) + ' մվ շուտ' : 'Նույն ժամանակը');
  write('duration', number(item.start) + ' → ' + number(item.end) + (archive ? ' քայլ' : ' մվ'));
  write('summary', archive
    ? item.hz === 60
      ? 'Դարակի մոտ A1-ը մեկ քայլ դանդաղում է ու խուսափում 114-րդ քայլի հպումից։'
      : 'Առաջին շրջադարձին բոտն ինքնուրույն ուղղում է ընթացքը։ Դանդաղեցում պետք չէ։'
    : gain
      ? 'Բազրիքի մոտ C5-ը շուտ է շրջվում և առանց պատին դիպչելու հասնում է առագաստների արհեստանոց։'
      : 'Բազրիքի մոտ դիրքերը մի քանի միլիմետրով տարբերվում են։ Երկու դեպքում էլ C5-ը հասնում է նույն պահին։');
  samples = (archive ? photographs : loftPhotographs).filter(p =>
    p.view === view && (archive ? p.hz === item.hz : p.clock === item.clock && p.reference === item.reference));
  const steps = samples.map((p, i) => {
    const b = document.createElement('button');
    b.textContent = p.step;
    b.dataset.step = p.step;
    b.setAttribute('aria-label', 'Քայլ ' + p.step);
    b.onclick = () => draw(i);
    return b;
  });
  byId('steps').replaceChildren(...steps);
  draw(at);
}

function selectPlace(place) {
  pressed('place', place);
  const archive = place === 'salt';
  write('state', archive ? 'Երկու փորձնական երթուղի · միայն ստուգման համար' : 'Տեղական թողարկում · Spindle Quay');
  write('title', archive ? 'A1-ը 19-րդ դարակի մոտ' : 'C5-ի շրջադարձը բազրիքի մոտ');
  write('left', archive ? 'Առանց դանդաղեցման' : 'Մինչև · Glasswing');
  write('right', archive ? 'Կանխատեսմամբ' : 'Հետո · Undertow');
  write('heading', archive ? 'Ինչու է պետք կանխատեսումը' : 'Ինչ փոխվեց');
  write('note', archive
    ? 'Բոտը ստուգում է՝ 100 մվ անց իր շարժման ուղղությամբ դեռ հնարավո՞ր է անցնել։ Փորձում փոխված է նաև հետադարձ ճանապարհի առաջին կետը։ Խաղում այս փոփոխությունները չկան։'
    : 'Ձախ ու աջ կադրերն արված են նույն պահին, նույն դիտակետից։ C5-ը դանդաղ ընթացքով շարունակում է շրջադարձը միայն վերջին 375 մմ-ի սահմաններում։ Նախկին 124 ուշացումներից 52-ը վերացել են։');
  byId('evidence').href = archive ? 'routes/README.md' : 'quay/README.md';
  const list = archive ? salt : clocks;
  const box = byId('trial');
  box.replaceChildren(...list.map((r,i) => new Option(archive ? r.hz + ' Հց' :
    r.clock + ' մվ · քայլ ' + r.reference + ' → ' + r.replacement + ' մվ', i)));
  box.onchange = () => selectTrial(list[box.selectedIndex]);
  selectTrial(list[0]);
}

for (const button of document.querySelectorAll('[data-place]')) {
  button.onclick = () => selectPlace(button.dataset.place);
}
for (const button of document.querySelectorAll('[data-view]')) {
  button.onclick = () => {
    view = button.dataset.view;
    pressed('view', view);
    selectTrial(trial, index);
  };
}
byId('back').onclick = () => draw(index - 1);
byId('next').onclick = () => draw(index + 1);
document.addEventListener('keydown', e => {
  if (e.altKey || e.ctrlKey || e.metaKey || e.target.tagName === 'SELECT') return;
  if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
    e.preventDefault();
    draw(index + (e.key === 'ArrowLeft' ? -1 : 1));
  }
});
selectPlace('loft');
