import { portrait } from "../../arda/devices/studio.js";

// Draw the artist's side silhouette in HUD lighting. A depth buffer keeps cut-outs
// and overlapping threads visible on both the base and the painted meshes.
export function devicePortrait(art, width = 256, height = 144) {
  if (art.studioPortrait) return portrait(art,width,height);
  const {mesh,materials} = art;
  const positions = mesh.vertices.map(([x, y, z]) => [z + .12*x, -y - .16*x - .035*z, x - .16*y - .12*z]);
  const horizontal = positions.map(p => p[0]);
  const vertical = positions.map(p => p[1]);
  const left = Math.min(...horizontal), right = Math.max(...horizontal);
  const top = Math.min(...vertical), bottom = Math.max(...vertical);
  const scale = Math.min((width - 10)/(right-left), (height - 10)/(bottom-top));
  const vertices = positions.map(([x,y,z]) => [
    (x - (left+right)/2)*scale + width/2, (y - (top+bottom)/2)*scale + height/2, z
  ]);
  const pixels = new Uint8ClampedArray(width * height * 4);
  const depths = new Float32Array(width * height).fill(-Infinity);

  function drawTriangle(a, b, c, color) {
    const area = (b[1]-c[1])*(a[0]-c[0]) + (c[0]-b[0])*(a[1]-c[1]);
    if (Math.abs(area) < .0001) return;
    for (let y = Math.floor(Math.min(a[1],b[1],c[1])); y <= Math.ceil(Math.max(a[1],b[1],c[1])); y++) {
      for (let x = Math.floor(Math.min(a[0],b[0],c[0])); x <= Math.ceil(Math.max(a[0],b[0],c[0])); x++) {
        const px = x+.5-c[0], py = y+.5-c[1];
        const u = ((b[1]-c[1])*px + (c[0]-b[0])*py)/area;
        const v = ((c[1]-a[1])*px + (a[0]-c[0])*py)/area;
        if (u < 0 || v < 0 || u+v > 1) continue;
        const depth = a[2]*u + b[2]*v + c[2]*(1-u-v);
        const index = y*width+x;
        if (depth < depths[index] - .000001) continue;
        depths[index] = depth;
        pixels.set(color, 4*index);
      }
    }
  }
  for (const { indices, material } of mesh.faces) {
    const [a,b,c] = indices.slice(0,3).map(i => mesh.vertices[i]);
    const u = b.map((value,i) => value-a[i]), v = c.map((value,i) => value-a[i]);
    const normal = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]];
    const shade = .84 + .24*Math.abs((.84*normal[0]+.48*normal[1]-.22*normal[2])/(Math.hypot(...normal)||1));
    const rgb = parseInt(materials[material].color.slice(1),16);
    const color = [rgb>>16, (rgb>>8)&255, rgb&255].map(channel => Math.min(255, Math.round(channel*shade)));
    color.push(255);
    for (let i = 1; i+1 < indices.length; i++) drawTriangle(vertices[indices[0]], vertices[indices[i]], vertices[indices[i+1]], color);
  }
  // A pale ink keyline follows the outer edges and the holes of the instrument.
  const rim = Math.max(1,Math.round(height/95));
  for (let y = rim; y < height-rim; y++) {
    for (let x = rim; x < width-rim; x++) {
      const i = y*width+x;
      if (depths[i] === -Infinity && (depths[i-rim] > -Infinity || depths[i+rim] > -Infinity ||
          depths[i-width*rim] > -Infinity || depths[i+width*rim] > -Infinity)) pixels.set([237,230,208,225],4*i);
    }
  }
  return { width, height, pixels };
}
