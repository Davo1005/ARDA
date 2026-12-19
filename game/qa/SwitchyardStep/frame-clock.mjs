import { readFileSync, writeFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';

const [publication, input, output] = process.argv.slice(2);
const clockFile = join(resolve(publication), 'wwwroot', 'rival-motion.js');
const { RivalMotion } = await import(pathToFileURL(clockFile));
const raw = JSON.parse(readFileSync(input, 'utf8'));
const walks = Map.groupBy(raw.frames, frame => [frame.sh, frame.posture, frame.offsetMm].join('/'));
for (const frames of walks.values()) {
  const motions = new Map();
  for (const frame of frames) {
    frame.actors = frame.actors.map(actor => ({
      ...actor,
      walkPhase: actor.horizontalTravelM * 2 * Math.PI / 2.4 % (2 * Math.PI),
      walkAmount: Math.min(1, actor.walkSpeedMps / 6)
    }));
    frame.renderActors = frame.actors.map(actor => {
      if (!motions.has(actor.id)) motions.set(actor.id, new RivalMotion());
      const motion = motions.get(actor.id);
      if (frame.tick % 3 === 0) motion.observe(actor, frame.timeMs);
      return motion.sample(frame.timeMs);
    });
    frame.camera = frame.actors.find(actor => actor.id === frame.sh);
  }
}
raw.clock = {
  rendererModuleSha256: createHash('sha256').update(readFileSync(clockFile)).digest('hex'),
  native: 'Use camera for the local shooter. Positions are actual 60 Hz server positions. walkSpeedMps is measured from the preceding tick. actors.walkPhase and walkAmount are direct displacement estimates.',
  remote: 'Use renderActors for remote players. Published RivalMotion observes one ideal snapshot every three native ticks and samples every frame. Actors share a 4500 ms clock at tick zero, with no hits or jitter in their presentation history.',
  controls: 'The compact controls array has separate west, centre, inner, return and post-preview east-continuation samples. These contain the authoritative shooter position and accepted shot, not full visual rosters.'
};
writeFileSync(output, JSON.stringify(raw) + '\n');
