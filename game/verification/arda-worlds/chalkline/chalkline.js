'use strict';
const el = id => document.getElementById(id);
const poses = {corner:'Անկյուն', street:'Փողոց', westbound:'Արևելքից', northbound:'Մուտքից',
  return:'Վերադարձ', wall:'Պատի մոտ', porters:'Ստորին օղակ', 'half-lit':'Առկայծում', signal:'Ազդանշան'};
const duels = {c6:'C6 → A1', a1:'A1 → C6', c7:'C7 → A2', a2:'A2 → C7'};
const pages = {
  street:['Cerulean Lift   /   01', 'Կավճի հետքը',
    'Բեռնակիրները կավճով նշել են բուժարանի լապտերի արևմտյան հենակներն ու երկու օղակները։ Արևելյան կողմում մնացել է ԱԲ-ի անցակետի նարնջագույնը։','checks/README.md'],
  cross:['Cerulean Lift   /   02', 'Հանդիպակաց հայացքներ',
    'Ընտրիր, թե ում աչքերով նայես։ Նեղ էկրանին 338-րդ քայլում մոտիկից լավ երևացող ներկը հեռվից գրեթե կորչում է։','lamp/README.md'],
  salt:['Salt Archive   /   03   ·   Միայն փորձ', 'Երբ ճանապարհները հատվում են',
    'Կողային քայլով A1-ը խուսափում է դարակին կրկին դիպչելուց, բայց շարունակում է շարժվել թիմակցի ճանապարհով։ Փորձի վերջում նա տեղ է հասնում 700 մվ ուշ։','salt/README.md']
};

function press(button, state) {
  button.setAttribute('aria-pressed', String(state));
}
function active(id) {
  return el(id).getAttribute('aria-pressed') === 'true';
}
function buttons(container, rows, select) {
  container.replaceChildren();
  for (const [value, text] of rows) {
    const button = document.createElement('button');
    button.textContent = text;
    button.value = value;
    button.onclick = () => select(value);
    container.append(button);
  }
}

let section, tick, row;
function choose(key) {
  section = key;
  const [eyebrow, title, intro, path] = pages[key];
  for (const button of document.querySelectorAll('[data-section]')) press(button, button.dataset.section === key);
  el('eyebrow').textContent = eyebrow;
  el('title').textContent = title;
  el('intro').textContent = intro;
  el('evidence').href = path;
  el('play').href = 'http://127.0.0.1:5081/?world=' + (key === 'salt' ? 'salt-archive' : 'lisbon');
  el('clinic').hidden = key === 'salt';
  el('traffic').hidden = key !== 'salt';
  if (key === 'salt') return drawRoutes();
  const cross = key === 'cross';
  el('pose').replaceChildren(...Object.entries(cross ? duels : poses).map(([id,label]) => new Option(label,id)));
  el('mode').options[1].disabled = !cross;
  el('mode').value = cross ? 'narrow' : 'webgl';
  el('split').value = cross ? 0 : 46;
  tick = 338;
  press(el('mark'), false);
  press(el('zoom'), false);
  loadPair();
}

function adjust() {
  const stage = el('stage'), split = Number(el('split').value);
  const zoom = active('zoom') ? 4 : 1;
  const centre = section === 'cross' ? (row.before.box[1]+row.before.box[3]/2)*100/row.height : ({porters:12, signal:90, 'half-lit':90, corner:42, street:42}[row.pose] || 54);
  stage.classList.toggle('magnified', zoom > 1);
  stage.style.setProperty('--factor', zoom);
  stage.style.setProperty('--cy', centre+'%');
  stage.style.setProperty('--split', split+'%');
  stage.style.setProperty('--clip', (50+(50-split)/zoom)+'%');
  el('split').setAttribute('aria-valuetext', 'Մինչև '+split+'%, հետո '+(100-split)+'%');
  el('bar').hidden = split === 0 || split === 100;
  el('left').hidden = split < 30;
  el('right').hidden = split > 70;
  el('marks').hidden = !active('mark');
  for (const button of document.querySelectorAll('[data-split]')) press(button, Number(button.dataset.split) === split);
}

function loadPair() {
  const mode = el('mode').value, pose = el('pose').value;
  const cross = section === 'cross';
  el('steps').hidden = !cross;
  if (cross) {
    const frames = window.chalklineLamp[mode].filter(f => f.observer === pose);
    row = frames.find(f => f.tick === tick) || frames[0];
    tick = row.tick;
    buttons(el('steps'), frames.map(f => [f.tick, f.tick]), value => {
      tick = value;
      loadPair();
      el('steps').querySelector('[aria-pressed=true]').focus({preventScroll:true});
    });
    for (const button of el('steps').children) press(button, Number(button.value) === tick);
  } else {
    row = records.street[mode].find(f => f.pose === pose);
  }
  el('before').src = row.before.path;
  el('after').src = row.after.path;
  el('stage').style.aspectRatio = row.width+' / '+row.height;
  const marks = el('marks');
  marks.width = row.width;
  marks.height = row.height;
  const ctx = marks.getContext('2d');
  ctx.fillStyle = 'rgba(0, 11, 19, .77)';
  ctx.fillRect(0, 0, row.width, row.height);
  ctx.fillStyle = '#fff08a';
  const spans = records.spans[row.after.path];
  for (let i=0; i<spans.length; i+=3) ctx.fillRect(spans[i], spans[i+1], 1, spans[i+2]);
  el('size').textContent = row.width+' × '+row.height+'   ·   Գունային տարբերություն';
  el('changes').textContent = row.strong.toLocaleString('hy')+' ընդգծված պիքսել';
  if (cross) {
    el('detail').textContent = 'Թիրախի ուրվագիծը   ·   '+row.target.toUpperCase();
    el('measure').textContent = row.before.body+' → '+row.after.body+' պիքսել';
    el('hint').textContent = 'Քայլ '+tick+'։ '+duels[pose]+'։ '+(row.after.body < 8 ?
      'Թիրախը շատ փոքր է։ Միացրու խոշորացումը։' : 'Ներկը պահպանել է թիրախի ուրվագիծը։');
  } else {
    el('detail').textContent = 'Լապտերի լույսը';
    el('measure').textContent = '11 անփոփոխ պահ';
    el('hint').textContent = ['signal','half-lit','porters'].includes(pose)
      ? 'Այս մոտիկ տեսարանը ստուգման տեսախցիկից է։'
      : 'Համեմատիր ձողերը կամ ընտրիր մեկ այլ դիտակետ։';
  }
  adjust();
}

function diagram(id, step) {
  const canvas = el(id), path = records.tracks[id], current = path[step];
  const ctx = canvas.getContext('2d');
  canvas.width = canvas.height = 768;
  ctx.scale(32,32);
  ctx.translate(-12,7);
  ctx.fillStyle = '#102730';
  ctx.fillRect(12,-7,24,24);
  ctx.fillStyle = '#41565b';
  for (const [x,z,w,d] of records.walls) ctx.fillRect(x-w/2,z-d/2,w,d);
  for (const actor of [0,2]) {
    const x = current[actor], z = current[actor+1];
    ctx.lineJoin = 'round';
    ctx.beginPath();
    for (let i=0; i<=step; i++) ctx.lineTo(path[i][actor],path[i][actor+1]);
    ctx.strokeStyle = ctx.fillStyle = actor ? '#ffbd71' : '#7eebd7';
    ctx.lineWidth = .12;
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(x,z,.45,0,2*Math.PI);
    ctx.fill();
    ctx.strokeStyle = '#102029';
    ctx.lineWidth = .055;
    ctx.stroke();
    ctx.font = 'bold .98px sans-serif';
    ctx.lineWidth = .19;
    const label = actor ? 'A6' : 'A1';
    const labelRight = current[4] < 3 ? x > current[2-actor] : actor === 2;
    const dx = labelRight ? .85 : -2.18;
    ctx.strokeText(label,x+dx,z+.33);
    ctx.fillText(label,x+dx,z+.33);
  }
  el(id+'Info').textContent = current[4].toFixed(3)+' մ հեռավորություն'+(current[5] ? '  ·  A1-ը հասավ' : '');
}

function drawRoutes() {
  const step = Number(el('time').value);
  el('step').value = step;
  el('time').setAttribute('aria-valuetext', step+' քայլ, '+Math.round(step*1000/60)+' մվ');
  diagram('original',step);
  diagram('side',step);
  for (const b of el('events').children) press(b, +b.value === step);
  el('note').textContent = Math.round(step*1000/60)+' մվ։ '+(
    step < 135 ? 'A1-ը շարժվում է դեպի դարակը։'
    : step < 169 ? 'A1-ը հետ է կանչվել։'
    : step < 230 ? 'Փորձնական անցման ժամանակ A1-ը մեկ քայլով փոխում է շարժման ուղղությունը։'
    : step < 404 ? 'Խաղում A1-ն արդեն այլ ճանապարհ է ընտրել։ Փորձում այն մնացել է նույնը։'
    : step < 546 ? 'Փորձում ամենամոտ անցման պահին խաղացողների կենտրոններն իրարից ընդամենը 40 սմ են հեռու։'
    : step < 588 ? 'Խաղում A1-ն արդեն տեղում է։ Փորձում դեռ ճանապարհին է։'
    : 'Երկու փորձերն էլ ավարտվեցին։ Խաղի երթուղին ավելի արագ էր։');
}

for (const b of document.querySelectorAll('[data-section]')) b.onclick = () => choose(b.dataset.section);
for (const b of document.querySelectorAll('[data-split]')) b.onclick = () => {el('split').value=b.dataset.split; adjust()};
for (const id of ['mark','zoom']) el(id).onclick = () => {press(el(id),!active(id)); adjust()};
el('split').oninput = adjust;
el('pose').onchange = el('mode').onchange = loadPair;
el('time').max = records.tracks.original.length-1;
el('time').oninput = drawRoutes;
buttons(el('events'), [[169,'Շեղում'],[230,'Նոր ուղի'],[404,'Հանդիպում'],[546,'9,1 վ'],[588,'9,8 վ']],
  value => {el('time').value=value; drawRoutes()});
choose('street');
