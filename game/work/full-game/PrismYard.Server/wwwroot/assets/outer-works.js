import {face,instance,mesh} from "./depot/geometry.js";

// The local +Z face always looks into the district. Every viewpoint is
// in front of these buildings, so their backs need no triangles. Flat
// inlays use the same materials as the equipment on the playable side.
const steel="flSteel",iron="flIron",carbon="flRubber",glass="flGlass",copper="flCopper",
  paint="flPaintSteel",stone="flConcrete",ivory="flPlaster",red="flLamp",lit="flGlow",
  gold="flSignal",jade="flGlazedJade",leaf="flLeaf",mist="flGlazedMist",snow="flFrost";
const tau=Math.PI*2;

function workshop(m){
  const panel=(mat,z,points)=>face(m,mat,points.map(([u,v])=>[u,v,z]));
  const rect=(mat,x,b,z,w,h)=>panel(mat,z,[[x-w/2,b],[x+w/2,b],[x+w/2,b+h],[x-w/2,b+h]]);
  function band(mat,z,x,y,r,s,a,b){
    const p=(t,d)=>[x+d*Math.cos(t),y+d*Math.sin(t)];
    panel(mat,z,[p(a,r),p(a,s),p(b,s),p(b,r)]);
  }
  function brace(mat,z,x1,y1,x2,y2,width){
    const k=width*.5/Math.hypot(x2-x1,y2-y1),u=(y1-y2)*k,v=(x2-x1)*k;
    panel(mat,z,[[x1-u,y1-v],[x2-u,y2-v],[x2+u,y2+v],[x1+u,y1+v]]);
  }
  function block(mat,x,y,z,w,h,d,roof=mat){
    const l=x-w/2,r=x+w/2,t=y+h,q=z-d;
    rect(mat,x,y,z,w,h);
    face(m,mat,[[l,y,q],[l,y,z],[l,t,z],[l,t,q]]);
    face(m,mat,[[r,y,z],[r,y,q],[r,t,q],[r,t,z]]);
    if(roof)face(m,roof,[[l,t,z],[r,t,z],[r,t,q],[l,t,q]]);
    if(y>0)face(m,mat,[[l,y,q],[r,y,q],[r,y,z],[l,y,z]]);
  }
  // Use a closed profile so the shoulder still reads from either corner of the map.
  function vessel(x,z,rings){
    const point=([y,r],i)=>[x+r*Math.cos(i*tau/12),y,z+r*Math.sin(i*tau/12)];
    for(let i=0;i<12;i++){
      for(let k=1;k<rings.length;k++){
        const a=rings[k-1],b=rings[k];
        face(m,b[2],[point(a,i),point(b,i),point(b,i+1),point(a,i+1)]);
      }
    }
  }
  return {panel,rect,band,brace,block,vessel};
}

function saltElevator({block,rect,vessel,brace}){
  block(iron,-2,-2,-3,41,5,10);
  for(const [x,h] of [[-12,13],[-4,15],[4,11]]){
    vessel(x,-5,[[-1,3.4],[h-2,3.4,ivory],[h-1.2,3.55,paint],[h,3.4,steel],[h+2,.84,ivory]]);
    rect(iron,x,2,-1.53,1.42,h-5);
    rect(lit,x,2.28,-1.43,.48,h===15?3.4:6.1);
  }
  // The tower cap hides this roof from inside the play area.
  block(steel,16,-1,-2.7,6.1,22,6,null);
  for(let j=0;j<3;j++)rect(iron,14.3+j*1.71,0,-2.59,.96,15.73);
  block(iron,16,20.78,-1.68,7.26,1.07,7.53);
  rect(iron,14.07,21,-2,.24,3.52);
  rect(red,14.07,24.52,-2,.46,.46);
  block(carbon,-8,17.06,-4.1,10,.87,1.95);
  block(carbon,16,16.2,-1.9,7.1,3,7);
  rect(lit,16,17.3,-1.83,6.4,.52);
  brace(iron,0,-21,8,16,16,1.4);
  brace(copper,.08,-21,8.38,16,16.38,.35);
  for(let j=0;j<5;j++)brace(steel,.16,-16+j*6.5,0,-16+j*6.5,9+j*1.41,.48);
}

function saltCollector({block,rect,brace,panel},x,y){
  block(steel,x,-1,-3,1.25,y+1,1.3);
  block(iron,x,-1,-1,5.41,3.21,6.13);
  brace(iron,-.7,x-3,0,x,y,.66);
  for(let j=-3;j<(x===1?1:3);j++){
    const u=x+j*2.31,b=y+1-j*.42;
    panel(glass,0,[[u,b-5],[u+2.17,b-5.4],[u+2.17,b],[u,b+.4]]);
    for(const v of [1.04,2.17,3.3,4.43])brace(mist,.04,u,b-v,u+2.17,b-v-.4,.083);
  }
  brace(iron,.09,x-7,y-4,x+7,y-6.55,.41);
  rect(red,x,y-3,.2,.59,.58);
}

function saltCollectors(tools){
  saltCollector(tools,19,8);
}
function saltField(tools){
  saltCollector(tools,-19,10);
  // The middle collector is missing half its panels.
  saltCollector(tools,1,13);
}

function binderyStack({rect,block,brace,vessel}){
  // An octagonal manuscript vault beside the damaged wireless tower.
  block(stone,-4,-1,-4,33,6,10);
  block(paint,-4,4,-2,15,6,9);
  for(let i=0;i<7;i++){
    const x=-10+i*2;
    rect(iron,x,5,-1.92,1.24,4);
    rect(copper,x,8.71,-1.79,1.52,.28);
    rect(i===5?lit:gold,x,6,-1.84,.66,2.6);
  }
  block(iron,-4,9.8,-1.66,16,1,10);
  vessel(-4,-7,[[10.75,6.7],[11.61,6.82,paint],[13.94,5.84,copper],
    [15.43,4.23,copper],[16.54,1.3,paint],[17.4,.86,iron]]);
  block(iron,-4,17.32,-6,1.81,.57,2);
  block(iron,-4,17.7,-7,.26,1.96,.26);
  for(const x of [-17,-14,6,9]){
    block(paint,x,-1,-3.45,2.75,5.9,5);
    rect(iron,x,1.58,-3.37,1.49,2.46);
    rect(gold,x,2.24,-3.25,.812,1.23);
  }
  block(iron,-4,4.5,-1.43,33.66,.828,7);
  for(const u of [-12.04,4.04]){
    block(stone,u,-1,-.82,1.51,11.8,6);
    block(copper,u,10.65,-.7,2.02,1.14,6.12);
  }
  block(iron,12,-1,.9,7,3.62,6.2);
  for(const s of [-1,1])brace(iron,0,12+s*2.6,0,12+s*.64,16,.51);
  for(let i=0;i<5;i++){
    const d=i%2?1:-1,w=2.6-.39*i;
    brace(steel,.06,12-d*w,i*3.2,12+d*(w-.39),i*3.2+3.2,.29);
  }
  brace(carbon,.08,-12.05,11.63,1,11.05,.11);
  brace(carbon,.08,1,11.05,12,15.73,.11);
  brace(iron,0,12,16,14,19,.39);
  brace(iron,0,14,19,18,17.8,.32);
  rect(red,12,15.4,.12,1.38,.54);
}

function oldSpans({panel,rect,brace,band,block}){
  // The intact span carries a divided service track. The broken one
  // still has a cable hanging off its last hanger.
  for(const x of [-25,-7,11,29]){
    block(stone,x,-1,-1,3.2,12.4,5);
    block(iron,x,9.7,-.6,4.8,1.3,6);
  }
  for(const x of [-16,2]){
    for(let j=0;j<12;j++){
      const a=j*tau/24,b=(j+1)*tau/24;
      band(stone,-1.2,x,2.45,7.28,8.84,a,b);
      band(j%3===1?paint:iron,-1.11,x,2.45,7.46,7.89,a,b);
    }
    for(let i=-3;i<=3;i++){
      const y=2.45+Math.sqrt(8.6*8.6-i*i*4);
      if(y<10.92)rect(iron,x+i*2,y,-1.27,.39,11-y);
    }
  }
  block(iron,-7,11,-.25,40,1.34,6);
  block(paint,-7,12.35,-.34,40,.68,5);
  for(let j=0;j<9;j++){
    const x=-25+4*j;
    brace(steel,0,x,13,x+4,16,.34);
    brace(steel,0,x,16,x+4,13,.34);
  }
  rect(iron,-7,16,.04,37,.5);
  block(steel,-15.4,13,-2,14.8,3.93,3.72);
  rect(glass,-15.4,14.37,-1.93,14.5,1.86);
  for(let j=0;j<5;j++)rect(gold,-21.21+j*2.68,14.7,-1.78,1.96,1.17);
  rect(paint,-15.4,16.88,-1.89,14.65,.54);
  brace(iron,-.1,11,12,17,9,.95);
  brace(carbon,.08,16,9.09,15.6,4.44,.13);
  panel(red,.18,[[10.4,13],[11.8,13],[11.1,14.25]]);
}

function wetNursery({panel,rect,brace,band,block}){
  for(const [x,y,r,z] of [[-13,3.2,6.8,-4],[12,4,6.1,-5],[0,4.7,7.9,-1]]){
    block(jade,x,-1,z,2*r,y+1,8);
    block(iron,x,y-.39,z+.43,2*r+.66,.5,9);
    for(const v of [-1,1])rect(mist,x+v*r*.85,.2,z+.08,.32,y-.48);
    for(let i=0;i<12;i++){
      const a=i*tau/24,b=(i+1)*tau/24;
      band(i%3?glass:mist,z,x,y,.02,r,a,b);
      band(steel,z+.09,x,y,r-.39,r+.05,a,b);
      if(i%2===0)brace(iron,z+.13,x,y,x+r*Math.cos(a),y+r*Math.sin(a),.21);
    }
    for(const s of [-1,1]){
      rect(iron,x+s*r*.55,.5,z+.07,r*.54,y-1.2);
      rect(gold,x+s*r*.55,1,z+.18,r*.41,.42);
    }
  }
  for(const s of [-1,1]){
    panel(leaf,1,[[s*5,0],[s*17,7],[s*9,5]]);
    for(let j=0;j<5;j++){
      const x=s*(11.7+j*2.15),h=3.7+(j*3%5);
      brace(jade,1.54,x,0,x+s*.78,h,.23);
      brace(copper,1.56,x+s*.72,h-.54,x+s*1.06,h+1.25,.56);
      panel(leaf,1.58,[[x,0],[x-s*1.2,h*.8],[x-s*.18,h*.44]]);
    }
    brace(iron,1.18,s*7,0,s*16,6.25,.27);
  }
}

function coolingFarm({block,rect,brace,panel}){
  for(const [x,y,dir] of [[-15,14,-1],[1,16,1],[16,11,-1]]){
    block(steel,x,0,-4,1.33,y,2);
    for(let k=0;k<3;k++){
      if(x===13&&k===1)continue;
      const a=.5*dir+tau*k/3,c=Math.cos(a),s=Math.sin(a);
      const p=(u,v)=>[x+c*u-s*v,y+s*u+c*v];
      const r=y*.477;
      panel(iron,-1,[p(.43,-.43),p(1.66,-.96),p(r,.02),p(1.6,.68)]);
      panel(red,-.92,[p(.74*r,-.27),p(r,.02),p(.74*r,.2)]);
    }
    block(iron,x,y-.7,0,1.5,1.42,4.6);
    rect(lit,x,y-.21,.08,.47,.42);
    brace(jade,.12,x-4,0,x+3,1.1,.47);
  }
}

function winterKilns({vessel,block,rect,brace,band}){
  // Three cold fireboxes on a common retaining wall beyond the truck lane.
  const door="clayShutter",wire="clayWire";
  block(iron,0,-10,2,43,10,14);
  // Snow slabs cover the roofs of the wall sill, fireboxes and service hut.
  block(stone,0,-1.05,2.45,43,.95,1,null);
  block(snow,0,-.12,2.55,43,.22,3);
  for(let i=-4;i<=4;i++){
    rect(carbon,i*4.8,-6,2.06,4.39,4.6);
    rect(stone,i*4.8,-5.96,2.09,4.07,4.18);
    rect(steel,i*4.8,-3.29,2.16,4.07,.17);
  }
  for(const [x,h,r] of [[-12,11,3.58],[-4,14,4.25],[7,9,3.93]]){
    vessel(x,-5,[[-1,r],[h*.49,r,copper],[h*.52,r+.14,iron],[h*.69,r*.62,paint],
      [h*.73,r*.54,snow],[h*.75,1.19,steel],[h-.88,.95,iron],[h-.49,1.1,copper],
      [h,1.07,iron],[h+.35,1.14,snow]]);
    block(paint,x,-1,.1,5.42,6.1,3.4,null);
    block(steel,x,4.71,.26,5.87,.35,3.6);
    block(snow,x,5.04,.41,5.99,.34,3.8);
    for(let i=0;i<8;i++){
      const a=i*tau/16,b=(i+1)*tau/16;
      band(i%2?stone:copper,.23,x,2.01,1.36,1.86,a,b-.022);
      band(iron,.27,x,2.01,1.27,1.46,a,b);
    }
    rect(carbon,x,.12,.29,2.67,2.95);
    for(const u of [-1,1]){
      rect(iron,x+u*1.59,.12,.21,.34,2.18);
      rect(door,x+u*.624,.21,.32,1.16,2.73);
      rect(steel,x+u*.99,.25,.35,.115,2.65);
      for(const y of [.47,2.42])rect(steel,x+u*1.21,y,.37,.89,.23);
      for(let j=0;j<5;j++)rect(j%2?stone:copper,x+u*(2.36-.14*(j%2)),.7+j*.76,.16,.52,.18);
      brace(wire,.46,x+u*.66,1.81,x+u*.26,1.43,.14);
    }
    rect(steel,x,1.26,.39,2.99,.33);
    rect(carbon,x,1.02,.45,.72,.77);
    rect(wire,x,1.21,.49,.43,.32);
    rect(snow,x,.09,.62,3.4,.24);
    for(const y of [3.93,4.25])rect(carbon,x,y,.18,1.55,.14);
  }
  // A frost-covered service walk. Hang both severed leads from their insulators.
  block(iron,0,5.61,.52,32,.71,2.2);
  rect(snow,0,6.26,.62,32,.16);
  rect(steel,0,7.34,.71,32,.115);
  for(let x=-16;x<=16;x+=2)rect(steel,x,6.38,.72,.097,1);
  for(const x of [-15,1.48,12.5]){
    block(steel,x,0,1,1.05,9,2);
    for(let i=0;i<3;i++)rect(jade,x,8.43+i*.25,1.14,.83,.15);
    rect(snow,x,9.02,1.15,1.38,.22);
    rect(carbon,x,.42,1.1,.54,4.6);
  }
  for(const [a,b] of [[-15,1.48],[1.48,12.5]]){
    const mid=(a+b)*.5;
    for(const s of [-1,1]){
      const pole=s<0?a:b,clip=mid+s*1.75;
      rect(steel,clip,6.39,1.17,.16,1.85);
      rect(jade,clip,8.11,1.2,.46,.21);
      const bend=(pole+clip)/2;
      brace(carbon,1.26,pole,8.83,bend,8,.134);
      brace(carbon,1.26,bend,8,clip,8.21,.134);
      brace(carbon,1.26,clip,8.21,clip-.35*s,7.71,.14);
      brace(wire,1.28,clip-.35*s,7.71,clip-.37*s,7.47,.17);
    }
  }
  block(iron,15,-1,-1,8,4,5,null);
  block(snow,15,3,-.65,9,.58,6);
  for(let i=0;i<5;i++)rect(glass,12+i*1.36,.57,-.94,1.03,1.58);
}

function roofFurnace({block,rect,brace,panel}){
  // Kiln district roofs step upward over a continuous conveyor gallery.
  for(const [x,h,z] of [[-14,5,-3],[10,8,-5],[-2,11,0]]){
    block(steel,x,-1,z,9,h+1,8);
    block(iron,x,h-.37,z-.51,1.4,4.8,1.32);
    rect(red,x,h+3.68,z-.45,1.36,.31);
    for(let j=0;j<h/3;j++){
      const w=6.2-j*.61,b=3+j*2.77;
      panel(iron,z+.34,[[x-w,b+.96],[x-w+1.7,b+.09],[x+w-1.7,b+.09],[x+w,b+.96],[x+w-2,b+.55],[x-w+2,b+.55]]);
      panel(paint,z+.29,[[x-w+1,b+.32],[x+w-1,b+.32],[x+w-3,b+1.41],[x-w+3,b+1.41]]);
      rect(carbon,x,b-1.8,z+.12,7.64,1.62);
      for(const s of [-1,0,1])rect(s===0?lit:gold,x+s*2.15,b-1.52,z+.18,1.59,.84);
    }
  }
  block(iron,-2,-1,1,36,2.13,5);
  block(steel,-7,1,-2,19,.39,4);
  for(const s of [-1,1])brace(iron,.57,18+s*1.71,0,18+s*.23,15,.47);
  rect(iron,18,13.6,.64,4.52,1.24);
  rect(red,18,14.91,.69,.46,.7);
}

function sluice({block,rect,brace,panel}){
  for(const s of [-1,1]){
    const x=s*10;
    block(steel,x,-2,-1,4,14,6);
    rect(iron,x,1,-.86,2.2,9);
    rect(lit,x,2.4,-.78,.47,5.2);
    block(iron,x,11.25,.33,5.7,2.3,8);
    brace(iron,.49,x,12,x-s*5.4,6,.44);
    rect(gold,x,11.95,.46,3.33,.66);
  }
  // The right gate has jammed partway up.
  for(const s of [-1,1]){
    const x=s*4,y=s<0?.3:2.11;
    block(jade,x,y,-1.8,7.94,4.23,2.1);
    for(let j=0;j<4;j++)rect(iron,x,y+.33+j,-1.62,7.8,.2);
    for(const u of [-2,2])rect(carbon,x+u,y+4.23,-1.39,.14,9.2-y);
  }
  block(steel,0,12.58,-.25,22,.67,4);
  panel(red,.13,[[.04,12.61],[2.68,13.26],[.04,14.5]]);
}

function quay({block,rect,brace,panel}){
  // A dismantled patrol hull rests in a repair frame beyond the water.
  panel(paint,0,[[-15,6],[-8,1.2],[11,1.2],[14,5]]);
  brace(iron,.19,-14,5.44,13,4.51,.65);
  block(iron,3,4.34,-.8,10,1.19,5);
  block(ivory,3,5,-1,8,3.6,4);
  rect(steel,3,5.21,-.66,8,1.35);
  block(iron,-4,5.49,-.75,2.18,3.9,3.52);
  rect(paint,-4,8.42,-.68,2.15,.551);
  brace(iron,0,-3.94,9.3,1,12.64,.11);
  brace(iron,0,1,12.64,11,5.5,.095);
  for(let j=0;j<4;j++)rect(steel,1+j*1.82,6.5,-.67,.21,1.64);
  rect(glass,3,6.51,-.83,7.84,1.57);
  block(iron,3,8.48,-.54,9.1,.61,5);
  rect(steel,1,8.84,-.82,.45,5.31);
  block(steel,0,-1,.73,22,2.69,6);
  rect(steel,1,12.65,-.72,5,.35);
  rect(red,1,14.1,-.51,.59,.51);
  for(let i=0;i<6;i++)rect(gold,-8+i*3.4,3.18,.12,.69,.56);
  for(const x of [-10,9]){
    block(iron,x,-1,1.5,1.07,11,3);
    brace(steel,1.62,x-4,0,x,8,.61);
    brace(steel,1.62,x+4,0,x,8,.61);
  }
}

function aerator({block,rect,brace,band}){
  // The paddlewheel returns brine to the lower channel.
  block(steel,0,-1,-2,35,3.7,6);
  for(let i=0;i<20;i++){
    const a=i*tau/20,b=(i+1)*tau/20;
    band(iron,0,0,6.55,6.95,7.7,a,b);
    band(i%2?copper:paint,.09,0,6.55,7.6,8.37,a+.02,b-.02);
    if(i%2===0)brace(steel,-.2,0,6.55,7.18*Math.cos(a),6.55+7.18*Math.sin(a),.35);
  }
  for(const s of [-1,1]){
    brace(iron,.23,s*4.9,0,0,6.55,.92);
    rect(steel,s*13,2.43,.42,3.8,3.35);
    rect(iron,s*13,5.78,.48,4.28,.58);
    rect(gold,s*13,4.06,.55,2.96,1);
  }
  block(iron,0,5.65,1.27,1.8,1.8,2);
  rect(lit,0,6.16,1.34,.75,.75);
}

// Direction of the boundary, offset along it, standoff, scale and landmark.
// Keep the installations behind the play volume, including each return lane.
const outerSites={
  "salt-archive":[["N",37,15,1.35,saltCollectors],["S",37,10,1.35,saltElevator]],
  "cinder-library":[["S",14,16,.91,binderyStack]],
  "opal-viaduct":[["S",14,9,1.18,oldSpans]],
  "reedline-conservatory":[["W",15,14,.63,wetNursery]],
  "cloudbell-conservatory":[["W",20,12,1,coolingFarm]],
  gyumri:[["E",-21,17,.88,winterKilns]],
  seoul:[["S",-22,11,1.06,roofFurnace]],
  "tideglass-works":[["S",-2,23,.83,sluice]],
  "cape-town":[["E",-7,19,1.04,quay]],
  "saffron-tideworks":[["N",15,8,1.33,aerator]]
};

export function addOuterWorks(scene,arena){
  const sites=outerSites[arena.world];
  if(!sites)return;
  for(const [edge,offset,depth,scale,build] of sites){
    const m=mesh("outer-works-"+edge);
    build(workshop(m));
    const distance=arena.halfSize+depth;
    const [x,z,yaw]={
      S:[offset,-distance,0],N:[offset,distance,Math.PI],
      W:[-distance,offset,Math.PI/2],E:[distance,offset,-Math.PI/2]
    }[edge];
    scene.meshes.push(m);
    const site=instance(m.id,x,0,z,yaw,[scale,scale,scale]);
    // The two free-standing collector banks can share a range with the elevator.
    // The west bank overlaps the old skyline and keeps its original draw order.
    if(build===saltCollectors){
      const field=mesh("outer-works-collector-field-N");
      saltField(workshop(field));
      scene.meshes.push(field);
      scene.instances.unshift(instance(field.id,x,0,z,yaw,site.scale));
    }
    if(build===saltElevator)scene.instances.unshift(site);
    else scene.instances.push(site);
  }
}
