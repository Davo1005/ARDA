import {ninthTray,nurseryCart,surveyIris,rainfoldMaterials} from "./rainfold.js";
import {fitDripline,irrigationMaterials} from "./dripline.js";
import {box,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const wet="rgWater",foam="rgFoam",navy="rgInk",edge="rgHem",flax="rgCloth",fold="rgFold";
const scan="rgScan",amber="rgBlank",copper="rgCopper",iron="flIron";
const materials={
  [wet]:{color:"#36eaff"},[foam]:{color:"#dffffe"},[navy]:{color:"#103042"},
  [edge]:{color:"#ffe1a0"},[flax]:{color:"#477281"},[fold]:{color:"#234459"},
  [scan]:{color:"#bbff6b"},[amber]:{color:"#ffae17"},[copper]:{color:"#ca7440"}
};

// The growers' rainwater seal. The rounded base and the hand-painted glint
// repeat on the nursery chest, the waterproof cover and the collector.
const dropOutline=[[0,1.51],[-.763,.27],[-.841,-.241],[-.611,-.734],[-.223,-.958],
  [.297,-.911],[.719,-.631],[.841,-.123],[.72,.314]];

function drop(p,x,y,r,d){
  p.patch(wet,dropOutline.map(([u,v])=>[x+u*r,y+v*r,d]));
  p.brace(foam,x-.498*r,y-.104*r,x-.305*r,y-.511*r,.17*r,d+.002);
}

// Split the two faces of each seedling in their original plane. The tapered
// veins share their edges with the leaf, including the needle at the tip.
function veinSeedlings(m){
  function between(a,b,t){
    const point=m.vertices[a].map((v,i)=>v+(m.vertices[b][i]-v)*t);
    return m.vertices.push(point)-1;
  }
  m.faces=m.faces.flatMap(face=>{
    const underside=face.material==="flVine";
    if((face.material!=="flLeaf"&&!underside)||face.indices.length!==3)return [face];
    const [a,b,tip]=face.indices;
    const blade=underside?"seedDeepLeaf":"rgStem";
    const fold=underside?"seedLeaf":"seedStem";
    const vein=underside?"rgBud":"dwRay";
    const left=between(a,b,.453),right=between(a,b,.547);
    const l1=between(left,tip,.21),l2=between(left,tip,.30);
    const r1=between(right,tip,.21),r2=between(right,tip,.30);
    const a1=between(a,tip,.49),a2=between(a,tip,.54);
    const b1=between(b,tip,.49),b2=between(b,tip,.54);
    const patch=(material,...indices)=>({material,indices});
    return [
      patch(blade,a,left,l1,a1),patch(vein,a1,l1,l2,a2),patch(blade,a2,l2,tip),
      patch(vein,left,right,r1,l1),patch(vein,l1,r1,r2,l2),patch(vein,l2,r2,tip),
      patch(fold,right,b,b1,r1),patch(vein,r1,b1,b2,r2),patch(fold,r2,b2,tip)
    ];
  });
}

function chest(m){
  veinSeedlings(m);
  for(const side of [-1,1]){
    const p=panel(m,([x,y,d])=>[x/3.25,y/1.45,side*d/1.4],side);
    nurseryCart(p);
    // Stitch the seal between the straps of the canvas roll.
    p.rect(navy,-.882,1.079,.601,.66,.49);
    for(const sign of [-1,1]){
      p.brace(edge,-.882+sign*.308,.869,-.882+sign*.308,1.289,.018,.604);
      p.brace(edge,-1.18,1.079+sign*.218,-.584,1.079+sign*.218,.012,.605);
    }
    drop(p,-.882,1.047,.159,.609);
    for(let i=0;i<3;i++){
      const x=.124+.543*i;
      p.rect(navy,x,1.066,.572,.415,.123);
      for(const s of [-1,1])p.rect(edge,x+.181*s,1.066,.575,.015,.089);
      for(let j=0;j<=i;j++)drop(p,x+.092*(j-i/2),1.057,.039,.577);
    }
  }
}

function nursery(m,open){
  // The second bay has a short end margin. Keep the cover inside its
  // wooden frame, above the bottom rail and clear of the next row.
  const x=-.0152;
  for(const side of [-1,1]){
    const p=panel(m,([u,v,d])=>[(x+u)/3.8,v/1.85,side*d/.75],side);
    ninthTray(p,drop,open);
  }
}

function survey(m){
  // Read the rack in its actual order. The lower middle cell is the only
  // one without a return. The scanner still has both of its original lenses.
  for(const side of [-1,1]){
    const p=panel(m,([x,y,d])=>[x/3.6,y/1.9,side*d/1.4],side);
    surveyIris(p);
    p.rect(navy,-.793,1.357,.518,.738,.523);
    for(let row=0;row<3;row++)for(let col=0;col<3;col++){
      const x=-.793+.219*(col-1),y=1.218+row*.144;
      if(row===0 && col===1){
        p.rect(amber,x,y,.522,.16,.115);
        p.rect(navy,x,y,.525,.093,.063);
      }else{
        p.rect(scan,x,y,.522,.163,.093);
        p.rect(iron,x,y,.524,.096,.019);
      }
    }
    p.rect(navy,.816,1.361,.518,.73,.512);
    for(const s of [-1,1]){
      for(let i=0;i<3;i++){
        const x=.816+s*(.127+i*.077),dy=.044+.037*i;
        p.brace("flAluminium",x,1.36-dy,x,1.36+dy,.022,.521);
      }
    }
    p.disk(iron,.816,1.36,.521,.12,12);
    p.disk(amber,.816,1.36,.524,.081,10);
    p.brace(navy,.756,1.36,.876,1.36,.034,.526);
  }
}

function collector(m){
  // Flared copper catch basin. An inner lip, a shaded liner and an angled
  // return pipe let the rail carry the load without extending into the yard.
  const x=-3.3,z=-7.46;
  box(m,iron,x,7.268,z,1.42,2.653,.898);
  for(const s of [-1,1]){
    box(m,copper,x+.747*s,7.25,z,.167,2.49,1.026);
    strut(m,iron,[x+1.767*s,5.95,z],[x+.714*s,7.626,z],.157);
    // The upright encloses this brace end where the two irons meet.
    m.faces.splice(m.faces.length-5,1);
    const p=panel(m,([u,v,d])=>[x+u,v,z+s*d],s);
    p.rect(navy,0,7.27,.46,1.305,2.41);
    p.rect(flax,-.213,7.27,.476,.711,2.167);
    p.rect(wet,-.213,6.932,.489,.665,1.429);
    p.rect(foam,-.213,7.623,.5,.685,.066);
    p.rect(foam,-.469,6.895,.502,.052,1.282);
    for(let i=0;i<9;i++){
      const w=i%4===0?.419:.206;
      p.rect(i===6?amber:edge,.543-w/2,6.329+i*.218,.489,w,.058);
    }
    p.disk(navy,-.21,6.968,.514,.315,12);
    drop(p,-.21,6.912,.191,.52);
  }
  const sections=[[.728,8.413],[1.65,9.41],[1.716,9.58],[1.716,9.786],[1.52,9.786],[.622,8.621]];
  const start=m.vertices.length, stride=sections.length;
  for(let i=0;i<=12;i++){
    const a=i*Math.PI/6,dx=Math.cos(a),dz=Math.sin(a);
    for(const [r,h] of sections)m.vertices.push([x+r*dx,h,z+r*dz]);
  }
  // Adjacent basin faces share the same rim, lip and liner vertices.
  for(let i=0;i<12;i++){
    const band=[i%3?copper:flax,iron,edge,copper,navy];
    for(let j=0;j<stride-1;j++){
      const a=start+i*stride+j,b=a+stride;
      m.faces.push({material:band[j],indices:[a,a+1,b+1,b]});
    }
  }
}

function fitRainGarden(models,roof,cover,open=false){
  const model=id=>models.find(m=>m.id===id);
  chest(model("frontline-salvage"));
  survey(model("frontline-foundry"));
  nursery(model("frontline-screen-0"),open);
  fitDripline(model("frontline-screen-2"),cover[4]);
  collector(roof);
}

export function withRill(scene){
  let lifted;
  return {...scene,fitRainGarden,
    materials:{...scene.materials,...materials,...irrigationMaterials,...rainfoldMaterials},
    // dressSector caches a separate dressed scene for the lifted cloth.
    // The default scene remains shared with matches and other visitors.
    hiddenTrayScene(position){
      if(position===1)return this;
      return lifted??={...this,fitRainGarden:(models,roof,cover)=>fitRainGarden(models,roof,cover,true)};
    },
    facingTray({x,z,yaw}){
      const dx=-5.5152-x,dz=11-z,distance=Math.hypot(dx,dz);
      return distance<=5.05 && Math.abs(dz)>.48 &&
        dx*Math.sin(yaw)+dz*Math.cos(yaw)>.80*distance;
    }
  };
}
