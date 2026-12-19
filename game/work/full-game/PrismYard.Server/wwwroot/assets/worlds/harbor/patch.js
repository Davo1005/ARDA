import {panel} from "../../depot/panel.js";

const ink="foInk",steel="flSteel",brass="foBrass",light="flAluminium";
const sleeve="dockWrap",red="dockLine",blue="dockWater",tooth="dockJaw",wire="dockWire";
export const repairPaint={
  [sleeve]:{color:"#ffe6a8"},[red]:{color:"#ef391c"},[blue]:{color:"#65dcff"},
  [tooth]:{color:"#ff8727"},[wire]:{color:"#6affcd"}
};

// The crew marks clean water with a drop inside a brass union. The same
// fitting is wired to the centre cell on the other side of the pier.
function union(p,x,y,z,r){
  p.disk(ink,x,y,z,r,12);
  p.band(brass,x,y,r*.93,r*.78,z+.001,z+.005,12);
  p.disk(steel,x,y,z+.005,r*.78,12);
  p.disk(ink,x,y,z+.006,r*.66,12);
  const shape=[[0,.56],[.31,.09],[.35,-.17],[.22,-.35],[0,-.42],
    [-.22,-.35],[-.35,-.17],[-.31,.09]];
  p.patch(blue,shape.map(([a,b])=>[x+r*a,y+r*b,z+.007]));
  p.brace("foIvory",x-.18*r,y-.15*r,x-.15*r,y+.02*r,.08*r,z+.008);
}

function pump(p){
  // Spare hose curls around the low panel, leaving the tug and gauge clear.
  const x=-.622,y=.672;
  p.rect(ink,x,y,.436,.605,.318);
  p.rect(steel,x,y,.438,.583,.296);
  const path=[[-.896,.752],[-.802,.752],[-.733,.67],[-.47,.67],[-.399,.577],[-.35,.577]];
  for(let i=1;i<path.length;i++){
    const args=[...path[i-1],...path[i]];
    p.brace(ink,...args,.099,.44);
    p.brace(red,...args,.072,.443);
  }
  for(let i=0;i<3;i++)p.brace(sleeve,-.887+i*.03,.718,-.873+i*.03,.788,.018,.445);
  p.rect(light,-.47,.671,.445,.028,.107);
  p.rect(ink,-.47,.68,.447,.017,.044);
  union(p,x,y,.449,.139);
}

function cell(p){
  const x=0,y=1.401;
  // Retain the side gauges, the orange trip and the lower service diagram.
  p.rect(ink,x,y,.37,.332,.647);
  p.rect(steel,x,y,.374,.306,.61);
  for(const sign of [-1,1]){
    const u=sign*.116;
    p.rect(ink,u,y,.378,.053,.546);
    p.rect(wire,u,y,.38,.021,.525);
    for(const end of [-1,1]){
      const height=y+end*.213;
      p.brace(tooth,u,height,u*.48,height-end*.086,.047,.391);
      p.rect(light,u,height,.392,.069,.058);
      p.disk(ink,u,height,.394,.015,6);
    }
  }
  p.rect(red,0,y+.194,.382,.086,.178);
  for(const k of [0,1])p.rect(sleeve,0,y+.228+k*.034,.384,.085,.017);
  p.rect(ink,0,y-.209,.381,.081,.134);
  for(const k of [-1,1])p.rect(wire,k*.018,y-.206,.382,.014,.107);
  union(p,0,y,.395,.148);
}

export function fitCouplings(models){
  for(const [id,width,height,fit] of [
    ["frontline-salvage",2.1,1.65,pump],["frontline-foundry",2.45,2,cell]
  ]){
    const unit=models.find(m=>m.id===id);
    for(const side of [-1,1])
      fit(panel(unit,([x,y,z])=>[x/width,y/height,side*z/.95],side));
  }
}
