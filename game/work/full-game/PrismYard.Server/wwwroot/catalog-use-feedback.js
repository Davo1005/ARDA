import {catalogBases} from './assets/arda/devices/catalog.js';

// Keys identify the accepted equipment independently of paint and inventory.
const slots = new Map([[18, 'five-seven'], [19, 'm4a4'], ...catalogBases.map(({slot,prop}) => [slot,prop.mesh.id])]);

const gleamKeys = new Set(['gleam-knife', ...Array.from(slots).filter(([slot]) => slot >= 35).map(([,key]) => key)]);

export function usesGleamFeedback(key) {
  return gleamKeys.has(key);
}

export function catalogUseFamily(player) {
  const key = slots.get(player.activeSlot);
  if (!key || key !== player.deviceKey) return null;
  return usesGleamFeedback(key) ? 'gleam' : 'direct';
}

// Direct hits use deviceImpacts. Gleam marks arrive through timed deviceEffects.
export const catalogImpactOutcomes = Array.from(slots.values())
  .filter(key => !usesGleamFeedback(key))
  .map(key => [key, ['hit']]);
