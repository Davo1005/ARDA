import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

// ARDA-CITY-TOKYO · UX/UI 04. Original, fictional station street in Tokyo.
// World units are metres. Local south is -Z. All signs are drawn here.
const palette = {
  asphalt: "#626c73", patch: "#586369", stone: "#abb4b1", curb: "#c8c7b6",
  joint: "#757d7c", stripe: "#e7e0cb", brass: "#dec477", drain: "#556063",
  column: "#989b91", foot: "#777e78", steel: "#406361", beamEdge: "#73968c",
  steelDark: "#324d4d", mint: "#a5cabe", ivory: "#efe3c9", ink: "#253f44",
  glass: "#74959b", glassShade: "#405c68", glassLight: "#bed2c8", cream: "#dfd0b1",
  tile: "#bda88d", brick: "#ac735d", darkBrick: "#895e52", indigo: "#41516a",
  wood: "#805d4b", paper: "#f4d9a0", vermilion: "#ce6249", rim: "#833e32",
  roof: "#666c6a", skyNear: "#85939b", skyFar: "#9ba6ab", railCar: "#c8c9b9",
  glaze: "#b6cec0", sandClay: "#bd8d65", persimmon: "#ec9252", trim: "#e8d2aa",
  linen: "#c49c78", charcoal: "#454b4d", slip: "#e2cb9f", vellum: "#f3ddb0",
  lamp: "#ffe4a0", enamel: "#44746b", reflection: "#d7bf90", screen: "#a18979",
  stucco: "#a2a69b", siding: "#929b94", coping: "#aeb5a9", sill: "#6f807f",
  farPane: "#839998", shadePane: "#657c7e", blind: "#b6afa0", door: "#657778",
  sunlitRoad: "#85908e", alleyFloor: "#758281", plaster: "#c4b9a3",
  signalGreen: "#99d8af", signalOff: "#465255", slate: "#869399"
};
const materials = Object.fromEntries(Object.entries(palette).map(([key,color])=>[key,{color}]));
const afternoonSun=[-.42,.82,.38];
const bridgeDeck={south:-.24,north:6.24,top:5.52};
Object.assign(materials,Object.fromEntries(Object.entries({
  bearingPlate:"#454e4c",ironWeb:"#546b65",ironLip:"#a1a397",oxide:"#795b49",
  stoneTread:"#aaa28d",stepNose:"#c0b7a1",stepBed:"#505756",terrazzo:"#b6afa0",
  cedarDark:"#53473f",cedarEnd:"#927557",revealShadow:"#565754",returnPlaster:"#c0af91",
  innerPanel:"#8e8778",doorGlass:"#626f70",paperDoor:"#d7c7a9",latch:"#a49a82",
  sunPlaster:"#dac6a0",doorGrain:"#857660"
}).map(([key,color])=>[key,{color}])));
function finish(ids,kind,cell,metres,strength,roughness,specular) {
  for(const id of ids) materials[id].surface={kind,cell,metres,strength,roughness,specular};
}
finish(["asphalt","patch","column","foot"],"limestone",0,1.20,.68,.92,.08);
finish(["stone","curb"],"limestone",1,2.3,.46,.85,.10);
finish(["cream","tile","brick","darkBrick"],"limestone",1,2.9,.56,.79,.14);
finish(["steel","beamEdge","steelDark","railCar","roof"],"brushed-metal",2,1.3,.40,.52,.38);
finish(["glass","glassLight","glassShade"],"glass",2,1.65,.18,.42,.42);
finish(["stucco","siding"],"limestone",0,1.8,.29,.88,.08);
finish(["farPane","shadePane","reflection"],"glass",2,1.4,.22,.29,.48);
finish(["wood"],"limestone",3,.81,.68,.74,.11);
finish(["cedarDark","cedarEnd","doorGrain"],"limestone",3,.72,.58,.78,.09);
finish(["stoneTread","stepNose","terrazzo","stepBed"],"limestone",0,1.36,.83,.84,.11);
finish(["returnPlaster","innerPanel","sunPlaster"],"limestone",0,1.72,.38,.90,.06);
finish(["ironWeb","ironLip","bearingPlate","latch"],"brushed-metal",2,1.25,.49,.55,.28);
const street = mesh("tokyo-station-street");
const viaduct = mesh("tokyo-riveted-railway");
const nameplate = mesh("tokyo-enamel-nameplate");
const shops = mesh("tokyo-shopfronts");
const skyline = mesh("tokyo-rooftops");

function paving(mat,x0,z0,x1,z1,y) {
  face(street,mat,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}

const row=[
  [-19.1,5.2,2,"cream","indigo"],[-13.2,5.8,3,"brick","vermilion"],
  [-7.5,5.1,1,"tile","steel"],[10,5.3,2,"cream","vermilion"],
  [15.9,5.9,3,"darkBrick","indigo"],[22,5.6,2,"tile","steel"]
];
// Sweep each rectangular pier or shop mass onto the street in the sun's
// direction. The six edges are shared across the paving, grout and road paint.
function castFootprint(x,z,width,depth,height) {
  const left=x-width/2, right=x+width/2, near=z-depth/2, far=z+depth/2;
  const dx=-height*afternoonSun[0]/afternoonSun[1], dz=-height*afternoonSun[2]/afternoonSun[1];
  return {left,right:right+dx,near:near+dz,far,outline:[
    [left,near],[left+dx,near+dz],[right+dx,near+dz],[right+dx,far+dz],[right,far],[left,far]
  ]};
}
const marketShadows=[];
for(const side of [-1,1]){
  for(const z of [.2,5.8]) marketShadows.push(castFootprint(side*8.6,z,.86,.94,4.22));
  for(const [z,width,levels] of row){
    const center=z+(side<0?.46:0);
    marketShadows.push(castFootprint(side*14.90,center,6.5,width,3.65+levels*2.65));
  }
}

function splitAtEdge(polygon,a,b) {
  const inside=[],outside=[];
  const distance=([x,z])=>(b[0]-a[0])*(z-a[1])-(b[1]-a[1])*(x-a[0]);
  let previous=polygon.at(-1), from=distance(previous);
  for(const current of polygon){
    const to=distance(current);
    if(from*to<0){
      const t=from/(from-to);
      const cut=previous.map((value,i)=>value+(current[i]-value)*t);
      inside.push(cut);outside.push(cut);
    }
    if(to>=0) inside.push(current);
    if(to<=0) outside.push(current);
    previous=current;from=to;
  }
  return {inside,outside};
}

function layMarketSurface(x0,z0,x1,z1,y,lit,shadow) {
  let open=[[[x0,z0],[x0,z1],[x1,z1],[x1,z0]]];
  const lay=(material,polygon)=>face(street,material,polygon.map(([x,z])=>[x,y,z]));
  for(const cast of marketShadows){
    if(x1<=cast.left || x0>=cast.right || z1<=cast.near || z0>=cast.far || lit===shadow)continue;
    const visible=[];
    for(let remaining of open){
      for(let i=0;i<cast.outline.length && remaining.length>=3;i++){
        const {inside,outside}=splitAtEdge(remaining,cast.outline[i],cast.outline[(i+1)%cast.outline.length]);
        if(outside.length>=3) visible.push(outside);
        remaining=inside;
      }
      if(remaining.length>=3)lay(shadow,remaining);
    }
    open=visible;
  }
  for(const polygon of open) lay(lit,polygon);
}

function marketFinish(material,shade) {
  const id=`market-${material}-${shade}`;
  if(materials[id])return id;
  const base=materials[material], t=shade/4;
  const sun=[1.20,1.14,1.01], sky=[.55,.64,.73];
  const rgb=sun.map((bright,channel)=>{
    const value=parseInt(base.color.slice(1+2*channel,3+2*channel),16);
    return Math.min(255,Math.round(value*(bright+(sky[channel]-bright)*t)));
  });
  materials[id]={...base,color:"#"+rgb.map(c=>c.toString(16).padStart(2,"0")).join("")};
  return id;
}

// The deck casts north-to-south across the route. Resolve its footprint on
// the road, curb, paint and paving before the renderer samples the street atlas.
// Splitting the long original faces also lets the renderer sample local occlusion.
function marketPaving(material,x0,z0,x1,z1,y) {
  const offset=(bridgeDeck.top-y)*afternoonSun[2]/afternoonSun[1];
  const near=bridgeDeck.south-offset, far=bridgeDeck.north-offset;
  const softEdge=.16;
  const cuts=[z0,...[near-softEdge,near,near+softEdge,far-softEdge,far,far+softEdge]
    .filter(z=>z>z0 && z<z1),z1];
  for(let i=1;i<cuts.length;i++){
    const midpoint=(cuts[i-1]+cuts[i])/2;
    const distance=Math.min(midpoint-near,far-midpoint);
    const shade=Math.round(4*Math.max(0,Math.min(1,.5+distance/(2*softEdge))));
    layMarketSurface(x0,cuts[i-1],x1,cuts[i],y,marketFinish(material,shade),
      marketFinish(material,Math.max(3,shade)));
  }
}

// The potter's forecourt replaces one stretch of the west footway. The sloping
// arrises give the existing sun real edges to graze. The original aggregate
// cell supplies grit at walking distance; only the coarser inclusions are mesh.
function pottersPavement() {
  const near=6.3, far=14.8, left=-11.5, right=-5.3;
  let seed=42169;
  function variation() {
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    return seed/4294967296;
  }
  const mineral=(color,metres,roughness,specular)=>({
    color,surface:{kind:"limestone",cell:0,metres,strength:.94,roughness,specular}
  });
  const pavers=[
    ["#8c928d","#999a8e","#b0a897"], ["#989d97","#a5a498","#bcb39e"],
    ["#92968f","#9fa193","#b5ad99"], ["#9aa29c","#a6a99a","#bcb7a4"]
  ];
  for(const [tone,shades] of pavers.entries()) {
    for(const [light,color] of shades.entries()) {
      materials[`potter-slab-${tone}-${light}`]=mineral(color,1.65,.79,.15);
    }
  }
  Object.assign(materials,{
    "potter-grout":mineral("#696e69",.95,.97,.02),
    "potter-seal":mineral("#484c4b",.68,.74,.18),
    "potter-repair":mineral("#666864",1.9,.92,.07),
    "potter-ochre":mineral("#afa076",1.15,.91,.06),
    "potter-quartz":{color:"#bcb8a6"}, "potter-grit":{color:"#777c76"},
    "potter-basalt":{color:"#50544f"}, "potter-chalk":{color:"#a09c8c"}
  });
  paving("potter-grout",left,near,right,far,.015);
  const rowDepth=.5, length=1.19;
  for(let row=0;row<17;row++) {
    const z=near+row*rowDepth;
    for(let x=left-(row%2)*length/2;x<right-.01;x+=length) {
      const x0=Math.max(x,left)+.006, x1=Math.min(x+length,right)-.006;
      if(x1-x0<.03) continue;
      const z0=z+.006, z1=z+rowDepth-.006;
      const height=.029+variation()*.002, bevel=.009+variation()*.006;
      const tone=Math.floor(variation()*pavers.length);
      // Warm bounce from the open street falls away underneath the shop eaves.
      const sky=(x0+x1)/2+9.9+(z-10)*.18;
      const light=sky<-.4 ? 0 : sky<1.25 ? 1 : 2;
      const surface=`potter-slab-${tone}-${light}`;
      const chip=.013+variation()*.035;
      const outline=[[x0,z0+chip],[x0,z1],[x1,z1],[x1,z0],[x0+chip,z0]];
      const inset=[[x0+bevel,z0+chip],[x0+bevel,z1-bevel],[x1-bevel,z1-bevel],
        [x1-bevel,z0+bevel],[x0+chip,z0+bevel]];
      const crown=inset.map(([px,pz])=>[px,height,pz]);
      face(street,surface,crown);
      for(let edge=0;edge<outline.length;edge++) {
        const next=(edge+1)%outline.length;
        face(street,surface,[[outline[edge][0],.018,outline[edge][1]],
          [outline[next][0],.018,outline[next][1]],crown[next],crown[edge]]);
      }
      for(let grain=0;grain<(x1-x0)*5;grain++) {
        const px=x0+.025+variation()*Math.max(0,x1-x0-.05);
        const pz=z0+.025+variation()*(z1-z0-.05), size=.007+variation()*.012;
        face(street,grain%3 ? "potter-grit" : "potter-quartz",
          [[px,height+.0008,pz],[px+.002,height+.0008,pz+size],[px+size*1.4,height+.0008,pz+size*.35]]);
      }
    }
  }

  // A saw-cut utility repair interrupts the laying pattern. Unequal margins
  // leave the bitumen seal exposed, with crushed dark and pale stone in the fill.
  const rows=[
    [8.78,-10.59,-9.22],[8.86,-10.72,-9.10],[9.02,-10.70,-8.98],
    [9.31,-10.74,-9.00],[9.48,-10.69,-8.95],[9.78,-10.73,-8.98],
    [10.06,-10.68,-8.94],[10.26,-10.66,-9.00],[10.31,-10.46,-9.12]
  ];
  for(let i=1;i<rows.length;i++) {
    const [z0,l0,r0]=rows[i-1], [z1,l1,r1]=rows[i];
    const strip=(id,y,a,b,c,d,first,last)=>face(street,id,[[a,y,first],[c,y,last],[d,y,last],[b,y,first]]);
    strip("potter-seal",.038,l0,r0,l1,r1,z0,z1);
    const first=z0+(i===1?.03:0), last=z1-(i===rows.length-1?.035:0);
    strip("potter-repair",.040,l0+.035,r0-.026,l1+.035,r1-.026,first,last);
    for(let n=0;n<(last-first)*175;n++) {
      const t=variation(), z=first+t*(last-first);
      const l=l0+(l1-l0)*t+.05, r=r0+(r1-r0)*t-.05;
      const x=l+variation()*(r-l), size=.007+.013*variation();
      face(street,n%4 ? "potter-basalt" : "potter-chalk",
        [[x,.0408,z],[x-size*.18,.0408,z+size],[x+size,.0408,z+size*.65]]);
    }
  }
  // Binder and exposed stone show through the old yellow stripe where wheels
  // cross the repair. The larger surviving paint flakes retain the shop's mark.
  for(let n=0;n<104;n++) {
    const z=8.85+variation()*1.40, x=-10.550+variation()*.081;
    const width=.004+variation()*.019, length=.008+variation()*.032;
    face(street,n%7 ? "potter-repair" : "potter-ochre",
      [[x,.044,z],[x-width*.18,.044,z+length],[x+width,.044,z+length*.74],[x+width*.84,.044,z+.002]]);
  }
}
paving("asphalt",-48,-48,-29,48,-.04);
marketPaving("asphalt",-29,-48,29,48,-.04);
paving("asphalt",29,-48,48,48,-.04);
for (const side of [-1,1]) {
  const l = side < 0 ? -11.5 : 5.3, r = side < 0 ? -5.3 : 11.5;
  if(side<0) {
    marketPaving("stone",l,-27,r,6.3,.025);
    pottersPavement();
    marketPaving("stone",l,14.8,r,27,.025);
  } else marketPaving("stone",l,-27,r,27,.025);
  marketPaving("curb",side*5.3-.13,-27,side*5.3+.13,27,.035);
  for (let z=-26;z<27;z+=1.7) {
    if(side>0 || z<6.29 || z>14.79) marketPaving("joint",l,z,r,z+.025,.032);
  }
  marketPaving("brass",side*7.6-.13,-25,side*7.6+.13,24,.04);
  for (let z=-23;z<=23;z+=4) {
    paving("drain",side*5.08-.12,z,side*5.08+.12,z+.62,-.024);
    for(let i=0;i<5;i++) paving("joint",side*5.08-.09,z+.08+i*.10,side*5.08+.09,z+.112+i*.10,-.018);
  }
}
for (let i=0;i<10;i++) marketPaving("stripe",-5+i*1.04,-8.3,-4.45+i*1.04,-5.9,-.025);
for (const z of [-21,-16,-12,10,15,20]) marketPaving("stripe",-.065,z,.065,z+2,-.024);
paving("patch",1.9,-18,4.7,-14.7,-.03);
for (let i=0;i<5;i++) paving("joint",2.05,-15.7+i*.09,2.7,-15.67+i*.09,-.022);

// The railway spans the street. Portal feet sit on the footways.
for (const x of [-8.6,8.6]) for (const z of [.2,5.8]) {
  box(viaduct,"foot",x,.14,z,1.20,.28,1.28);
  box(viaduct,"column",x,2.18,z,.86,4.08,.94);
  box(viaduct,"curb",x,4.16,z,1.18,.24,1.16);
  box(viaduct,"steelDark",x,4.44,z,1.45,.36,1.34);
  for(const y of [1.01,2.43,3.79]) {
    box(viaduct,"foot",x,y,z,.866,.021,.946);
    for(const dx of [-.22,.22])
      box(viaduct,"foot",x+dx,y+.17,z-.475,.041,.04,.013);
  }
}
box(viaduct,"column",0,5.34,3,61,.36,6.48);
for(const z of [-.18,6.18]) {
  box(viaduct,"steel",0,4.93,z,61,.65,.23);
  for(const y of [4.63,5.23]) box(viaduct,"beamEdge",0,y,z,61,.09,.39);
  for(let x=-29;x<30;x+=2.4) {
    box(viaduct,"beamEdge",x,4.92,z,.12,.54,.30);
    for(const h of [4.76,5.09]) box(viaduct,"mint",x,h,z-.16,.05,.05,.035);
  }
  for(let x=-29;x<=29;x+=2) box(viaduct,"steelDark",x,5.97,z,.075,1.0,.08);
  box(viaduct,"steelDark",0,6.39,z,60,.085,.08);
}
for(let x=-29;x<31;x+=2.4) box(viaduct,"steelDark",x,5.02,3,.16,.24,6.16);
// Lower flanges separate the joists from the slab in the view up from the
// crosswalk. Each support has a bed plate and a bolted triangular haunch.
for(const x of [-8.6,-4.3,0,4.3,8.6]) {
  box(viaduct,"ironWeb",x,4.87,3,.105,.47,6.28);
  box(viaduct,"bearingPlate",x,4.63,3,.32,.065,6.34);
}
for(const x of [-8.6,8.6]) for(const z of [.2,5.8]) {
  box(viaduct,"bearingPlate",x,4.27,z,1.14,.075,1.08);
  const intoRoad=-Math.sign(x);
  for(const dz of [-.38,.38]){
    const front=z+dz;
    face(viaduct,"ironWeb",[[x,4.29,front],[x+intoRoad*1.28,4.92,front],[x,4.92,front]]);
    strut(viaduct,"ironLip",[x,4.30,front],[x+intoRoad*1.28,4.92,front],.058,.055);
    for(const dx of [.16,.42,.68]) box(viaduct,"bearingPlate",x+intoRoad*dx,4.84,front-.016,.055,.055,.034);
  }
  // Damp at the concrete plinth and the narrow worn strip above it read
  // from pedestrian eye height without requiring a decal or another atlas.
  box(viaduct,"stepBed",x,.050,z,1.27,.036,1.34);
  box(viaduct,"stoneTread",x,.257,z,1.22,.035,1.30);
}
for(const z of [-.18,6.18]) for(const x of [-12,-6,0,6,12]){
  const front=z+(z<0?-.162:.162);
  box(viaduct,"ironWeb",x,4.92,front,.62,.54,.026);
  for(const dx of [-.22,.22]) for(const h of [4.76,5.08])
    box(viaduct,"ironLip",x+dx,h,front+(z<0?-.020:.020),.045,.045,.025);
}
for (const x of [-5.8,0,5.8]) box(viaduct,"paper",x,4.81,3,1.24,.09,.26);

// Original enamel lettering. These strokes spell the city name 東京 and TOKYO.
box(nameplate,"steelDark",0,4.76,-.38,4.48,1.56,.20);
box(nameplate,"ivory",0,4.76,-.495,4.34,1.43,.05);
box(nameplate,"steel",0,4.13,-.527,4.32,.115,.023);
function strokes(paths,centerX,bottom,scale,width) {
  for(const path of paths) for(let i=1;i<path.length;i++) {
    const point=([x,y])=>[centerX+x*scale,bottom+y*scale,-.537];
    strut(nameplate,"ink",point(path[i-1]),point(path[i]),width,.016);
  }
}
const east = [
  [[-.5,.89],[.5,.89]],[[-.36,.70],[.36,.70],[.36,.31],[-.36,.31],[-.36,.70]],
  [[-.36,.5],[.36,.5]],[[0,1.03],[0,.01]],[[0,.35],[-.22,.16],[-.51,.03]],[[.03,.35],[.24,.16],[.51,.04]]
];
const capital = [
  [[-.05,1.05],[.035,.91]],[[-.5,.84],[.5,.84]],[[-.32,.68],[.32,.68],[.32,.40],[-.32,.40],[-.32,.68]],
  [[0,.38],[0,.02],[-.11,.02]],[[-.19,.29],[-.38,.07]],[[.19,.29],[.41,.07]]
];
strokes(east,-.54,4.49,.82,.048);
strokes(capital,.54,4.49,.82,.048);
const alphabet = {
  T:[[[-.34,.85],[.34,.85]],[[0,.85],[0,0]]],
  O:[[[-.21,0],[-.33,.13],[-.33,.72],[-.21,.85],[.21,.85],[.33,.72],[.33,.13],[.21,0],[-.21,0]]],
  K:[[[-.29,0],[-.29,.85]],[[.32,.85],[-.25,.43],[.34,0]]],
  Y:[[[-.33,.85],[0,.45],[.33,.85]],[[0,.45],[0,0]]]
};
[..."TOKYO"].forEach((c,i)=>strokes(alphabet[c],(i-2)*.28,4.23,.25,.022));

// Narrow, individually fitted shop bays stand in front of taller blocks.
// Displays face into the public footway. The shop walls line its outer edge.
function vessel(x,y,z,radius,height,material) {
  const levels=[[0,.56],[.07,.60],[.29,.98],[.83,1],[1,1.12]];
  const point=([level,r],i)=>[x+radius*r*Math.cos(i*Math.PI/4),
    y+height*level,z+radius*r*Math.sin(i*Math.PI/4)];
  for(let j=1;j<levels.length;j++) for(let i=0;i<8;i++) {
    face(shops,material,[point(levels[j-1],i),point(levels[j],i),
      point(levels[j],i+1),point(levels[j-1],i+1)]);
  }
  const lip = [1,1.12], inner = [.945,.80];
  for (let i=0;i<8;i++) {
    face(shops,"slip",[point(lip,i),point(inner,i),point(inner,i+1),point(lip,i+1)]);
  }
  face(shops,"charcoal",Array.from({length:8},(_,i)=>point(inner,8-i)));
}

// A single rain trace rests against the east shop's stone riser. Its outline
// is fixed in the asphalt plane. The reflecting door faces come from the
// same boxes as the visible door, including the narrow rails and metal latch.
const wetThreshold={height:-.038, sections:[], sources:[]};

function layThresholdWater(center,south) {
  // Measured from the south wall. The back margin meets the foot of the step.
  const profile=[
    [-1.22,-.85,-.81],[-1.10,-.96,-.76],[-.94,-.99,-.73],
    [-.79,-1.21,-.70],[-.55,-1.27,-.69],[-.34,-1.41,-.67],
    [-.12,-1.38,-.69],[.13,-1.45,-.67],[.37,-1.35,-.68],
    [.52,-1.32,-.70],[.71,-1.12,-.71],[.92,-1.10,-.72],
    [1.08,-.95,-.74],[1.19,-.88,-.85]
  ];
  const point=([x,near,far],fraction)=>[center+x,south+near+(far-near)*fraction];
  for(let i=1;i<profile.length;i++) {
    const a=profile[i-1], b=profile[i];
    const section=(low,high)=>[point(a,low),point(b,low),point(b,high),point(a,high)];
    wetThreshold.sections.push({body:section(.06,.94),edges:[section(0,.06),section(.94,1)]});
  }
}

function thresholdReflection(camera,eye) {
  const water=wetThreshold.height;
  if(camera.z>=7 || camera.z< -10 || Math.abs(camera.x-14.89)>15 || eye<=water)return [];
  if(wetThreshold.last?.x===camera.x && wetThreshold.last.z===camera.z && wetThreshold.last.eye===eye)
    return wetThreshold.last.faces;
  const faces=[];
  const layer=(outline,h,color,opacity)=>({
    points:outline.map(([x,z])=>[x,h,z]),color,opacity
  });
  const distance=Math.hypot(camera.x-14.89,camera.z-6.32,eye-water);
  const grazing=1-(eye-water)/distance;
  for(const {body,edges} of wetThreshold.sections) {
    for(const edge of edges)faces.push(layer(edge,water,[49,58,57],.26));
    faces.push(layer(body,water,[62,82,87],.45+.19*grazing));
  }
  // Intersection of eye → mirrored door corner with the horizontal water
  // plane. Clipping each image to the fixed wet edge keeps the dry road dry.
  const project=(x,y,z)=>{
    const t=(eye-water)/(eye+y-2*water);
    return [camera.x+t*(x-camera.x),camera.z+t*(z-camera.z)];
  };
  for(const source of wetThreshold.sources){
    const {left,right,top,bottom,z,color}=source;
    const polygon=[project(left,top,z),project(right,top,z),project(right,bottom,z),project(left,bottom,z)];
    const minX=Math.min(...polygon.map(p=>p[0])), maxX=Math.max(...polygon.map(p=>p[0]));
    for(const {body} of wetThreshold.sections){
      if(maxX<=body[0][0] || minX>=body[1][0])continue;
      let visible=polygon;
      for(let edge=0;edge<4 && visible.length>=3;edge++)
        visible=splitAtEdge(visible,body[edge],body[(edge+1)%4]).inside;
      if(visible.length>=3)faces.push(layer(visible,water+.0008,color,.29+.37*grazing));
    }
  }
  wetThreshold.last={x:camera.x,z:camera.z,eye,faces};
  return faces;
}

// The blank south end of each corner shop opens into a 1.24 m vestibule.
// This section uses distance out from the display front and distance in from
// the street-facing gable. The market, sliding door and tiled sill stay separate.
function shopReturn(side, south, plaster, variant) {
  const width=2.46, center=3.24, inset=1.24;
  const x=out=>side*(11.65+out);
  const wetDoor=side===1 && variant===4;
  if(wetDoor)layThresholdWater(x(center),south);
  const block=(mat,out,y,depth,w,h,d)=>{
    box(shops,mat,x(out),y,south+depth,w,h,d);
    if(wetDoor && depth>0 && y>.2){
      const hex=materials[mat].color;
      wetThreshold.sources.push({left:x(out)-w/2,right:x(out)+w/2,
        top:y+h/2,bottom:y-h/2,z:south+depth-d/2,
        color:[1,3,5].map(start=>parseInt(hex.slice(start,start+2),16))});
    }
  };
  // Fill the two solid wings and the lintel around the cut in the building.
  for(const [a,b] of [[1.32,center-width/2],[center+width/2,6.50]]){
    block(plaster,(a+b)/2,1.52,inset/2,b-a,3.04,inset);
    block("stepBed",(a+b)/2,.19,-.025,b-a,.38,.06);
  }
  block(plaster,center,2.79,inset/2,width,.50,inset);
  block("cedarDark",center,2.47,.61,width,.09,1.25);
  for(const sign of [-1,1]){
    const jamb=center+sign*(width/2-.038);
    block("cedarDark",jamb,1.30,.63,.076,2.37,1.20);
    block("cedarEnd",jamb,1.31,.020,.10,2.38,.09);
    block("bearingPlate",jamb,.18,.018,.14,.22,.12);
  }

  // Narrow vestibules catch reflected light from the open street. One has
  // paper sliders and a short curtain, the other a ribbed timber/glass door.
  const paperShop=side<0;
  block("revealShadow",center,1.30,1.20,width-.13,2.36,.052);
  for(const sign of [-1,1]) {
    const sash=center+sign*.535;
    block("cedarDark",sash,1.26,1.145,1.06,2.24,.072);
    block(paperShop?"paperDoor":"doorGlass",sash,1.54,1.094,.89,1.40,.018);
    block("cedarEnd",sash,.50,1.094,.87,.63,.026);
    for(const y of [1.18,1.69,2.14]) block("cedarDark",sash,y,1.075,.91,.032,.020);
    if(paperShop) block("cedarDark",sash,1.54,1.063,.030,1.41,.024);
    else for(const dx of [-.29,-.14,0,.14,.29]) block("doorGrain",sash+dx,.50,1.065,.028,.62,.033);
    block("latch",center+sign*.115,1.06,1.025,.035,.21,.054);
  }
  // Warm recess lamp and its opening are physically behind the rail.
  block("cedarDark",center,2.38,.94,.55,.12,.20);
  block("lamp",center,2.313,.94,.46,.018,.14);
  block("stepBed",center,.055,.29,width+.18,.085,1.90);
  block("stoneTread",center,.103,.285,width+.20,.058,1.87);
  block("stepNose",center,.120,-.647,width+.17,.026,.046);
  for(let i=0;i<6;i++){
    const out=center-width/2+(i+.5)*width/6;
    block(i%3===0?"terrazzo":"stoneTread",out,.141,.34,width/6-.013,.023,1.55);
  }
  block("cedarEnd",center,.165,1.04,width-.12,.046,.18);
  block("bearingPlate",center,2.65,-.26,width+.46,.094,.69);
  block("ironLip",center,2.70,-.59,width+.49,.046,.045);
  for(const sign of [-1,1]) strut(shops,"ironWeb",
    [x(center+sign*1.18),2.36,south-.01],[x(center+sign*1.18),2.64,south-.55],.042);
  if(paperShop){
    for(const sign of [-1,1]){
      const out=center+sign*.51, edge=variant%2===0?1.95:2.03;
      face(shops,"indigo",[[x(out-.48),2.48,south+.13],[x(out-.46),edge,south+.095],
        [x(out+.45),edge-.035,south+.13],[x(out+.48),2.48,south+.13]]);
    }
  } else {
    block("cedarEnd",center+1.45,1.48,-.09,.26,.53,.075);
    for(let row=0;row<3;row++) block("paperDoor",center+1.45,1.60-row*.105,-.135,.13,.019,.012);
  }
}

function shopBay(side,z,width,levels,finish,awning,variant) {
  const frontage = 11.65;
  const xAt = projection => side*(frontage-projection);
  function piece(color,projection,y,offset,depth,height,length) {
    box(shops,color,xAt(projection),y,z+offset,depth,height,length);
  }
  const height = 3.65+levels*2.65;
  // The shopfront is a glazed recess. The back, reveals, shelving and front
  // mullions sit on distinct planes, creating parallax as the player walks.
  piece(finish,-3.25,(height+3.04)/2,0,6.5,height-3.04,width);
  const cornerEntry=z>-9 && z<12;
  if(cornerEntry){
    piece(finish,-3.91,1.52,.62,5.18,3.04,width-1.24);
    shopReturn(side,z-width/2,finish,variant);
  } else piece(finish,-3.91,1.52,0,5.18,3.04,width);
  for (const end of [-1,1]) piece(finish,-.64,1.51,end*(width/2-.10),1.38,3.02,.20);
  piece("wood",-.63,.33,0,1.44,.66,width-.18);
  piece("wood",-.62,2.88,0,1.44,.31,width-.18);
  const printShop=variant%3===2;
  piece(printShop?"screen":"cream",-1.27,1.66,0,.07,2.12,width-.33);
  if(z<8 || z>13) {
    // A pale reveal nearest the open street and a shaded head above the
    // shelving give these bays readable depth even before their stock resolves.
    for(const end of [-1,1]){
      piece("cedarDark",-.77,1.61,end*(width/2-.19),.97,2.14,.06);
      piece("cedarEnd",-.12,1.60,end*(width/2-.18),.24,2.17,.078);
    }
    piece("cedarDark",-.66,2.62,0,1.23,.10,width-.24);
    piece("stoneTread",.23,.076,0,.70,.089,width-.12);
    piece("stepNose",.577,.094,0,.034,.031,width-.18);
    piece("stepBed",.595,.035,0,.10,.028,width-.16);
  }
  if (printShop) {
    for (const end of [-1,1]) {
      const offset=end*width*.23;
      piece("charcoal",-1.14,2.27,offset,.12,.07,width*.38);
      for (let sheet=0;sheet<3;sheet++) {
        const centre=offset+(sheet-1)*.42;
        piece(sheet===1?"linen":"vellum",-1.08,1.88,centre,.025,.70,.38);
        piece(sheet===1?"ink":"enamel",-1.058,1.92,centre,.012,.23,.26);
        piece("slip",-1.05,1.80,centre+.032,.012,.05,.16);
      }
    }
  }
  piece("wood",.08,1.58,0,.14,2.06,.10);
  piece("glassLight",.09,2.62,0,.033,.19,width-.28);
  piece("wood",.10,2.50,0,.085,.048,width-.20);
  for (const sign of [-1,1]) {
    const counter=sign*width*.25;
    piece("ink",-.95,1.02,counter,.49,.67,width*.39);
    piece("wood",-.68,1.24,counter,.61,.082,width*.39);
    piece("trim",-.43,.71,counter,.72,.072,width*.40);
    piece("paper",-.76,2.69,counter,.31,.065,width*.27);
    if (variant%3===1) {
      for(const y of [1.58,2.04])
        piece("wood",-1.06,y,counter,.30,.043,width*.37);
      for(let row=0;row<2;row++) for(let i=0;i<5;i++) {
        const off=counter+(i-2)*.255;
        piece(["sandClay","ivory","glaze"][(i+row)%3],-.99,1.77+.46*row,off,.15,.31,.19);
        piece("cream",-.90,1.75+.46*row,off,.034,.071,.15);
      }
    } else if (printShop) {
      for (let i=0;i<4;i++) {
        const offset=counter+(i-1.5)*.33;
        piece("paper",-.60,1.32,offset,.34,.077,.27);
        piece(i%2?"enamel":"vermilion",-.60,1.365,offset,.25,.011,.19);
      }
    } else {
      for(let i=0;i<4;i++)
        vessel(xAt(-.61),1.29,z+counter+(i-1.5)*.31,.105+.015*(i%2),
          .19+.09*((variant+i)%3),i%2?"glaze":"sandClay");
      piece("wood",-1.04,1.84,counter,.34,.057,width*.36);
      for(const offset of [-.34,.12,.42])
        vessel(xAt(-1.04),1.875,z+counter+offset,.128,.24,"ivory");
    }
    for(const offset of [-.36,.33]) {
      vessel(xAt(-.23),.76,z+counter+offset,.142,.17,variant%2?"glaze":"sandClay");
      piece("ivory",.032,.755,counter+offset+.13,.026,.091,.124);
    }
    for(let bar=0;bar<2;bar++) piece("wood",.14,1.57,sign*(.46+bar*width*.24),.085,2.0,.052);
  }
  if (side<0 && variant===3) {
    // One enamel pendant lights the pottery counter. Its warm reflection sits
    // on the glazing in front of the shaded shelf, leaving the rest transparent.
    const offset=-width*.34, centre=xAt(-.48), height=2.15;
    piece("charcoal",-.48,2.54,offset,.032,.56,.032);
    const rim=(radius,y,i)=>[centre+radius*Math.cos(i*Math.PI/6),y,z+offset+radius*Math.sin(i*Math.PI/6)];
    for(let i=0;i<12;i++) {
      face(shops,"enamel",[rim(.072,height+.21,i),rim(.32,height,i),rim(.32,height,i+1),rim(.072,height+.21,i+1)]);
      face(shops,"lamp",[rim(.32,height,i),rim(.24,height+.025,i),rim(.24,height+.025,i+1),rim(.32,height,i+1)]);
    }
    piece("lamp",-.48,2.10,offset,.12,.15,.12);
    for(const [along,length] of [[.18,.39],[.25,.16]]) {
      strut(shops,"reflection",[xAt(.115),1.86,z+offset+along],[xAt(.115),1.86+length,z+offset+along+.11],.018,.008);
    }
    piece("slip",-.59,1.291,offset,.37,.012,.74);
  }
  piece(awning,.42,2.94,0,1.10,.15,width+.10);
  for(let panel=0;panel<5;panel++) {
    const start=-width*.47+panel*width*.19;
    const hem=2.4+(panel===1||panel===3?.09:0);
    face(shops,awning,[[xAt(.93),2.87,z+start],[xAt(.95),hem,z+start+.025],
      [xAt(.94),hem-.04,z+start+width*.168],[xAt(.93),2.87,z+start+width*.174]]);
  }
  for (let level=0;level<levels;level++) {
    const y=4.48+level*2.65;
    piece("tile",.07,y-.79,0,.20,.13,width+.16);
    for(const offset of [-width*.235,width*.235]) {
      piece("ink",.041,y,offset,.10,1.52,width*.35);
      for(const pane of [-1,1])
        piece(pane===1?"glass":"glassLight",.105,y,offset+pane*width*.080,.028,1.36,width*.15);
      piece("cream",.24,y-.73,offset,.44,.10,width*.38);
    }
  }
  piece("roof",-.15,height+.09,0,.64,.18,width+.12);
  piece("joint",-2.4,height+.57,.4,1.38,.96,1.68);
  for(let line=0;line<5;line++) piece("roof",-1.69,height+.26+.13*line,.4,.035,.043,1.27);
  if(variant%2===0) {
    piece("steelDark",.71,3.64,width*.39,1.4,.075,.08);
    piece("ivory",1.23,3.16,width*.39,.46,.87,.12);
    piece(awning,1.23,2.84,width*.39,.48,.10,.14);
  }
  if(variant%3===0) {
    for(let i=0;i<3;i++){
      const off=width*.21+(i-1)*.36;
      piece("wood",.51,.54,off,.49,.49,.33);
      for(let j=0;j<3;j++) piece("sandClay",.51,.38+j*.14,off,.51,.038,.35);
      for(const along of [-.066,.066]) vessel(xAt(.50),.785,z+off+along,.076,.116,"persimmon");
    }
  }
}
for(const side of [-1,1]) row.forEach(([z,w,n,mat,cloth],i)=>
  shopBay(side,z+(side<0?.46:0),w,n,mat,side>0?cloth:["steel","indigo","vermilion"][i%3],i+(side>0?1:0)));

// Folded paper lantern bodies catch different amounts of light on each rib.
function lantern(x,y,z) {
  const sections=[[-.35,.12],[-.27,.206],[-.12,.246],[.15,.25],[.29,.198],[.35,.12]];
  const point=([dy,r],a)=>[x+r*Math.cos(a),y+dy,z+r*Math.sin(a)];
  for(let j=1;j<sections.length;j++) for(let i=0;i<12;i++) {
    const a=i*Math.PI/6,b=(i+1)*Math.PI/6;
    face(shops,j%2?"vermilion":"rim",[point(sections[j-1],a),point(sections[j],a),
      point(sections[j],b),point(sections[j-1],b)]);
  }
  for(const dy of [-.37,.37]) box(shops,"ink",x,y+dy,z,.24,.075,.24);
}
for(const [x,z] of [[-10.48,-7.6],[10.48,-12.4],[-10.48,10.4],[10.48,16.8]]) {
  lantern(x,2.08,z);
  strut(shops,"wood",[x,2.49,z],[x,2.91,z],.044);
}

// Facade-mounted brackets keep the drooping service wires above the walkway.
for(const side of [-1,1]) {
  for(const z of [-19,-8,9,21]) strut(shops,"roof",[11.63*side,5.22,z],[9.76*side,5.48,z],.075);
  for(const dx of [0,.22]) for(const [start,end] of [[-19,-8],[-8,9],[9,21]]) {
    const pt=i=>[(9.76+dx)*side,5.49-.62*Math.sin(i*Math.PI/8),start+(end-start)*i/8];
    for(let i=0;i<8;i++) strut(shops,"ink",pt(i),pt(i+1),.018);
  }
}

// An unbranded commuter train crosses the long skyline behind the nameplate.
for(let coach=0;coach<3;coach++) {
  const cx=-14.5+coach*10.4;
  box(viaduct,"railCar",cx,6.79,2.78,10.05,2.41,2.68);
  box(viaduct,"roof",cx,8.02,2.78,9.97,.16,2.63);
  for(const z of [1.425,4.135]) {
    box(viaduct,"steel",cx,6.31,z,10.0,.26,.044);
    for(let i=0;i<9;i++) {
      const x=cx-4.42+i*1.11;
      box(viaduct,"glassShade",x,7.08,z, i%4===0?.57:.85,.84,.057);
      if(i%4===0) box(viaduct,"joint",x-.45,6.89,z,.034,1.64,.072);
    }
  }
  for(const x of [cx-2.7,cx+2.7]) box(viaduct,"column",x,8.23,2.78,1.76,.30,1.12);
}

// The skyline is original massing, with rooftop setbacks, vents and pale glazing.
for(const side of [-1,1]) for(let i=0;i<10;i++) {
  if(side===1 && i===5) continue; // The cross street passes beneath the railway here.
  const x=side*(21+(i%3)*3), z=-39+i*8.7;
  const h=9+((i*7+(side>0?3:0))%13), w=4.8+(i%3)*.9;
  box(skyline,i%2?"skyFar":"skyNear",x,h/2,z,w,h,5.7);
  box(skyline,"skyFar",x+.45,h+1.15,z+.38,w*.64,2.3,3.8);
  for(let level=4;level<h-1;level+=2.65)
    box(skyline,"glass",x-side*(w*.5+.012),level,z,.055,.64,4.50);
}
for(const sign of [-1,1]) for(let i=0;i<13;i++) {
  if(sign===1 && (i===6 || i===7)) continue; // Leave the north street open at ground level.
  const x=-40+i*6.5, z=sign*(38+(i%2)*5), h=8+(i*5%13);
  box(skyline,i%3?"skyFar":"skyNear",x,h/2,z,5.85,h,5.12);
  if(i%2===0) box(skyline,"roof",x+.45,h+.64,z,2.3,1.28,1.9);
  for(let y=3.0;y<h-1;y+=2.9)
    box(skyline,"glass",x,y,z-sign*2.58,4.41,.53,.05);
}

// Street-facing elevations are fitted on the two faces visible from the
// railway. The window recess, sill and balcony slab occupy different planes.
function elevation(x,z,outX,outZ,width,height,variant) {
  const place=(material,along,y,depth,length,h,thickness)=>{
    if (thickness<=.22) {
      const front=depth+thickness/2;
      const corner=(u,v)=>[x+outZ*(along+u)+outX*front,y+v,z-outX*(along+u)+outZ*front];
      face(skyline,material,[corner(-length/2,-h/2),corner(length/2,-h/2),corner(length/2,h/2),corner(-length/2,h/2)]);
      return;
    }
    box(skyline,material,x+outZ*along+outX*depth,y,z-outX*along+outZ*depth,
      outX?thickness:length,h,outX?length:thickness);
  };
  place("stucco",0,1.14,.04,width,2.28,.10);
  place("door",-width*.22,1.09,.107,width*.27,2.08,.07);
  place("sill",-width*.22,2.24,.25,width*.35,.12,.52);
  place("charcoal",width*.19,1.16,.115,width*.37,1.48,.08);
  place("blind",width*.19,1.18,.17,width*.34,1.32,.06);
  for(let i=0;i<4;i++) place("screen",width*.19,.72+i*.27,.207,width*.34,.038,.021);
  for(let y=3.38,floor=0;y<height-.62;y+=2.77,floor++) {
    place("siding",0,y-.87,.10,width,.20,.22);
    const balcony=(floor+variant)%3===0;
    for(let col=0;col<3;col++) {
      const offset=(col-1)*width*.29;
      place("sill",offset,y,.08,width*.23,1.35,.16);
      place((col+floor+variant)%4?"farPane":"blind",offset,y+.02,.18,width*.193,1.13,.05);
      place("shadePane",offset-width*.045,y+.02,.215,width*.078,1.13,.028);
    }
    place("coping",0,y-.67,balcony?.37:.18,width*.94,.095,balcony?.66:.33);
    if(balcony) {
      place("sill",0,y-.28,.60,width*.88,.075,.075);
      for(const p of [-.42,-.14,.14,.42]) place("sill",width*p,y-.49,.60,.043,.41,.055);
    }
  }
  place("coping",0,height-.14,.13,width+.16,.23,.29);
}

for(const side of [-1,1]) for(let i=0;i<10;i++) {
  if(side===1 && i===5) continue;
  const x=side*(21+(i%3)*3), z=-39+i*8.7;
  const h=9+((i*7+(side>0?3:0))%13), w=4.8+(i%3)*.9;
  elevation(x-side*w/2,z,-side,0,5.7,h,i);
  elevation(x,z+(z<4?2.85:-2.85),0,z<4?1:-1,w,h,i+1);
}
for(const side of [-1,1]) for(let i=1;i<12;i++) {
  if(side===1 && (i===6 || i===7)) continue;
  const x=-40+i*6.5, z=side*(38+(i%2)*5), h=8+i*5%13;
  elevation(x,z-side*2.56,0,-side,5.85,h,i);
}
// A second roofline is visible through gaps in the nearer row.
for(const sign of [-1,1]) for(const [x,z,h,width] of [[-13,53,24,8],[5,57,29,7],[19,56,22,9]]) {
  if(sign===1 && x===5) continue;
  box(skyline,"skyFar",x,h/2,sign*z,width,h,6);
  box(skyline,"siding",x+.65,h+1.2,sign*z,width*.69,2.4,4.8);
  for(let y=7;y<h-1;y+=3.6)box(skyline,"farPane",x,y,sign*(z-3.03),width*.73,.58,.08);
}

// The northern shop row opens onto a cross street. A narrower road continues
// between two occupied corners and turns to the east beyond the next block.
paving("sunlitRoad",-5.1,25,9.1,80,-.031);
paving("sunlitRoad",-27,28.7,35,34.4,-.027);
for(const [left,right] of [[-5.3,-3.6],[7.55,9.35]]) {
  for(const [near,far] of [[24.95,28.7],[34.4,63.4],[68.4,78.5]]) {
    paving("stone",left,near,right,far,.018);
    const curb=left<0?right:left;
    box(street,"curb",curb,.045,(near+far)/2,.17,.09,far-near);
  }
}
for(let x=-3.05;x<7.2;x+=1.03) paving("stripe",x,26.6,x+.49,28.18,-.012);
for(const z of [37,43.5,50.7,57.6,72]) paving("stripe",1.66,z,1.79,z+1.9,-.012);
paving("alleyFloor",-3.6,63.4,23,68.4,-.022);

// The first passage branches off the playable lane at z=3. Both existing
// railway piers stand clear of the 3.3 m road between their bases.
paving("alleyFloor",5.25,1.35,39,4.65,.048);
for(const z of [1.40,4.52]) {
  paving("curb",9.3,z,20.4,z+.085,.051);
  paving("stone",27.9,z,38.5,z+.20,.051);
}
paving("sunlitRoad",30.6,1.35,46,4.65,.051);

// Small corner buildings face the receding street. Setbacks and different
// rooflines let daylight through the side roads at z=31 and z=66.
function cornerHouse(x,z,width,depth,height,wall,blind,side) {
  const front=x-side*width/2;
  box(skyline,wall,x,height/2,z,width,height,depth);
  box(skyline,"coping",x,height+.07,z,width+.22,.14,depth+.19);
  box(skyline,"sill",front-side*.06,1.48,z,.16,2.64,depth*.76);
  box(skyline,"shadePane",front-side*.16,1.46,z,.055,2.24,depth*.70);
  for(const end of [-1,0,1]) {
    box(skyline,"coping",front-side*.22,1.46,z+end*depth*.285,.10,2.34,.075);
  }
  box(skyline,blind,front-side*.47,2.91,z,.94,.16,depth*.85);
  box(skyline,blind,front-side*.91,2.75,z,.055,.33,depth*.85);
  for(let y=4.25;y<height-.44;y+=2.65) {
    for(const offset of [-.31,0,.31]) {
      box(skyline,"farPane",front-side*.035,y,z+depth*offset,.085,1.27,depth*.19);
      box(skyline,"sill",front-side*.13,y-.65,z+depth*offset,.29,.10,depth*.21);
    }
    // The street-facing end wall is visible through the north opening.
    const near=z-depth/2-.05;
    box(skyline,"shadePane",x,y,near,width*.71,1.19,.105);
    for(const bar of [-.18,.18]) box(skyline,wall,x+bar*width,y,near-.061,.087,1.2,.04);
  }
}
cornerHouse(-7,47,6.2,7.4,7.4,"plaster","indigo",-1);
cornerHouse(11.4,49.2,5.9,8.6,10.4,"tile","steel",1);
cornerHouse(-8.8,58,8.2,7.7,12.8,"siding","roof",-1);
cornerHouse(12.1,59.1,5.4,7.1,6.8,"brick","vermilion",1);
cornerHouse(-7.4,75.3,6.2,8.6,9.4,"slate","steel",-1);
cornerHouse(12.6,76.0,7.8,9.6,12.9,"stucco","roof",1);
box(skyline,"skyFar",-12,9.4,88,12,18.8,8);
box(skyline,"skyFar",15,12.1,94,12.5,24.2,10);

// A small three-aspect signal and its side-facing companion mark the actual
// crossing. Both are attached to one mast on the far pavement.
const mastX=7.97, mastZ=34.9;
box(skyline,"joint",mastX,2.65,mastZ,.13,5.3,.13);
strut(skyline,"joint",[mastX,5.14,mastZ],[3.1,5.29,mastZ],.10);
box(skyline,"charcoal",3.65,4.96,mastZ,1.38,.51,.33);
for(let lamp=0;lamp<3;lamp++) {
  const x=3.21+lamp*.44;
  face(skyline,lamp===0?"signalGreen":"signalOff",Array.from({length:12},(_,i)=>{
    const angle=-i*Math.PI/6;
    return [x+.155*Math.cos(angle),4.96+.155*Math.sin(angle),mastZ-.172];
  }));
  box(skyline,"roof",x,5.123,mastZ-.20,.37,.045,.26);
}
box(skyline,"steelDark",mastX+.11,3.94,mastZ,.30,.54,.88);
for(const [x,z,h] of [[-4.5,36.7,7.1],[8.3,54.2,7.6],[-4.6,70.1,7.2]]) {
  box(skyline,"sill",x,h/2,z,.12,h,.12);
  box(skyline,"sill",x,h-.29,z,1.44,.10,.10);
}
for(const [x1,z1,h1,x2,z2,h2] of [[-4.5,36.7,7.1,8.3,54.2,7.6],[8.3,54.2,7.6,-4.6,70.1,7.2]]) {
  for(const offset of [-.36,.30]) {
    const wire=t=>[x1+(x2-x1)*t+offset,h1+(h2-h1)*t-.66*Math.sin(t*Math.PI),z1+(z2-z1)*t];
    for(let i=0;i<6;i++) strut(skyline,"joint",wire(i/6),wire((i+1)/6),.024);
  }
}

const parts=[street,viaduct,nameplate,shops,skyline];
wetThreshold.sources.sort((a,b)=>b.z-a.z);
export const worldScene={
  materials,surfaceAtlas:{url:new URL("./street-surfaces.webp",import.meta.url).href},
  meshes:parts,instances:[...parts.map(part=>instance(part.id,0,0,0)),instance(nameplate.id,0,0,6,Math.PI)],
  viewFaces:thresholdReflection,
  lighting:{direction:afternoonSun,color:"#ffe5bf",ambient:"#cddce5"}
};
