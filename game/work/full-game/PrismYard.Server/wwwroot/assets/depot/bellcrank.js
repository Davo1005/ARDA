import {box,mesh} from "./geometry.js";
import {panel} from "./panel.js";

const ink="foInk",steel="flSteel",iron="flIron",rim="flAluminium",green="yardGuard";
const ivory="yardWrench",gold="semRails",copper="yardLead",red="yardSensor",blue="flGlow";

// The crank is still engaged. Behind the housing the crew have pulled
// the copper jumper out of the machine's blue receiver.
function crank(p){
  p.rect(green,0,1.05,.403,.466,1.20);
  p.rect(ink,0,1.298,.414,.401,.57);
  for(let i=-3;i<=3;i++){
    const a=i*.36,x=Math.sin(a),y=Math.cos(a);
    p.brace(i===3?red:ivory,x*.133,1.351+y*.133,x*.171,1.351+y*.171,.017,.421);
  }
  p.disk(steel,0,1.351,.425,.122,16);
  p.disk(ink,0,1.351,.432,.093,16);
  p.brace(gold,0,1.351,-.097,1.461,.023,.442);
  p.brace(copper,0,1.351,.125,1.116,.057,.446);
  p.disk(rim,0,1.351,.453,.049,12);
  p.disk(iron,0,1.351,.458,.022,8);
  p.rect(red,.092,1.115,.457,.17,.066);
  p.brace(gold,.125,1.092,.125,.804,.034,.426);
  p.brace(gold,.125,.804,-.095,.672,.034,.426);
  p.disk(ink,-.095,.672,.433,.085,12);
  p.disk(gold,-.095,.672,.448,.049,10);
  for(const y of [.82,.865,.91])p.rect(ink,-.081,y,.416,.173,.022);
}

function jumper(p){
  p.rect(steel,0,1.05,.403,.47,1.20);
  p.rect(ink,0,1.386,.41,.385,.364);
  p.disk(rim,0,1.384,.419,.14,16);
  p.disk(blue,0,1.384,.425,.106,16);
  p.disk(ink,0,1.384,.435,.079,12);
  p.brace(red,-.155,1.53,.155,1.24,.038,.446);
  p.brace(copper,-.126,.64,-.08,.535,.036,.425);
  p.brace(copper,-.08,.535,.083,.535,.036,.425);
  p.brace(copper,.083,.535,.135,.652,.036,.425);
  p.brace(copper,.135,.652,.135,.961,.036,.425);
  p.rect(ink,-.125,.79,.433,.11,.324);
  p.rect(gold,.135,.962,.438,.109,.128);
  for(const x of [.11,.16])p.rect(ivory,x,1.055,.432,.018,.058);
  for(const y of [.711,.786,.861])p.rect(steel,-.125,y,.441,.091,.027);
}

export function bellcrank(b,index){
  const m=mesh("frontline-screen-"+index);
  box(m,iron,0,.5,0,.984,1,.78);
  // Both ends of the casing meet the cap or the bolted foot.
  m.faces.splice(-2);
  box(m,ink,0,.065,0,1,.13,.98);
  box(m,steel,0,.974,0,1,.052,1);
  // Full-height corner angles meet the server cover silhouette. Leave
  // the mechanisms recessed so neither the handle nor the lead protrudes.
  for(const s of [-1,1]){
    for(const end of [-1,1]){
      box(m,steel,s*.487,.474,end*.436,.026,.948,.128);
      m.faces.pop(); // Enclosed by the cap.
    }
    const p=panel(m,([x,y,z])=>[s*x/b.w,y/b.h,s*z],1);
    if(s>0)crank(p);
    else jumper(p);
    const edge=panel(m,([x,y,z])=>[s*z,y/b.h,-s*x],1);
    edge.rect(ink,0,1.1,.494,.64,1.17);
    for(const y of [.715,.91,1.39,1.585])edge.brace(gold,-.26,y-.049,.26,y+.049,.063,.499);
    for(const x of [-.195,.195])p.disk(rim,x,.11,.5,.022,6);
  }
  return m;
}
