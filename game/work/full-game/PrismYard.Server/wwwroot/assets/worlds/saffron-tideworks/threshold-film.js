// WORLD-TIDE · UX/UI 02. Optional south-sill study, separate from the pinned world.
// Coordinates in metres. The physical door supplies the opening used for the reflection.
const filmY = 0.026;
const colours = {
  dry: "#89938a", margin: "#818f87", damp: "#718780", wet: "#627e79"
};
const clamp = (number, low, high) => Math.max(low, Math.min(high, number));

function stripEdge(t) {
  const scallop = Math.pow(Math.sin(Math.PI * t), 0.58);
  const rough = 0.06 * Math.sin(22 * t) + 0.026 * Math.sin(59 * t);
  return (0.36 + rough) * scallop;
}

function section(door, t, cross) {
  const x = door.x + (t - 0.5) * (door.width - 0.58);
  const mid = door.z + 1.72 + 0.09 * Math.sin(t * 8 + 0.55);
  return [x, filmY, mid + stripEdge(t) * cross];
}

function appendQuad(mesh, material, points) {
  const first = mesh.vertices.length;
  mesh.vertices.push(...points);
  mesh.faces.push({material, indices:[first, first + 1, first + 2, first + 3]});
}

// Clip a water polygon in the ground plane against one projected side of the aperture.
function clipEdge(input, a, b) {
  if (!input.length) return input;
  const signed = p => (b[0] - a[0]) * (p[2] - a[2]) - (b[2] - a[2]) * (p[0] - a[0]);
  const output = [];
  let p = input.at(-1), dp = signed(p);
  for (const next of input) {
    const dn = signed(next);
    if ((dn >= 0) !== (dp >= 0)) {
      const t = dp / (dp - dn);
      output.push([p[0] + t * (next[0] - p[0]), p[1], p[2] + t * (next[2] - p[2])]);
    }
    if (dn >= 0) output.push(next);
    p = next;
    dp = dn;
  }
  return output;
}

function mirrorBand(door, camera, eye, bottom, top, inset) {
  const project = (side, y) => {
    const t = (eye - filmY) / (eye + y - 2 * filmY);
    return [camera.x + (door.x + side * (door.width / 2 - inset) - camera.x) * t,
      filmY + 0.002, camera.z + (door.z - camera.z) * t];
  };
  return [project(-1, bottom), project(1, bottom), project(1, top), project(-1, top)];
}

export function createThresholdFilm(scene, door) {
  const mesh = {id:"saffron-south-sill-film-study", vertices:[], faces:[]};
  const materials = {...scene.materials};
  for (const [name, roughness, specular] of [
    ["dry",0.86,0.075], ["margin",0.64,0.14], ["damp",0.43,0.25], ["wet",0.28,0.36]
  ]) {
    materials["threshold-"+name] = {color:colours[name],
      surface:{kind:"wet-tile",cell:3,metres:3.4,strength:0.62,roughness,specular}};
  }
  // Identical stone and world UVs continue under the film and onto adjacent dry tiles.
  const width = door.width - 0.16;
  for (let column = 0; column < 5; column++) {
    const x = door.x - width / 2 + column * width / 5;
    for (let row = 0; row < 2; row++) {
      const z = door.z + 1.10 + row * 0.88;
      appendQuad(mesh,"threshold-dry",[[x,.018,z],[x,.018,z+.86],
        [x+width/5-.02,.018,z+.86],[x+width/5-.02,.018,z]]);
    }
  }
  const surfaceQuads = [];
  for (let i = 0; i < 32; i++) {
    const a = i / 32, b = (i + 1) / 32;
    for (const [low, high, finish] of [[-1,-.91,"margin"],[-.91,-.76,"damp"],
      [-.76,.76,"wet"],[.76,.91,"damp"],[.91,1,"margin"]]) {
      const points = [section(door,a,low),section(door,a,high),section(door,b,high),section(door,b,low)];
      appendQuad(mesh,"threshold-"+finish,points);
      if (finish === "wet") surfaceQuads.push(points.map(([x,y,z]) => [x,y+.002,z]));
    }
  }
  const extendedScene = {...scene, materials, meshes:[...scene.meshes,mesh],
    instances:[...scene.instances,{mesh:mesh.id,position:[0,0,0],rotationY:0,scale:[1,1,1]}]};

  function reflectionFaces(camera, eye) {
    if (eye <= filmY || camera.z <= door.z + 1.1) return [];
    const faces = [];
    // Mirror the actual aperture in the water plane. The aperture and its warm sill
    // move in the film with the viewer. The feathered bands approximate rough-water blur.
    const bands = [
      [.08,door.height, -.07,[182,190,171],.17],
      [.14,door.height-.10, .04,[205,207,180],.15],
      [.29,door.height-.20, .13,[204,216,199],.18],
      [.40,door.height-.30, .20,[207,220,208],.13],
      [.10,.24, .08,[204,186,144],.12]
    ];
    for (const [low,high,inset,color,strength] of bands) {
      const edges = mirrorBand(door,camera,eye,low,high,inset);
      for (const quad of surfaceQuads) {
        let points = quad;
        for (let i = 0; i < 4 && points.length; i++) points = clipEdge(points,edges[i],edges[(i+1)%4]);
        if (points.length < 3) continue;
        const p = quad[0], dy = eye - filmY;
        const cosine = dy / Math.hypot(camera.x - p[0],dy,camera.z - p[2]);
        const fresnel = 0.02 + 0.98 * (1 - clamp(cosine,0,1)) ** 5;
        faces.push({points,color,opacity:strength*(0.45 + 1.95*fresnel)});
      }
    }
    return faces;
  }
  return {scene:extendedScene,reflectionFaces};
}
