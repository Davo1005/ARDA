import { drawSkinPreview } from '../assets/economy/skins.js';
import { deviceForSlot } from '../device-ui.js';
import { finishNameForTile } from '../assets/loadout/ui/device-tiles.js';

const finishes = new Map([
  ['ember', 'Copper finish with broad diagonal stripes'],
  ['tide', 'Cool blue finish with a grid pattern'],
  ['aurora', 'Violet finish with a mint-accented grid'],
  ['five-seven-pomegranate', 'Deep red pomegranate, pale seeds and green leaves']
]);

export function createSkinPreview(skin, slot = 1) {
  const device = deviceForSlot(slot);
  const name = finishNameForTile(device, skin?.id);
  if (!name || (skin.equipSlot != null && skin.equipSlot !== slot)) {
    const message = document.createElement('span');
    message.textContent = skin?.name ? 'Preview unavailable for ' + skin.name + '.' : 'Select a skin to preview.';
    return message;
  }

  const canvas = document.createElement('canvas');
  canvas.width = 460;
  canvas.height = 210;
  canvas.style.maxWidth = '100%';
  canvas.style.height = 'auto';
  const description = finishes.get(skin.id);
  const label = name + ' on the ' + device.name + '.' + (description ? ' ' + description + '.' : '');
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', label);
  canvas.dataset.device = device.key;
  canvas.dataset.skin = skin.id;
  canvas.textContent = label;
  drawSkinPreview(canvas, skin.id, slot);
  return canvas;
}
