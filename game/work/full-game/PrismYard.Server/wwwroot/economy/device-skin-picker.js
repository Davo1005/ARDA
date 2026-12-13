import { deviceTiles } from '../assets/loadout/ui/device-tiles.js';
import { finishFamily } from '../assets/arda/devices/finishes/registry.js';
import { deviceFamily, deviceForSlot, weaponDevices } from '../device-ui.js';

// The shop handles ownership, submission and retry. This control selects the target device.
export function createDeviceSkinPicker(container, onChange) {
  const select = document.createElement('select');
  select.id = 'equip-slot';
  const label = document.createElement('label');
  label.htmlFor = select.id;
  label.textContent = 'Device to customize';

  const utilities = deviceTiles.filter(device => deviceFamily(device.slot) === 'Utilities');
  function setCatalog(skins) {
    const previous = select.value;
    const scoped = new Set(skins.map(skin => skin.equipSlot).filter(Number.isInteger));
    const weapons = deviceTiles.filter(device => deviceFamily(device.slot) === 'Weapons' &&
      (weaponDevices.includes(device) || scoped.has(device.slot) || finishFamily(device.key)));
    const groups = [['Weapons', weapons], ['Utilities', utilities]].map(([family, devices]) => {
      const group = document.createElement('optgroup');
      group.label = family;
      for (const device of devices) group.append(new Option(device.name, String(device.slot)));
      return group;
    });
    select.replaceChildren(...groups);
    if ([...select.options].some(option => option.value === previous)) {
      select.value = previous;
    }
  }
  setCatalog([]);
  select.addEventListener('change', () => onChange(Number(select.value)));
  container.replaceChildren(label, select);

  return {
    setCatalog,
    get slot() { return Number(select.value); },
    selectSlot(slot) {
      if (select.disabled || select.value === String(slot) ||
          ![...select.options].some(option => option.value === String(slot))) return;
      select.value = String(slot);
      select.dispatchEvent(new Event('change', { bubbles: true }));
    },
    render(equippedItemIdsBySlot, availableItems, itemLabel) {
      for (const option of select.options) {
        const device = deviceForSlot(Number(option.value));
        const itemId = equippedItemIdsBySlot?.[option.value];
        const item = availableItems.find(candidate => candidate.id === itemId);
        const text = device.name + ' · ' + (item ? itemLabel(item) : 'Base finish');
        if (option.textContent !== text) option.textContent = text;
      }
    }
  };
}
