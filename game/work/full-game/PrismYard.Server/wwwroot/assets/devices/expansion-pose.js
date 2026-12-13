const posedProps = new WeakMap();
const flightProps = new WeakMap();

// Phase 0 rests in the hand. Phases 1 and 2 form a short anticipation and
// follow-through. The caller feeds accepted actions and returns the pose to 0.
export function poseExpansionDevice(prop, phase = 0) {
  if (!prop.actionPose || (phase !== 1 && phase !== 2)) return prop;
  if (!posedProps.has(prop)) posedProps.set(prop, new Map());
  const poses = posedProps.get(prop);
  if (poses.has(phase)) return poses.get(phase);
  const {rise,pitch,roll} = prop.actionPose;
  const weight = phase === 1 ? -0.45 : 1;
  const cx = Math.cos(pitch*weight), sx = Math.sin(pitch*weight);
  const cz = Math.cos(roll*weight), sz = Math.sin(roll*weight);
  const vertices = prop.mesh.vertices.map(([x,y,z]) => {
    const raised = y*cx-z*sx;
    return [x*cz-raised*sz, x*sz+raised*cz+rise*weight, y*sx+z*cx];
  });
  const posed = { ...prop, mesh:{ ...prop.mesh, vertices } };
  poses.set(phase, posed);
  return posed;
}

// Both flight views reuse the held faces and materials. Center the vertices
// for the renderer to position the orb along its game-space visual path.
export function getAirborneOrb(prop) {
  if (!prop.flightOrigin) return null;
  if (!flightProps.has(prop)) {
    const vertices = prop.mesh.vertices.map(p => p.map((value,index) => value-prop.flightOrigin[index]));
    flightProps.set(prop, { mesh:{...prop.mesh, vertices}, materials:prop.materials });
  }
  return flightProps.get(prop);
}
