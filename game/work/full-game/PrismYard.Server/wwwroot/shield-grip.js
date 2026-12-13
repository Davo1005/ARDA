// The weave is authored in [x, up, forward]. Its short handle slants
// forward by 0.22 m per metre of height between its two ends.
const handleSlope = .22;
const tilt = .55;
const cosTilt = Math.cos(tilt);
const sinTilt = Math.sin(tilt);

function wristPoint([x, y, z]) {
  return [.014 + x, -.061 + cosTilt * y - sinTilt * z, .075 + sinTilt * y + cosTilt * z];
}

// Sweep an oval cross section around the front and sides of the handle.
// The two ends taper into the palm and fingertip, respectively.
function addFinger(hand, material, path, halfHeight) {
  const first = hand.vertices.length;
  const sides = 8;
  path.forEach(([x, y, z, radius], i) => {
    const prev = path[Math.max(0, i - 1)];
    const next = path[Math.min(path.length - 1, i + 1)];
    const dx = next[0] - prev[0], dz = next[2] - prev[2];
    const length = Math.hypot(dx, dz);
    for (let side = 0; side < sides; side++) {
      const angle = side * 2 * Math.PI / sides;
      const radial = radius * Math.cos(angle) / length;
      hand.vertices.push(wristPoint([x + dz * radial, y + halfHeight * Math.sin(angle), z - dx * radial]));
    }
  });
  const ring = (station, side) => first + station * sides + side % sides;
  hand.faces.push({material, indices: Array.from({length: sides}, (_, s) => ring(0, sides - 1 - s))});
  for (let i = 1; i < path.length; i++) {
    for (let s = 0; s < sides; s++) {
      hand.faces.push({material, indices: [ring(i-1, s), ring(i-1, s+1), ring(i, s+1), ring(i, s)]});
    }
  }
  hand.faces.push({material, indices: Array.from({length: sides}, (_, s) => ring(path.length - 1, s))});
}

export function shieldGrip(handMesh, prop) {
  // Retain the outfit's wrist and glove. Fold its relaxed lower mitten back
  // into a palm; only the Shield Weave version of this hand gets curled digits.
  const hand = {...handMesh, faces: [...handMesh.faces], vertices: handMesh.vertices.map(([x,y,z]) => {
    const curl = Math.max(0, Math.min(1, -y / .09));
    return [x, y * (1 - .24 * curl), z + .022 * curl];
  })};
  const material = handMesh.faces[0].material;
  for (const y of [.034, .011, -.012, -.034]) {
    const z = -.005 + handleSlope * y;
    addFinger(hand, material, [
      [.007,y,-.063+z,.013], [.032,y,-.035+z,.014], [.040,y,-.008+z,.014],
      [.037,y,.018+z,.013], [.023,y,.031+z,.013], [-.011,y,.031+z,.011],
      [-.022,y,.027+z,.007]
    ], y < -.02 ? .009 : .010);
  }
  addFinger(hand, material, [
    [-.012,.038,-.061,.017], [-.034,.039,-.036,.017], [-.042,.028,-.010,.016],
    [-.038,.014,.014,.015], [-.025,.005,.028,.010]
  ], .014);
  return {hand, points: prop.mesh.vertices.map(wristPoint)};
}
