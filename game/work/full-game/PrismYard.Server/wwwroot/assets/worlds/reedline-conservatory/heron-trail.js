import {face, instance, mesh} from "../../depot/geometry.js";

// Four-toed bronze inlays mark the boardwalk fork. Each tapered toe is a convex face.
function castTrack(model, x, y, z, heading) {
  const sin = Math.sin(heading), cos = Math.cos(heading);
  const point = (u,v) => [x+u*cos+v*sin, y, z-u*sin+v*cos];
  for (const [u,v,width] of [[-.15,.16,.022],[0,.255,.025],[.155,.18,.022],[.022,-.124,.018]]) {
    const length = Math.hypot(u,v);
    const sideU = v/length*width, sideV = -u/length*width;
    const toe = [[-sideU,-sideV],[u*.57-sideU,v*.57-sideV],[u,v],
      [u*.57+sideU,v*.57+sideV],[sideU,sideV]];
    face(model,"rlTrailBrass",toe.map(([a,b])=>point(a,b)));
  }
}

export function withHeronTrail(scene) {
  const tracks = mesh("rl-heron-boardwalk-tracks");
  const steps = [
    [2.72,18.48,.04], [2.51,19.08,-.07],
    [2.88,25.20,.08], [2.65,25.83,.05],
    [2.89,31.55,.49], [3.22,32.04,.90], [3.75,32.43,1.30],
    [4.55,32.80,1.52], [5.45,32.66,1.55], [6.40,32.80,1.34],
    [7.28,32.92,.75], [7.68,33.44,.25]
  ];
  for (const [x,z,heading] of steps) castTrack(tracks,x,x<4.90?-.029:-.024,z,heading);
  return {...scene, materials:{...scene.materials,rlTrailBrass:{color:"#b88349"}},
    meshes:[...scene.meshes,tracks], instances:[...scene.instances,instance(tracks.id,0,0,0)],
    explorePlace:{name:"Sedge Pool Bird Hide",x:7.8,z:32.8,yaw:0,
      arrivalClue:"Follow the bronze tracks into the hide. Look through the open shutters for the heron."}};
}
