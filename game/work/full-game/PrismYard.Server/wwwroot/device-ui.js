import { catalogBases } from "./assets/arda/devices/catalog.js";
import { deviceTiles, finishNameForTile } from './assets/loadout/ui/device-tiles.js';

const weaponSlots = new Set([1, 2, 9, 10, 11, 12, 13, 14, 18, 19, ...catalogBases.map(entry => entry.slot)]);

export function deviceForSlot(slot) {
  return Number.isInteger(slot) ? deviceTiles[slot - 1] : undefined;
}

export function deviceFamily(slot) {
  if (slot >= 15 && slot <= 17) return 'Free gear';
  return weaponSlots.has(slot) ? 'Weapons' : 'Utilities';
}

// The shop offers legacy finishes only on their original devices.
export const weaponDevices = deviceTiles.filter(tile => deviceFamily(tile.slot) === 'Weapons' && tile.supportsLegacyFinishes);

export function deviceSkin(slot, equippedSkinId) {
  return finishNameForTile(deviceForSlot(slot), equippedSkinId) ? equippedSkinId : null;
}
