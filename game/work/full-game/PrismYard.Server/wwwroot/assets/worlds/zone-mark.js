// ZONE-ART-UX02 · Original ground marking by UX/UI 02 for Prism Yard, in metres.
// The server supplies the circle and its state. Both world renderers consume the same opaque faces.
const ink = [31, 42, 51];
const porcelain = [249, 242, 220];
const cyan = [102, 226, 228];
const amber = [255, 188, 90];
const segments = 40;

// Reuse the same silhouette on the pavement and on both faces of each folded edge marker.
function glyph(status, owner, polygon) {
  if (status === "controlled" && owner === "cyan") {
    polygon([[0,-1],[1,0],[0,1],[-1,0]]);
  } else if (status === "controlled" && owner === "amber") {
    polygon([[0,1],[-1,-.79],[1,-.79]]);
  } else if (status === "contested") {
    polygon([[-.91,-.61],[-.61,-.91],[.91,.61],[.61,.91]]);
    polygon([[-.91,.61],[.61,-.91],[.91,-.61],[-.61,.91]]);
  } else {
    const point = (i,r) => [r*Math.cos(i*Math.PI/4),r*Math.sin(i*Math.PI/4)];
    for (let i=0; i<8; i++) polygon([point(i,1),point(i+1,1),point(i+1,.56),point(i,.56)]);
  }
}

export function zoneMarkFaces(zone, floorY = 0) {
  if (!zone || ![zone.x, zone.z, zone.radius].every(Number.isFinite) || zone.radius <= 0) return [];
  const {x, z, radius, owner, status} = zone;
  if (status !== "empty" && status !== "contested" &&
      !(status === "controlled" && (owner === "cyan" || owner === "amber"))) return [];
  const surface = typeof floorY === "function" ? floorY(x,z) : floorY;
  // Both worlds have shallow paving joints. The outside ink edge sits 25 mm above the sampled floor.
  const base = surface + .025;
  const faces = [];
  const accent = status === "controlled" && owner === "cyan" ? cyan
    : status === "controlled" && owner === "amber" ? amber : porcelain;
  const corner = (angle, distance, height = 0) => [
    x + radius*distance*Math.cos(angle), base + height, z + radius*distance*Math.sin(angle)
  ];
  const add = (color, points) => faces.push({color, opacity:1, points});

  for (let i = 0; i < segments; i++) {
    const a = 2*Math.PI*i/segments, b = 2*Math.PI*(i+1)/segments;
    add(ink, [corner(a,1), corner(b,1), corner(b,.89), corner(a,.89)]);
    const stripe = (outer,inner,color) => add(color, [corner(a,outer,.004),corner(b,outer,.004),
      corner(b,inner,.004),corner(a,inner,.004)]);
    if (status === "controlled" && owner === "amber") {
      stripe(.982,.959,amber);
      stripe(.935,.912,amber);
    } else if (status === "contested") {
      stripe(.979,.924,Math.floor(i/5)%2 ? amber : cyan);
    } else if (status !== "empty" || i%5 !== 4) {
      stripe(.979,.936,accent);
    }
  }

  // Each enamel plate folds back onto the line. The silhouette stays visible through both
  // entrances at a shallow angle and from the middle of the zone, without filling the circle.
  for (let i = 0; i < 8; i++) {
    const a = Math.PI*i/4;
    const radial = [Math.cos(a), Math.sin(a)], tangent = [-radial[1],radial[0]];
    const plate = (u,v,side,lift=0) => {
      const distance = radius*(.923 + side*(1-v)*.051) + side*lift;
      return [x+radial[0]*distance+tangent[0]*u*radius*.145,
        base+.012+v*.56, z+radial[1]*distance+tangent[1]*u*radius*.145];
    };
    for (const side of [-1,1]) {
      add(ink, [plate(-1,0,side),plate(1,0,side),plate(.84,1,side),plate(-.84,1,side)]);
      glyph(status,owner,points => add(accent, points.map(([u,v]) => plate(u*.65,.52+v*.38,side,.004))));
    }
    for (const edge of [-1,1]) {
      add(ink, [plate(edge,0,-1),plate(edge,0,1),plate(edge*.84,1,1)]);
    }
  }

  // The horizontal medallion stays on the floor when the player walks through its centre.
  add(ink, Array.from({length:8}, (_,i) => corner((i+.5)*Math.PI/4,.315,.006)));
  glyph(status,owner,points => add(accent, points.map(([u,v]) =>
    [x+u*radius*.22,base+.014,z-v*radius*.22])));
  return faces;
}
