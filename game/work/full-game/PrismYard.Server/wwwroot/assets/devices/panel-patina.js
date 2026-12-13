import { face } from "../depot/geometry.js";

// All coordinates are on the side of the outer casing, in forward/height order.
// The islands tint the paint beneath them. Thin bright rubs sit along contact edges.
const layouts = {
  "long-emitter": {
    sideX: () => 0.061,
    zones: [[-0.061,0.128,0.105,0.158], [0.132,0.222,0.139,0.170]],
    scars: [[-0.069,0.189,0.054,-0.004], [0.171,0.173,0.038,-0.006]]
  },
  "compact-emitter": {
    sideX: () => 0.058,
    zones: [[-0.040,0.052,0.110,0.151], [0.053,0.169,0.105,0.144]],
    scars: [[0.063,0.151,0.041,-0.003], [-0.089,0.159,0.032,-0.004]]
  },
  "echo-prism": {
    sideX: z => 0.077 - Math.max(0,z-0.153) * (0.009/0.147),
    zones: [[-0.095,0.057,0.107,0.164], [0.131,0.251,0.109,0.151]],
    scars: [[-0.079,0.182,0.048,-0.006], [0.174,0.158,0.039,-0.005]]
  }
};

const toneStrength = { patinaDark: -0.15, patinaHaze: 0.11, patinaGrain: 0.18, patinaRub: 0.36 };

export function patinaColor(color, tone) {
  const strength = toneStrength[tone];
  const target = strength < 0 ? [18,23,26] : [196,200,191];
  const rgb = color.slice(1).match(/../g).map(hex => parseInt(hex,16));
  return "#" + rgb.map((v,i) => Math.round(v + (target[i]-v)*Math.abs(strength))
    .toString(16).padStart(2,"0")).join("");
}

export function addPanelPatina(art, layout = layouts[art.mesh.id]) {
  for (const tone of Object.keys(toneStrength)) {
    art.materials[tone] = { color: patinaColor(art.materials.skinPanel.color,tone) };
  }
  art.patinaMaterials = Object.keys(toneStrength);
  function mark(tone, outline) {
    for (const side of [-1,1]) {
      const points = outline.map(([z,y]) => [side*(layout.sideX(z)+0.0008), y, z]);
      face(art.mesh, tone, side > 0 ? points : points.reverse());
    }
  }
  for (const [z0,z1,y0,y1] of layout.zones) {
    const z = u => z0 + u*(z1-z0);
    const y = v => y0 + v*(y1-y0);
    const island = (tone,uv) => mark(tone,uv.map(([u,v]) => [z(u),y(v)]));
    island("patinaDark", [[0.06,0.33],[0.20,0.20],[0.52,0.26],[0.62,0.42],[0.40,0.46],[0.17,0.43]]);
    island("patinaHaze", [[0.35,0.62],[0.53,0.48],[0.81,0.51],[0.91,0.63],[0.68,0.70],[0.48,0.71]]);
    for (let row=0; row<3; row++) {
      for (let col=0; col<5; col++) {
        const u=0.04+col*0.19+((row*5+col*2)%7)*0.008;
        const v=0.05+row*0.30+((row*2+col*3)%5)*0.026;
        const length=0.025+((col+2*row)%3)*0.014;
        island((col+row)%3 ? "patinaDark" : "patinaGrain", [
          [u,v],[u+length*0.4,v+0.064],[u+length,v+0.055],[u+length*0.8,v+0.012]
        ]);
      }
    }
  }
  for (const [z,y,length,slope] of layout.scars) {
    mark("patinaRub", [[z,y],[z+length*0.22,y+0.0035],[z+length*0.64,y+slope+0.003],
      [z+length,y+slope],[z+length*0.58,y+slope-0.0008]]);
  }
}
