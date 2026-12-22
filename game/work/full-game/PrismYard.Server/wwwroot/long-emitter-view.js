import { isFirearm } from "./assets/loadout/ui/device-tiles.js";

// Presentation only. Durations are milliseconds. The room owns cadence and ammo.
const rifle = {kick: .9, settle: 220, draw: 200, tilt: .19};
// Keep the sleeve below the frame when sprint and reload rotations overlap.
const sidearm = {kick: .73, settle: 175, draw: 145, tilt: .245};
const tec9 = {...sidearm, tilt: .29};
const heavy = {kick: .97, settle: 215, draw: 175, tilt: .24};
const compact = {kick: .62, settle: 160, draw: 160, tilt: .22};
const scatter = {kick: 1, settle: 235, draw: 225, tilt: .16};
const scoped = {kick: .84, settle: 240, draw: 240, tilt: .13};
const handling = new Map([
  [18,sidearm], [19,rifle], [20,heavy], [21,scatter], [22,{...rifle, tilt:.205}], [23,heavy],
  [24,compact], [25,tec9], [26,compact], [27,scoped], [28,compact], [29,{...rifle, tilt:.175}],
  [30,rifle], [31,sidearm], [32,compact], [33,rifle], [34,compact]
]);

// These curves affect the local canvas only. The world trace uses the accepted
// server endpoint even while the foreground artwork is settling.
export function longUseOffset(elapsedMs, slot) {
  const {kick = 1, settle = 240} = handling.get(slot) ?? {};
  if (elapsedMs < 0 || elapsedMs >= settle) return 0;
  if (elapsedMs < 40) return kick * (1 - .65 * (1 - elapsedMs / 40) ** 2);
  const remaining = 1 - (elapsedMs - 40) / (settle - 40);
  return kick * remaining ** 2 * (3 - 2 * remaining);
}

function ease(t) {
  return t <= 0 ? 0 : t >= 1 ? 1 : t*t*(3-2*t);
}

// Support palm travel to the well and the path of the detached magazine,
// in the same projected units as the held artwork.
const reloadPaths = new Map([
  [19,{gripX:.105, gripY:.215, travelX:-.18, travelY:.43}],
  [22,{gripX:.397, gripY:.318, travelX:-.155, travelY:.243, lift:.15}],
  [24,{gripX:.104, gripY:.183, travelX:-.161, travelY:.42}],
  [25,{gripX:-.058, gripY:-.043, travelX:-.178, travelY:.182, lift:.157}],
  [26,{gripX:.079, gripY:.146, travelX:-.132, travelY:.398}],
  [27,{gripX:.118, gripY:.169, travelX:-.15, travelY:.38}],
  [28,{gripX:.16, gripY:.326, travelX:-.236, travelY:.14, lift:.191}],
  [29,{gripX:.345, gripY:.307, travelX:-.176, travelY:.197, lift:.182}],
  [30,{gripX:.104, gripY:.165, travelX:-.154, travelY:.417}],
  [33,{gripX:.105, gripY:.172, travelX:-.18, travelY:.43}]
]);

// Every part of the pose follows the room clock, even on a late snapshot.
// Interrupting the reload discards the pose without a queued animation.
export function firearmHandPose(slot, ammo, sinceSnapshot, sinceDraw, sinceEmpty) {
  const {draw, tilt} = handling.get(slot) ?? rifle;
  if (!ammo?.reloading && sinceDraw >= draw && sinceEmpty >= 120) return null;
  const dry = 1 - ease(sinceEmpty / 120);
  if (ammo?.reloading && ammo.reloadDurationMs > 0 && Number.isFinite(ammo.reloadRemainingMs)) {
    const progress = 1 - (ammo.reloadRemainingMs - sinceSnapshot) / ammo.reloadDurationMs;
    const turn = ease(progress/.23) - ease((progress-.73)/.27);
    const seat = ease((progress-.55)/.07) - ease((progress-.62)/.1);
    const path=reloadPaths.get(slot);
    if (path) {
      const reach=ease((progress-.03)/.19)-ease((progress-.68)/.23);
      const drop=ease((progress-.22)/.21)-ease((progress-.44)/.18);
      const lift=path.lift ?? (handling.get(slot)===compact ? .095 : .057);
      return {x:.035*turn, y:-lift*turn-.027*seat+.013*dry, angle:-tilt*turn+.048*seat,
        reach,drop,path};
    }
    return {x: -.046*turn, y: .078*turn - .027*seat + .013*dry, angle: -tilt*turn + .048*seat};
  }
  const lower = 1 - ease(sinceDraw / draw);
  return {x: .038*lower, y: .135*lower + .013*dry, angle: -.12*lower + .026*dry};
}

export function acceptedLongUse(player, previous) {
  const use = player.lastLongUse;
  if (!previous || previous.id !== player.id || previous.spawnSequence !== player.spawnSequence) return null;
  if (!isFirearm(player.activeSlot) || use?.sourceId !== player.id || use.slot !== player.activeSlot || use.pulseSequence !== player.pulseSequence ||
      !(player.pulseSequence > previous.pulseSequence)) return null;
  return use.outcome === 'hit' || use.outcome === 'miss' ? use : null;
}

// Draw in the artwork's own 960×640 coordinate system. Walking and kick move
// the cell and both contacts together, and the count is always the last snapshot's.
export function drawLongCell(ctx, ammo, sinceSnapshot, sinceEmpty, reducedMotion) {
  if (!ammo || !(ammo.capacity > 0)) return;
  const duration = Math.max(1, ammo.reloadDurationMs);
  const progress = ammo.reloading ? Math.min(1, Math.max(0,
    1 - (ammo.reloadRemainingMs - sinceSnapshot) / duration)) : 1;
  const emptyFlash = Math.max(0, 1 - sinceEmpty / 190);
  ctx.save();
  ctx.rotate(.437);
  ctx.fillStyle = '#222c32';
  ctx.beginPath();
  ctx.roundRect(0, 0, 157, 24, 9);
  ctx.fill();
  ctx.strokeStyle = emptyFlash > 0 ? '#ffc57d' : '#8d958c';
  ctx.lineWidth = 2;
  ctx.stroke();

  // A translucent energy cell approaches its socket and is seated for the
  // final part of the reload. Reduced motion keeps it seated throughout.
  const travel = ammo.reloading && !reducedMotion ? Math.max(0, 1 - progress / .86) ** 2 : 0;
  ctx.translate(-23 * travel, 49 * travel);
  ctx.fillStyle = '#253e42';
  ctx.beginPath();
  ctx.roundRect(4, 3, 149, 18, 6);
  ctx.fill();
  const pitch = 138 / ammo.capacity;
  for (let i = 0; i < ammo.capacity; i++) {
    const x = 10 + i * pitch;
    ctx.fillStyle = '#12252a';
    ctx.fillRect(x, 6, pitch - 4, 12);
    if (i < ammo.loaded) {
      ctx.fillStyle = '#67d4c7';
      ctx.fillRect(x, 6, pitch - 4, 12);
      ctx.fillStyle = '#d5fff1';
      ctx.fillRect(x, 6, pitch - 4, 2);
    }
    if (emptyFlash > 0) {
      ctx.fillStyle = 'rgba(255,168,83,' + emptyFlash + ')';
      ctx.fillRect(x, 6, pitch - 4, 12);
    }
  }
  if (ammo.reloading) {
    ctx.fillStyle = '#a6f7ff';
    ctx.fillRect(10, 15, 136 * progress, 3);
  }
  ctx.restore();
}

// Keep the aiming dot and the scope axes clear. The four notches stay fixed
// through recoil, including when the player requests reduced motion.
export function drawLongHit(ctx, elapsedMs) {
  if (elapsedMs < 0 || elapsedMs >= 175) return;
  ctx.save();
  ctx.translate(ctx.canvas.width / 2, ctx.canvas.height / 2);
  ctx.globalAlpha *= Math.min(1, (175 - elapsedMs) / 60);
  ctx.lineCap = 'round';
  ctx.beginPath();
  for (let i = 0; i < 4; i++) {
    ctx.moveTo(8, 8);
    ctx.lineTo(14, 14);
    ctx.rotate(Math.PI / 2);
  }
  ctx.lineWidth = 5;
  ctx.strokeStyle = '#181825';
  ctx.stroke();
  ctx.lineWidth = 2.5;
  ctx.strokeStyle = '#fff4b8';
  ctx.stroke();
  ctx.restore();
}
