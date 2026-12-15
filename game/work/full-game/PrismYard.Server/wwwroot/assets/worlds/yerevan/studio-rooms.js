import {studioWestWallCorners} from "./potters-lane.js";
import geometry from "./studio-rooms.json" with {type:"json"};
import {instance} from "../../depot/geometry.js";

const palette = {
  rose:"#bc856f", buff:"#cda788", russet:"#9d6352", basalt:"#6f6862",
  lime:"#d9cbb3", walnut:"#805b3f", plank:"#9b7759", teal:"#426763",
  linen:"#c7b591", madder:"#944639", indigo:"#475a69", iron:"#41494a",
  terracotta:"#ae7152", glaze:"#507c78", shadow:"#473c32", paper:"#d3c7a3",
  bark:"#605241", leaf:"#506d41", sage:"#7d8c56", soil:"#554435", pavers:"#9e9183"
};

const grains = {
  rose:["rose",2.9], buff:["rose",3], russet:["rose",2.8], lime:["lime",1.6],
  walnut:["walnut",1.6], teal:["walnut",1.4], plank:["plank",2.4],
  linen:["linen",.55], madder:["linen",.55], indigo:["linen",.65]
};

// The south-facing window spreads light across the woven rug. Project the seat
// and stretcher footprints onto it, preserving the textile through the shade.
function diningShadows() {
  const shadows = [];
  const shadowColor = [37, 30, 33];
  function patch(points, opacity) {
    shadows.push({points:points.map(([x,z]) => [x,.038,z]), color:shadowColor, opacity});
  }
  function seatOrTable(x,z,width,depth,height,opacity) {
    const cx = x + height*.35, cz = z + height*.52;
    for (const [spread,alpha] of [[.038,opacity*.45],[0,opacity*.75]]) {
      const w = width/2 + spread, d = depth/2 + spread;
      patch([[cx-w,cz-d],[cx-w,cz+d],[cx+w,cz+d],[cx+w,cz-d]], alpha);
    }
  }
  function leg(x,z,height,radius) {
    const dx = height*.35, dz = height*.52;
    patch([[x-radius,z],[x-radius+dx,z+dz],[x+dx,z+dz+radius],
      [x+dx+radius,z+dz],[x+radius,z],[x,z-radius]],.36);
  }
  seatOrTable(-30.8,54,2.5,1.35,.78,.23);
  for (const dx of [-1.13,1.13]) for (const dz of [-.575,.575]) {
    leg(-30.8+dx,54+dz,.78,.047);
  }
  for (const x of [-31.44,-30.16]) for (const z of [52.94,55.06]) {
    seatOrTable(x,z,.5,.46,.47,.32);
    for (const dx of [-.19,.19]) for (const dz of [-.17,.17]) {
      leg(x+dx,z+dz,.45,.032);
    }
  }
  return shadows;
}

export const diningRoomShadows = diningShadows();

export function furnishStudioRooms(scene) {
  const materials = {...scene.materials};
  const rooms = {
    id:"yerevan-studio-house",
    vertices:geometry.points.map(point => point.map(cm => cm / 100)),
    faces:[]
  };
  const oldWestWall = studioWestWallCorners(geometry.points);
  for (const [name, indices] of Object.entries(geometry.indices)) {
    const material = "houseStudio-" + name;
    const finish = materials[material] = {color:palette[name]};
    if (!finish.color) throw new Error("Missing Yerevan house finish for " + name);
    if (grains[name]) {
      const [tile, metres] = grains[name];
      finish.surface = {kind:"limestone", tileUrl:new URL("./house-" + tile + ".jpg", import.meta.url).href,
        metres, strength:.88, roughness:.85, specular:.04};
    }
    for (let i=0; i<indices.length; i+=3) {
      const triangle = indices.slice(i,i+3);
      if (name === "lime" && triangle.every(index => oldWestWall.has(index))) continue;
      rooms.faces.push({material, indices:triangle});
    }
  }
  // Keep the graded outdoor approach and the hand-woven rug on the collision shell.
  // The measured Studio shell supplies the actual window openings, ceilings and furniture.
  const meshes = scene.meshes.map(model => {
    if (model.id !== "yerevan-residential-structure") return model;
    const vertices = [...model.vertices];
    const faces = model.faces.filter(face => face.material.startsWith("kilim") ||
      face.indices.every(index => model.vertices[index][2] < 48.5));
    // The native woven faces use their own vertices. Centre the 3:2 rug under the dining table.
    const rugVertices = new Set(faces.filter(face => face.material.startsWith("kilim")).flatMap(face => face.indices));
    for (const index of rugVertices) {
      const [x, , z] = vertices[index];
      vertices[index] = [-30.8 + (x + 27.76) * 1.35, .032, 54 + (z - 52.11) * 1.35];
    }
    return {...model, vertices, faces};
  });
  return {...scene, materials, meshes:[...meshes, rooms],
    instances:[...scene.instances, instance(rooms.id,0,0,0)]};
}
