import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// The print workers have brushed over the relay's red broadcast stamp.
// On the paving, positive u is west. Leaving the workroom the feather
// points right down the lane. On the trip back it points left to the door.
function quill(p,light){
  const shape=(colour,d,pts)=>p.patch(colour,pts.map(([u,v])=>[u,v,d]));
  const disk=(colour,u,v,r,d,n=16)=>p.disk(colour,u,v,d,r,n);
  const line=(colour,u,v,x,y,w,d)=>p.brace(colour,u,v,x,y,w,d);
  const tip=light?"rgIvory":"rgGold";
  const vane=light?"rgGold":"rgIvory";
  // Ink, weathered rim, and the two little unprinted registration cuts.
  disk("rgIndigo",0,0,.84,0,32);
  disk("rgGold",0,0,.80,1,32);
  disk("rgTeal",0,0,.752,2,32);
  for(const k of [-1,1])line("rgIndigo",0,k*.735,0,k*.824,.085,3);
  for(const x of [-.46,-.32,-.18]){
    line("rgIndigo",x,-.44,x,.46,.083,3);
    line("rgVermilion",x,-.42,x,.43,.042,4);
  }
  shape("rgBlack",5,[[-.685,.24],[-.37,.465],[-.04,.24],[-.37,.018]]);
  disk("rgPaper",-.37,.24,.158,6);
  disk("rgIndigo",-.37,.24,.121,7);
  disk("rgVermilion",-.37,.24,.075,8);
  // The gold disk behind the vane is the same sunrise as the printed sheet.
  disk("rgOrange",.216,.138,.38,4,24);
  disk("rgGold",.216,.138,.33,5,24);
  for(let i=0;i<3;i++)line("rgTeal",-.1,.03+i*.085,.55,.03+i*.085,.028,6);
  // Split barbs run along the shaft. The tip and the double chevron
  // both point west into the open lane beyond the rail.
  shape("rgIndigo",9,[[-.50,-.23],[-.04,.122],[.62,.45],[.25,-.20],[-.095,-.41]]);
  shape(tip,10,[[-.42,-.215],[-.01,.092],[.56,.39],[.2,.024]]);
  shape(vane,10,[[-.31,-.268],[.56,.39],[.21,-.188],[-.10,-.358]]);
  for(let i=0;i<3;i++){
    const u=-.25+i*.16;
    shape("rgTeal",11,[[u-.07,u+.23],[u+.064,u-.02],[u+.008,u+.27]]);
    shape("rgTeal",11,[[u+.1,u-.095],[u+.34,u-.14],[u+.32,u-.22]]);
  }
  line("rgIndigo",-.567,-.395,.52,.344,.057,12);
  line("rgIvory",-.566,-.398,.41,.27,.025,13);
  for(const u of [.78,1.04]){
    for(const k of [-1,1])line("rgIndigo",u,k*.29,u+.31,0,.185,3);
    for(const k of [-1,1])line(tip,u,k*.25,u+.266,0,.103,4);
  }
  for(const u of [-.68,-.53,-.38]){
    line("rgMint",u,-.06,u+.09,-.06,.039,6);
  }
}

function fascia(p){
  p.rect("rgIndigo",0,0,0,1.84,.212);
  p.rect("rgTeal",0,0,1,1.82,.176);
  for(const s of [-1,1]){
    p.rect("rgGold",0,.092*s,2,1.81,.012);
    for(const x of [.59,.708,.826]){
      for(const y of [-.068,.068])p.brace("rgIvory",s*x,y,s*(x+.065),0,.038,3);
    }
  }
  p.disk("rgGold",0,0,2,.081,16);
  p.patch("rgIvory",[[-.52,-.044,3],[-.23,.065,3],[.48,.06,3],[-.13,-.018,3]]);
  p.patch("rgGold",[[-.38,-.047,4],[.46,.048,4],[.15,-.048,4],[-.12,-.069,4]]);
  p.brace("rgIndigo",-.50,-.055,.418,.05,.015,5);
  for(let j=0;j<4;j++)p.brace("rgTeal",-.24+j*.111,.07,-.18+j*.111,.006,.014,5);
}

export function quillBend(){
  const m=mesh("ink-quill");
  m.decoration=true;
  // Coat the opaque wooden beam below the raised deck. Keep the space
  // between balusters and the entire undercroft open to existing views.
  fascia(panel(m,([u,v,d])=>[-14.49954+d*.00019,2.627+v,17.25+u],-1));
  for(const s of [-1,1]){
    fascia(panel(m,([u,v,d])=>[-15.5+u,2.627+v,17.25+s*(1.25046+d*.00019)],s));
    // Stack the inks in print order, then flatten them just above the grout.
    // Paint is visible on stone but contributes no depth to a passing boot.
    const z=s<0?14.85:20.20;
    const start=m.faces.length;
    quill(panel(m,([u,v,layer])=>[-13.4-u,layer,z+s*v],s),s<0);
    const layers=m.faces.splice(start);
    const order=face=>m.vertices[face.indices[0]][1];
    layers.sort((a,b)=>order(a)-order(b));
    for(const face of layers){
      face.decal=true;
      for(const index of face.indices)m.vertices[index][1]=-.029;
      m.faces.push(face);
    }
  }
  return m;
}
