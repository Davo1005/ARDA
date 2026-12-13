// Metres. Local +Y is up; the outward winding is counterclockwise.
export function mesh(id) {
  return {id, vertices: [], faces: []};
}

export function face(model, material, points) {
  const first = model.vertices.length;
  model.vertices.push(...points);
  model.faces.push({indices: points.map((_, index) => first + index), material});
}

const cubeFaces = [[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]];

export function solid(model, material, corners) {
  const first = model.vertices.length;
  model.vertices.push(...corners);
  for (const indices of cubeFaces) {
    model.faces.push({indices: indices.map(index => first + index), material});
  }
}

export function box(model, material, x, y, z, width, height, depth) {
  const l=x-width/2, r=x+width/2, b=y-height/2, t=y+height/2, n=z-depth/2, f=z+depth/2;
  solid(model, material, [[l,b,n],[r,b,n],[r,t,n],[l,t,n],[l,b,f],[r,b,f],[r,t,f],[l,t,f]]);
}

export function strut(model, material, a, b, width, depth=width) {
  const span = b.map((value,index) => value-a[index]);
  const length = Math.hypot(...span);
  const direction = span.map(value => value/length);
  const cross = (u,v) => [u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];
  const lateral = cross(Math.abs(direction[1])<0.9?[0,1,0]:[0,0,1],direction);
  const x = lateral.map(value => value / Math.hypot(...lateral));
  const y = cross(direction,x);
  function section(p) {
    return [[-1,-1],[1,-1],[1,1],[-1,1]].map(([sx,sy]) =>
      p.map((value,i) => value + sx*width*x[i]/2 + sy*depth*y[i]/2));
  }
  solid(model,material,[...section(a),...section(b)]);
}

export function instance(mesh, x, y, z, rotationY=0, scale=[1,1,1]) {
  return {mesh,position:[x,y,z],rotationY,scale};
}
