import {shopWindowArt, shopWindowPlacement} from "./shelf-window.js";

const {pane, displayLight, reflectedLight} = shopWindowPlacement;
const glaze = new Set(["porcelain","blueGlaze","cobalt","lidEdge"]);
const direction = (from,to) => {
  const v = to.map((n,i)=>n-from[i]);
  const length = Math.hypot(...v) || 1;
  return v.map(n=>n/length);
};
const dot = (u,v) => u.reduce((sum,n,i)=>sum+n*v[i],0);

function lightDisplay() {
  const materials = {}, glazedFaces = [];
  const meshes = shopWindowArt.meshes.map(mesh=>({...mesh,faces:mesh.faces.map(face=>{
    const points=face.indices.map(i=>mesh.vertices[i]);
    const [a,b,c]=points, u=b.map((n,i)=>n-a[i]), v=c.map((n,i)=>n-a[i]);
    const normal=direction([0,0,0],[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]);
    const center=a.map((_,i)=>points.reduce((sum,p)=>sum+p[i],0)/points.length);
    const light=direction(center,displayLight.position);
    const distance=Math.hypot(...center.map((n,i)=>n-displayLight.position[i]));
    const incident=Math.max(0,dot(normal,light));
    const band=Math.round(12*incident/(1+.35*distance*distance));
    const material="potters-window-"+face.material+"-"+band;
    if(!materials[material]){
      const base=shopWindowArt.materials[face.material];
      const rgb=[1,3,5].map((offset,i)=>{
        const channel=parseInt(base.color.slice(offset,offset+2),16);
        return Math.min(255,Math.round(channel*(.78+.64*band/12*displayLight.color[i]/255)));
      });
      materials[material]={...base,color:"#"+rgb.map(n=>n.toString(16).padStart(2,"0")).join("")};
    }
    if(incident>0 && glaze.has(face.material)){
      const reflected=normal.map((n,i)=>2*incident*n-light[i]);
      glazedFaces.push({points:points.map(p=>p.map((n,i)=>n+normal[i]*.001)),center,reflected});
    }
    return {...face,material};
  })}));
  return {materials,meshes,glazedFaces};
}

function windowLight(camera,eye,glazedFaces) {
  const distance=camera.x-pane.x;
  if(distance<=0 || distance>22 || camera.z<pane.minZ-12 || camera.z>pane.maxZ+12)return [];
  const viewer=[camera.x,eye,camera.z], faces=[];
  for(const {center,points,reflected} of glazedFaces){
    const strength=dot(reflected,direction(center,viewer));
    if(strength>.91)faces.push({points,color:displayLight.color,opacity:.32*strength**55});
  }
  // The virtual image of the street lantern is behind this pane. Clip its
  // projection to the selected bay as a player walks past either jamb.
  const [lx,ly,lz]=reflectedLight.position;
  const portion=distance/(distance+lx-pane.x);
  const cy=eye+(ly-eye)*portion, cz=camera.z+(lz-camera.z)*portion;
  const grazing=1-distance/Math.hypot(distance,camera.z-(pane.minZ+pane.maxZ)/2);
  for(const [radius,height,opacity] of [[.18,.26,.045],[.115,.20,.095],[.047,.145,.16]]){
    const ry=height*portion,rz=radius*portion;
    if(cy+ry<pane.minY || cy-ry>pane.maxY || cz+rz<pane.minZ || cz-rz>pane.maxZ)continue;
    const points=Array.from({length:16},(_,i)=>{
      const angle=i*Math.PI/8;
      return [pane.x,Math.max(pane.minY,Math.min(pane.maxY,cy+ry*Math.sin(angle))),
        Math.max(pane.minZ,Math.min(pane.maxZ,cz+rz*Math.cos(angle)))];
    });
    faces.push({points,color:reflectedLight.color,opacity:opacity*(.65+grazing)});
  }
  return faces;
}

export function applyShopWindow(baseScene) {
  const {materials,meshes,glazedFaces}=lightDisplay();
  return {...baseScene,materials:{...baseScene.materials,...materials},
    meshes:[...baseScene.meshes,...meshes],instances:[...baseScene.instances,...shopWindowArt.instances],
    viewFaces(camera,eye,context){
      const existing=baseScene.viewFaces?.(camera,eye,context) ?? [];
      return existing.concat(windowLight(camera,eye,glazedFaces));
    }};
}
