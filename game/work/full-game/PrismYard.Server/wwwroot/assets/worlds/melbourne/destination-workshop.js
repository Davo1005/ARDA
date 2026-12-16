import {box,face,instance,mesh,strut} from "../../depot/geometry.js";
import {sign} from "./arcade.js";
import {buildDestinationBlind,destinationBlindMaterials} from "./destination-blind.js";

const colors={
  blindBrick:"#a16d54", blindLime:"#c3af88", blindSill:"#95826a", blindRail:"#476b61",
  blindWindow:"#a9bfaf", blindFloor:"#b5ab90", blindOchre:"#cfaa65", blindRoof:"#83988d"
};
const workshopShellMaterials=Object.fromEntries(Object.entries(colors).map(([key,color])=>[key,{color}]));

// Mounted above the tram-side pavement. The existing stop flag stands a few metres to the south.
function tramLaneSign(m,terrace) {
  const wall=terrace.x+terrace.w/2, z=terrace.z-terrace.d/2+1.62;
  box(m,"blindOchre",wall+.038,1.68,z,.081,.86,2.06);
  box(m,"blindRail",wall+.079,1.68,z,.033,.785,1.99);
  box(m,"blindOchre",wall+.101,1.69,z,.010,.017,1.84);
  for(const [word,y,dir] of [["BOOKS",1.88,1],["BLINDS",1.49,-1]]) {
    const point=(u,v)=>[wall+.105,y+v,z+u];
    sign(m,word,.052,(u,v)=>point(u-dir*.16,v));
    box(m,"blindOchre",wall+.102,y,z+dir*.62,.015,.052,.18);
    face(m,"blindOchre",[[.67,.113],[.85,0],[.67,-.113]].map(([u,v])=>point(dir*u,v)));
  }
}

// A vitreous enamel tram front identifies this workroom when viewed from the rails.
function tramBadge(m,wall) {
  const x=wall.x+wall.w/2,z=wall.z,y=1.48;
  function plate(mat,points,depth){face(m,mat,points.map(([u,v])=>[x+depth,y+v,z+u]));}
  const chamfer=(w,h,c)=>[[-w+c,-h],[w-c,-h],[w,-h+c],[w,h-c],[w-c,h],[-w+c,h],[-w,h-c],[-w,-h+c]];
  plate("blindOchre",chamfer(.64,.70,.11),.008);
  plate("blindRail",chamfer(.594,.65,.092),.013);
  plate("blindLime",chamfer(.321,.313,.063).map(([u,v])=>[u,v-.027]),.018);
  for(const side of [-1,1]){
    plate("blindWindow",[[.026,.140],[.263,.140],[.263,-.008],[.026,-.008]].map(([u,v])=>[u*side,v]),.023);
    plate("blindRail",[[.042,.143],[.270,.143],[.270,.168],[.042,.168]].map(([u,v])=>[u*side,v]),.023);
    const wheel=Array.from({length:12},(_,i)=>[side*.186+.067*Math.cos(i*Math.PI/6),-.364+.068*Math.sin(i*Math.PI/6)]);
    plate("blindOchre",wheel,.022);
  }
  plate("blindRail",[[-.163,-.18],[.163,-.18],[.163,-.129],[-.163,-.129]],.025);
  for(const [a,b] of [[[-.19,.325],[.065,.495]],[[.065,.495],[.19,.325]]]){
    strut(m,"blindOchre",[x+.022,y+a[1],z+a[0]],[x+.022,y+b[1],z+b[0]],.025);
  }
}

function buildWorkshopShell(walls,doors,terrace) {
  const m=mesh("melbourne-destination-workshop");
  for(const b of walls) {
    const alongX=b.w>b.d;
    const outer=b.id==="blind-west"||b.id.startsWith("blind-south")?-1:1;
    const length=alongX?b.w:b.d;
    const part=(mat,u,y,v,w,h,d)=>box(m,mat,b.x+(alongX?u:v*outer),y,b.z+(alongX?v*outer:u),
      alongX?w:d,h,alongX?d:w);
    part("blindLime",0,b.h/2,0,length,b.h,.16);
    part("blindBrick",0,b.h/2,.073,length,b.h,.033);
    part("blindSill",0,.19,0,length+.012,.38,.193);
    part("blindRail",0,2.81,0,length,.14,.207);
    if(b.id==="blind-east-south") tramBadge(m,b);
    // Small clerestory sashes are set high on the tram and crosswalk exterior elevations.
    if(b.id==="blind-east-south"||b.id==="blind-south-east"){
      const count=Math.max(1,Math.floor(length/1.1));
      for(let i=0;i<count;i++) {
        const w=length/count-.18,u=-length/2+(i+.5)*length/count;
        part("blindRail",u,2.41,.10,w,.48,.035);
        part("blindWindow",u,2.41,.126,w-.09,.38,.018);
        part("blindRail",u,2.41,.139,.039,.39,.019);
      }
    }
  }
  for(const d of doors) {
    const south=d.axis==="x";
    const at=(u,y,v)=>south?[d.x+u,y,d.z-v]:[d.x+v,y,d.z+u];
    const part=(mat,u,y,v,w,h,depth)=>box(m,mat,...at(u,y,v),south?w:depth,h,south?depth:w);
    for(const side of [-1,1])part("blindRail",side*(d.width/2+.037),d.height/2,0,.074,d.height,.213);
    part("blindRail",0,(d.height+3)/2,0,d.width,3-d.height,.20);
    for(const side of [-1,1]) {
      const cy=2.69;
      part("blindOchre",0,2.92,.111*side,d.width+.084,.038,.027);
      const name=side===1?"TRAM BLINDS":south?"CROSSING":"BOOKS";
      sign(m,name,.039,(u,v)=>at(u*side,cy+v,side*.108));
      for(const shift of [-.91,.91]) {
        const corners=Array.from({length:12},(_,i)=>at(shift+.074*Math.cos(i*Math.PI/6),
          cy+.074*Math.sin(i*Math.PI/6),side*.110));
        face(m,"blindLime",corners);
        part("blindRail",shift,cy,side*.116,.085,.024,.010);
      }
    }
  }
  const west=walls.find(b=>b.id==="blind-west").x;
  const east=doors.find(d=>d.axis==="z").x;
  const south=doors.find(d=>d.axis==="x").z;
  const north=walls.find(b=>b.id==="blind-north").z,mid=(west+east)/2;
  box(m,"blindFloor",mid,-.023,(south+north)/2,east-west,.054,north-south);
  for(let x=west+.33;x<east;x+=.32){
    face(m,"blindSill",[[x,.007,south+.08],[x,.007,north-.08],[x+.012,.007,north-.08],[x+.012,.007,south+.08]]);
  }
  for(const side of [-1,1]) {
    const eave=side<0?west-.10:east+.12;
    const roof=(x,z,y)=>[x,y,z];
    const panel=[roof(eave,south-.12,3),roof(eave,north+.12,3),roof(mid,north+.12,3.58),roof(mid,south-.12,3.58)];
    if(side>0)panel.reverse();
    face(m,side<0?"blindRoof":"blindWindow",panel);
    face(m,side<0?"blindLime":"blindWindow",panel.slice().reverse().map(([x,y,z])=>[x,y-.035,z]));
    for(let i=0;i<=6;i++){
      const z=south+.02+i*(north-south-.04)/6;
      strut(m,"blindRail",[eave,2.978,z],[mid,3.56,z],.069);
    }
    for(const z of [south,north])face(m,"blindLime",[[mid,3.58,z],[eave,3.0,z],[mid,3.0,z]]);
  }
  strut(m,"blindRail",[mid,3.59,south-.14],[mid,3.59,north+.14],.086);
  const tramDoor=doors.find(d=>d.axis==="z");
  // Cantilevered edge clears the entire boarding aisle, including the two-faced lintel.
  box(m,"blindRail",east+.19,2.99,tramDoor.z,.45,.071,tramDoor.width+.26);
  box(m,"blindOchre",east+.408,2.967,tramDoor.z,.028,.056,tramDoor.width+.26);
  for(const side of [-1,1]) {
    const z=tramDoor.z+side*(tramDoor.width/2+.08);
    strut(m,"blindRail",[east+.09,2.68,z],[east+.39,2.96,z],.039);
  }
  if (terrace) tramLaneSign(m,terrace);
  return m;
}


export function withDestinationBlindWorkshop(scene,plan) {
  // A previous city edition can use the same scene code with its original map.
  const room=plan.rooms?.find(r=>r.id==="destination-blind-workshop");
  const cabinet=plan.blocks?.find(b=>b.id==="blind-roller-case");
  if(!room || !cabinet)return scene;
  const doors=["blind-tram-door","blind-crosswalk-door"].map(id=>plan.doors?.find(d=>d.id===id));
  const walls=["blind-west","blind-north","blind-south-west","blind-south-east","blind-east-south","blind-east-north"]
    .map(id=>plan.blocks.find(b=>b.id===id && b.kind==="wall"));
  if(doors.some(d=>!d) || walls.some(w=>!w))return scene;
  const shell=buildWorkshopShell(walls,doors,plan.blocks.find(b=>b.id==="west-terrace-a"));
  const fittings=[buildDestinationBlind(1),buildDestinationBlind(2)];
  function decorate(base) {
    function destinationBlindScene(stop) {
      if(stop!==1 && stop!==2) throw new RangeError("Select tram destination 1 or 2.");
      return states[stop-1];
    }
    const materials={...base.materials,...workshopShellMaterials,...destinationBlindMaterials};
    const instances=[...base.instances,instance(shell.id,0,0,0),instance(fittings[0].id,0,0,0)];
    const states=fittings.map(blind=>({...base,materials,instances,destinationBlindScene,
      meshes:[...base.meshes,shell,blind]}));
    return states;
  }
  const states=decorate(scene);
  if(scene.prepareBackground) {
    let ready;
    states.forEach((state,i)=>{
      state.prepareBackground=async()=>{
        ready??=Promise.resolve(scene.prepareBackground()).then(prepared=>prepared===scene ? states : decorate(prepared));
        return (await ready)[i];
      };
    });
  }
  return states[0];
}
