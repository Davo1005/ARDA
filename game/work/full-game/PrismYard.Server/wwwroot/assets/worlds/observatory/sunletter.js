import {face} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const enamel={
  slInk:{color:"#17283a"},slCord:{color:"#d68436"},slGold:{color:"#ffbf43"},
  slFold:{color:"#ca9b63"},slPaper:{color:"#ffeaba"},slFlap:{color:"#fff8db"},
  slWax:{color:"#ee4025"},slStamp:{color:"#a22721"},slBeam:{color:"#61e7fe"}
};

// Fold the same field message at three sizes. A cream flap and a cord
// under the red wax distinguish it from the equipment's metal nameplates.
function letter(p){
  p.rect("slInk",0,0,0,2.10,1.31);
  p.rect("slFold",0,0,.1,1.98,1.17);
  for(const k of [-1,1]){
    p.patch("slPaper",[[k*.99,.46,.2],[k*.99,-.51,.2],[k*.18,-.026,.2]]);
  }
  p.patch("slPaper",[[-.934,-.585,.3],[.934,-.585,.3],[0,-.014,.3]]);
  p.patch("slFlap",[[-.99,.585,.4],[.99,.585,.4],[0,-.018,.4]]);
  p.brace("slCord",-1.015,.063,1.015,-.15,.079,.5);
  p.brace("slCord",-.054,.601,.083,-.597,.082,.5);
  p.disk("slStamp",0,-.046,.6,.292,10);
  p.disk("slWax",0,-.018,.7,.242,9);
  p.brace("slPaper",-.05,-.115,.07,.102,.061,.8);
}

function radio(m,side){
  letter(panel(m,([x,y,d])=>[(.225-side*x*.084)/2.1,(1.278+y*.084)/1.85,
    side*(.367+d*.009)/.95],-1));
}

function mirrorFrames(m,side){
  const plate=([u,v,d])=>[u/3.585,v/1.85,side*d/.75];
  const p=panel(m,plate,side);
  const centre=.516*1.85,spacing=3.585*.91/3;
  for(const n of [-1,0,1]){
    const x=n*spacing;
    // The outer sights are parked at ten and two. Only the sealed cell
    // points to one o'clock. Keep the angle legible from either approach.
    const angle=(n?2*n:1)*Math.PI/6;
    const marker=panel(m,([u,v,d])=>plate([x-side*(Math.sin(angle)*v+Math.cos(angle)*u),
      centre+Math.cos(angle)*v-Math.sin(angle)*u,d]),side);
    marker.patch("slInk",[[-.079,.277,.364],[-.079,.351,.364],[0,.438,.364],
      [.079,.351,.364],[.079,.277,.364]]);
    marker.patch("slGold",[[-.064,.301,.366],[.064,.301,.366],[0,.416,.366]]);
    marker.disk("slCord",0,.297,.367,.029,8);
    marker.disk("slFlap",0,.297,.368,.017,6);
    // Three copper stitches bridge the repaired seam in each rubber seat.
    for(const k of [-1,1]){
      if(n && k===-side*n)continue;
      const u=x+k*.373;
      p.brace("slInk",u-k*.01,1.042,u-k*.081,1.163,.038,.365);
      for(let i=0;i<3;i++){
        const a=u-k*.02*i,b=1.05+.038*i;
        p.brace("slCord",a-k*.033,b,a+k*.009,b+.021,.016,.367);
      }
    }
  }
  for(const k of [-1,1]){
    p.brace("slCord",k*.27,.761,k*.089,.681,.018,.367);
    p.disk("slGold",k*.27,.761,.369,.023,8);
  }
  letter(panel(m,([u,v,d])=>plate([-side*u*.147,.71+v*.147,.368+d*.005]),-1));
}

// Open the backing around the seat. Replace the coplanar rubber face with
// a bevel, then repeat the three gold triangles over three equal mirrors.
function trailEnd(m,side){
  function takeCap(material){
    const i=m.faces.findIndex(f=>f.material===material &&
      f.indices.every(i=>{const [x,y]=m.vertices[i];return x===side*.5 && y>.11}));
    if(i<0)throw Error("Missing mirror cap");
    return m.faces.splice(i,1)[0].indices.map(i=>m.vertices[i]);
  }
  const steel=takeCap("flSteel"),rubber=takeCap("flRubber");
  const bed=rubber.map(([x,y,z])=>[side*.498,.511+(y-.511)*.91,z*.92]);
  for(let i=0;i<4;i++){
    const j=(i+1)%4;
    face(m,"flSteel",[steel[i],steel[j],rubber[j],rubber[i]]);
    face(m,"flRubber",[rubber[i],rubber[j],bed[j],bed[i]]);
  }
  face(m,"slInk",bed);
  const tile=(mat,h,...points)=>face(m,mat,points.map(([x,y])=>
    [side*(.498+h*.00031),.511+y/1.85,-side*x/.75]));
  for(const k of [-1,0,1]){
    const u=.125*k;
    tile("slGold",1,[u-.055,.028],[u+.055,.028],[u,.139]);
    tile("apBrass",1,[u-.059,-.062],[u-.031,-.125],[u+.031,-.125],[u+.059,-.062],
      [u+.031,.001],[u-.031,.001]);
    tile("apShadow",2,[u-.045,-.062],[u-.023,-.109],[u+.023,-.109],[u+.045,-.062],
      [u+.023,-.015],[u-.023,-.015]);
    tile("apFacet",3,[u-.045,-.062],[u+.023,-.015],[u-.023,-.015]);
  }
}

function receiver(m,side){
  const p=panel(m,([u,y,d])=>[u/2.45,y/1.30,side*d/.95],side);
  // Copper bypass at the left end. Keep the centre of each cut wire
  // exposed, and keep the three original cyan scan traces intact.
  for(const k of [-1,1]){
    const y=.939+k*.111;
    p.brace("slBeam",.823,y,.995,y,.017,.389);
    p.brace("slBeam",-.823,y,-.871,y,.019,.389);
    p.brace("slCord",-.951,y-.024,-.996,y,.019,.389);
    p.disk("slGold",-.874,y,.391,.023,7);
    p.disk("slGold",-.948,y-.024,.391,.023,7);
  }
}

export function withSunletter(scene){
  const chart=scene.meshes.find(m=>m.id==="parallax-alignment");
  letter(panel(chart,([u,v,d])=>[5.5+.174+u*.159,1.77-.191+v*.159,-3.858-d*.012],-1));
  function fitSweep(models){
    scene.fitSweep(models);
    const screen=models.find(m=>m.id==="frontline-screen-2");
    const lens=models.find(m=>m.id==="frontline-foundry");
    for(const side of [-1,1]){
      trailEnd(screen,side);
      mirrorFrames(screen,side);
      receiver(lens,side);
    }
  }
  function fitFieldRadio(m){
    scene.fitFieldRadio(m);
    for(const side of [-1,1])radio(m,side);
  }
  return {...scene,fitSweep,fitFieldRadio,materials:{...scene.materials,...enamel}};
}
