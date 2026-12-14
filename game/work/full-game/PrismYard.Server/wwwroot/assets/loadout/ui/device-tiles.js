import { catalogBases } from "../../arda/devices/catalog.js";
import { getEconomyProp } from "../../economy/skins.js";
import { finishFamily } from "../../arda/devices/finishes/registry.js";
import { devicePortrait } from "./device-portrait.js";

// The slot order and gameplay effects follow the server's DeviceCatalog and Loadout.
const rows = [
  ["long-emitter", "Long emitter", "25-point pulse", "#64E8FF"],
  ["compact-emitter", "Compact emitter", "50-point pulse", "#C59AFF"],
  ["shield-weave", "Shield weave", "Restore 25 armor to an ally or yourself", "#62E5B2"],
  ["bloom-lens", "Bloom lens", "Restore 30 HP to an ally or yourself", "#FF93CA"],
  ["glide-ribbon", "Glide ribbon", "Move forward up to 1.5 units", "#FFE267"],
  ["orbit-fan", "Orbit fan", "Push an opponent back up to 1.25 units", "#FF965E"],
  ["tempo-dial", "Tempo dial", "Move at 1.5× speed for 2 seconds", "#94F26D"],
  ["stasis-bell", "Stasis bell", "Slow an opponent to 0.5× speed for 2 seconds", "#88A8FF"],
  ["echo-prism", "Echo Prism", "Mark a rival for 2 seconds. Hit them again for a 20-point pulse.", "#CDEC99"],
  ["chime-loom", "Chime Loom", "Cycle through 10, 10 and 20 points on successive pulses.", "#E7BE8E"],
  ["mosaic-halo", "Mosaic Halo", "Mark a tile for 1 second. A rival still on it takes 15 points.", "#FFAD72"],
  ["lunar-shuttle", "Lunar Shuttle", "Pulse for 8 points, then 8 more after 0.5 seconds.", "#A9CEFF"],
  ["chorus-knot", "Chorus Knot", "Pulse for 12 points. The nearest other rival within 2 units takes 8.", "#E3A1DE"],
  ["lantern-fold", "Lantern Fold", "Pulse for 10 points on a moving rival or 18 on a stationary rival.", "#FFE689"],
  ["gleam-knife", "Gleam Knife", "Mark a nearby rival with light for 2 seconds.", "#E6FAFF", "K"],
  ["tint-orb", "Tint Orb", "Throw to color the floor for 4 seconds. Ready again after 6 seconds.", "#F08EC3", "G", "throwable game grenade"],
  ["aegis-orb", "Aegis Orb", "Throw to shield one nearby teammate for up to 15 points for 5 seconds. Ready again after 6 seconds.", "#81E4D1", "H", "throwable game grenade"],
  ["five-seven", "Five-SeveN", "Unpainted metal and dark rubber grip.", "#AAB6B0"],
  ["m4a4", "M4A4", "Unpainted base model.", "#9CA7AA"],
  ...catalogBases.map(({ name, prop }) => [prop.mesh.id, name, "Unpainted base model.", "#9CA7AA"])
];

export const deviceTiles = Object.freeze(rows.map(([key, name, effect, color, gearKey, kind], index) =>
  Object.freeze({ slot: index + 1, key, name, label: kind ? name + " · " + kind : name,
    effect, color, gearKey, supportsLegacyFinishes: index < 14,
    icon: new URL("./" + key + ".png", import.meta.url).href })));

// Storage and old transaction receipts keep the original slot IDs.
export const playableTiles = Object.freeze(deviceTiles.slice(17));
export const defaultWeaponSlot = 19;
export const knifeSlot = 35;
export const scopeSlot = 27;
export const quickSlots = Object.freeze([defaultWeaponSlot,18,20,21,22,23,24,25,26]);
export const isFirearm = slot => Number.isInteger(slot) && slot >= 18 && slot < knifeSlot;
export const weaponGroup = slot => isFirearm(slot) ? 'Firearms' : 'Knives';

const finishNames = Object.freeze({ ember: "Ember", tide: "Tide", aurora: "Aurora" });
const finishedIcons = new Map();

export function finishNameForTile(tile, skinId) {
  const family = finishFamily(tile?.key);
  if (family) return family.finishes.find(finish => finish.id === skinId)?.name ?? null;
  return tile?.supportsLegacyFinishes && Object.hasOwn(finishNames, skinId) ? finishNames[skinId] : null;
}

export function deviceIcon(tile, skinId) {
  if (!finishNameForTile(tile, skinId)) return tile.icon;
  const key = tile.key + "/" + skinId;
  if (!finishedIcons.has(key)) {
    const { width, height, pixels } = devicePortrait(getEconomyProp(tile.slot, skinId));
    const canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    canvas.getContext("2d").putImageData(new ImageData(pixels, width, height), 0, 0);
    finishedIcons.set(key, canvas.toDataURL());
  }
  return finishedIcons.get(key);
}

export function applyDeviceFinish(group, skinId) {
  const finish = skinId || "";
  if (group.dataset.finish === finish) return;
  for (const button of group.querySelectorAll("[data-slot]")) {
    const tile = deviceTiles[Number(button.dataset.slot) - 1];
    const finishName = finishNameForTile(tile, finish);
    const tileFinish = finishName ? finish : "";
    const name = finishName || "Base finish";
    button.querySelector("img").src = deviceIcon(tile, tileFinish);
    button.dataset.skin = tileFinish || tile.key + "-base";
    button.setAttribute("aria-label", "Slot " + tile.slot + ", " + tile.label + (tile.gearKey ? "" : ", " + name));
    button.title = tile.label + (tile.gearKey ? "" : " · " + name) + " · " + tile.effect;
  }
  group.dataset.finish = finish;
}

export function createDeviceButtons(group) {
  const buttons = playableTiles.map(({ slot, key, label, effect, color, icon }) => {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.slot = String(slot);
    button.dataset.device = key;
    button.style.setProperty("--device-color", color);
    button.setAttribute("aria-label", "Slot " + slot + ", " + label);
    button.setAttribute("aria-description", effect);
    const shortcut = slot === knifeSlot ? "K" : quickSlots.includes(slot) ? String(quickSlots.indexOf(slot) + 1) : "";
    if (shortcut) button.setAttribute("aria-keyshortcuts", shortcut);
    button.setAttribute("aria-pressed", "false");
    button.title = label + " · " + effect;
    const number = document.createElement(shortcut ? "kbd" : "b");
    number.className = "slot-number";
    number.setAttribute("aria-hidden", "true");
    number.textContent = shortcut;
    const art = document.createElement("img");
    art.src = icon;
    art.alt = "";
    art.draggable = false;
    const caption = document.createElement("span");
    caption.textContent = label;
    button.append(number, art, caption);
    return button;
  });
  group.replaceChildren(...buttons);
  delete group.dataset.finish;
  applyDeviceFinish(group, null);
  return buttons;
}
