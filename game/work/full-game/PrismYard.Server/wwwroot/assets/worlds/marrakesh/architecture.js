import {box, face, strut} from "../../depot/geometry.js";

// Wedges wrap a genuinely open passage. The vertical reveal is drawn above
// the clearance in the map, so it cannot appear to block the walking route.
export function riadPortal(model, door, wallHeight) {
  const {x, z, width, height} = door;
  const radius = width / 2;
  const rise = wallHeight - height - .48;
  for (let i = 0; i < 16; i++) {
    const archPoint = step => {
      const angle = Math.PI * (1 - step / 16);
      return [x + radius * Math.cos(angle), height + rise * Math.sin(angle)];
    };
    const [left, low] = archPoint(i), [right, high] = archPoint(i + 1);
    const near = z - .4, far = z + .4;
    const plaster = i % 2 === 0 ? "lime" : "chalk";
    for (const side of [near, far]) {
      const panel = [[left,low,side],[right,high,side],[right,wallHeight,side],[left,wallHeight,side]];
      face(model, plaster, side === near ? panel.reverse() : panel);
    }
    face(model, "archShade", [[left,low,near],[right,high,near],[right,high,far],[left,low,far]]);
    strut(model, i % 2 ? "jade" : "ivory", [left,low,near-.045], [right,high,near-.045], .12);
  }
  for (const sign of [-1,1]) {
    const jamb = x + sign * (radius + .13);
    box(model,"chalk",jamb,height/2,z,.26,height,.99);
    box(model,"jade",jamb,.42,z,.30,.78,1.03);
    box(model,"ivory",jamb,height-.11,z,.41,.22,1.08);
  }
}

export function finishHouse(model, block) {
  const {x,z,w,d,h,finish} = block;
  box(model, finish, x,h/2,z,w,h,d);
  const isHouse = block.kind === "building" || block.kind === "tower";
  if (!isHouse) return;
  box(model, "chalk", x,h-.17,z,w+.17,.19,d+.17);
  box(model, "clay", x,h+.07,z,w+.12,.14,d+.12);
  // Narrow paired windows and projecting timber lintels turn toward each street.
  for (const side of [-1,1]) {
    const sideX = x + side * (w/2+.024);
    const rows = Math.max(1, Math.floor(d/3.6));
    for (let row=0; row<rows; row++) {
      const centerZ = z + ((row+.5)/rows-.5)*d;
      for (const offset of [-.34,.34]) {
        box(model, "umber", sideX,h-.96,centerZ+offset,.06,.78,.35);
        box(model, "cedar", sideX+side*.045,h-.97,centerZ+offset,.05,.78,.055);
      }
      box(model, "cedar", sideX,h-.50,centerZ,.25,.14,1.22);
    }
  }
  const frontZ = z-d/2-.035;
  box(model, "umber",x,1.11,frontZ,1.14,2.22,.08);
  box(model, "cedar",x,1.07,frontZ-.045,.99,2.14,.04);
  for (const height of [.56,1.53]) box(model,"copper",x,height,frontZ-.075,.95,.09,.06);
}

export function layTerrace(model, surfaces) {
  for (const {x,z,width,depth,startY,endY} of surfaces) {
    const left=x-width/2, right=x+width/2, near=z-depth/2, far=z+depth/2;
    const top = (x0,x1,z0,z1,y0,y1,mat) =>
      face(model,mat,[[x0,y0,z0],[x0,y1,z1],[x1,y1,z1],[x1,y0,z0]]);
    if (endY < startY) {
      // Each visual tread stays within 6 cm of the continuous walking surface.
      const steps=Math.ceil((startY-endY)/.12);
      for(let step=0;step<steps;step++) {
        const z0=near+depth*step/steps, z1=near+depth*(step+1)/steps;
        const y=startY+(endY-startY)*(step+.5)/steps, below=Math.max(0,y+(endY-startY)/steps);
        top(left,right,z0,z1,y,y,"paving");
        top(left,right,z1-.055,z1,y+.003,y+.003,"chalk");
        face(model,"brick",[[left,y,z1],[left,below,z1],[right,below,z1],[right,y,z1]]);
      }
    } else {
      top(left,right,near,far,startY,endY,"paving");
    }
    for (const edge of [left,right]) {
      const side=[[edge,-.04,near],[edge,-.04,far],[edge,endY,far],[edge,startY,near]];
      face(model,"ochre",edge===left?side:side.reverse());
    }
    // The visible nosings lie on the same slope the player actually walks.
    const bands = endY < startY ? 0 : Math.round(depth / .65);
    const yAt = t => startY + t*(endY-startY) + .012;
    for (let i=0;i<bands;i++) {
      const t=(i+.2)/bands, end=t+.075/bands;
      top(left,right,near+depth*t,near+depth*end,yAt(t),yAt(end),startY===endY?"brick":"chalk");
    }
    for (const edge of [left,right-.20]) top(edge,edge+.2,near,far,startY+.014,endY+.014,"jade");
  }
}
