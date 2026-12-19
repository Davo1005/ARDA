import {box, instance, mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const colours={
  smIron:"#182632",smCopper:"#a57148",smBronze:"#634735",smSea:"#48d9c7",
  smGold:"#ffbf47",smCobalt:"#123c71",smCream:"#fff0ca",smClay:"#ee6a39",
  smGlass:"#34495b",smRed:"#ff4027",smAmber:"#ff9251",smShade:"#071524"
};
const materials=Object.fromEntries(Object.entries(colours).map(([name,color])=>[name,{color}]));

// Fired slip on the west leaves. A bowl, the firing and a finished wrist
// splint. The last two ties match the straps on the casting trolley.
function makersTile(p,step){
  const patch=(material,points,z)=>p.patch(material,points.map(([x,y])=>[x,y,z]));
  const diamond=(mat,x,y,r,z)=>patch(mat,[[x-r,y],[x,y+r],[x+r,y],[x,y-r]],z);
  p.rect("smCopper",0,0,.009,.864,.931);
  p.rect("smCream",0,0,.011,.826,.89);
  p.rect("smCobalt",0,0,.013,.773,.837);
  for(const s of [-1,1]){
    for(const a of [-1,1]){
      diamond("smSea",s*.312,a*.341,.048,.015);
      p.brace("smSea",s*.327,a*.129,s*.327,a*.248,.018,.015);
    }
  }
  p.rect("smSea",0,.347,.015,.395,.018);
  for(let i=0;i<=step;i++)diamond("smGold",(i-step/2)*.115,-.339,.043,.016);

  if(step===0){
    patch("smCream",[[-.28,.067],[.28,.067],[.124,-.178],[-.124,-.178]],.017);
    p.rect("smGold",0,.095,.019,.588,.056);
    p.rect("smCream",0,-.193,.019,.254,.043);
    for(const s of [-1,1]){
      p.brace("smCobalt",s*.184,.035,s*.121,-.076,.029,.021);
      p.brace("smSea",s*.084,.158,s*.151,.247,.037,.019);
    }
    diamond("smClay",0,-.023,.077,.021);
  }else if(step===1){
    patch("smCream",[[-.23,-.065],[-.175,.12],[.01,.292],[.02,-.204],[-.123,-.204]],.017);
    patch("smGold",[[.003,-.204],[.003,.086],[.18,.197],[.234,-.066],[.112,-.204]],.018);
    patch("smClay",[[-.126,-.094],[.035,.126],[.096,-.121],[.02,-.202],[-.072,-.202]],.02);
    p.rect("smSea",0,-.245,.016,.49,.029);
  }else{
    patch("smCream",[[-.18,-.248],[.08,-.205],[.16,.185],[-.067,.235]],.017);
    patch("smCream",[[.071,.058],[.214,.212],[.265,.129],[.111,-.036]],.018);
    for(const y of [-.107,.078]){
      const x=y*.22;
      p.brace("smCobalt",x-.168,y+.043,x+.15,y-.02,.089,.02);
      p.brace("smGold",x-.168,y+.043,x+.15,y-.02,.056,.022);
    }
  }
}

// Each reader carries the same lens. The red bars count the remaining seals.
function reader(p,step){
  p.rect("smGlass",0,0,.01,.824,.883);
  p.rect("smIron",0,0,.012,.792,.84);
  for(const k of [-1,1]){
    for(const side of [-1,1])p.disk("smCopper",k*.335,side*.354,.014,.022,6);
    p.brace("smGlass",k*.335,.269,k*.218,.347,.04,.014);
    p.rect("smAmber",k*.319,-.012,.015,.04,.167);
  }
  p.disk("smShade",0,.048,.014,.279,12);
  p.band("smCopper",0,.048,.253,.218,.015,.024,12);
  p.disk("smRed",0,.048,.026,.189,12);
  p.disk("smShade",0,.048,.028,.122,12);
  p.rect("smAmber",0,.048,.03,.151,.043);
  p.disk("smCream",-.076,.154,.031,.021,6);
  for(let i=0;i<3;i++)p.rect(i<3-step?"smRed":"smGlass",(i-1)*.149,-.305,.016,.113,.042);
}

export function withSlipmark(scene,doors){
  const marks=mesh("slipmark-doorways");
  marks.decoration=true;
  const gates=["entry","inside","exit"].map(id=>doors.find(door=>door.id===id));
  for(const [step,door] of gates.entries()){
    for(const facing of [-1,1]){
      // Three faces have parked sliding leaves. The reverse side mounts
      // directly to the plaster. Neither plate enters the clear opening.
      const leaves=step===2 ? facing===1 : facing===-1;
      const depth=leaves ? .318 : .2;
      for(const side of [-1,1]){
        const x=door.x+side*2.38;
        const at=d=>door.z+facing*(depth+d);
        const p=panel(marks,([u,v,d])=>[x+u,1.928+v,at(d)],facing);
        box(marks,"smIron",x,1.928,at(.003),.884,.942,.011);
        if(side<0)makersTile(p,step);
        else reader(p,step);
        // A second row is readable while crouched. Broken turquoise
        // brushstrokes point inward, red slots sit under the reader.
        if(side<0){
          for(const u of [-.224,.075]){
            for(const k of [-1,1])p.brace("smSea",u,-1.178+k*.144,u+.16,-1.178,.061,.009);
          }
        }else{
          p.rect("smIron",0,-1.178,.009,.682,.172);
          for(let i=-2;i<=2;i++)p.brace("smRed",i*.122-.023,-1.225,i*.122+.023,-1.131,.052,.012);
        }
      }
    }
  }
  return {...scene,materials:{...scene.materials,...materials},
    meshes:[...scene.meshes,marks],instances:[...scene.instances,instance(marks.id,0,0,0)],
    viewFaces:readerReply};
}

// Only a visitor following the potters sees the iris blink and the three
// seals turn green. These faces never enter the shared arena.
function readerReply(camera,eye,{player,active}){
  const state=player?.slipmark;
  if(active || !state)return;
  const {step,accepted,elapsed,still}=state;
  const z=(step-1)*12-(step===2 ? .2 : .318)-.04;
  if(camera.z>=z)return;
  const t=still?1:Math.min(elapsed/660,1);
  const faces=[];
  const add=(color,pts,d=0)=>faces.push({color,points:pts.map(([x,y])=>[2.38+x,1.928+y,z-d]),opacity:1});
  const bar=(color,x,y,w,h,d)=>add(color,[[x-w,y-h],[x+w,y-h],[x+w,y+h],[x-w,y+h]],d);
  const dark=[7,21,36],mint=[69,255,176],hot=[255,86,41],white=[232,255,224];
  const signal=accepted?mint:hot;
  const iris=(r,color,d)=>add(color,Array.from({length:16},(_,i)=>{
    const a=i*Math.PI/8;
    return [r*Math.cos(a),.048+r*Math.sin(a)];
  }),d);
  iris(.208,dark,0);
  iris(.18*(.14+.86*Math.abs(Math.cos(t*Math.PI))),signal,.002);
  if(t>.55){
    if(accepted){
      add(dark,[[-.125,.038],[-.088,.074],[-.025,.008],[-.025,-.061]],.004);
      add(dark,[[-.025,-.061],[-.025,.008],[.091,.137],[.131,.099]],.004);
    }else{
      for(const sign of [-1,1])add(dark,[[-.11,.048+sign*.066],[-.066,.048+sign*.11],[.11,.048-sign*.066],[.066,.048-sign*.11]],.004);
    }
  }
  for(let i=0;i<3;i++){
    const x=(i-1)*.149,lit=i<step || (i===step && accepted && t>.52);
    bar(lit?mint:dark,x,-.305,.061,.026,.002);
    if(lit)bar(white,x,-.302,.041,.006,.004);
  }
  return faces;
}
