import {fitRekindle,jarKey,rekindlePaint} from "./rekindle.js";
import {box,face,solid} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const glaze="clayCeladon", slip="claySlip", repair="clayGold", lead="clayLead",
  fuse="clayFuse", cold="clayShutter", wire="clayWire", iron="flIron", rubber="flRubber",
  steel="flSteel", snow="flFrost", wood="flCedar", copper="flCopper";

export const kilnMaterials={...rekindlePaint,...Object.fromEntries(Object.entries({
  [glaze]:"#4ca5a3",[slip]:"#fae0b2",[repair]:"#ffc54e",[lead]:"#154c58",
  [fuse]:"#8cfdff",[cold]:"#36414a",[wire]:"#cf6b32",
  kilnWing:"#135763",kilnCrest:"#ae4830"
}).map(([key,color])=>[key,{color}]))};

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

// The market potters stamp a courting hoopoe: three upright crest feathers,
// a long bill and a barred wing. The charger holds two halves of its stamp.
function hoopoe(mark){
  mark("kilnWing",0,[[-.95,.28],[-.43,.08],[-.36,-.22],[-.78,-.04]]);
  mark("kilnWing",0,[[-.89,-.09],[-.39,-.09],[-.27,-.29],[-.66,-.32]]);
  mark("kilnWing",0,[[-.52,.11],[.07,.20],[.38,.47],[.51,.39],[.38,-.03],[.07,-.39],[-.36,-.37]]);
  mark("verdigris",.00025,[[-.48,.09],[-.05,.19],[.12,.08],[-.06,-.20],[-.35,-.18]]);
  for(let i=0;i<3;i++){
    const u=-.39+i*.127;
    mark("brass",.0005,[[u,.09],[u+.062,.11],[u+.018,-.114],[u-.034,-.128]]);
  }
  mark("kilnWing",.00025,[[.21,.38],[.31,.56],[.53,.57],[.63,.45],[.53,.30],[.32,.29]]);
  mark("kilnCrest",.00025,[[.47,.33],[.56,.435],[.97,.30],[.78,.285]]);
  for(const [u,v] of [[-.07,.76],[.103,.91],[.265,.88]]){
    mark("kilnCrest",.00025,[[.34,.49],[u,v],[u+.077,v+.027],[.388,.51]]);
  }
  mark("flChalk",.0006,[[.424,.46],[.452,.508],[.485,.465],[.455,.423]]);
  for(const u of [-.18,.053])mark("kilnCrest",.00025,[[u,-.32],[u+.060,-.32],[u+.01,-.57],[u-.13,-.61],[u-.11,-.55],[u-.025,-.50]]);
}

// Cut the stamp at the actual jar facet and shoulder boundaries. This
// lets the underglaze follow the fired surface underneath the old gold seam.
function clipped(points,axis,bound,above){
  const result=[];
  for(let i=0;i<points.length;i++){
    const a=points[i],b=points[(i+1)%points.length];
    const da=a[axis]-bound,db=b[axis]-bound;
    if(above?da>=0:da<=0)result.push(a);
    if(da*db<0){
      const t=da/(da-db);
      result.push(a.map((n,j)=>n+(b[j]-n)*t));
    }
  }
  return result;
}

function stampBird(patch,project,xCuts,yCuts){
  return (mat,relief,outline)=>{
    const draw=(shape)=>{
      if(shape.length<3)return;
      const area=shape.reduce((n,[x,y],i)=>{const q=shape[(i+1)%shape.length];return n+x*q[1]-y*q[0];},0);
      if(Math.abs(area)<.000001)return;
      const pts=shape.map(([x,y])=>project(x,y,relief));
      patch(mat,area<0?pts.reverse():pts);
    };
    function split(shape,cuts,axis){
      let rest=shape;
      const pieces=[];
      for(const bound of cuts){
        const left=clipped(rest,axis,bound,false);
        if(left.length>2)pieces.push(left);
        rest=clipped(rest,axis,bound,true);
      }
      if(rest.length>2)pieces.push(rest);
      return pieces;
    }
    for(const x of split(outline,xCuts,0))for(const cell of split(x,yCuts,1))draw(cell);
  };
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
  {
    function project(u,v,d){
      const h=.155+.071*v;
      const i=rings.findIndex(row=>row[0]>=h);
      const low=rings[i-1],high=rings[i],t=(h-low[0])/(high[0]-low[0]);
      const radius=low[1]+(high[1]-low[1])*t;
      const j=Math.floor(u*3),a=j*Math.PI/8,b=(j+1)*Math.PI/8,f=u*3-j;
      return [cx+scale*radius*((1-f)*Math.sin(a)+f*Math.sin(b)),.606+scale*h,
        .419+scale*radius*.8*((1-f)*Math.cos(a)+f*Math.cos(b))+.0004+d];
    }
    const mark=stampBird(patch,project,[-2/3,-1/3,0,1/3,2/3],
      [.095,.156,.17,.212].map(h=>(h-.155)/.071));
    if(mat===glaze){
      jarKey(mark);
      return;
    }
    hoopoe(mark);
    // Three copper staples through paired piercings hold the chipped tail.
    for(const v of [-.55,-.29,-.03]){
      mark(wire,.0024,[[-.81,v+.082],[-.64,v-.037],[-.61,v+.029],[-.78,v+.149]]);
    }
  }
}

// A salvaged scanner housing holds the potters' tiles. The local +X end
// faces south after placement. Fold the back against the rake of the glass.
// The two corner irons reach the exact collision edge at X .5, Z ±.5.
function tileChest(m){
  const rim=(mat,x,y,z,w,h,d)=>box(m,mat,x,y,z,w,h,d);
  // Wrap both ends of the steel sill. Even a low sightline clears the
  // bumper by a few centimetres. Keep the headlamps and rear glass clear.
  for(const end of [-1,1]){
    rim(iron,end*.476,.499,0,.048,.03,.892);
    for(const side of [-1,1])rim(copper,end*.482,.528,side*.473,.036,.088,.054);
  }
  for(const s of [-1,1]){
    rim(lead,-.459,.746,s*.429,.082,.348,.142);
    rim(wood,-.459,.93,s*.448,.082,.02,.104);
    // A brass insert sits between the upright and the jar rack.
    rim(copper,-.413,.746,s*.481,.01,.348,.036);
  }
  const section=z=>[[.391,.56,z],[.492,.56,z],[.492,.953,z],[.247,.953,z]];
  solid(m,lead,[...section(-.472),...section(.472)]);
  rim(rubber,.442,.565,0,.114,.038,.992);
  rim(wood,.369,.954,0,.251,.036,.974);
  rim(iron,.369,.976,0,.258,.02,.988);
  rim(snow,.361,.992,-.013,.231,.016,.944);

  // Riveted posts bridge the bumper and lid. The old amber lamps remain
  // visible below the box. The painted sides mirror the jar's copper seam.
  for(const s of [-1,1]){
    rim(copper,.482,.777,s*.473,.036,.41,.054);
    rim("rkNick",.497,.778,s*.452,.005,.37,.009);
    const p=panel(m,([u,v,d])=>[.398+s*u/3.5,(1.27+v)/1.65,s*(.472+d/1200)],s);
    p.brace(wood,-s*.009,-.306,-s*.464,.277,.045,2);
    p.brace("rkFeather",-s*.010,-.29,-s*.455,.28,.012,4);
    p.rect(wood,s*.19,0,3,.072,.575);
    for(const y of [-.212,.208]){
      p.disk(iron,s*.19,y,5,.029,8);
      p.disk("rkNick",s*.19,y,7,.014,6);
    }
    // A sun over a cream quill, with three fired copper barbs.
    p.disk("rkFeather",-s*.063,.112,5,.104,12);
    p.patch(slip,[[s*.115,-.083,7],[-s*.086,.001,7],[-s*.21,.21,7],
      [-s*.082,.17,7],[s*.09,.079,7]]);
    p.brace(repair,s*.166,-.172,-s*.135,.139,.018,9);
    for(let i=0;i<3;i++){
      const u=s*(.015-.049*i),v=.004+.043*i;
      p.brace("kilnCrest",u,v,u+s*.056,v+.089,.021,11);
    }
  }

  // The potters cut the machine's lens in two and wired a brass clasp
  // across the break. All relief remains behind the iron corner guards.
  const f=panel(m,([u,v,d])=>[.492+d/3500,(1.27+v)/1.65,-u/1.2],1);
  for(const s of [-1,1]){
    f.rect(rubber,s*.381,0,3,.107,.592);
    f.rect(wood,s*.381,0,5,.069,.592);
    for(const y of [-.224,.224]){
      f.rect(copper,s*.381,y,7,.093,.075);
      f.disk("rkNick",s*.381,y,10,.016,6);
    }
    for(let i=0;i<3;i++)f.rect(iron,s*.232,.062*i-.062,3,.107,.031);
  }
  f.patch(iron,[[-.316,0,5],[-.092,-.143,5],[.092,-.143,5],[.316,0,5],[.092,.143,5],[-.092,.143,5]]);
  f.disk(glaze,0,0,8,.119,12);
  f.disk(rubber,0,0,10,.089,12);
  f.disk(fuse,0,0,12,.046,10);
  f.brace(rubber,-.107,.161,.096,-.158,.053,14);
  for(const v of [-.083,0,.083]){
    const u=-.64*v;
    f.brace("rkFeather",u-.064,v-.026,u+.064,v+.026,.036,16);
    for(const side of [-1,1])f.disk("rkNick",u+side*.064,v+side*.026,19,.016,6);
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

// Small shard tray on the aluminium rim below the cells. The torn
// edge is real: air separates the neck from the bird's body. A wire end
// passes through the stripping jaws and winds onto the take-up reel.
function shardTray({patch,rect}){
  rect(lead,-.071,.343,.4756,.418,.086);
  const left=[[-.180,.348],[-.085,.349],[-.064,.369],[-.079,.390],[-.062,.421],[-.171,.422]];
  const right=[[-.036,.350],[.017,.356],[.025,.419],[-.038,.419],[-.054,.390],[-.041,.368]];
  for(const shard of [left,right]){
    patch(wood,shard.map(([x,y])=>[x,y-.003,.479]));
    patch(slip,shard.map(([x,y])=>[x,y,.481]));
  }
  // Draw each half of the original stamp on its own piece of fired clay.
  for(const rightHalf of [false,true]){
    const dx=rightHalf?.027:0;
    const mark=stampBird(patch,(x,y,d)=>[-.090+.078*x+dx,.383+.036*y,.483+d],[],[]);
    hoopoe((mat,d,shape)=>mark(mat,d,clipped(shape,0,.20,rightHalf)));
  }
  for(const s of [-1,1]){
    const y=.384+s*.018;
    rect(steel,.031,y-.005,.486,.041,.010);
    rect(cold,.026,y-.002,.488,.016,.005);
  }
  patch(wire,[[.012,.385,.487],[.044,.382,.487],[.091,.399,.487],
    [.091,.405,.487],[.044,.389,.487],[.012,.391,.487]]);
  rect(rubber,.075,.354,.478,.056,.061);
  for(const x of [.083,.123])rect(steel,x,.354,.487,.008,.061);
  for(let i=0;i<4;i++){
    const x=.087+.009*i;
    patch(wire,[[x,.358,.489],[x+.005,.358,.489],[x+.011,.407,.489],[x+.006,.407,.489]]);
  }
  rect(fuse,.078,.418,.486,.053,.006);
}

export function fitKilnEquipment(truck,rack){
  fitRekindle(truck,rack);
  tileChest(truck);
  for(const side of [-1,1]){
    pottersVan(surface(truck,side));
    const bank=surface(rack,side);
    diversionRack(bank);
    shardTray(bank);
  }
}
