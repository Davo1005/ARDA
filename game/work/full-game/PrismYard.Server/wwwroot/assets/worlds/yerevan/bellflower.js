import {box,face,mesh,instance} from "../../depot/geometry.js";
import lines from "../../frontlines.json" with {type:"json"};

const relay=lines.yerevan.cover[6];
const ink="flRubber",trim="flCopper",gold="ffBrass",paper="ffIvory",dark="flGlazedDark";
const at=(u,y,d)=>[relay.x-u,y,relay.z+relay.d/2-.021+d*.001];
const strokes={
  0:[0,1,2,4,5,6],1:[2,5],4:[1,2,3,5],7:[0,2,5]
};
const segments=[
  [0,.074,.079,.016],[-.041,.037,.016,.070],[.041,.037,.016,.070],
  [0,0,.079,.017],[-.041,-.037,.016,.070],[.041,-.037,.016,.070],[0,-.074,.079,.016]
];

// Look south at the north end of the relay. Positive dial coordinates
// point left in world space. Clip both rolls to the same pair of slots.
function rolls(patch,time,cut){
  const rect=(material,x,y,w,h,d)=>{
    const a=x-w/2,b=x+w/2,l=y-h/2,r=y+h/2;
    patch(material,[at(a,l,d),at(a,r,d),at(b,r,d),at(b,l,d)]);
  };
  const phase=(i,start,duration)=>Math.max(0,Math.min(1,(time-start-i*130)/duration));
  for(let i=0;i<2;i++){
    const x=i ? .078 : -.078;
    const u=cut?0:phase(i,1210,460),shift=u*u*(3-2*u);
    rect(ink,x,1.432,.144,.202,9);
    for(let row=0;row<=1;row++){
      const n=(row?[1,7]:[0,4])[i];
      for(const k of strokes[n]){
        const [dx,dy,w,h]=segments[k],mid=dy+(row-shift)*.21;
        const low=Math.max(-.096,mid-h/2),high=Math.min(.096,mid+h/2);
        if(high-low>.00001)rect(row?"ffJaw":paper,x+dx,1.432+(high+low)/2,w,high-low,12);
      }
    }
    rect(trim,x,1.432,.143,.005,13);
  }
  for(let i=0;i<4;i++){
    const lit=time>=170+i*265 && (!cut || i<3);
    const x=(i-1.5)*.078;
    rect(trim,x,1.285,.062,.046,9);
    rect(lit?(i===3?"flLamp":"ffJaw"):ink,x,1.285,.049,.033,12);
  }
}

export function withCallBox(scene){
  const m=mesh("rosevault-calls");
  m.decoration=true;
  box(m,trim,...at(0,1.40,2),.398,.316,.004);
  box(m,dark,...at(0,1.40,5),.380,.301,.003);
  for(const x of [-.176,.176])for(const y of [1.265,1.534])
    box(m,gold,...at(x,y,8),.012,.012,.002);
  rolls((material,points)=>face(m,material,points),0,false);
  return {...scene,meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}

const colour={
  flRubber:[18,29,38],flCopper:[161,109,63],ffIvory:[255,239,191],
  ffJaw:[139,255,218],flLamp:[255,123,33]
};

// The static mesh stays on 04. Only this visitor sees the porters' reply.
export function trainReply(camera,{active,player}={}){
  const state=player?.bellflower;
  if(active || !state || camera.z<=relay.z+relay.d/2)return;
  const faces=[];
  const time=state.still || state.stage==="hold" ? 1800 : state.elapsed;
  rolls((mat,points)=>faces.push({color:colour[mat],opacity:1,
    points:points.map(([x,y,z])=>[x,y,z+.007])}),time,state.stage==="cut");
  return faces;
}
