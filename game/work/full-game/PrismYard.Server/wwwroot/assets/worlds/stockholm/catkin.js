import {box,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};

const [nursery,receiver]=lines.stockholm.cover;
const snow="rimeInsulation",light="rimeLeaf",green="rimeTwine",dark="ferryGreen";
const iron="ferryBlue",brass="ferryGold",ink="flRubber",wax="rimeSeal";

// All three labels use the two leaves painted on the nursery hood.
// In the cold the porters count white notches through their gloves.
function sprout(p){
  p.rect(light,0,-.078,.004,.087,.52);
  p.patch(light,[[-.01,-.084,.005],[-.324,.01,.005],[-.442,.396,.005],[-.12,.288,.005]]);
  p.patch(light,[[0,.041,.006],[.101,.365,.006],[.452,.47,.006],[.345,.169,.006]]);
  p.rect(snow,0,-.33,.007,.48,.068);
}

function ticks(p,n,x,y,d,h){
  for(let i=0;i<n;i++)p.rect(snow,x+(i-(n-1)/2)*h*.86,y,d,h*.51,h);
}

export function cargoTag(m,side){
  // Inset beside the loose end of the grip, below the receiver display.
  const p=panel(m,([x,y,d])=>[-side*x/receiver.d,y/receiver.h,side*d],side);
  p.rect(ink,.307,.687,.43,.486,.142);
  p.rect(brass,.307,.687,.434,.473,.13);
  p.rect(dark,.307,.687,.439,.455,.115);
  const mark=panel(m,([x,y,d])=>[-side*(.3+x*.114)/receiver.d,(.684+y*.114)/receiver.h,side*(.442+d)],side);
  sprout(mark);
  ticks(p,1,.151,.685,.447,.066);
  ticks(p,2,.446,.685,.447,.066);
  for(const x of [.095,.521])p.disk(wax,x,.69,.451,.013,8);
}

export function traySeals(m,side){
  // Stamp the count into two small wax labels between strap and handle.
  // Keep every face on the existing wooden fronts, below the foliage.
  for(const [row,n] of [[2,1],[24,2]]){
    const p=panel(m,([x,y,d])=>[.21-side*((26-50)*.0052+x/nursery.d),
      .57+(row+9)*.0055+y/nursery.h,side*d],side);
    p.rect(ink,0,0,.417,.243,.137);
    p.rect(brass,0,0,.42,.23,.127);
    p.rect(dark,0,0,.423,.217,.113);
    const logo=panel(m,([x,y,d])=>[.21-side*((26-50)*.0052+(-.044+x*.106)/nursery.d),
      .57+(row+9)*.0055+y*.106/nursery.h,side*(.425+d)],side);
    sprout(logo);
    ticks(p,n,.056,0,.433,.059);
  }
}

export function loadingFrames(m,cx){
  // Two empty cradles stand behind the bow rail, clear of the ring buoy.
  // The cable spans the tops of the guides and the sling awaits its tray.
  for(const s of [-1,1]){
    const x=cx+s*1.19,z=-41.84;
    const part=(mat,u,y,d,w,h,t)=>box(m,mat,x+u,y,z+d,w,h,t);
    const cable=(mat,a,b,w)=>strut(m,mat,[x+a[0],a[1],z+a[2]],[x+b[0],b[1],z+b[2]],w);
    part(iron,s*.57,1.923,-.19,.117,2.185,.141);
    part(brass,s*.57,1.21,-.19,.19,.54,.23);
    part(brass,s*.16,2.96,-.19,1.01,.112,.15);
    part(snow,s*.16,3.024,-.19,1.04,.05,.17);
    cable(iron,[s*.57,2.445,-.19],[s*.14,2.918,-.19],.067);
    for(const u of [-.37,.37]){
      cable(ink,[u,2.373,0],[0,2.775,-.19],.034);
      cable(iron,[u,1.19,.05],[u,1.01,.35],.052);
    }
    part(brass,0,2.84,-.19,.165,.212,.17);
    part(iron,0,1.804,0,1.02,1.272,.128);
    part(snow,0,1.804,.071,.959,1.211,.029);
    part(dark,0,1.804,.091,.901,1.145,.02);
    const logo=panel(m,([u,v,d])=>[x-u*.758,1.876+v*.758,z+.107+d],1);
    sprout(logo);
    const p=panel(m,([u,y,d])=>[x-u,y,z+d],1);
    // Bolt the brass tag to the outside guide. Its inner edge stays
    // beyond the swinging tray even when the sling takes up the load.
    const tag=-s*.95;
    part(iron,s*.735,2.301,-.053,.405,.174,.238);
    part(brass,s*.95,2.301,.089,.716,.448,.086);
    p.rect(ink,tag,2.301,.135,.66,.394);
    for(const d of s===1?[0]:[-.19,.19])p.rect(snow,tag+d,2.301,.14,.16,.282);
    part(iron,0,1.136,.189,1.084,.114,.51);
    part(brass,0,1.136,.45,1.028,.055,.027);
    for(const u of [-.406,.406])part(wax,u,1.208,.44,.118,.172,.086);
  }
}
