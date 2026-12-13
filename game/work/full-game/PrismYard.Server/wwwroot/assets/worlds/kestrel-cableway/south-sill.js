// WORLD-KESTREL-SILL · UX/UI 02. Coordinates are metres from the south door centre.
import {face,mesh} from "../../depot/geometry.js";

// Each course has its own joint positions. The short pieces are laid on
// opposite sides of neighbouring courses, as on a repaired station floor.
const courses=[
  {front:-2.34,back:-1.52,joints:[-1.90,-.62,.82,1.89]},
  {front:-1.52,back:-.62,joints:[-1.94,-1.18,.18,1.92]},
  {front:-.62,back:.12,joints:[-1.91,-.35,.91,1.93]},
  {front:.12,back:1.05,joints:[-1.93,-.92,.45,1.90]},
  {front:1.05,back:1.99,joints:[-1.88,-.21,1.06,1.91]},
  {front:1.99,back:2.83,joints:[-1.88,-.71,.61,1.84]}
];
const stone=["sillGneiss","sillSmoke","sillSilver","sillLichen","sillGrey"];
const leadingEdge=[.17,-.07,.095,.22];
const trailingEdge=[-.10,.025,-.065,-.15];

export function southSill(door) {
  const model=mesh("kestrel-south-worn-flags");
  const patch=(material,points,y)=>face(model,material,points.map(([x,z])=>[door.x+x,y,door.z+z]));
  const point=(xz,y)=>[door.x+xz[0],y,door.z+xz[1]];
  patch("sillJoint",[[-1.74,-2.06],[-1.75,2.62],[1.72,2.62],[1.74,-2.06]],.023);

  for(const [r,course] of courses.entries()){
    for(let c=0;c<course.joints.length-1;c++){
      const id=3*r+c;
      const left=course.joints[c]+.020,right=course.joints[c+1]-.020;
      const near=course.front+.018,far=course.back-.018;
      const a=near+(r===0?leadingEdge[c]:0), b=near+(r===0?leadingEdge[c+1]:0);
      const d=far+(r===courses.length-1?trailingEdge[c]:0), e=far+(r===courses.length-1?trailingEdge[c+1]:0);
      const chip=.041+.017*((id*5)%7);
      const outer=[[left,a+chip],[left,d-.08],[left+.09,d],[right-chip,e],
        [right,e-.08],[right,b+.07],[right-.085,b],[left+chip,a]];
      const cx=(left+right)/2,cz=(a+b+d+e)/4;
      const shoulder=(r===0||r===2) && c!==2;
      const top=outer.map(([x,z],i)=>[
        x+Math.sign(cx-x)*.025,
        z+Math.sign(cz-z)*((i>=6 && shoulder)?.105:.032)
      ]);
      const y=.053+.002*((id*7)%4);
      const finish=stone[(id*7+r)%stone.length];
      patch(finish,top,y);
      for(let i=0;i<outer.length;i++){
        const j=(i+1)%outer.length;
        const material=i===6 && shoulder?"sillWorn":i===0||i===5?"sillEdge":finish;
        face(model,material,[point(outer[i],.027),point(outer[j],.027),point(top[j],y),point(top[i],y)]);
      }
      // Abrasion follows the grain at the two traffic-worn lips. A broken,
      // low-contrast strip leaves the underlying flag colour visible between chips.
      if(shoulder) {
        const x0=left+.13,x1=right-.13;
        const frontAt=x=>a+(b-a)*(x-left)/(right-left);
        patch("sillRub",[[x0,frontAt(x0)+.14],[x0+.14,frontAt(x0+.14)+.18],
          [x1-.13,frontAt(x1-.13)+.155],[x1,frontAt(x1)+.12]],y+.0025);
      }
    }
  }
  // Wind has carried sand over the two shoulders and into isolated joints.
  // These small deposits break up the stone outline at standing eye height.
  const deposits=[
    [[-1.96,-2.18],[-1.89,-1.89],[-1.60,-2.04],[-1.37,-2.22]],
    [[-1.95,-1.63],[-1.94,-1.32],[-1.62,-1.48],[-1.43,-1.52]],
    [[1.17,-2.34],[1.35,-2.15],[1.68,-2.09],[1.94,-1.91],[1.94,-2.28]],
    [[1.68,-.60],[1.91,-.49],[1.94,-.70]],
    [[-.66,-2.34],[-.67,-2.17],[-.61,-1.98],[-.58,-2.27]]
  ];
  for(const lip of deposits)patch("gravel",lip,.066);
  return model;
}
