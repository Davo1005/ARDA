import {face} from "../../depot/geometry.js";

// Five existing buildings seen from the station square. A facade uses world
// metres: u runs right as seen from the street, d runs out towards the viewer.
const buildings = [
  {x:-14, z:38, width:5.85, depth:5.12, height:15, finish:"oyster", seed:4},
  {x:-7.5,z:43, width:5.85, depth:5.12, height:20, finish:"slate", seed:5},
  {x:12,  z:38, width:5.85, depth:5.12, height:9,  finish:"ochre", seed:8},
  {x:-21, z:13.2,width:4.8, depth:5.7, height:12, finish:"slate", seed:6, side:1},
  {x:21,  z:13.2,width:4.8, depth:5.7, height:15, finish:"oyster", seed:7, side:-1}
];
const tolerance=.0001;
const close=(a,b)=>Math.abs(a-b)<tolerance;
const stone=(color)=>({color,surface:{kind:"limestone",cell:0,metres:1.65,strength:.19,roughness:.88,specular:.09}});
const finishes={
  "row-oyster":stone("#b9b7a4"),"row-slate":stone("#849a9c"),"row-ochre":stone("#bda585"),
  "row-flank-sun":stone("#c2b397"),"row-flank-sky":stone("#738991"),
  "row-sun-edge":stone("#c9c5aa"),"row-cool-edge":stone("#81979c"),"row-sill":stone("#a5a799"),
  "row-cavity":{color:"#3a4446"},"row-jamb":{color:"#697273"},"row-lit-jamb":{color:"#a99b7e"},
  "row-window":{color:"#35494e"},"row-sky-pane":{color:"#546b71"},"row-window-frame":{color:"#4d5a58"},
  "row-linen":{color:"#c3b18a"},"row-linen-edge":{color:"#a28e6e"},
  "row-timber":{color:"#836f54"},"row-teal":{color:"#466365"}
};

function facade(building,nx,nz) {
  const {x,z,width,depth}=building;
  return {...building,nx,nz,cx:x+nx*width/2,cz:z+nz*depth/2,span:nx?depth:width};
}
const fronts=buildings.flatMap(b=>[facade(b,0,-1),...(b.side?[facade(b,b.side,0)]:[])]);

function point(f,u,y,d) {
  return [f.cx-f.nz*u+f.nx*d,y,f.cz+f.nx*u+f.nz*d];
}
function quad(model,f,material,corners){
  face(model,material,corners.map(([u,y,d])=>point(f,u,y,d)));
}
function panel(model,f,material,l,r,b,t,d) {
  quad(model,f,material,[[l,b,d],[l,t,d],[r,t,d],[r,b,d]]);
}

// Remove the old facing wall and its raised strips. Borders shared with
// the neighbouring wall and the rooftop plant stay on their own planes.
function oldElevation(f,points,material) {
  const local=points.map(([x,y,z])=>[
    -(x-f.cx)*f.nz+(z-f.cz)*f.nx,y,(x-f.cx)*f.nx+(z-f.cz)*f.nz
  ]);
  if(!local.every(([u,y,d])=>Math.abs(u)<=f.span/2+.18 && y>=-tolerance &&
      y<=f.height+.035 && d>=-.031 && d<=.97))return false;
  if(material==="skyNear" || material==="skyFar")
    return local.every(p=>close(p[2],0)) && local.some(p=>close(p[1],0)) && local.some(p=>close(p[1],f.height));
  return true;
}

function recess(model,f,l,r,b,t,depth,variant,ground) {
  // The cavity is open at d=0. Left and right returns shade differently
  // under the north-west sun. All glass sits behind the masonry opening.
  const litLeft=f.nz<0 || f.nx<0;
  quad(model,f,litLeft?"row-jamb":"row-lit-jamb",[[l,b,0],[l,b,-depth],[l,t,-depth],[l,t,0]]);
  quad(model,f,litLeft?"row-lit-jamb":"row-jamb",[[r,b,0],[r,t,0],[r,t,-depth],[r,b,-depth]]);
  quad(model,f,"row-cavity",[[l,t,0],[l,t,-depth],[r,t,-depth],[r,t,0]]);
  quad(model,f,"row-sill",[[l,b,0],[r,b,0],[r,b,-depth],[l,b,-depth]]);
  const d=-depth+.005, split=l+(r-l)*(variant%2?.39:.60);
  panel(model,f,"row-window",l,r,b,t,d);
  panel(model,f,"row-sky-pane",l,split,b,t,d+.002);
  if(ground && variant%2===0){
    panel(model,f,"row-teal",l+.055,r-.055,b+.045,t-.12,d+.045);
    panel(model,f,"row-window",l+.13,r-.13,b+.77,t-.25,d+.050);
    panel(model,f,"row-linen-edge",r-.21,r-.17,b+.84,b+1.01,d+.058);
  }else{
    if(variant%3!==0){
      const hem=t-(t-b)*(variant%3===1?.31:.56);
      panel(model,f,"row-linen",split+.04,r-.035,hem,t-.035,d+.017);
      panel(model,f,"row-linen-edge",split+.04,r-.035,hem,hem+.044,d+.020);
    }
    panel(model,f,"row-window-frame",split-.035,split+.035,b,t,d+.05);
    if(ground)panel(model,f,"row-timber",l,r,b+.33,b+.41,d+.055);
  }
  // A sloping sill catches the sky above the dark leading lip.
  const overhang=ground?.09:.22, lip=ground?.055:.115;
  quad(model,f,"row-sun-edge",[[l-.08,b-.025,overhang],[r+.08,b-.025,overhang],[r+.08,b+.023,-.025],[l-.08,b+.023,-.025]]);
  panel(model,f,"row-jamb",l-.08,r+.08,b-.025-lip,b-.025,overhang);
  for(const u of [l-.08,r+.08])
    quad(model,f,"row-sill",[[u,b-.025-lip,0],[u,b-.025-lip,overhang],[u,b-.025,overhang],[u,b+.023,0]]);
}

function elevation(model,f) {
  const l=-f.span/2,r=f.span/2,wall="row-"+f.finish;
  const rows=[{b:.105,t:2.32,ground:true}];
  for(let y=3.38;y<f.height-.62;y+=2.77)rows.push({b:y-.63,t:y+.69,ground:false});
  let base=0;
  for(const [index,{b,t,ground}] of rows.entries()){
    if(base<b)panel(model,f,wall,l,r,base,b,0);
    const columns=ground?2:3, spacing=f.span/(columns+.22), windowWidth=spacing*(ground?.70:.72);
    let edge=l;
    for(let col=0;col<columns;col++){
      const u=(col-(columns-1)/2)*spacing, left=u-windowWidth/2, right=u+windowWidth/2;
      panel(model,f,wall,edge,left,b,t,0);
      recess(model,f,left,right,b,t,ground?.59:.42+.07*((col+f.seed)%2),f.seed+index+col,ground);
      edge=right;
    }
    panel(model,f,wall,edge,r,b,t,0);
    if(ground || (index+f.seed)%4===0){
      const height=ground?t+.20:b-.12, projection=ground?.45:.38;
      quad(model,f,"row-sill",[[l+.06,height,0],[r-.06,height,0],
        [r-.06,height-.015,projection],[l+.06,height-.015,projection]]);
      panel(model,f,"row-cool-edge",l+.06,r-.06,height-.115,height-.015,projection);
      quad(model,f,"row-cavity",[[l+.06,height-.115,projection],[r-.06,height-.115,projection],
        [r-.06,height-.09,0],[l+.06,height-.09,0]]);
    }
    base=t;
  }
  if(base<f.height)panel(model,f,wall,l,r,base,f.height,0);
  // The chamfer leads around the masonry corner instead of running across
  // the windows. On the shaded side it reflects cooler sky.
  const sunEnd=f.nx<0 || f.nz<0;
  quad(model,f,sunEnd?"row-sun-edge":"row-cool-edge",[[l,.04,.004],[l,f.height,.004],
    [l+.115,f.height,.043],[l+.115,.04,.043]]);
  panel(model,f,"row-sill",l,r,f.height-.12,f.height+.015,.095);
}

function skyline(original) {
  const result={...original,vertices:original.vertices.slice(),faces:[]};
  for(const old of original.faces){
    const points=old.indices.map(i=>original.vertices[i]);
    // A cheap bounding-box test keeps the rest of the skyline out of the
    // local projection calculation during first load.
    const [x,,z]=points[0];
    const replaced=fronts.some(f=>Math.abs(x-f.cx)<=f.span/2+1 && Math.abs(z-f.cz)<=f.span/2+1 &&
      oldElevation(f,points,old.material));
    if(replaced)continue;
    if(old.material==="skyNear" || old.material==="skyFar"){
      const flank=buildings.find(b=>close(Math.abs(x-b.x),b.width/2) &&
        points.every(p=>close(p[0],x) && Math.abs(p[2]-b.z)<=b.depth/2+tolerance) &&
        points.some(p=>close(p[1],0)) && points.some(p=>close(p[1],b.height)));
      if(flank){
        result.faces.push({...old,material:x<flank.x?"row-flank-sun":"row-flank-sky"});
        continue;
      }
    }
    result.faces.push(old);
  }
  for(const f of fronts)elevation(result,f);
  return result;
}

function footway(original,materials) {
  // Register the tints for each paving finish together. Their faces keep the
  // clipped shadow polygons and still meet the rail piers in the same order.
  const tints=new Map();
  const faces=original.faces.map(polygon=>{
    const match=/^(?:east-)?market-(?:stone|curb|joint|brass)-(\d)$/.exec(polygon.material);
    if(!match)return polygon;
    const points=polygon.indices.map(i=>original.vertices[i]);
    const side=Math.sign(points[0][0]);
    if(!points.every(([x,y,z])=>x*side>=5.15 && x*side<=11.51 && y>=.024 && y<=.041 && Math.abs(z)<=27.2))return polygon;
    const id="row-walk-"+(side>0?"east-":"west-")+polygon.material;
    const finish=polygon.material.replace(/-\d$/, "");
    if(!tints.has(finish))tints.set(finish,{});
    const palette=tints.get(finish);
    if(!palette[id]){
      // Existing cast-shadow polygons already meet the pier and shop edges.
      // Tint only the skylight/side-light response, retaining their UV and grain.
      const old=materials[polygon.material], shade=Number(match[1])/4;
      const sun=side<0?[.97,.998,1.025]:[1.065,1.015,.945];
      const sky=side<0?[.78,.88,.98]:[.84,.92,1.00];
      const channels=sun.map((value,i)=>{
        const c=parseInt(old.color.slice(1+i*2,3+i*2),16);
        return Math.min(255,Math.round(c*(value+(sky[i]-value)*shade))).toString(16).padStart(2,"0");
      });
      palette[id]={...old,color:"#"+channels.join("")};
    }
    return {...polygon,material:id};
  });
  Object.assign(materials,...tints.values());
  return {...original,faces};
}

export function applyMarketWindowLight(scene) {
  const materials={...scene.materials,...finishes};
  const meshes=scene.meshes.map(m=>{
    if(m.id==="tokyo-rooftops")return skyline(m);
    if(m.id==="tokyo-station-street")return footway(m,materials);
    return m;
  });
  return {...scene,materials,meshes};
}
