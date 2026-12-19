import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [publication, nativeFrames, output] = process.argv.slice(2);
const clientFile = join(resolve(publication), 'wwwroot', 'rival-motion.js');
const { RivalMotion } = await import(pathToFileURL(clientFile));
const data = JSON.parse(readFileSync(nativeFrames, 'utf8'));

function selectedTick(frame) {
  if (!frame.sc) return 9;
  return frame.side === 'left' ? 6 : 3;
}

function arrivalSource(variant, tick, selected) {
  if (variant !== 'ideal' && tick === selected) return null;
  if (variant === 'delayed' && tick === selected + 2) return selected;
  return tick % 3 === 0 ? tick : null;
}

for (const series of Map.groupBy(data.frames, frame => frame.side + '/' + frame.posture).values()) {
  assert.equal(series.length, 31);
  const affected = selectedTick(series[0]);
  const variants = ['ideal', 'delayed', 'omitted'];
  const motions = new Map(variants.map(name => [name, new RivalMotion()]));
  const last = new Map();
  for (const frame of series) {
    const index = frame.actors.findIndex(actor => actor.id === 'c1');
    frame.c1Schedule = { selectedSourceTick: affected };
    for (const variant of variants) {
      const motion = motions.get(variant);
      const sourceTick = arrivalSource(variant, frame.tick, affected);
      if (sourceTick !== null) {
        const snapshot = series[sourceTick].actors[index];
        assert.equal(snapshot.id, 'c1');
        // A late snapshot starts its interpolation on arrival using its original sampled position.
        motion.observe(snapshot, frame.timeMs);
        last.set(variant, { sourceTick, arrivalTick: frame.tick });
      }
      const displayed = motion.sample(frame.timeMs);
      const acquired = last.get(variant);
      frame.c1Schedule[variant] = {
        ...acquired,
        sourceAgeTicks: frame.tick - acquired.sourceTick,
        ticksSinceArrival: frame.tick - acquired.arrivalTick
      };
      if (variant === 'ideal') {
        assert.deepEqual(displayed, frame.renderActors[index]);
      } else {
        const name = variant === 'delayed' ? 'delayedActors' : 'omittedActors';
        frame[name] = frame.renderActors.map((actor, i) => i === index ? displayed : actor);
      }
    }
  }
}

data.c1Delivery = {
  moduleSha256: createHash('sha256').update(readFileSync(clientFile)).digest('hex'),
  frequencyHz: { native: 60, snapshots: 20, display: 60 },
  alterations: 'The snapshot sampled at the selected native tick is delivered two display ticks later, or independently omitted. Every other snapshot keeps its original arrival tick. Only remote C1 is disturbed. Omission retains the player object and lets its actual client interpolation run.',
  selectedSourceTicks: { standingC5: 9, crouchedC5Left: 6, crouchedC5Right: 3 },
  displayArrays: { ideal: 'renderActors', delayed: 'delayedActors', omitted: 'omittedActors' },
  age: 'sourceAgeTicks is measured from the native state captured. ticksSinceArrival is measured from the most recent real observe call. Render ticks last 1/60 s. Observe is called at arrival wall time using the original source pose. The next regularly scheduled C1 snapshot arrives one tick after the delayed snapshot.',
};
writeFileSync(output, JSON.stringify(data) + '\n');
