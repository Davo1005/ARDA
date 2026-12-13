import { getAvatarModel, sampleAvatarPose } from "./avatar-model.js";
import { equipAvatar } from "./loadout-model.js";

const standingMeshes = new WeakMap();

// Compose the authored joint hierarchy once per outfit and badge combination.
function standingMesh(model) {
  if (standingMeshes.has(model)) return standingMeshes.get(model);
  const pose = sampleAvatarPose(model.modelId, 0, 0, 0);
  const joints = new Map();
  const pieces = model.parts.map(part => {
    const parent = joints.get(part.parent);
    const [rx, ry, rz] = pose[part.id];
    const sx = Math.sin(rx), sy = Math.sin(ry), sz = Math.sin(rz);
    const cx = Math.cos(rx), cy = Math.cos(ry), cz = Math.cos(rz);
    const [px, py, pz] = part.pivot;
    function transform([x, y, z]) {
      const a = cz*x - sz*y, b = sz*x + cz*y;
      const c = cy*z - sy*a;
      const point = [px + cy*a + sy*z, py + cx*b - sx*c, pz + sx*b + cx*c];
      return parent ? parent(point) : point;
    }
    joints.set(part.id, transform);
    return { vertices: part.mesh.vertices.map(transform), faces: part.mesh.faces };
  });
  standingMeshes.set(model, pieces);
  return pieces;
}

export function drawAvatarPreview(canvas, modelId, team = "cyan", yaw = 0.42, slot, skinId = null) {
  const model = equipAvatar(getAvatarModel(modelId, team), slot, skinId);
  const context = canvas.getContext("2d");
  const { width, height } = canvas;
  if (!context || !width || !height) return;
  const cosine = Math.cos(yaw), sine = Math.sin(yaw);
  const polygons = [];
  const focal = Math.min(height * 1.86, width * 3.7);
  // The camera looks toward the front (+Z) of the same mesh used during play.
  for (const piece of standingMesh(model)) {
    const points = piece.vertices.map(([x, y, z]) => {
      const right = cosine*x + sine*z;
      const towards = cosine*z - sine*x;
      const up = y - 0.93;
      const depth = 4 - (0.995*towards + 0.1*up);
      return { x: width/2 + focal*right/depth, y: height/2 - focal*(0.995*up - 0.1*towards)/depth,
        right, up, towards, depth };
    });
    for (const { indices, material } of piece.faces) {
      const corners = indices.map(index => points[index]);
      const [a, b, c] = corners;
      const bx = b.right-a.right, by = b.up-a.up, bz = b.towards-a.towards;
      const cx = c.right-a.right, cy = c.up-a.up, cz = c.towards-a.towards;
      const nx = by*cz-bz*cy, ny = bz*cx-bx*cz, nz = bx*cy-by*cx;
      const light = Math.max(0, (-0.35*nx + 0.75*ny + 0.56*nz) / (Math.hypot(nx,ny,nz) || 1));
      const shade = 0.73 + 0.31*light;
      const rgb = parseInt(model.materials[material].color.slice(1), 16);
      const fill = [rgb >> 16, (rgb >> 8) & 255, rgb & 255].map(v => Math.round(v * shade));
      const depth = corners.reduce((total, point) => total + point.depth, 0) / corners.length;
      polygons.push({ corners, depth, color: "rgb(" + fill.join(",") + ")" });
    }
  }
  context.clearRect(0, 0, width, height);
  polygons.sort((a, b) => b.depth - a.depth);
  for (const { corners, color } of polygons) {
    context.beginPath();
    context.moveTo(corners[0].x, corners[0].y);
    for (let i = 1; i < corners.length; i++) context.lineTo(corners[i].x, corners[i].y);
    context.closePath();
    context.fillStyle = color;
    context.fill();
  }
}
