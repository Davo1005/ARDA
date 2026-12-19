import {panel} from "./panel.js";

const finishes={
  bcOil:{color:"#181f26"},bcSteel:{color:"#46636b"},bcLeaf:{color:"#19736f"},
  bcStock:{color:"#fce4ac"},bcTear:{color:"#aa6536"},bcStripe:{color:"#ffd143"},
  bcPunch:{color:"#161b22"},bcBright:{color:"#fff1cb"},bcEye:{color:"#f8ab3f"},
  bcFault:{color:"#ff7146"}
};

// A strip of linen card with two punched fares. Leave a sliver of light
// at the lower edge of each cut and two gold rules in the green margin.
function transfer(p){
  p.rect("bcOil",0,0,0,2.10,.835);
  p.patch("bcStock",[[-.995,-.36,.12],[.90,-.36,.12],[.995,-.255,.12],
    [.995,.36,.12],[-.995,.36,.12]]);
  p.rect("bcLeaf",-.643,0,.21,.555,.72);
  for(const x of [-.733,-.553])p.rect("bcStripe",x,0,.34,.091,.72);
  for(const x of [-.022,.397]){
    p.disk("bcBright",x,-.012,.25,.171,12);
    p.disk("bcPunch",x,.012,.39,.146,12);
  }
  for(const y of [-.259,-.086,.087,.26])p.rect("bcTear",.716,y,.3,.026,.086);
  p.patch("bcTear",[[.9,-.36,.29],[.9,-.257,.29],[.995,-.257,.29]]);
}

function cab(m,s){
  // Clip the paired ticket above the old folded stub. The fixed eye is
  // in the windscreen, leaving room for the pull ring in the cab close-up.
  transfer(panel(m,([u,v,d])=>[(-.655-s*u*.17)/2.1,(1.232+v*.17)/1.45,
    s*(.399+d*.008)/.95],-1));
  const p=panel(m,([u,v,d])=>[(.24+u)/2.1,(1.313+v)/1.45,s*d/.95],s);
  p.rect("bcOil",0,0,.402,.193,.076);
  p.rect("bcSteel",0,0,.407,.181,.064);
  for(const x of [-.068,.068])p.disk("bcStock",x,0,.416,.011,6);
  p.disk("bcOil",0,0,.424,.048,14);
  p.band("bcTear",0,0,.042,.038,.425,.434,12);
  p.band("bcEye",0,0,.038,.019,.434,.439,12);
}

// The crew slipped matching transfers into the steel handle and under
// the taped reader. The powered face keeps its blue scanning window.
function interlock(m){
  transfer(panel(m,([u,v,d])=>[.4986+d*.002,(1.375+v*.168)/1.85,u*.169/.95],-1));
  transfer(panel(m,([u,v,d])=>[(.343+u*.176)/2.4,(.817+v*.176)/1.85,
    -(.439+d*.009)/.95],-1));
}

function confiscated(m,s){
  // A seized pair still hangs from an indexing jaw beside the lock.
  const plate=([x,y,d])=>[(-.147+x)/2.45,(1.195+y)/1.9,s*d/.95];
  transfer(panel(m,([u,v,d])=>plate([-s*u*.166,v*.166,.385+d*.009]),-1));
  const p=panel(m,plate,s);
  p.rect("bcOil",0,.101,.386,.276,.079);
  for(const k of [-1,1]){
    p.rect("bcSteel",k*.097,.094,.397,.062,.109);
    p.rect("bcFault",k*.097,.055,.401,.062,.022);
    p.disk("bcBright",k*.097,.11,.399,.012,6);
  }
}

function arm(m,s){
  // Two wire loops hold the return stub on the red portion of the arm.
  // Match the fixed 1.89 by 1.28 slope and leave the pivot lamp free.
  const length=Math.hypot(1.89,1.28);
  const at=([u,v,d])=>[-.81-1.89*.406+(1.89*u+1.28*v)/length,
    3.82+1.28*.406+(-1.28*u+1.89*v)/length,s*d];
  transfer(panel(m,([x,y,d])=>at([-s*x*.302,y*.302,.166+d*.015]),-1));
  const p=panel(m,at,s);
  for(const x of [-.361,.361]){
    p.rect("bcOil",x,0,.165,.047,.258);
    p.rect("bcStock",x,0,.167,.023,.258);
    p.disk("bcEye",x,.018,.171,.046,8);
    p.disk("bcOil",x,.018,.174,.019,6);
  }
}

export function withBellcord(scene){
  function fitSemaphore(m,models){
    scene.fitSemaphore(m,models);
    const fixture=id=>models.find(model=>model.id===id);
    for(const s of [-1,1]){
      cab(fixture("frontline-salvage"),s);
      confiscated(fixture("frontline-foundry"),s);
      arm(m,s);
    }
    interlock(fixture("frontline-screen-5"));
  }
  return {...scene,fitSemaphore,materials:{...scene.materials,...finishes}};
}
