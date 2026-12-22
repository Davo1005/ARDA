import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [player, output, flag, ...more] = process.argv.slice(2);
assert(player && output && (!flag || flag === '--reference') && !more.length,
  'node game/qa/playagain_messages.mjs PLAYER OUTPUT.json [--reference]');
const reference = flag === '--reference';
const web = name => resolve(player, 'wwwroot', name);
const read = name => readFileSync(web(name), 'utf8');
const digest = name => createHash('sha256').update(readFileSync(web(name))).digest('hex');
const { initGameReconnect, isConfirmedBanClose } = await import(pathToFileURL(web('game-reconnect.js')));
const html = read('index.html'), client = read('client.js');
const play = html.match(/<button\b[^>]*id="join"[^>]*>\s*<span>([^<]+)<\/span>/)?.[1];
const retry = html.match(/<button\b[^>]*id="reconnect-game"[^>]*>([^<]+)<\/button>/)?.[1];
assert.equal(play, 'Play');
assert.equal(retry, 'Return to game');
const labels = client.match(/const label=banJoinCheck\?"([^"]+)":create\?"([^"]+)":"([^"]+)"/)?.slice(1);
assert.deepEqual(labels, ['Check access and join', 'Create room', play]);
const expected = reference ? 'Join room' : play;
const fallback = [
  client.match(/Room access could not be confirmed\. Select (.*?) to try again\./)?.[1],
  client.match(/Connection lost\. When the server is available, select (.*?) to (?:rejoin|request a seat in) /)?.[1]
];
assert.deepEqual(fallback, [expected, expected]);
assert(client.includes('Select Create room to start one.') && client.includes('Select Check access and join to check again.'));
if (!reference) {
  assert.doesNotMatch(client, /\b(?:select|use) Join room\b/i);
  assert(client.includes('select Play to request a seat in '));
}

const key = 'prism-yard.room-return.v1';
const saved = {room:'CHECK', name:'Runner', world:'yerevan', teamSize:5,
  team:'amber', modelId:'fitter', mode:'casual', resumeProof:'fixture'};
const welcome = {room:saved.room, team:saved.team, roomConfig:{world:saved.world,mode:saved.mode},
  returnProof:'replacement', returnWindowSeconds:30};
const ban = {code:1008, reason:'This profile is banned from game rooms.'};
const calls = [];
function tab(stored = saved, blocked = false) {
  let raw = JSON.stringify(stored);
  function access(k) {
    assert.equal(k,key);
    if (blocked) throw new Error('Storage unavailable');
  }
  const storage = {
    getItem(k) { access(k); return raw; },
    setItem(k,v) { access(k); raw=v; },
    removeItem(k) { access(k); raw=null; }
  };
  let click;
  const button = {addEventListener(type,handler) { assert.equal(type,'click'); click=handler; }};
  const status = {};
  const reconnect = initGameReconnect({button,status,storage,join(selection,signal) {
    const pending = Promise.withResolvers();
    calls.push({selection, signal, ...pending});
    return pending.promise;
  }});
  function state(visibility, match) {
    assert.equal(button.hidden,visibility==='hidden');
    assert.equal(button.disabled,visibility!=='ready');
    assert.equal(status.hidden,!match);
    if (match) assert.match(status.textContent,match);
    else assert.equal(status.textContent,'');
    assert.doesNotMatch(status.textContent,/fixture|replacement/);
  }
  function start() {
    const before=calls.length;
    const done=click({detail:1});
    assert.equal(calls.length,before+1);
    state('pending',/Returning to CHECK/);
    assert(!calls.at(-1).signal.aborted);
    return {...calls.at(-1),done};
  }
  return {reconnect, state, status, start, click:detail=>click({detail}), stored:()=>JSON.parse(raw)};
}

// Each failure is delivered both before the socket opens and through its
// disconnect callback after open. An open socket is not yet a welcome.
const cases = [
  ['expired',{status:410},/expired/,true],
  ['conflict',{statusCode:409},/unavailable/,true],
  ['proof',{kind:'invalidReturnProof'},/verify this return/,true],
  ['competing',{code:1008,reason:'This return is no longer available.'},/no longer available/,true],
  ['full',{status:409,message:'no open seat'},/previous team has no open seat/,false],
  ['verified',{status:409,kind:'verification_required'},/verified account/,false],
  ['occupied',{code:1008,reason:'This profile already has an active or reserved seat in this room.'},/already has a seat/,false],
  ['denied',{status:403},/denied/,false],
  ['identity',{status:401},/denied/,false],
  ['policy',{code:1008},/declined/,false],
  ['ban',ban,/banned/,false],
];
const rows = [];
for (const [name,failure,reason,offer] of cases) {
  const messages = [];
  for (const route of ['failed','opened']) {
    const t=tab();
    const a=t.start();
    if (route==='opened') {
      a.resolve();
      await a.done;
      t.state('pending',/Returning/);
      assert(t.reconnect.disconnected(failure));
    } else {
      a.reject(failure);
      await a.done;
    }
    assert(a.signal.aborted);
    t.state('hidden',reason);
    assert.equal(t.stored(),null);
    const text=t.status.textContent;
    assert(!text.includes(retry),'Refusal points at a hidden return button');
    assert.equal(text.includes(expected),offer,name);
    if (offer && !reference) assert.match(text,/\b[Ss]elect Play to (?:request|join|check)\b/);
    if (!reference) {
      assert.doesNotMatch(text,/Join room/i);
      if (name==='competing') assert.match(text,/already playing in another tab.*continue there.*otherwise.*select Play/i);
    }
    if (!offer) assert.doesNotMatch(text,/\b(?:Play|Join room|Create room)\b/);
    messages.push(text);
  }
  assert.equal(messages[0],messages[1]);
  rows.push({name,offer,text:messages[0]});
}

const controls = [];
{
  const t=tab({...saved,mode:'zone-control'});
  const count=calls.length;
  await t.click(2);
  assert.equal(calls.length,count);
  t.reconnect.rememberHand({slot:19,skin:'base',scale:512});
  assert.equal(t.reconnect.handHint.slot,19);
  const a=t.start();
  assert.equal(a.selection.resumeProof,saved.resumeProof);
  assert(!('hand' in a.selection));
  await t.click(1);
  assert.equal(calls.length,count+1);
  a.reject(new Error('Network unavailable'));
  await a.done;
  t.state('ready',/Return to game to try again.*Zone Control/);
  assert.equal(t.stored().resumeProof,saved.resumeProof);
  const b=t.start();
  assert(t.reconnect.cancelPending());
  assert(!t.reconnect.cancelPending());
  assert(b.signal.aborted);
  t.state('ready',/Return cancelled.*Return to game/);
  const c=t.start();
  b.reject({status:410});
  await b.done;
  t.state('pending',/Returning/);
  t.reconnect.joined(welcome,saved);
  c.reject({status:409});
  await c.done;
  t.state('hidden');
  assert.equal(t.stored().resumeProof,welcome.returnProof);
  assert(!t.reconnect.handHint);
  assert(t.reconnect.disconnected({code:1006}));
  t.state('ready',/Connection lost.*Return to game/);
  controls.push('single-flight','retry','cancel','late-failure','welcome','hand','network');
}
{
  const t=tab(null,true);
  t.state('hidden');
  t.reconnect.joined(welcome,saved);
  assert(t.reconnect.disconnected({status:410}));
  t.state('ready',/expired/);
  const a=t.start();
  assert.equal(a.selection.resumeProof,welcome.returnProof);
  t.reconnect.leave();
  assert(a.signal.aborted);
  a.reject({status:410});
  await a.done;
  assert(!t.reconnect.disconnected({status:409}));
  t.state('hidden');
  controls.push('storage-blocked','connected-denial','leave');
}
{
  const t=tab();
  const a=t.start();
  assert(isConfirmedBanClose(ban));
  assert(!isConfirmedBanClose({...ban,code:1006}));
  t.reconnect.confirmBan();
  assert(a.signal.aborted);
  assert(t.reconnect.disconnected({code:1006}));
  a.reject({status:410});
  await a.done;
  t.state('hidden',/banned/);
  assert.equal(t.stored(),null);
  t.reconnect.clearBan();
  t.state('hidden');
  controls.push('ban-priority');
}
{
  const t=tab({...saved,resumeProof:''});
  assert.equal(t.stored(),null);
  t.state('hidden');
  t.reconnect.joined(welcome,saved);
  t.reconnect.leave();
  assert.equal(t.stored(),null);
  assert(!t.reconnect.disconnected({status:410}));
  t.state('hidden');
  controls.push('invalid-storage','clear-on-leave');
}
{
  const t=tab();
  const a=t.start();
  assert(t.reconnect.disconnected({code:1006}));
  assert(a.signal.aborted);
  t.state('ready',/Could not reach your room.*Return to game/);
  const b=t.start();
  a.reject({status:410});
  await a.done;
  t.state('pending',/Returning/);
  t.reconnect.disconnected({reason:'This return is no longer available.',code:1008});
  assert(b.signal.aborted);
  b.reject({code:1006});
  await b.done;
  t.state('hidden',/no longer available/);
  assert.equal(t.stored(),null);
  assert(!t.reconnect.disconnected({code:1006}));
  t.state('hidden',/no longer available/);
  controls.push('disconnect-before-open','disconnect-before-rejection');
}
const report={reference,controller:digest('game-reconnect.js'),client:digest('client.js'),
  html:digest('index.html'),labels,retry,fallback,rows,controls};
writeFileSync(output,JSON.stringify(report)+'\n',{flag:'wx'});
console.log(rows.length*2,'refusal deliveries,',controls.length,'controls,',reference?'reference':'candidate');
