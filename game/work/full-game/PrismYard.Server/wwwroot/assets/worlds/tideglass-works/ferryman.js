import {panel} from "../../depot/panel.js";

// The water carriers riveted matching enamel tallies to the wheel and the
// working leaf. Their three brass inlays repeat the seal on the flask sling.
function crewPlate(p){
  function blank(mat,w,h,chamfer,z) {
    p.patch(mat,[[-w+chamfer,-h,z],[w-chamfer,-h,z],[w,-h+chamfer,z],[w,h-chamfer,z],
      [w-chamfer,h,z],[-w+chamfer,h,z],[-w,h-chamfer,z],[-w,-h+chamfer,z]]);
  }
  blank("twInk",1.78,.77,.29,0);
  blank("twBrass",1.73,.71,.26,.1);
  blank("twTeal",1.65,.63,.21,.2);
  blank("twInk",1.58,.52,.19,.3);
  for(const x of [-.94,0,.94]){
    const drop=[[0,.44],[.296,.02],[.282,-.167],[.167,-.32],[0,-.36],
      [-.167,-.32],[-.282,-.167],[-.296,.02]];
    p.patch("twTally",drop.map(([u,v])=>[x+u,v,.4]));
    p.brace("twSplice",x-.16,-.054,x-.089,-.18,.092,.5);
  }
  for(const x of [-1.57,1.57])p.disk("twBrass",x,0,.4,.077,6);
}

function wheel(m,side){
  crewPlate(panel(m,([x,y,d])=>[.326+x*.057,.747+y*.081,side*(.42+d*.019)],side));
  // Worn brass on the outer edge, with a break at the wrapped spoke.
  const p=panel(m,([x,y,d])=>[.124+x*1.85/2.4,.549+y,d*side],side);
  const rim=(i,r)=>[Math.cos(i*Math.PI/8)*r,Math.sin(i*Math.PI/8)*r,.489];
  for(const i of [0,1,2,5,6,7,8,9,14,15]){
    p.patch("twBrass",[rim(i,.181),rim(i,.189),rim(i+1,.189),rim(i+1,.181)]);
  }
  p.disk("twInk",0,0,.497,.032,8);
  p.disk("twBrass",0,0,.498,.025,6);
  p.brace("twCopper",-.014,-.009,.014,.009,.007,.499);
}

function scanner(m,side){
  const p=panel(m,([x,y,z])=>[x,y,side*z],side);
  const eye=panel(m,([x,y,z])=>[-.183+x*2/3.85,.856+y,side*z],side);
  eye.disk("twWater",0,0,.459,.054,12);
  eye.band("twEnamel",0,0,.047,.036,.460,.462,12);
  eye.disk("twInk",0,0,.463,.036,12);
  eye.rect("twLevel",0,0,.464,.013,.056);
  eye.disk("twSplice",-.013,.016,.466,.009,6);

  // The cut runs down to the seized claw. Both tails stay over the solid
  // arm housing and leave the torn cord and its brass flask tag exposed.
  for(const [x,y,u,v] of [[-.121,.843,-.063,.785],[-.063,.785,-.022,.785],
      [.031,.745,.071,.775],[.071,.775,.118,.735]]){
    p.brace("twInk",x,y,u,v,.039,.421);
    p.brace("twLevel",x,y,u,v,.014,.423);
  }
  for(const [x,y,dir] of [[-.022,.785,1],[.031,.745,-1]]){
    p.rect("twBrass",x,y,.424,.011,.035);
    for(const s of [-1,1])p.brace("twAlarm",x,y+s*.005,x+dir*.016,y+s*.013,.007,.425);
  }
}

function gate(m){
  crewPlate(panel(m,([u,v,d])=>[3.73+u*.714,5.88+v*.565,-1.469+d*.09],1));
  // Pair the hoist bolts with the hand-spliced ties on each side of the
  // plate. Everything sits above the opening and the two float sockets.
  const p=panel(m,v=>v,1);
  for(const side of [-1,1]){
    const x=4+side*2;
    p.brace("twSling",x,5.84,x+side*.39,4.24,.16,-1.39);
    p.brace("twSling",x+side*.39,4.24,x+side*1.33,2.83,.16,-1.39);
    for(const y of [4.49,4.75,5.01]){
      const u=x+side*(5.84-y)*.244;
      p.brace("twSplice",u-.17,y-side*.06,u+.17,y+side*.06,.11,-1.369);
    }
    p.disk("twBrass",x+side*1.33,2.83,-1.364,.21,8);
    p.disk("twInk",x+side*1.33,2.83,-1.352,.109,6);
  }
}

export function withFerryman(scene){
  const fixture=name=>scene.meshes.find(m=>m.id==="tideglass-"+name);
  for(const side of [-1,1]){
    wheel(fixture("wheel"),side);
    scanner(fixture("arm"),side);
  }
  gate(fixture("passage"));
  return scene;
}
