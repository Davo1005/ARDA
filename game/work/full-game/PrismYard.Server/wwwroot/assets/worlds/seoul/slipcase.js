import {panel} from "../../depot/panel.js";
import {kilnPost} from "./shuttle.js";

const ivory="seedPorcelain", blue="seedCobalt", gold="seedLacquer";
const green="seedVein", scarlet="seedFault", ink="flRubber";

// The growers conceal seed packets in the cool drawer below the furnace.
// The opposite face still carries the sorter's inventory marks.
export function seedVault(m,b){
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z=.452])=>[side*x/b.w,y/b.h,side*z],1);
    p.rect(ink,0,1.454,.434,.933,.218);
    p.rect(side<0?blue:"flSteel",0,1.454,.44,.905,.191);
    for(const j of [-1,1])p.disk(gold,j*.418,1.454,.449,.014,8);
    if(side<0){
      p.brace(gold,-.194,1.397,.194,1.397,.012,.449);
      p.brace(gold,0,1.391,0,1.494,.014,.451);
      for(const j of [-1,1]){
        p.patch(green,[[0,1.422],[j*.082,1.498],[j*.176,1.514],[j*.11,1.444]]);
        p.brace(blue,j*.048,1.446,j*.152,1.5,.007,.456);
        for(let i=0;i<3;i++)p.disk(ivory,j*(.235+i*.059),1.454,.45,.019-i*.003,8);
      }
      p.disk(ivory,0,1.506,.457,.027,10);
    }else{
      for(let i=0;i<25;i++){
        const x=(i-12)*.03;
        p.rect(ink,x,1.454,.448,i%3===0?.024:.012,i%5===0?.153:.113);
      }
      p.rect(scarlet,0,1.454,.456,.775,.027);
      for(const j of [-1,1])p.rect(scarlet,j*.383,1.454,.456,.012,.111);
    }
    p.rect(ink,0,.391,.434,.762,.182);
    if(side<0){
      for(const x of [-.231,0,.231]){
        p.rect(ivory,x,.391,.442,.191,.132);
        for(const j of [-1,1])p.brace(gold,x+j*.095,.451,x,.373,.013,.45);
        p.disk(blue,x,.377,.455,.021,8);
      }
    }else{
      for(const x of [-.231,0,.231]){
        p.rect("flSteel",x,.391,.442,.191,.132);
        p.rect(ink,x,.391,.45,.136,.075);
        p.rect(scarlet,x,.391,.456,.083,.023);
      }
    }
  }
  return m;
}

// Reuse the kiln's flush ceramic edging. A pair of red bands identifies
// the inspection gate at the far end of the hall from either approach.
export function vaultEdge(index){
  const m=kilnPost(index);
  if(index===8){
    for(const f of m.faces)if(f.material===blue)f.material=scarlet;
  }
  return m;
}
