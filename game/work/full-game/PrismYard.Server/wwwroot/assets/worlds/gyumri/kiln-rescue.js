import {face} from "../../depot/geometry.js";

const glaze="clayCeladon", slip="claySlip", repair="clayGold", lead="clayLead",
  fuse="clayFuse", cold="clayShutter", wire="clayWire", iron="flIron", rubber="flRubber",
  steel="flSteel", snow="flFrost", wood="flCedar", copper="flCopper";

export const kilnMaterials=Object.fromEntries(Object.entries({
  [glaze]:"#4ca5a3",[slip]:"#fae0b2",[repair]:"#ffc54e",[lead]:"#154c58",
  [fuse]:"#8cfdff",[cold]:"#36414a",[wire]:"#cf6b32"
}).map(([key,color])=>[key,{color}]));

// Reliefs sit just outside the original glass. The body behind them closes
// the back of each half vessel and keeps the truck's cover footprint intact.
function surface(mesh,side){
  function patch(mat,pts){
    const vs=pts.map(([x,y,z])=>[x,y,side*z]);
    face(mesh,mat,side===1?vs:vs.reverse());
  }
  function rect(mat,x,y,z,w,h){
    const l=x-w/2,r=x+w/2,t=y+h;
    patch(mat,[[l,y,z],[r,y,z],[r,t,z],[l,t,z]]);
  }
  // Adjacent jar panels share their profile vertices. Their winding matches patch().
  function vertex([x,y,z]){
    return mesh.vertices.push([x,y,side*z])-1;
  }
  function quad(material,indices){
    mesh.faces.push({material,indices:side===1?indices:indices.reverse()});
  }
  return {patch,rect,vertex,quad};
}

function reliefJar({patch,vertex,quad},cx,scale,mat){
  // Each row gives height above the shelf, horizontal radius and glaze.
  const rings=[[0,.045],[.025,.052,lead],[.095,.079,mat],[.156,.084,mat],
    [.17,.082,slip],[.212,.068,mat],[.245,.04,mat],[.266,.04,lead],
    [.27,.052,mat],[.286,.052,slip],[.286,.041,lead]];
  const point=(i,a,d=0)=>{
    const [h,r]=rings[i];
    return [cx+scale*(r+d)*Math.sin(a),.606+scale*h,.419+scale*(r+d)*.8*Math.cos(a)];
  };
  const rows=rings.map((_,i)=>Array.from({length:9},(_,j)=>vertex(point(i,(j-4)*Math.PI/8))));
  for(let i=1;i<rows.length;i++){
    const lower=rows[i-1],upper=rows[i];
    for(let j=0;j<8;j++)quad(rings[i][2],[lower[j],lower[j+1],upper[j+1],upper[j]]);
  }
  // Two hairline repairs follow the changing curvature at the shoulder.
  const seam=mat===slip?[-.26,-.21,.06,-.16,-.08,.25,.03,.08]:[.02,.12,.34,.09,.16,-.24,.06,.31];
  for(let i=1;i<seam.length;i++){
    const u=seam[i-1],v=seam[i];
    patch(repair,[point(i-1,u-.065,.002),point(i-1,u+.065,.002),
      point(i,v+.065,.002),point(i,v-.065,.002)]);
  }
}

function pottersVan(s){
  const {rect}=s;
  rect(rubber,-.192,.579,.418,.443,.325);
  for(const x of [-.395,-.202,.009]){
    rect(wood,x,.584,.431,.021,.33);
    rect(copper,x,.61,.435,.024,.036);
    rect(copper,x,.845,.435,.024,.036);
  }
  reliefJar(s,-.303,.86,slip);
  reliefJar(s,-.092,1,glaze);
  rect(wood,-.192,.569,.475,.452,.053);
  rect(iron,-.192,.565,.478,.456,.016);
  rect(snow,-.192,.612,.48,.457,.014);
  for(const x of [-.395,-.203,.011]){
    rect(rubber,x,.578,.483,.027,.029);
    rect(steel,x,.585,.485,.01,.012);
  }
  for(const [x,w,h] of [[-.351,.095,.007],[-.245,.059,.015],[-.09,.117,.009]]){
    rect(snow,x,.623,.481,w,h);
  }
  rect(iron,-.198,.88,.445,.446,.025);
  rect(copper,-.198,.898,.447,.444,.013);
}

function diversionRack({rect,patch}){
  // Five charging positions share a copper bus. Each has two ceramic clamps.
  rect(wire,0,.925,.433,.665,.013);
  for(let i=-2;i<=2;i++){
    const x=i*.142,b=.753-.023*Math.abs(i);
    rect(rubber,x,.938,.434,.084,.044);
    rect(fuse,x,.952,.436,.044,.012);
    for(const s of [-1,1]){
      const p=x+s*.052;
      rect(lead,p,b-.149,.386,.012,.295);
      rect(copper,p,b-.132,.388,.012,.061);
      rect(slip,p,b+.106,.388,.012,.034);
    }
    rect(iron,x,b-.164,.39,.088,.023);
    rect(wire,x,b-.157,.392,.06,.011);
  }
  for(const s of [-1,1]){
    const x=s*.398;
    for(const h of [.178,.24,.30])rect(rubber,x,h,.489,.078,.01);
    for(const dx of [-.061,.061]){
      for(const y of [.154,.331])rect(iron,x+dx,y,.481,.009,.018);
    }
    for(let i=0;i<3;i++){
      const a=s*(.326+.022*i),b=a+.012;
      patch(wire,[[a,.345,.478],[b,.345,.478],[b+.019,.39,.478],[a+.019,.39,.478]]);
    }
  }
}

export function fitKilnEquipment(truck,rack){
  for(const side of [-1,1]){
    pottersVan(surface(truck,side));
    diversionRack(surface(rack,side));
  }
}
