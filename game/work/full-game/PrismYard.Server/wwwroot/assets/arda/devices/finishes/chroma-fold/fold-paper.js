import { createPortraitFinishes } from "../chroma-sail/portrait.js";

// The raised cheek has two caps. Only the outward cap receives the continuation
// of the illustration; its inner face, edge, grip and roundel keep their materials.
export function isIllustratedInset(base, face) {
  if (face.material !== "metal") return false;
  const points = face.indices.map(index => base.mesh.vertices[index]);
  const panel = base.mesh.faces.find(side => side.material === base.skinSurface);
  const panelHalfWidth = Math.abs(base.mesh.vertices[panel.indices[0]][0]);
  return points.every(point => point[0] === points[0][0]) &&
    Math.abs(points[0][0]) > panelHalfWidth;
}

function followFold(base) {
  const panels = base.mesh.faces.filter(face => face.material === base.skinSurface)
    .map(face => face.indices.map(i => base.mesh.vertices[i]));
  const vertices = panels.flat();
  const axisRange = axis => {
    const values = vertices.map(point => point[axis]);
    return [Math.min(...values), Math.max(...values)];
  };
  const [low, high] = axisRange(1), [left, right] = axisRange(2);
  const rows = new Map();
  function spanAt(y) {
    if (rows.has(y)) return rows.get(y);
    const level = low + Math.max(.001, Math.min(.999, y / 80)) * (high - low);
    const intersections = [];
    for (const polygon of panels) {
      polygon.forEach((a, i) => {
        const b = polygon[(i + 1) % polygon.length];
        if ((a[1] <= level) === (b[1] <= level)) return;
        const t = (level - a[1]) / (b[1] - a[1]);
        intersections.push(a[2] + t * (b[2] - a[2]));
      });
    }
    const span = [Math.min(...intersections), Math.max(...intersections)];
    rows.set(y, span);
    return span;
  }
  return ({ink, points}) => ({ink, points: points.map(([x, y]) => {
    const [a, b] = spanAt(y);
    const forward = a + (b - a) * x / 32;
    return [(forward - left) * 32 / (right - left), y];
  })});
}

export function createFoldFinishes(base, designs) {
  const follow = followFold(base);
  const artBase = {...base, mesh: {...base.mesh, faces: base.mesh.faces.map(face =>
    isIllustratedInset(base, face) ? {...face, material:base.skinSurface} : face)}};
  const catalog = createPortraitFinishes(artBase, designs.map(design => ({
    ...design, patches:design.patches.map(follow)
  })));
  const painted = new Map();
  const outerPlanes = new Set(base.mesh.faces.filter(face => isIllustratedInset(base, face))
    .map(face => base.mesh.vertices[face.indices[0]][0]));
  return {
    list:catalog.list,
    get(id) {
      const prop = catalog.get(id);
      if (prop === artBase) return base;
      if (painted.has(id)) return painted.get(id);
      const materials = {...prop.materials};
      const faces = prop.mesh.faces.map(face => {
        if (!face.material.startsWith("finish-")) return face;
        const firstX = prop.mesh.vertices[face.indices[0]][0];
        if (!outerPlanes.has(firstX) || !face.indices.every(i => prop.mesh.vertices[i][0] === firstX)) return face;
        const name = face.material+"-relief";
        if (!materials[name]) {
          const rgb = materials[face.material].color.slice(1).match(/../g);
          const shadow = rgb.map(value => Math.round(parseInt(value, 16) * .88).toString(16).padStart(2, "0"));
          materials[name] = {color:"#"+shadow.join("")};
        }
        return {...face, material:name};
      });
      const finished = {...prop, materials, mesh:{...prop.mesh, faces}};
      painted.set(id, finished);
      return finished;
    }
  };
}
