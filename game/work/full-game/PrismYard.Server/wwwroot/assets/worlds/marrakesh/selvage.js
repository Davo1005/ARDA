import {panel} from "../../depot/panel.js";
import {face} from "../../depot/geometry.js";

const cotton="svCotton", pool="svPool", scan="svScan", fault="svFault";
const ink="dcInk", gold="dcOchre", blue="dcFold", red="dcFired", iron="flIron";
export const selvageMaterials={
  [cotton]:{color:"#fff0c6"},[pool]:{color:"#77edcd"},
  [scan]:{color:"#4edaf8"},[fault]:{color:"#ff9838"}
};

// The heron from the dyers' seal carries the uncounted drop in its bill.
// The hand-stitched panel fits between the two cedar rails of the jar cache.
export function weaveHeron(m){
  const {rect,patch,brace,disk}=panel(m,([x,y,d])=>[x/3.5,y/1.85,-d/.72],-1);
  const stitch=(mat,d,...points)=>patch(mat,points.map(([x,y])=>[x,y,d]));
  rect(ink,0,.94,.339,.972,1.29);
  rect(blue,0,.94,.341,.894,1.224);
  for(const sign of [-1,1]){
    rect(gold,sign*.414,.94,.344,.015,1.208);
    for(let i=0;i<8;i++){
      const x=sign*.457,y=.423+.148*i;
      stitch(i%2?"dcIvory":red,.346,[x,y-.048],[x+.027,y],[x,y+.048],[x-.027,y]);
    }
    brace(red,sign*.396,1.514,sign*.263,1.392,.044,.346);
    brace(gold,sign*.396,.358,sign*.266,.474,.027,.346);
  }
  // A stepped pinion, folded neck, black eye and two legs in the shallows.
  disk(red,-.088,1.193,.345,.226,16);
  rect(gold,-.088,1.193,.346,.532,.018);
  for(const s of [-1,1]){
    const x=-.035+s*.053;
    brace(gold,x,.854,x-.028,.647,.024,.348);
    brace(gold,x-.028,.647,x+.039,.528,.022,.348);
  }
  stitch(cotton,.349,[-.352,.826],[-.094,1.018],[.126,.983],[.056,.801],[-.119,.763]);
  stitch("seaGlaze",.351,[-.302,.838],[-.105,.985],[.026,.967],[-.11,.861]);
  for(let i=0;i<3;i++)brace(ink,-.213+i*.069,.86,-.127+i*.069,.931,.014,.352);
  stitch(cotton,.349,[.017,.896],[.141,.947],[.195,1.061],[.127,1.092]);
  stitch(cotton,.35,[.128,1.04],[.197,1.054],[.115,1.236],[.031,1.216]);
  stitch(cotton,.351,[.029,1.191],[.114,1.174],[.214,1.279],[.142,1.321]);
  disk(cotton,.196,1.289,.352,.078,10);
  disk(ink,.21,1.301,.354,.019,8);
  stitch(gold,.354,[.247,1.318],[.37,1.202],[.236,1.261]);
  // The three marks under the bird correspond to the jars on the other side.
  stitch(pool,.355,[.337,1.138],[.393,1.037],[.337,.985],[.281,1.037]);
  for(const x of [-.18,0,.18]){
    brace(pool,x-.064,.487,x,.46,.022,.35);
    brace(pool,x,.46,x+.064,.487,.022,.35);
  }
}

// The machine logs two vessels. A cut copper lead ends at the empty contact.
// Build the reader into the paving on the level landing, clear of both slopes.
export function inlayLedger(m){
  const {rect,disk,brace}=panel(m,([u,v,d])=>[8+u,3+d,4.87-v],1);
  rect(iron,0,0,.016,3.68,1.65);
  rect("flSteel",0,0,.019,3.54,1.53);
  rect(ink,0,0,.022,3.35,1.37);
  for(const s of [-1,1]){
    for(const t of [-1,1])disk("flAluminium",s*1.704,t*.66,.023,.038,8);
    rect("flCopper",0,s*.604,.025,2.98,.032);
    rect(iron,s*1.476,0,.025,.175,.924);
    for(let i=-2;i<=2;i++)rect("flSteel",s*1.476,i*.173,.028,.131,.063);
  }
  for(const i of [-1,0,1]){
    const x=.942*i;
    disk("flSteel",x,0,.025,.416,16);
    disk(iron,x,0,.028,.357,16);
    disk(i===1?fault:scan,x,0,.031,.273,12);
    disk(ink,x,0,.034,i===1?.205:.106,12);
    if(i===1){
      brace(fault,.783,-.158,1.104,.158,.052,.037);
      brace("flCopper",.923,-.35,.923,-.425,.051,.037);
      brace("flCopper",1.073,-.5,1.144,-.6,.051,.037);
    }else rect("flCopper",x,-.474,.037,.046,.236);
  }
  // The braid splits at the reader, leaving the centre of the walk open.
  for(const s of [-1,1]){
    const x=8+s*1.993;
    for(let j=0;j<7;j++){
      const z=-1.75+j*.874;
      const point=(u,v)=>[x+u,3.018,z+v];
      face(m,j===6?gold:"deepGlaze",[point(-.122,0),point(0,.26),point(.122,0),point(0,-.26)]);
    }
  }
}
