import {box, face, instance, mesh} from "../../depot/geometry.js";
import lines from "../../frontlines.json" with {type:"json"};

// The west strap below the handle is a separate low piece of cover. Clip
// this repair to the locker itself, even where the strap projects past it.
export function withRivet(scene){
  const {cover}=lines.tokyo;
  const {x,z,w,d,h}=cover[2], foot=cover[7].h;
  const west=x-w/2, south=z-d/2, lid=h*(.956-.088/2);
  const m=mesh("coil-rivet");
  m.decoration=true;
  const at=(u,y,v)=>[west+u,y,south+v];
  // Recess the enamel and bolts behind the thin folded rim. The rim
  // alone must meet both contact planes at the height of a torso shot.
  const setback=.018, recess=.006;
  function band(mat,bottom,top,edge=false){
    const u=edge?0:setback, v=edge?0:recess, depth=edge ? .16 : .126;
    box(m,mat,...at((u+.142)/2,(bottom+top)/2,(v+depth)/2),.142-u,top-bottom,depth-v);
    // The ends and both lips of the folded steel remain exposed.
    const bottomFace=m.faces.length-2;
    if(!edge && top!==lid)m.faces.pop();
    if(!edge && bottom!==foot)m.faces.splice(bottomFace,1);
  }
  band("flIron",foot,1.004);
  band("dyLacquer",1.004,1.067);
  band("dyPaper",1.067,1.137);
  band("dyLacquer",1.137,1.199);
  band("flSteel",1.199,1.221,true);
  band("flSteel",1.221,1.307);
  band("dyEnamel",1.307,1.54);
  band("flSteel",1.54,lid-.051);
  band("flIron",lid-.051,lid);

  // Mirror the drawer seal onto the two returns of the folded plate.
  // Rivet heads and paint stay recessed behind both outer planes.
  for(const side of ["west","south"]){
    const centre=side==="west" ? .065 : .077;
    const patch=(mat,level,points)=>{
      const p=points.map(([u,y])=>side==="west"?at(setback-.006+level,y,centre+u):at(centre+u,y,recess-.006+level));
      face(m,mat,side==="west"?p:p.reverse());
    };
    for(const y of [1.343,1.504]){
      const ring=r=>Array.from({length:8},(_,i)=>[r*Math.cos(i*Math.PI/4),y+r*Math.sin(i*Math.PI/4)]);
      patch("flRubber",.004,ring(.017));
      patch("flAluminium",.002,ring(.011));
    }
    for(const k of [-1,1]){
      const stroke=[[0,1.388],[.047,1.432],[.047,1.46],[0,1.418]].map(([u,y])=>[k*u,y]);
      patch("postGold",.003,k===1?stroke:stroke.reverse());
    }
  }
  // Short catches on the back of the same bank lock the row to its
  // two end plates. The bar sits flush above each recessed bolt carrier.
  const north=z+d/2;
  for(const sign of [-1,1]){
    const end=x+sign*w/2;
    function catchPlate(mat,u0,y0,v0,u1,y1,v1){
      box(m,mat,end-sign*(u0+u1)/2,(y0+y1)/2,north-(v0+v1)/2,u1-u0,y1-y0,v1-v0);
    }
    catchPlate("flIron",.017,1.086,.007,.137,1.294,.115);
    catchPlate("dyLacquer",.012,1.105,.004,.124,1.178,.111);
    catchPlate("flSteel",0,1.191,0,.14,1.224,.22);
    catchPlate("dyOchre",.015,1.241,.003,.133,1.264,.104);
    for(const u of [.04,.094]){
      catchPlate("flAluminium",u,1.13,.001,u+.019,1.15,.005);
    }
  }
  return {...scene,meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}
