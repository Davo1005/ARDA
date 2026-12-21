import { face, mesh } from "../../depot/geometry.js";
import { grip, roundel, shape } from "./bases/exterior.js";
import { bladeGlove } from "./gloves.js";
import { photograph } from "./studio.js";

// Close-up profiles follow the original painted panels in the Chroma grid.
// Each run traces the visible edge from the shoulder to the tip.
const profiles = {
  35: {sign:-1, width:4.1, root:6, lean:.72, face:"#93a1ae",
    edge:[[-1,6,0],[-2,10,1.25],[-4,14,1.45],[-8,18,1.55],[-14,21,0]]},
  36: {sign:1, width:4.8, root:4.1, lean:.88, face:"#697680",
    edge:[[4.1,4.1,0],[4.3,18.5,1.55],[2.5,22.1,1.15],[.7,24.7,0]]},
  37: {sign:1, width:3.5, root:3.7, lean:.80, face:"#53616c",
    edge:[[2.9,4,0],[3.2,17,1.55],[1.1,25,.6],[-.1,25.6,0]]},
  38: {sign:1, width:4, root:4, lean:.75, face:"#79818a",
    edge:[[4,4,0],[5.8,13,1.15],[5.5,23,1.25],[2.2,29,0]]}
};

function closeup(tool,slot,profile) {
  const {width,sign,edge,face:steel,root}=profile;
  const model=mesh(tool.mesh.id);
  const materials={...tool.materials};
  for (const [name,color] of Object.entries({
    skinPanel:steel,skinTrim:"#b0bbc3",skinFront:"#c5ccd0",honed:"#e2ebed",
    grind:"#b2bec7",flat:"#424e59",pin:"#d0c5aa",inset:"#1a1d20",polymer:"#34383a",
    guard:"#525a5d",liner:slot===35?"#a28155":"#838b8d",rubber:"#292b2f"
  })) materials[name]={color};
  const art={mesh:model,materials};
  // Retain every clipped paint patch. Narrow only the thickness of the
  // collectible's panel so the spine reads as steel at arm's length.
  for(const {material,indices} of tool.mesh.faces){
    if(!material.startsWith("finish-") && !material.startsWith("skin")) continue;
    face(model,material,indices.map(i=>{
      const [x,y,z]=tool.mesh.vertices[i];
      return [x/width,y,z*sign];
    }));
  }
  // The ground bevel and the bright edge taper independently towards the tip.
  let prev;
  for(const [z,y,w] of edge) {
    const row=[[-.5,0],[-.14,.82],[0,1],[.14,.82],[.5,0]].map(([x,t])=>
      [x*.008,y*.008,(z*sign+t*w)*.008]);
    if(prev)for(let j=0;j<4;j++)
      face(model,j===0||j===3?"grind":"honed",[prev[j],prev[j+1],row[j+1],row[j]]);
    prev=row;
  }
  // Bring the two planes together at the end of each painted panel.
  const tips={
    35:[[14,21],[13,22],[16.8,21.6]],
    36:[[.7,24.7],[-.5,24.7],[.15,25.9]],
    37:[[-.1,25.6],[-1,25],[-.15,26.3]],
    38:[[2.2,29],[.6,29.5],[.9,31.6]]
  };
  const [a,b,p]=tips[slot];
  const at=([z,y],side)=>[side*.004,y*.008,z*.008];
  const point=at(p,0);
  for(const side of [-1,1]){
    face(model,"grind",[at(a,side),at(b,side),point]);
    face(model,"honed",[at(side<0?a:b,-1),at(side<0?a:b,1),point]);
  }
  if(!tool.mesh.faces.some(f=>f.material.startsWith("finish-"))){
    // Shallow facets sit just above the unpainted satin face.
    if(slot===35){
      shape(art,[[-1.9,7.2],[-.5,7.3],[.1,11],[2.6,15.8],[8.3,20.3],[12.8,21.7],
        [8,21],[2,17],[-1,12]],1.03,"flat","grind");
    }else{
      const dz=slot===38?3:0;
      const top=slot===38?26:22;
      shape(art,[[-1+dz,6],[.3+dz,6],[1.3+dz,top-4],[dz,top],[-.75+dz,top-5]],1.03,"flat","grind");
      shape(art,[[-1+dz,6],[-.75+dz,top-5],[dz,top],[-1.25+dz,top-5]],1.07,"grind","honed");
    }
  }

  // Flared pommel, layered grip, bevelled finger stop and a recessed stud.
  grip(art,[[-14,0,2.4,2.2],[-13.6,0,3,2.7,"guard"],[-13,0,3.1,2.8,"liner"],
    [-12.7,0,3.2,2.8,"inset"],[-12.2,0,3.3,2.9,"polymer"],
    [-8,0,2.6,2.55,"rubber"],[-2,0,2.9,2.7,"rubber"],[2,0,2.9,2.7,"rubber"],
    [2.3,0,3.2,2.95,"liner"],[2.6,0,3.2,3,"inset"]]);
  const span=slot===36 ? 6 : 4.8;
  shape(art,[[-span,2.2],[-3,1.65],[3,1.65],[span,1.1],[span+.42,2.3],
    [3,3.4],[2.5,root+.7],[-2.3,root+.6],[-3.1,3.6],[-span,3.3]],5.9,"guard","flat");
  shape(art,[[-span,2.25],[-3,1.7],[3,1.7],[span,1.15],[span,1.55],[3,2.1],
    [-3,2.1],[-span,2.65]],6,"liner","guard");
  roundel(art,0,3.2,1.18,1.18,6.05,"inset","flat");
  roundel(art,0,3.2,.83,.83,6.12,"pin","guard");
  roundel(art,0,3.2,.4,.4,6.15,"flat","flat");
  for(let i=0;i<3;i++){
    const z=-2.6+i*.47;
    shape(art,[[z,2.25],[z+.2,2.25],[z+.35,3.25],[z+.15,3.25]],6.1,"liner","inset");
  }
  return art;
}

export function bladeImage(tool,slot,team,scale) {
  const profile=profiles[slot];
  const c=Math.cos(profile.lean), s=Math.sin(profile.lean);
  const tilt=([x,y,z])=>[x,(y+.04)*c-z*s-.04,(y+.04)*s+z*c];
  const blade=closeup(tool,slot,profile);
  blade.mesh.vertices=blade.mesh.vertices.map(([x,y,z])=>tilt([x,y+.008,z]));
  const glove=bladeGlove(team,tilt);
  const left=-.66, top=.59;
  const width=Math.ceil(1.34*scale),height=Math.ceil((top+.49)*scale);
  const project=([x,y,z])=>{
    const d=.89*x+.45*z-.14*(y+.04);
    const focal=2.03/(1+d*.82);
    const u=(.45*x-.89*z)*focal, v=(y+.04+.12*x+.06*z)*focal;
    return [(u-left)*scale,(top-v)*scale,d];
  };
  const {pixels}=photograph([blade,glove],project,width,height,scale);
  return {left,top,grip:project([0,-.04,0]).slice(0,2),width,height,pixels};
}

export function heldBlade(tool,slot,team,scale,prepared) {
  const {left,top,grip,width,height,pixels}=prepared ?? bladeImage(tool,slot,team,scale);
  const surface=document.createElement("canvas");
  surface.width=width;
  surface.height=height;
  surface.getContext("2d").putImageData(new ImageData(pixels,width,height),0,0);
  return {surface,scale,left,top,blade:true,grip};
}
