import { createDeviceButtons, deviceIcon, playableTiles, quickSlots, weaponGroup, finishNameForTile } from './assets/loadout/ui/device-tiles.js';
import { deviceForSlot } from './device-ui.js';
import { skinForPlayerDevice } from './loadout-model.js';

function updateTileFinish(button, tile, player) {
  const known = player.activeSlot === tile.slot || player.equippedSkinIdsBySlot != null;
  const skin = skinForPlayerDevice(player, tile.slot);
  const key = known ? skin || tile.key + '-base' : '';
  if ((button.dataset.skin || '') === key) return;

  if (known) button.dataset.skin = key;
  else delete button.dataset.skin;
  const finish = finishNameForTile(tile, skin) || 'Base finish';
  const label = tile.label || tile.name;
  const name = known ? label + ', ' + finish : label;
  button.setAttribute('aria-label', 'Slot ' + tile.slot + ', ' + name);
  button.title = name + ' · ' + tile.effect;
  button.querySelector('img').src = deviceIcon(tile, skin);
}

function groupDeviceButtons(group, buttons) {
  const names = [...new Set(buttons.map(button => weaponGroup(Number(button.dataset.slot))))];
  const families = names.map(name => {
    const family = document.createElement('div');
    family.className = 'device-family';
    family.setAttribute('role', 'group');
    family.setAttribute('aria-label', name);
    const heading = document.createElement('div');
    heading.className = 'device-family-name';
    heading.textContent = name;
    const slots = document.createElement('div');
    slots.className = 'device-family-slots';
    slots.append(...buttons.filter(button => weaponGroup(Number(button.dataset.slot)) === name));
    family.append(heading, slots);
    return family;
  });
  group.replaceChildren(...families);
}

function updatePracticeTarget(field, player, phase, players) {
  let bot;
  if (phase === 'playing' && player && !player.isBot) {
    const opponents = players.filter(other => other.team !== player.team);
    if (opponents.length && opponents.every(other => other.isBot)) {
      const lastTarget = player.lastLongUse?.targetId;
      bot = opponents.find(other => other.id === lastTarget) ||
        opponents.find(other => other.id === field.dataset.targetId) ||
        (opponents.length === 1 ? opponents[0] : undefined);
    }
  }
  if (!bot || !Number.isFinite(bot.hp) || !Number.isFinite(bot.armor)) {
    field.hidden = true;
    delete field.dataset.targetId;
    if (field.textContent) field.textContent = '';
    return;
  }
  field.dataset.targetId = bot.id;
  const text = 'Target bot · ' + (bot.name ? bot.name + ' · ' : '') +
    'HP ' + bot.hp + ' · Armor ' + bot.armor;
  field.hidden = false;
  if (field.textContent !== text) field.textContent = text;
}

export function connectLoadout(canvas, equip, resume, bindTouchAction) {
  const panel = document.getElementById('loadout');
  const group = panel.querySelector('.loadout-slots');
  const buttons = createDeviceButtons(group);
  groupDeviceButtons(group, buttons);
  const detail = document.createElement('div');
  detail.className = 'loadout-detail';
  detail.setAttribute('role', 'status');
  group.after(detail);
  group.id = 'loadout-options';
  const summary = document.createElement('div');
  summary.className = 'loadout-summary';
  const current = document.createElement('div');
  current.className = 'loadout-current';
  const icon = document.createElement('img');
  icon.alt = '';
  const name = document.createElement('span');
  current.append(icon, name);
  const toggle = document.createElement('button');
  toggle.id = 'loadout-toggle';
  toggle.className = 'loadout-toggle';
  toggle.type = 'button';
  toggle.setAttribute('aria-controls', group.id);
  summary.append(current, toggle);
  group.before(summary);
  const vitals = ['hp', 'armor', 'xp'].map(key => [key, document.getElementById('loadout-' + key)]);
  const target = document.createElement('div');
  target.id = 'practice-target-vitals';
  target.className = 'loadout-detail';
  target.setAttribute('role', 'status');
  target.setAttribute('aria-label', 'Practice target');
  target.setAttribute('aria-atomic', 'true');
  target.hidden = true;
  panel.append(target);
  let slot = 0;
  let playing = false;
  let fixedWeapon = false;
  let lastWheel = -Infinity;
  let expanded = false;
  let touchSelection = false;
  let lastPlayer;

  function showOptions(open, byTouch = false) {
    touchSelection = open && byTouch;
    expanded = open;
    panel.dataset.open = String(open);
    summary.hidden = !playing && !fixedWeapon;
    group.hidden = detail.hidden = !open;
    group.inert = !open;
    toggle.textContent = open ? 'Close loadout' : 'Open loadout';
    toggle.setAttribute('aria-expanded', String(open));
  }

  function closeAndResume() {
    showOptions(false);
    resume();
  }

  function closeToToggle() {
    toggle.focus({preventScroll: true});
    showOptions(false);
  }

  bindTouchAction(toggle, event => {
    if (expanded) return closeToToggle();
    showOptions(true, event.pointerType === 'touch' || event.sourceCapabilities?.firesTouchEvents);
    const selected = buttons.find(button => Number(button.dataset.slot) === slot);
    if (!selected) return;
    selected.focus({preventScroll: true});
    const item = selected.getBoundingClientRect();
    const list = group.getBoundingClientRect();
    if (item.top < list.top) group.scrollTop += item.top - list.top;
    else if (item.bottom > list.bottom) group.scrollTop += item.bottom - list.bottom;
  }, {tapFallback:true});
  panel.addEventListener('keydown', event => {
    if (playing && expanded && event.key === 'Escape') {
      event.preventDefault();
      event.stopPropagation();
      closeToToggle();
    }
  });
  canvas.addEventListener('focus', () => {
    if (playing && expanded) showOptions(false);
  });

  function select(next, returnToGame = panel.contains(document.activeElement)) {
    if (!playing || fixedWeapon || !equip({ type: 'equip', slot: next })) return false;
    // A shortcut or canvas wheel can select while a tile still has focus.
    // Return movement to the arena without taking focus from other controls.
    if (returnToGame) closeAndResume();
    return true;
  }
  for (const button of buttons) {
    // A touch activation may finish without ever focusing the button.
    bindTouchAction(button, () => select(Number(button.dataset.slot), true), {tapFallback:true});
  }
  function shortcut(event) {
    if (!playing || fixedWeapon || event.isComposing || event.altKey || event.ctrlKey || event.metaKey) return;
    if (!/^(Digit|Numpad)[1-9]$/.test(event.code)) return;
    const next = quickSlots[Number(event.code.slice(-1)) - 1];
    if (!deviceForSlot(next)) return;
    event.preventDefault();
    if (!event.repeat) select(next);
  }
  canvas.addEventListener('keydown', shortcut);
  group.addEventListener('keydown', shortcut);
  canvas.addEventListener('wheel', event => {
    if (!playing || fixedWeapon || event.ctrlKey || !event.deltaY) return;
    // Hovering the canvas while controls are released is still page scrolling.
    if (document.activeElement !== canvas && !panel.contains(document.activeElement)) return;
    event.preventDefault();
    const now = performance.now();
    if (now - lastWheel < 180) return;
    const index = playableTiles.indexOf(deviceForSlot(slot));
    const count = playableTiles.length;
    const next = playableTiles[(index + Math.sign(event.deltaY) + count) % count].slot;
    if (select(next)) lastWheel = now;
  }, { passive: false });

  return (player, phase, players = [], automaticProgression = false) => {
    const changedMode = fixedWeapon !== automaticProgression;
    fixedWeapon = automaticProgression;
    toggle.hidden = fixedWeapon;
    updatePracticeTarget(target, player, phase, players);
    const device = deviceForSlot(player?.activeSlot);
    panel.hidden = !device;
    const wasPlaying = playing;
    playing = Boolean(device) && phase === 'playing';
    if (changedMode || wasPlaying !== playing || !lastPlayer || lastPlayer.id !== player?.id ||
        lastPlayer.spawnSequence !== player?.spawnSequence) {
      showOptions(!playing && !fixedWeapon);
    } else if (playing && expanded && !touchSelection && !group.contains(document.activeElement)) {
      // The rack takes focus and releases movement before the player stops.
      // Keep the focused choices open through leftover sprint snapshots.
      // Returning focus to the canvas still closes the rack immediately.
      // Recoil can outlast the fire cooldown. Even the frame where
      // feedback reaches zero still includes the last bit of push.
      const recoil = player.feedback > 0 || lastPlayer.feedback > 0 ||
        player.pulseSequence !== lastPlayer.pulseSequence;
      if (!recoil && Math.hypot(player.x-lastPlayer.x, player.z-lastPlayer.z) > .001) closeAndResume();
    }
    lastPlayer = player;
    if (!device) {
      slot = 0;
      lastWheel = -Infinity;
      return;
    }
    slot = player.activeSlot;
    const skin = skinForPlayerDevice(player);
    const selectedName = device.label || device.name;
    if (name.textContent !== selectedName) name.textContent = selectedName;
    const image = deviceIcon(device, skin);
    if (icon.getAttribute('src') !== image) icon.src = image;
    const finish = finishNameForTile(device, skin) || 'Base finish';
    const description = selectedName + ' · ' + finish;
    if (detail.textContent !== description) {
      detail.textContent = description;
      detail.dataset.skin = skin || device.key + '-base';
      detail.dataset.device = device.key;
    }
    for (const button of buttons) {
      const buttonSlot = Number(button.dataset.slot);
      updateTileFinish(button, deviceForSlot(buttonSlot), player);
      const pressed = String(buttonSlot === slot);
      if (button.getAttribute('aria-pressed') !== pressed) button.setAttribute('aria-pressed', pressed);
      if (button.disabled !== (!playing || fixedWeapon)) button.disabled = !playing || fixedWeapon;
    }
    for (const [key, field] of vitals) {
      const text = String(player[key]);
      if (field.textContent !== text) field.textContent = text;
    }
  };
}
