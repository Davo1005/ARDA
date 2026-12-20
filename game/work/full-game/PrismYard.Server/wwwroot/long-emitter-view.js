import { isFirearm } from "./assets/loadout/ui/device-tiles.js";
// These curves affect the local canvas only. The world trace uses the accepted
// server endpoint even while the foreground artwork is settling.
export function longUseOffset(elapsedMs) {
  if (elapsedMs < 0 || elapsedMs >= 240) return 0;
  if (elapsedMs < 40) return 1 - .65 * (1 - elapsedMs / 40) ** 2;
  const remaining = 1 - (elapsedMs - 40) / 200;
  return remaining ** 2 * (3 - 2 * remaining);
}

export function acceptedLongUse(player, previous) {
  const use = player.lastLongUse;
  if (!previous || previous.id !== player.id || previous.spawnSequence !== player.spawnSequence) return null;
  if (!isFirearm(player.activeSlot) || use?.sourceId !== player.id || use.pulseSequence !== player.pulseSequence ||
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
