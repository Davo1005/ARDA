import {mesh,instance} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const colours={
  rgIndigo:"#14243e",rgBlack:"#0a1625",rgVermilion:"#f84728",rgOrange:"#ff8541",
  rgGold:"#ffcf57",rgPaper:"#fff1cf",rgMint:"#71f0cb",rgTeal:"#097a78",
  rgSky:"#2499b1",rgIvory:"#fffcec",rgRust:"#9f3026"
};
const finishes=Object.fromEntries(Object.entries(colours).map(([k,color])=>[k,{color}]));

// A registration target from the print shop. The coloured quarters meet at
// the intersection when the crew has all four passes of ink aligned.
function target(p,x,y,r,z,d){
  p.disk("rgPaper",x,y,z,r,24);
  p.disk("rgIndigo",x,y,z+d,r*.83,24);
  const ink=["rgMint","rgGold","rgVermilion","rgPaper"];
  for(let i=0;i<4;i++){
    const arc=Array.from({length:7},(_,j)=>{
      const a=i*Math.PI/2+j*Math.PI/12;
      return [x+Math.cos(a)*r*.65,y+Math.sin(a)*r*.65,z+d*2];
    });
    p.patch(ink[i],[[x,y,z+d*2],...arc]);
  }
  p.rect("rgIndigo",x,y,z+3*d,2.35*r,r*.105);
  p.rect("rgIndigo",x,y,z+3*d,r*.105,2.35*r);
  p.disk("rgPaper",x,y,z+4*d,r*.18,10);
}

// The printers turn the original wing into a bird breaking through the
// broadcast bars. On the adjoining sheet the relay watches the same sunrise.
function broadsides(m,side){
  for(const bird of [true,false]){
    const x=bird?-.773:.273;
    const p=panel(m,([u,y,z])=>[x+u*side,y,12.25+side*z],side);
    const shape=(mat,z,pts)=>p.patch(mat,pts.map(([u,y])=>[u,y,z]));
    p.rect("rgPaper",0,1.019,.356,.725,.954);
    p.rect("rgIndigo",0,1.045,.357,.655,.823);
    p.rect(bird?"rgTeal":"rgRust",0,1.104,.358,.59,.623);
    if(bird){
      p.disk("rgGold",-.035,1.135,.359,.236,24);
      for(let i=0;i<4;i++)p.rect("rgOrange",-.035,.946+.04*i,.360,.268+.043*i,.023);
      // Two blocks of skyline underneath the split tail.
      for(let i=-4;i<=4;i++){
        const h=.065+((i+5)*3%7)*.018;
        p.rect("rgIndigo",i*.067,.786+h/2,.361,.069,h);
        if(i%2===0)p.rect("rgGold",i*.067,.815,.362,.024,.02);
      }
      shape("rgBlack",.362,[[-.274,1.18],[.096,1.072],[-.13,.886]]);
      shape("rgIvory",.363,[[-.26,1.334],[.081,1.129],[-.058,1.067]]);
      shape("rgMint",.364,[[-.2,1.155],[.057,1.099],[-.12,1.016]]);
      shape("rgIvory",.365,[[-.161,.935],[.012,1.16],[.185,1.242],[.133,1.081]]);
      shape("rgPaper",.366,[[.112,1.142],[.18,1.241],[.301,1.173]]);
      p.disk("rgIndigo",.147,1.177,.367,.022,8);
      p.brace("rgIvory",-.045,1.086,.219,1.366,.039,.363);
      p.brace("rgMint",.02,1.082,.25,1.30,.028,.364);
    }else{
      for(let i=-2;i<=2;i++)p.rect("rgVermilion",i*.12,1.114,.359,.055,.59);
      shape("rgIndigo",.360,[[-.307,1.12],[-.134,1.286],[.134,1.286],[.307,1.12],[.134,.954],[-.134,.954]]);
      p.disk("rgPaper",0,1.12,.361,.157,20);
      p.disk("rgBlack",0,1.12,.362,.129,20);
      p.disk("rgVermilion",0,1.12,.363,.071,16);
      p.disk("rgGold",-.019,1.146,.364,.025,10);
      for(const s of [-1,1]){
        p.rect("rgGold",.217*s,1.12,.364,.084,.015);
        p.rect("rgPaper",.256*s,1.347,.36,.07,.017);
        p.rect("rgPaper",.281*s,1.321,.36,.018,.068);
      }
      for(let i=-3;i<=3;i++)p.rect("rgGold",i*.06,.879,.361,.028,i%2===0?.064:.039);
    }
    // Fine printer's furniture stays inside the outer folds and clamps.
    for(const s of [-1,1]){
      p.rect("rgGold",s*.215,1.435,.36,.145,.015);
      p.rect("rgPaper",s*.2,.732,.36,.174,.018);
      p.rect("rgPaper",s*.175,.692,.36,.124,.012);
    }
    target(p,0,.711,.092,.36,.0015);
    for(const [i,mat] of ["rgIndigo","rgTeal","rgVermilion","rgGold"].entries())
      p.rect(mat,(i-1.5)*.145,.585,.36,.145,.035);
  }
}

function returnEdge(m){
  // The narrow face has a raised latch. Keep the colour plates above and
  // below it. The eastmost point stays inside the cabinet at x = 0.95.
  // Compress the ink layers above the wood at .9428. At full depth a
  // grazing view from the ramp lost the last pixel of a moving player.
  const end=panel(m,([u,y,d])=>[.943+d*.25,y,12.25-u],1);
  end.rect("rgBlack",0,1.345,0,.546,.496);
  end.rect("rgGold",0,1.345,.001,.498,.46);
  end.rect("rgTeal",0,1.345,.002,.452,.422);
  target(end,0,1.345,.183,.0025,.00075);
  end.rect("rgBlack",0,.568,0,.528,.456);
  for(let i=0;i<3;i++){
    const y=.453+i*.116;
    for(const s of [-1,1])end.brace(i===1?"rgMint":"rgGold",s*.16,y+.041,0,y-.034,.053,.002);
  }
  for(const s of [-1,1]){
    // The dotted register continues around each return under the cap.
    const p=panel(m,([x,y,d])=>[x,y,12.25+s*d],s);
    p.rect("rgIndigo",.562,1.751,.366,.744,.147);
    for(let j=0;j<5;j++)p.brace(j===0?"rgVermilion":"rgGold",.284+j*.131,1.704,.343+j*.131,1.798,.067,.368);
    p.rect("rgMint",.914,1.751,.368,.034,.126);
  }
}

export function withRegister(scene){
  const m=mesh("register-screen");
  m.decoration=true;
  for(const side of [-1,1])broadsides(m,side);
  returnEdge(m);
  return {...scene,materials:{...scene.materials,...finishes},meshes:[...scene.meshes,m],
    instances:[...scene.instances,instance(m.id,0,0,0)]};
}
