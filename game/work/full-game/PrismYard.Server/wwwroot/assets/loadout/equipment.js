import { box, face, mesh, strut } from "../depot/geometry.js";

// Crew coordinates: Y up, Z forward. Geometry is authored around each attachment.
// Assets are shared across rigs. Renderers can upload their buffers once per ID.
function palette(colors) {
  return Object.fromEntries(Object.entries(colors).map(([key, color]) => [key, { color }]));
}

function teamBadge(part, team, z, centerY, radius) {
  const outline = team === "cyan" ? [[0,1],[-1,0],[0,-1],[1,0]] : [[0,1],[-1,-0.75],[1,-0.75]];
  // The raised fabric field covers the original jacket patch even at grazing angles.
  const sign = Math.sign(z);
  const edge = outline.map(([x,y]) => [x*radius*1.1, centerY+y*radius*1.32, z-sign*0.001]);
  const border = outline.map(([x,y]) => [x*radius,centerY+y*radius*1.2,z]);
  const base = edge.map(([x,y]) => [x,y,sign*0.139]);
  for (let i = 0; i < edge.length; i++) {
    const j = (i+1)%edge.length;
    const side = [base[i],base[j],edge[j],edge[i]];
    const hem = [edge[i],edge[j],border[j],border[i]];
    face(part, "vestShell", sign > 0 ? side : side.reverse());
    face(part, "vestPanel", sign > 0 ? hem : hem.reverse());
  }
  for (const [material, scale, relief] of [["vestBorder",1,0],["vestInk",0.77,0.003]]) {
    const points = outline.map(([x,y]) => [x*radius*scale,centerY+y*radius*scale*1.2,z+Math.sign(z)*relief]);
    face(part, material, z > 0 ? points : points.reverse());
  }
}

function vest(modelId, team) {
  const part = mesh("vest-" + modelId + "-" + team);
  const fitter = modelId === "fitter";
  const shoulder = fitter ? 0.236 : 0.252;
  const materials = palette({
    vestShell: fitter ? "#575c4e" : "#454f5e", vestPanel: fitter ? "#777d65" : "#687381",
    vestBand: fitter ? "#393e38" : "#343b48", vestWeb: fitter ? "#aca47c" : "#b49b76",
    vestMetal: "#c4c7b7", vestBorder: "#18262b", vestInk: team === "cyan" ? "#55f1e5" : "#ffb140"
  });
  // The lower shell wraps the waist. Cutaway upper panels leave clear armholes.
  const levels = [
    [0.142,0.18,0.144], [0.163,0.194,0.154], [0.252,shoulder-0.02,0.171], [0.293,shoulder-0.009,0.162]
  ];
  const rings = levels.map(([y,width,depth]) => Array.from({length:16}, (_,i) => {
    const a = (i+0.5)*Math.PI/8;
    return [Math.sin(a)*width,y,Math.cos(a)*depth];
  }));
  for (let r=1; r<rings.length; r++) {
    for (let i=0; i<16; i++) {
      const j=(i+1)%16;
      face(part, r === 1 ? "vestBand" : "vestShell", [rings[r-1][i],rings[r-1][j],rings[r][j],rings[r][i]]);
    }
  }
  const topY = fitter ? 0.444 : 0.452;
  for (const sign of [-1,1]) {
    // Faceted chest and back, with a flat central field for the sewn team patch.
    const rows = [[0.172,0.166,0.16],[0.254,0.199,0.179],[0.36,shoulder-0.057,0.181],[topY,0.144,0.151]];
    const panel = rows.map(([y,w,d]) => [[-w,y,sign*(d-0.062)],[-0.105,y,sign*d],[0.105,y,sign*d],[w,y,sign*(d-0.062)]]);
    for (let r=1; r<panel.length; r++) {
      for (let i=0; i<3; i++) {
        const points = [panel[r-1][i],panel[r-1][i+1],panel[r][i+1],panel[r][i]];
        face(part,i === 1 ? "vestPanel" : "vestShell",sign > 0 ? points : points.reverse());
      }
    }
    for (const side of [-1,1]) {
      const x = side*(shoulder-0.1);
      strut(part,"vestWeb",[x,topY-0.021,sign*0.132],[x*1.06,0.485,sign*0.06],0.044,0.018);
      strut(part,"vestWeb",[x*1.06,0.485,sign*0.06],[x*1.06,0.493,0],0.044,0.018);
      box(part,"vestMetal",x,topY-0.006,sign*0.122,0.049,0.014,0.02);
      box(part,"vestBand",side*0.066,0.195,sign*0.173,0.102,0.048,0.019);
      box(part,"vestWeb",side*0.066,0.21,sign*0.182,0.105,0.013,0.009);
    }
    if (team) teamBadge(part,team,sign*0.185,sign > 0 ? 0.3744 : 0.3432,sign > 0 ? 0.096 : 0.108);
  }
  return {mesh:part,materials,parent:"torso",pivot:[0,0,0]};
}

const vests = new Map();
for (const modelId of ["fitter","signal","wayfinder"]) {
  for (const team of ["cyan","amber",null]) vests.set(modelId+":"+team,vest(modelId,team));
}

export function getLoadoutVest(modelId, team = null) {
  const fitted = vests.get(modelId+":"+team);
  if (!fitted) throw new RangeError("Unknown loadout vest: " + modelId + ", " + team);
  return fitted;
}
