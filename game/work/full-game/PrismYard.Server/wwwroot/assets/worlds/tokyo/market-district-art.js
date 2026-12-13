import map from "../../maps/tokyo.json" with {type: "json"};
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {applyMarketSkyline} from "./market-skyline.js";

// UX/UI 04. Original station market interiors, in metres. The district map
// owns the walls, counters, thresholds and deck. These fixtures use its anchors.
const finishes = {
  oak: "#977859", endgrain: "#594b3e", iron: "#384646", brass: "#b79959",
  clay: "#be8667", porcelain: "#dee2d1", tea: "#687a67", ink: "#2f4246",
  paper: "#e0d2ae", red: "#a85e4e", tile: "#809b9d", grout: "#526a70",
  silver: "#b5c9c5", slate: "#586e73", night: "#354b55", ice: "#c1d4d3"
};
const id = key => "tokyo-district-art-" + key;
const materials = Object.fromEntries(Object.entries(finishes).map(([key,color]) => [id(key), {color}]));

function ceramic(model, x, y, z, profile, outside, inside) {
  // The last two rings turn inward over the lip, leaving the bowl visibly open.
  const sides = 16;
  const vertex = ([radius,height], index) => {
    const angle = index * 2 * Math.PI / sides;
    return [x + radius * Math.cos(angle), y + height, z + radius * Math.sin(angle)];
  };
  for (let row = 1; row < profile.length; row++) {
    const color = row >= profile.length - 2 ? inside : outside;
    for (let side = 0; side < sides; side++) {
      face(model,id(color),[vertex(profile[row-1],side),vertex(profile[row],side),
        vertex(profile[row],side+1),vertex(profile[row-1],side+1)]);
    }
  }
  const bottom = profile.at(-1);
  face(model,id(inside),Array.from({length:sides},(_,i) => vertex(bottom,sides-i)));
}

function teaInterior(model, shop, counter) {
  const {x,z,h} = counter;
  const tableTop = h + .11;
  const kettleZ = z + counter.d/2 - .39;
  ceramic(model,x,tableTop,kettleZ,[[.13,0],[.22,.09],[.24,.20],[.18,.31],
    [.12,.34],[.11,.34],[.105,.31]],"iron","ink");
  box(model,id("brass"),x,tableTop+.36,kettleZ,.074,.06,.074);
  const handle = Array.from({length:11},(_,i) => {
    const angle = i * Math.PI / 10;
    return [x,tableTop+.22+.37*Math.sin(angle),kettleZ+.22*Math.cos(angle)];
  });
  for (let i=1;i<handle.length;i++) strut(model,id("iron"),handle[i-1],handle[i],.032,.044);
  strut(model,id("iron"),[x-.13,tableTop+.12,kettleZ],
    [x-.38,tableTop+.32,kettleZ-.04],.092,.098);

  // A shallow tea alcove against the closed north wall, visible from both doors.
  const wallZ = shop.z1 - .15;
  const centre = shop.x0 + 2.02;
  box(model,id("endgrain"),centre,1.55,wallZ-.07,2.52,2.34,.14);
  box(model,id("tea"),centre,1.58,wallZ-.15,2.33,2.08,.035);
  box(model,id("paper"),centre+.19,1.82,wallZ-.18,.68,1.12,.025);
  for (const y of [1.25,2.39]) box(model,id("oak"),centre+.19,y,wallZ-.19,.76,.046,.037);
  // Three hand-shaped ink strokes and a seal on the hanging paper.
  for (const [x0,y0,x1,y1,w] of [[-.08,1.45,.18,2.18,.042],[.06,1.81,-.05,2.01,.024],
    [.09,1.92,.31,2.05,.021]]) {
    strut(model,id("ink"),[centre+x0,y0,wallZ-.20],[centre+x1,y1,wallZ-.20],w,.014);
  }
  box(model,id("red"),centre+.36,1.41,wallZ-.20,.072,.078,.018);
  box(model,id("oak"),centre,.64,wallZ-.23,2.55,.095,.49);
  const bowl = [[.052,0],[.067,.04],[.128,.10],[.148,.17],[.132,.17],[.056,.047]];
  for (const [offset,color] of [[-.73,"porcelain"],[-.35,"clay"],[.68,"tea"]]) {
    ceramic(model,centre+offset,.688,wallZ-.31,bowl,color,"porcelain");
  }
}

function paperClock(model, shop) {
  // The clock folds out over the print shop eave. Its silhouette and two
  // unequal hands read from Station passage without narrowing the pavement.
  const x = (shop.x0+shop.x1)/2, z = shop.z0-.59, y = shop.height+.54;
  for (const offset of [-.63,.63]) {
    strut(model,id("iron"),[x+offset,shop.height+.24,shop.z0+.55],
      [x+offset,y+.28,z+.05],.078);
  }
  box(model,id("night"),x,y,z,1.72,1.66,.18);
  const corners = [[0,1.09],[1.12,0],[0,-1.09],[-1.12,0]];
  const point = ([dx,dy], scale, depth) => [x+dx*scale,y+dy*scale,z-depth];
  for (let i=0;i<4;i++) {
    const a=corners[i], b=corners[(i+1)%4];
    face(model,id(i%2?"brass":"porcelain"),[point(a,1,.09),point(b,1,.09),
      point(b,.78,.19),point(a,.78,.19)]);
  }
  const dial = (index,r,depth) => {
    const a = index * Math.PI/6;
    return [x+r*Math.sin(a),y+r*Math.cos(a),z-depth];
  };
  face(model,id("paper"),Array.from({length:24},(_,i)=>dial(i/2,.63,.23)));
  for (let i=0;i<12;i++) strut(model,id("ink"),dial(i,.50,.246),dial(i,.59,.246),i%3?.024:.047);
  strut(model,id("ink"),[x,y,z-.26],[x-.33,y+.20,z-.26],.061);
  strut(model,id("red"),[x,y,z-.28],[x+.16,y+.42,z-.28],.042);
}

function printInterior(model, shop, bench) {
  const {x,z,h}=bench;
  // A hand-turned roller above the printer's stacked stock. Both bearings
  // sit on the existing bench, leaving its east-west passage at full width.
  const top = h+.11;
  for (const dx of [-.66,.66]) {
    box(model,id("iron"),x+dx,top+.25,z,.12,.50,.51);
    strut(model,id("brass"),[x+dx,top+.45,z-.15],[x+dx,top+.55,z+.19],.075);
  }
  const roller = i => [Math.cos(i*Math.PI/8)*.149,Math.sin(i*Math.PI/8)*.149];
  for (let i=0;i<16;i++) {
    const [z0,y0]=roller(i),[z1,y1]=roller(i+1);
    face(model,id("ink"),[[x-.6,top+.36+y0,z+z0],[x+.6,top+.36+y0,z+z0],
      [x+.6,top+.36+y1,z+z1],[x-.6,top+.36+y1,z+z1]]);
  }
  strut(model,id("brass"),[x+.70,top+.36,z],[x+.70,top+.65,z+.15],.049);
  box(model,id("oak"),x+.79,top+.65,z+.15,.23,.071,.071);

  const back = shop.z1-.22;
  box(model,id("endgrain"),x,2.48,back-.04,5.5,.075,.09);
  for (let i=0;i<5;i++) {
    const cx = x+(i-2)*.93;
    const sheetZ = back-.12;
    box(model,id("brass"),cx,2.45,sheetZ,.11,.10,.07);
    const low=1.59+(i%3)*.04;
    const front=sheetZ-.13-(i%2)*.05;
    face(model,id("paper"),[[cx-.33,2.43,sheetZ],[cx+.33,2.43,sheetZ],
      [cx+.33,low,front],[cx-.33,low+.045,front]]);
    const color = i%2 ? "red" : "ink";
    face(model,id(color),[[cx-.22,low+.19,front-.005],[cx-.07,low+.51,front+.018],
      [cx+.17,low+.31,front+.001],[cx+.23,low+.15,front-.012]]);
  }
  paperClock(model,shop);
}

function fishInterior(model, shop, counter) {
  // A washable glazed wall behind the auction table, with staggered joints,
  // drainage taps and a hanging dial scale facing the centre aisle.
  const wall=shop.x0+.135, centre=counter.z;
  box(model,id("grout"),wall+.015,1.32,centre,.05,1.58,6.46);
  for (let row=0;row<4;row++) {
    for (let i=0;i<9;i++) {
      const begin=Math.max(-3.20,-3.20+(i-(row%2)*.5)*.79);
      const end=Math.min(3.20,-3.20+(i+1-(row%2)*.5)*.79);
      if (end-begin>.06) box(model,id((i+row)%4?"tile":"silver"),wall+.05,.74+row*.385,
        centre+(begin+end)/2,.037,.367,end-begin-.018);
    }
  }
  for (const offset of [-1.7,1.15]) {
    strut(model,id("brass"),[wall+.07,1.37,centre+offset],[wall+.40,1.37,centre+offset],.046);
    strut(model,id("brass"),[wall+.40,1.37,centre+offset],[wall+.40,1.26,centre+offset],.049);
  }
  const scaleX=counter.x, scaleZ=centre-.68;
  strut(model,id("iron"),[scaleX,shop.height-.04,scaleZ],[scaleX,2.48,scaleZ],.026);
  box(model,id("night"),scaleX,2.24,scaleZ,.22,.48,.49);
  const dial=Array.from({length:20},(_,i)=>{
    const a=i*Math.PI/10;
    return [scaleX+.118,2.24+.192*Math.cos(a),scaleZ+.192*Math.sin(a)];
  });
  face(model,id("paper"),dial);
  strut(model,id("red"),[scaleX+.13,2.24,scaleZ],[scaleX+.13,2.33,scaleZ-.10],.023);
  for (const dz of [-.20,.20]) strut(model,id("slate"),[scaleX,2,scaleZ],
    [scaleX,1.69,scaleZ+dz],.017);
  box(model,id("silver"),scaleX,1.68,scaleZ,.37,.038,.48);
  // Slender ice shards between existing trays catch the light from both doors.
  for (const [dz,dx] of [[-.78,.19],[.64,-.16],[.82,.05]]) {
    const px=counter.x+dx, pz=centre+dz, y=counter.h+.112;
    const tips=[[px-.14,y,pz-.07],[px+.12,y,pz-.08],[px+.15,y,pz+.05],[px-.10,y,pz+.07]];
    for (let i=0;i<4;i++) face(model,id(i%2?"silver":"ice"),[tips[i],tips[(i+1)%4],[px+.04,y+.13,pz]]);
  }
}

export function applyMarketDistrictArt(scene) {
  const additions = [
    ["tea-house","market-tea-counter",teaInterior],
    ["print-workshop","market-print-bench",printInterior],
    ["fish-hall","market-fish-counter",fishInterior]
  ].map(([shopId,counterId,build])=>{
    const shop = map.district.shops.find(item=>item.id===shopId);
    const counter = map.blocks.find(item=>item.id===counterId);
    if (!shop || !counter) throw new Error("Tokyo district art is missing the map anchor for "+shopId);
    const model = mesh("tokyo-district-interior-"+shopId);
    build(model,shop,counter);
    return model;
  });
  return applyMarketSkyline({...scene,materials:{...scene.materials,...materials},meshes:[...scene.meshes,...additions],
    instances:[...scene.instances,...additions.map(model=>instance(model.id,0,0,0))]});
}
