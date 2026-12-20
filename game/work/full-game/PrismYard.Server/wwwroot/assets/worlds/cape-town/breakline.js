import {box,instance,mesh,solid} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};

const rail="capeArt-rail",steel="capeArt-dustyIron",bone="capeArt-saltPatina",
  dark="tmNight",ink="tmInk",sea="tmSea",teal="tmReef",blue="tmBlue",
  ivory="tmLight",foam="tmFoam",sun="tmSun",brass="tmGold",red="tmRed",rust="tmRust";

function shoulder(m,b){
  const west=b.x-b.w/2,east=b.x+b.w/2,south=b.z-b.d/2,north=b.z+b.d/2;
  const stock=(mat,l,r,y0,y1,s,n)=>box(m,mat,(l+r)/2,(y0+y1)/2,(s+n)/2,r-l,y1-y0,n-s);
  // A steel lip around the instrument windows. Return at both sides of the
  // old southwest fender so the three gold stripes and their bolts stay clear.
  stock(steel,west,west+.082,1.206,1.214,south+.168,north);
  stock(steel,east-.082,east,1.206,1.214,south,north);
  stock(steel,west+.123,east-.082,1.206,1.214,south,south+.082);
  stock(steel,west+.082,east-.082,1.206,1.214,north-.082,north);
  // Short ties on the crowns carry the lip over the existing sloping
  // end castings. Tab into the inside of the southwest corner post.
  stock(rail,b.x-.037,b.x+.037,1.206,1.214,north-.46,north-.082);
  stock(rail,b.x-.037,b.x+.037,1.206,1.214,south+.082,south+.46);
  stock(rail,west+.053,west+.078,1.206,1.214,south+.073,south+.168);
  // This end faces the upper approach. Fold the cap over the north edge
  // and back along the starboard side to meet the raised walkway sightline.
  const rib=(s,n,lo,hi)=>solid(m,rail,[
    [east-.055,1.214,s],[east,1.214,s],[east,lo,s],[east-.055,lo,s],
    [east-.055,1.214,n],[east,1.214,n],[east,hi,n],[east-.055,hi,n]
  ]);
  rib(north-.875,north-.71,1.234,1.269);
  rib(north-.71,north-.5,1.269,b.h);
  stock(rail,east-.055,east,1.214,b.h,north-.5,north);
  stock(rail,east-.39,east-.055,1.214,b.h,north-.054,north);
  stock(steel,east-.201,east-.055,b.h-.012,b.h,north-.335,north-.054);
}

// A stamped back sheet carries both fittings. Distances on these panels
// are in metres, and positive relief points toward the nearest end of the quay.
function board(m,b,side){
  // The receiver's end strut runs from (.459,.411) to (.365,.981)
  // in model space. Follow that slope so a player peeking along an edge
  // sees the same silhouette around the two working screens.
  const slope=.094/.57;
  const inset=.0385*Math.hypot(1,slope);
  const p=panel(m,([u,v,d])=>{
    const y=.884+v;
    const plane=b.d*(.459+inset-(y/b.h-.411)*slope);
    return [b.x-side*u,y,b.z+side*(plane+.00041+d*.076)];
  },-1);
  p.rect(dark,0,0,0,.876,.576);
  p.rect(brass,0,0,.002,.85,.55);
  p.rect(ink,0,0,.004,.836,.534);
  for(const k of [-1,1]){
    for(const t of [-1,1]){
      const x=k*.38,y=t*.23;
      p.disk(dark,x,y,.006,.024,8);
      p.disk(bone,x,y,.011,.017,8);
      p.brace(steel,x-.009,y-.006,x+.009,y+.006,.005,.013);
    }
    p.rect(sea,.389*k,0,.005,.027,.336);
    for(let i=-2;i<=2;i++)p.rect(steel,.389*k,.064*i,.008,.018,.032);
    p.rect(steel,.421*k,0,.009,.018,.196);
    for(const y of [-.068,.068])p.disk(brass,.421*k,y,.012,.009,8);
  }
  return p;
}

// Each of the four pale bindings wraps across all three facets of the life buoy.
function buoy(p){
  p.disk(sea,0,0,.006,.264,28);
  p.disk(dark,0,0,.009,.246,28);
  const n=28;
  for(let i=0;i<n;i++){
    const pt=(k,r,z)=>{
      const a=(k-1.5)*2*Math.PI/n;
      return [Math.sin(a)*r,Math.cos(a)*r,z];
    };
    const patch=(mat,r,s,z,t)=>p.patch(mat,[pt(i,r,z),pt(i+1,r,z),pt(i+1,s,t),pt(i,s,t)]);
    const stripe=i%7<3;
    patch(stripe?bone:rust,.259,.243,.011,.033);
    patch(stripe?ivory:red,.243,.182,.033,.036);
    patch(stripe?bone:rust,.182,.161,.036,.012);
    if(i%7===5){
      const [x,y]=pt(i,.291),[u,v]=pt(i,.275);
      p.brace(brass,x,y,u,v,.017,.017);
      p.disk(brass,x,y,.018,.016,8);
      p.disk(ink,x,y,.021,.008,6);
    }
  }
  // The sailmaker's mark is cast into the hub with the same two folds
  // and straight waterline as the receiver display down the long side.
  p.band(brass,0,0,.147,.132,.01,.022,24);
  p.disk(sea,0,0,.016,.132,24);
  p.patch(ivory,[[-.102,-.043,.021],[-.013,-.043,.021],[-.013,.107,.021]]);
  p.patch(brass,[[.009,-.043,.021],[.102,-.043,.021],[.009,.067,.021]]);
  p.rect(sun,0,-.064,.024,.199,.013);
  p.rect(foam,0,-.088,.024,.117,.008);
  for(const k of [-1,1]){
    p.rect(brass,.317*k,0,.011,.023,.184);
    p.rect(steel,.306*k,0,.014,.067,.055);
    p.disk(dark,.306*k,0,.019,.019,8);
  }
}

function coil(p){
  const x=-.061;
  p.disk(dark,x,0,.007,.261,24);
  p.band(brass,x,0,.258,.236,.012,.021,24);
  // Three blue turns on a metal spool, with highlights riding the high edge.
  for(const r of [.224,.177,.13]){
    p.band(teal,x,0,r,r-.038,.01,.026,20);
    p.band(blue,x,0,r-.009,r-.021,.016,.022,20);
  }
  p.disk(steel,x,0,.013,.091,16);
  p.disk(ink,x,0,.018,.074,16);
  p.disk(brass,x,0,.024,.058,8);
  p.disk(sun,x,0,.027,.038,8);
  p.brace(dark,x-.018,-.01,x+.018,.01,.013,.029);
  for(const k of [-1,1]){
    p.rect(brass,x+.096*k,0,.030,.031,.546);
    p.rect(steel,x+.096*k,0,.031,.016,.529);
    for(const j of [-1,1])p.disk(brass,x+.096*k,.249*j,.033,.016,8);
  }
  // The free end leads over the guard to a release and a forged hook.
  p.brace(blue,x,.223,.282,.223,.027,.027);
  p.brace(blue,.275,.236,.275,.085,.027,.034);
  p.rect(steel,.275,.047,.017,.138,.237);
  p.rect(dark,.275,.042,.018,.115,.219);
  p.rect(red,.275,.064,.035,.086,.123);
  p.brace(ivory,.237,.066,.314,.066,.013,.037);
  p.rect(brass,.275,-.053,.038,.039,.079);
  p.disk(ink,.275,-.084,.039,.031,8);
  p.disk(sun,.275,-.084,.041,.018,8);
  const arc=[[.275,-.103],[.30,-.131],[.307,-.18],[.281,-.21],[.23,-.21],[.205,-.179],[.209,-.142]];
  for(let i=1;i<arc.length;i++){
    p.brace(brass,...arc[i-1],...arc[i],.03,.028);
    p.disk(brass,...arc[i-1],.029,.015,8);
  }
  p.patch(ivory,[[.191,-.151,.029],[.226,-.151,.029],[.228,-.108,.029]]);
}

export function withBreakline(scene){
  const m=mesh("spindle-breakline");
  m.decoration=true;
  const b=lines["cape-town"].cover[1];
  shoulder(m,b);
  m.groups={rim:m.faces.length};
  buoy(board(m,b,-1));
  m.groups.buoy=m.faces.length;
  coil(board(m,b,1));
  m.groups.coil=m.faces.length;
  return {...scene,meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)]};
}
