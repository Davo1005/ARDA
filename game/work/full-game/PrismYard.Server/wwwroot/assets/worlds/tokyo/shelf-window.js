import { box, face, instance, mesh, strut } from "../../depot/geometry.js";

// UX/UI 04. The west potter's window is fitted to the bay in art.js.
// World coordinates are metres. The public face of the pane looks east.
export const shopWindowPlacement = {
  pane: { x: -11.498, minY: 0.68, maxY: 2.50, minZ: 7.99, maxZ: 12.93 },
  displayLight: { position: [-12.13, 2.10, 8.658], color: [255, 222, 157] },
  reflectedLight: { position: [-10.48, 2.08, 10.40], color: [236, 156, 94] },
  tray: { x: -11.98, y: 1.439, z: 9.21, width: 0.48, length: 1.48 }
};

const display = mesh("tokyo-west-potters-window");
const materials = {
  porcelain: { color: "#b5c6c0" }, blueGlaze: { color: "#547b82" },
  cobalt: { color: "#254955" }, lidEdge: { color: "#c3af83" },
  cedar: { color: "#845b44" }, cedarEdge: { color: "#b99363" },
  cupFoot: { color: "#89745e" }, cupInside: { color: "#546c68" },
  contactShade: { color: "#6b4e3d" }, innerGlaze: { color: "#a8bab0" },
  paperBacking: { color: "#ccbb98" }, threshold: { color: "#958f80" },
  thresholdEdge: { color: "#b5ad97" }, stepShade: { color: "#65716d" },
  shadedStone: { color: "#919c95" }, wornPaint: { color: "#bbac83" },
  paintFlake: { color: "#c7bb96" }
};

// Each profile section supplies its own radius and material. The foot, glaze
// bands, shoulder and fitted lid remain legible in the silhouette.
function turnedClay(x, y, z, rings, facets = 20, tilt = 0) {
  const c = Math.cos(tilt), s = Math.sin(tilt);
  const point = ([height, radius], i) => {
    const angle = 2 * Math.PI * i / facets;
    const dx = radius * Math.cos(angle);
    return [x + dx*c + height*s, y + height*c - dx*s, z + radius*Math.sin(angle)];
  };
  for (let ring = 1; ring < rings.length; ring++) {
    for (let i = 0; i < facets; i++) {
      face(display, rings[ring][2], [
        point(rings[ring - 1], i), point(rings[ring], i),
        point(rings[ring], i + 1), point(rings[ring - 1], i + 1)
      ]);
    }
  }
  const top = rings.at(-1);
  face(display, top[2], Array.from({length:facets}, (_, i) => point(top, -i)));
}

function spout(x, y, z) {
  // Cross-sections are taken along the rising spout. Its mouth is hollow.
  const profile = [[0, 0, .084], [-.09, .035, .069], [-.17, .121, .050], [-.21, .159, .058]];
  const point = ([offset, height, radius], i) => {
    const a = i * Math.PI / 6;
    return [x + radius * Math.cos(a), y + height + radius * .69 * Math.sin(a),
      z + offset + radius * .73 * Math.sin(a)];
  };
  for (let row = 1; row < profile.length; row++) for (let i = 0; i < 12; i++) {
    face(display, row === 3 ? "porcelain" : "blueGlaze", [
      point(profile[row-1], i), point(profile[row], i),
      point(profile[row], i+1), point(profile[row-1], i+1)
    ]);
  }
  const lip = profile.at(-1), bore = [lip[0]+.006, lip[1]-.005, .039];
  for (let i=0;i<12;i++) {
    face(display,"lidEdge",[point(lip,i),point(bore,i),point(bore,i+1),point(lip,i+1)]);
  }
  face(display,"cobalt",Array.from({length:12},(_,i)=>point(bore,11-i)));
}

function shadow(x,y,z,rx,rz) {
  face(display,"contactShade",Array.from({length:16},(_,i)=>{
    const angle=-i*Math.PI/8;
    return [x+rx*Math.cos(angle),y,z+rz*Math.sin(angle)];
  }));
}

const tray = shopWindowPlacement.tray;
box(display,"cedar",tray.x,tray.y-.035,tray.z,tray.width,.07,tray.length);
box(display,"cedarEdge",tray.x+.239,tray.y-.022,tray.z,.012,.023,tray.length);
for (const z of [8.65,9.78]) {
  strut(display,"cedar",[tray.x-.20,1.20,z],[tray.x+.16,tray.y-.071,z],.048);
}
const potZ=9.27, potY=tray.y+.003;
shadow(tray.x,tray.y+.001,potZ,.132,.169);
turnedClay(tray.x,potY,potZ,[
  [0,.074,"cupFoot"],[.023,.087,"cupFoot"],[.052,.138,"cobalt"],
  [.098,.179,"porcelain"],[.115,.186,"cobalt"],[.136,.194,"porcelain"],
  [.193,.201,"blueGlaze"],[.254,.169,"blueGlaze"],[.280,.112,"porcelain"],
  [.290,.133,"cobalt"],[.309,.123,"lidEdge"],[.328,.084,"blueGlaze"],
  [.336,.032,"blueGlaze"],[.358,.030,"cobalt"],[.378,.047,"porcelain"],[.393,.028,"blueGlaze"]
]);
spout(tray.x,potY+.159,potZ-.116);

const handle=[];
for (let i=0;i<=12;i++) {
  const a=Math.PI*i/12;
  handle.push([tray.x,potY+.190+.113*Math.cos(a),potZ+.122+.149*Math.sin(a)]);
}
for(let i=1;i<handle.length;i++) strut(display,"cobalt",handle[i-1],handle[i],.043,.043);

for (const [z,r,tilt] of [[8.65,.105,.64],[9.79,.088,.32]]) {
  shadow(tray.x+.025,tray.y+.001,z,r*.88,r*.93);
  const footHeight=r*.54*Math.sin(tilt);
  box(display,"cupFoot",tray.x+.007,potY+footHeight*.50,z,.085,footHeight,.080);
  turnedClay(tray.x+.025,potY+footHeight,z,[
    [0,r*.54,"cupFoot"],[.017,r*.62,"cupFoot"],[.048,r*.81,"cobalt"],
    [.109,r,"porcelain"],[.126,r*1.03,"blueGlaze"],[.128,r*.88,"lidEdge"],
    [.090,r*.77,"innerGlaze"],[.052,r*.51,"cupInside"],[.046,r*.38,"cupInside"]
  ],20,tilt);
}

// A recessed paper lining catches the pendant, about 0.9 m behind the teapot.
// The small facets let the same measured lamp vary across the back wall.
for(let column=0;column<9;column++) {
  const z=8.07+column*.245;
  for(let row=0;row<6;row++) {
    const y=1.08+row*.237;
    face(display,"paperBacking",[[-12.873,y,z],[-12.873,y+.237,z],
      [-12.873,y+.237,z+.245],[-12.873,y,z+.245]]);
  }
}

const doorstep=mesh("tokyo-potters-doorstep");
function ground(material,y,outline) {
  face(doorstep,material,outline.map(([x,z])=>[x,y,z]));
}
// A short lip and its contact shadow belong only to this shop.
ground("shadedStone",.035,[[-11.48,7.99],[-11.48,12.87],[-10.92,12.84],[-10.79,8.03]]);
ground("stepShade",.038,[[-11.44,8.12],[-11.44,12.72],[-11.10,12.70],[-11.07,8.13]]);
box(doorstep,"threshold",-11.34,.062,10.42,.40,.068,4.58);
box(doorstep,"thresholdEdge",-11.143,.092,10.42,.018,.014,4.54);

// The old loading mark has worn through across the walking line. Irregular
// pieces leave the original paving exposed inside the break.
const wornLengths=[[0,.40],[.44,.69],[.77,.95],[1.16,1.24],[1.61,1.65],
  [1.87,2.09],[2.14,2.42],[2.47,2.98],[3.01,3.17]];
for(const [start,end] of wornLengths) {
  const z=8.51+start, last=8.51+end;
  ground("wornPaint",.042,[[-10.54,z+.012],[-10.548,last-.017],[-10.526,last],
    [-10.476,last-.012],[-10.470,z+.009],[-10.501,z]]);
}
for(const [x,z,size] of [[-10.542,9.52,.019],[-10.506,9.57,.011],[-10.489,9.93,.016],
  [-10.524,10.16,.012],[-10.512,10.26,.018],[-10.48,10.33,.010]]) {
  ground("paintFlake",.043,[[x,z],[x-.006,z+size],[x+size,z+size*.6]]);
}

export const shopWindowArt = {
  materials, meshes: [display,doorstep],
  instances: [instance(display.id,0,0,0),instance(doorstep.id,0,0,0)]
};
