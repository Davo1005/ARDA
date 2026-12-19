import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const [publication, input, output] = process.argv.slice(2);
const data = JSON.parse(readFileSync(input, 'utf8'));
const clock = join(resolve(publication), 'wwwroot', 'rival-motion.js');
const { RivalMotion } = await import(pathToFileURL(clock));
const groups = Map.groupBy([...data.frames, ...data.controls], row => row.pose + '/' + row.side);
for (const sequence of groups.values()) {
  const motions = new Map();
  for (const row of sequence) {
    row.actors = row.actors.map(a => ({
      ...a,
      walkAmount: Math.min(1, a.walkSpeedMps / 6),
      walkPhase: a.horizontalTravelM * 2 * Math.PI / 2.4 % (2 * Math.PI)
    }));
    row.renderActors = row.actors.map(actor => {
      if (!motions.has(actor.id)) motions.set(actor.id, new RivalMotion());
      const motion = motions.get(actor.id);
      if (row.tick % 3 === 0) motion.observe(actor, row.timeMs);
      return motion.sample(row.timeMs);
    });
    row.camera = row.actors.find(a => a.id === row.sh);
    assert.equal(row.camera.yaw, row.shots.occupied.yaw);
  }
}
data.delivery = {
  time: '4500 ms plus native tick/60 s, before an independent shot',
  camera: 'Use authoritative camera; renderActors uses the publication’s RivalMotion at 20 Hz snapshots/60 Hz display. Exclude the shooter. For duel also remove all actors except aim; for omitA1 remove only A1. Native and interpolated stationary rivals have the same xyz/yaw/gait.',
  sourceSha256: createHash('sha256').update(readFileSync(clock)).digest('hex'),
  shots: 'shots gives Wayfinder outcomes, nativeByModel gives all three uniform model fixtures. Each roster starts full before omissions; original seat positions remain. Within-cylinder and first-solid distances use the release’s actual torso heights and finite target cylinder.'
};
writeFileSync(output, JSON.stringify(data) + '\n');
