import { paintFiveSeven } from "../five-seven/paint.js";

// These upright panels use a 32 × 80 drawing grid. The shared game painter
// clips to the actual flanks and leading face using a 100 × 30 UV field.
function toPaintField(marks) {
  return marks.map(({ink, points}) => ({
    ink, points: points.map(([x, y]) => [x * 100 / 32, y * 30 / 80])
  }));
}

export function createPortraitFinishes(base, designs) {
  const list = Object.freeze(designs.map(({id, name}) => Object.freeze({id, name})));
  const painted = new Map();
  function get(id) {
    const design = designs.find(entry => entry.id === id);
    if (!design) return base;
    if (!painted.has(id)) {
      painted.set(id, paintFiveSeven(base, {
        ...design, patches: toPaintField(design.patches), front: toPaintField(design.front)
      }));
    }
    return painted.get(id);
  }
  return {list, get};
}
