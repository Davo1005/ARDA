import { deviceFamily, deviceSkin } from '../../../device-ui.js';
import { deviceIcon, deviceTiles, finishNameForTile } from './device-tiles.js';

// Pass the same per-slot skin IDs used by the HUD when a profile is available.
export function renderLobbyWeaponIcons(container, skinIdsBySlot = {}) {
  const weapons = deviceTiles.filter(tile => deviceFamily(tile.slot) === 'Weapons');
  const list = document.createElement('ul');
  list.className = 'lobby-weapon-icons';
  list.setAttribute('aria-label', 'Weapons');
  for (const tile of weapons) {
    const skin = deviceSkin(tile.slot, skinIdsBySlot?.[tile.slot]);
    const row = document.createElement('li');
    const img = document.createElement('img');
    img.src = deviceIcon(tile, skin);
    img.alt = skin ? finishNameForTile(tile, skin) + ' finish' : 'Base finish';
    img.width = 144;
    img.height = 81;
    const label = document.createElement('span');
    label.textContent = tile.name;
    row.dataset.slot = String(tile.slot);
    row.dataset.device = tile.key;
    row.dataset.skin = skin || tile.key + '-base';
    row.append(img, label);
    list.append(row);
  }
  container.replaceChildren(list);
}
