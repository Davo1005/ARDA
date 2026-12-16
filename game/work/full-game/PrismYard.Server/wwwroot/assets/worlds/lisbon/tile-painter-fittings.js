import {box,face,mesh,strut} from "../../depot/geometry.js";

const glaze=color=>({color,surface:{kind:"wet-tile",metres:.52,strength:.06,roughness:.32,specular:.38}});
export const tileFittingsMaterials={
  azCobalt:glaze("#284f9a"),azIndigo:glaze("#183869"),azWash:glaze("#769ec0"),
  azGlaze:glaze("#f1e9d0"),azPearl:glaze("#fbf3de"),azClay:{color:"#b47657"},
  azOchre:{color:"#cc9a48"},azGrout:{color:"#bbb6a4"},azTransfer:{color:"#adb7b6"},
  painterWood:{color:"#75513d"},painterOak:{color:"#a97850"},painterEdge:{color:"#c79a68"},
  painterIron:{color:"#42545c"},painterBrass:{color:"#bd9963"},pigmentRaw:{color:"#424761"}
};

const tau=Math.PI*2;

// Painted shapes are tessellated in the plane of the tiles, so the same drawing
// can hang on a wall or tilt on the painter's wedge. One unit is half a panel width.
function panel(m,at,unfinished=false) {
  function patch(mat,points,out) {
    let area=0;
    for(let i=0;i<points.length;i++){
      const [x,y]=points[i],[nx,ny]=points[(i+1)%points.length];area+=x*ny-y*nx;
    }
    const vertices=points.map(([u,v])=>at(u,v,out));
    face(m,mat,area>0?vertices.reverse():vertices);
  }
  const rect=(mat,x0,y0,x1,y1,d)=>patch(mat,[[x0,y0],[x0,y1],[x1,y1],[x1,y0]],d);
  function ellipse(mat,x,y,rx,ry,d){
    const rim=Array.from({length:20},(_,i)=>[x+rx*Math.cos(i*tau/20),y+ry*Math.sin(i*tau/20)]);
    patch(mat,rim,d);
  }
  const q=(a,b,c,t)=>[0,1].map(i=>(1-t)*(1-t)*a[i]+2*t*(1-t)*b[i]+t*t*c[i]);
  // Two quadratic edges meeting at their tips give the wings and leaves their
  // pointed, hand-painted silhouettes. Stroke widths narrow toward each tip.
  function leaf(mat,a,b,c,e,d,steps=9){
    for(let i=0;i<steps;i++){
      const t=i/steps,n=(i+1)/steps,points=[q(a,b,c,t),q(a,b,c,n),q(a,e,c,n),q(a,e,c,t)];
      if(i===0)points.pop();
      if(i===steps-1)points.splice(2,1);
      patch(mat,points,d);
    }
  }
  function line(mat,a,b,c,thickness,d,steps=12){
    let prev;
    for(let i=0;i<=steps;i++){
      const t=i/steps,[u,v]=q(a,b,c,t);
      const dx=(1-t)*(b[0]-a[0])+t*(c[0]-b[0]),dy=(1-t)*(b[1]-a[1])+t*(c[1]-b[1]);
      const w=thickness/(2*Math.hypot(dx,dy));
      const pair=[[u-dy*w,v+dx*w],[u+dy*w,v-dx*w]];
      if(prev)patch(mat,[...prev,pair[1],pair[0]],d);
      prev=pair;
    }
  }
  rect("azClay",-1,-.8,1,.8,.002);
  rect("azGlaze",-.987,-.787,.987,.787,.006);
  for(const edge of [-1,1]){
    const lo=edge<0?-.761:.701;
    rect(unfinished&&edge===1?"azTransfer":"azCobalt",-.96,lo,.96,lo+.06,.009);
    const lx=edge<0?-.960:.900;
    rect(unfinished&&edge===1?"azTransfer":"azCobalt",lx,-.703,lx+.060,.703,.009);
    for(let i=-4;i<=4;i++) {
      const x=i*.202,y=edge*.732;
      patch("azPearl",[[x-.045,y],[x,y+.019],[x+.045,y],[x,y-.019]],.010);
    }
  }
  function swallow(x,y,size,dir,ghost){
    const p=(u,v)=>[x+dir*size*u,y+size*v];
    const ink=ghost?"azTransfer":"azIndigo",blue=ghost?"azTransfer":"azCobalt";
    const wing=(colour,a,b,c,e,d)=>leaf(colour,p(...a),p(...b),p(...c),p(...e),d);
    wing(blue,[-.10,-.02],[-.30,.36],[-.66,.42],[-.50,.13],.014);
    wing(ink,[-.16,.02],[-.33,.17],[-.66,.42],[-.44,.04],.015);
    wing(blue,[-.12,-.015],[-.39,-.24],[-.58,-.47],[-.16,-.29],.014);
    wing(ink,[-.14,-.08],[-.32,-.15],[-.58,-.47],[-.4,-.20],.015);
    wing(ink,[-.42,-.06],[-.17,-.135],[.19,.082],[.017,.095],.016);
    patch(ink,[p(-.28,-.040),p(-.66,-.063),p(-.46,-.010),p(-.30,.012)],.014);
    patch(blue,[p(-.30,.00),p(-.47,-.018),p(-.67,.085)],.014);
    ellipse(ink,...p(.127,.063),size*.062,size*.047,.017);
    patch(ink,[p(.151,.08),p(.265,.07),p(.153,.032)],.017);
    if(!ghost){
      wing("azWash",[-.21,.07],[-.30,.16],[-.48,.28],[-.31,.11],.017);
      wing("azPearl",[-.17,-.066],[-.02,-.075],[.098,.012],[-.04,-.021],.018);
      ellipse("azPearl",...p(.147,.078),size*.009,size*.010,.018);
    }
  }
  swallow(.02,.16,.99,1,false);
  swallow(.42,-.11,.60,-1,unfinished);
  // Olive leaves arch over a pair of short waves at the lower edge.
  const leaves=unfinished?"azTransfer":"azCobalt";
  line(leaves,[-.78,-.57],[-.40,-.53],[.06,-.31],.020,.011);
  for(const [x,y,flip] of [[-.68,-.55,1],[-.53,-.51,-1],[-.37,-.47,1],[-.23,-.41,-1]]){
    leaf(leaves,[x,y],[x+.015,y+flip*.13],[x+.145,y+flip*.18],[x+.15,y+flip*.055],.013);
    ellipse(unfinished?"azTransfer":"azIndigo",x-.02,y+.059,.026,.034,.013);
  }
  for(let i=0;i<2;i++)line(unfinished?"azTransfer":"azWash",[.19,-.48-i*.081],[.43,-.34-i*.081],[.72,-.47-i*.081],.022,.013);
  // Glaze stops at the joins, including where a bird crosses two tiles.
  for(let i=1;i<5;i++){
    const x=-1+i*.4;rect("azGrout",x-.005,-.785,x+.005,.785,.023);
  }
  for(let i=1;i<4;i++){
    const y=-.8+i*.4;rect("azGrout",-.986,y-.006,.986,y+.006,.023);
  }
}

function displayPanels(m){
  box(m,"azGrout",4.04,1.65,-1.924,1.55,1.252,.048);
  panel(m,(u,v,d)=>[4.04+.75*u,1.65+.75*v,-1.951-d]);
  box(m,"painterOak",-2.598,1.94,1.19,.043,1.29,1.586);
  panel(m,(u,v,d)=>[-2.571+d,1.94+.77*v,1.19+.77*u]);
}

function bowl(m,x,y,z,radius,pigment){
  const rings=[[.54,0],[.79,.016],[1,.057],[1,.071],[.83,.071],[.67,.032]];
  const ring=(r,h)=>Array.from({length:20},(_,i)=>[x+r*radius*Math.cos(i*tau/20),y+h,z+r*radius*Math.sin(i*tau/20)]);
  for(let i=1;i<rings.length;i++){
    const a=ring(...rings[i-1]),b=ring(...rings[i]);
    for(let j=0;j<a.length;j++){const k=(j+1)%a.length;face(m,i===3?"azCobalt":"azGlaze",[a[j],b[j],b[k],a[k]]);}
  }
  face(m,pigment,ring(.68,.034).reverse());
}

function brush(m,a,b,c){
  const p=t=>a.map((v,i)=>v+t*(b[i]-v));
  strut(m,"painterOak",a,p(.72),.013);
  strut(m,"painterBrass",p(.72),p(.87),.019);
  strut(m,c,p(.87),b,.015);
}

function worktable(m){
  const x=-1.69,z=1.15;
  for(const dx of [-.346,.346])for(const dz of [-1.105,1.105]){
    box(m,"painterWood",x+dx,.482,z+dz,.105,.951,.116);
    box(m,"painterIron",x+dx,.085,z+dz,.116,.116,.123);
    box(m,"painterBrass",x+dx+.056,.838,z+dz,.011,.023,.026);
  }
  for(const dx of [-.346,.346])box(m,"painterOak",x+dx,.866,z,.097,.173,2.38);
  for(const dz of [-1.105,1.105]){
    box(m,"painterOak",x,.864,z+dz,.794,.179,.106);
    box(m,"painterWood",x,.225,z+dz,.782,.068,.075);
  }
  box(m,"painterWood",x,.225,z,.105,.078,2.25);
  box(m,"painterEdge",x,.982,z,.92,.099,2.48);
  for(let i=0;i<4;i++)box(m,i%3?"painterOak":"painterEdge",x-.345+i*.23,1.035,z,.225,.01,2.469);

  // The transfer on the second swallow remains visible on the propped workboard.
  const at=(u,v,d)=>[-1.72-.33*v+.805*d,1.247+.245*v+.592*d,1.14+.607*u];
  const outer=(x0,y0,x1,y1,d)=>[at(x0,y0,d),at(x0,y1,d),at(x1,y1,d),at(x1,y0,d)];
  const back=outer(-1.025,-.846,1.025,.846,-.036),front=outer(-1.025,-.846,1.025,.846,0);
  face(m,"painterOak",front);face(m,"painterWood",back.slice().reverse());
  for(let i=0;i<4;i++){const j=(i+1)%4;face(m,"painterEdge",[front[j],front[i],back[i],back[j]]);}
  for(const dz of [-.46,.46]) strut(m,"painterWood",[-1.96,1.043,1.14+dz],[-1.95,1.40,1.14+dz],.046);
  panel(m,at,true);

  bowl(m,-1.51,1.043,.146,.126,"azCobalt");
  bowl(m,-1.84,1.043,.272,.117,"pigmentRaw");
  bowl(m,-2.008,1.043,.062,.086,"azOchre");
  brush(m,[-2.03,1.063,.427],[-1.57,1.063,.466],"azCobalt");
  brush(m,[-1.98,1.068,.398],[-1.66,1.068,.325],"pigmentRaw");

  // The rack holds fired and unpainted test tiles on edge at the far end.
  box(m,"painterWood",-1.75,1.081,2.09,.49,.075,.52);
  for(let i=0;i<4;i++) {
    const zz=1.911+.116*i;
    box(m,"azClay",-1.75,1.29,zz,.365,.343,.030);
    box(m,i===0?"azPearl":i%2?"azWash":"azGlaze",-1.75,1.29,zz-.018,.350,.33,.009);
    if(i===0) {
      for(const edge of [-1,1]){
        box(m,"azCobalt",-1.75,1.29+edge*.139,zz-.026,.307,.015,.008);
        box(m,"azCobalt",-1.75+edge*.145,1.29,zz-.026,.015,.28,.008);
      }
      face(m,"azCobalt",[[-1.75,1.4,zz-.033],[-1.665,1.29,zz-.033],[-1.75,1.18,zz-.033],[-1.835,1.29,zz-.033]]);
    }
  }
}

export function buildTileFittings(){
  const fittings=mesh("lisbon-tile-painter-fittings");
  displayPanels(fittings);
  worktable(fittings);
  return fittings;
}
