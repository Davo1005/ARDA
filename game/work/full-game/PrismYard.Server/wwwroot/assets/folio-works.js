// World units are metres. Keep relief on existing solids and overhead work clear of players.
import {mesh,instance,box,face,strut} from "./depot/geometry.js";

const iron="flIron", steel="flSteel", black="flRubber", brass="foBrass", paper="foIvory", rust="foOxide",
  oak="flCedar", glass="flGlass", zinc="flAluminium", blue="foBlue", wine="foWine", jade="foJade",
  frost="flGlow", ember="flLamp", honey="foHoney", ink="foInk", pine="foPine";
const colours={
  foBrass:"#cc9652",foIvory:"#f2dfae",foOxide:"#cc5435",foWine:"#87343a",foBlue:"#336087",
  foJade:"#488e86",foHoney:"#eab761",foInk:"#172931",foPine:"#24504a"
};
const tau=2*Math.PI;
const loop=(count,point)=>Array.from({length:count},(_,i)=>point(tau*i/count));

// Surface coordinates follow the horizontal and vertical axes of the wall.
// Relief is in millimetres, including the plates on the backs of the cabinets.
function panel(m,x,y,z,side,alongZ=false){
  const point=([u,v],d)=>alongZ?[x+side*d/1000,y+v,z+u]:[x+u,y+v,z+side*d/1000];
  function fill(mat,d,pts){
    const vertices=pts.map(p=>point(p,d));
    face(m,mat,side===(alongZ?1:-1)?vertices.reverse():vertices);
  }
  function rect(mat,u,v,w,h,d){
    const l=u-w/2,b=v-h/2;
    fill(mat,d,[[l,b],[l+w,b],[l+w,b+h],[l,b+h]]);
  }
  function line(mat,a,b,w,d){
    const dx=b[0]-a[0],dy=b[1]-a[1],k=w/(2*Math.hypot(dx,dy));
    const shift=([u,v],s)=>[u+s*dy*k,v-s*dx*k];
    fill(mat,d,[shift(a,1),shift(b,1),shift(b,-1),shift(a,-1)]);
  }
  function disc(mat,u,v,r,d,n=16){
    fill(mat,d,loop(n,a=>[u+r*Math.cos(a),v+r*Math.sin(a)]));
  }
  return {fill,rect,line,disc};
}

// Brass corner stops and packing straps keep the salvaged volumes in their cases.
export function bookCase(key,block,index){
  const m=mesh("frontline-screen-"+index);
  const span=Math.max(block.w,block.d),bays=Math.max(1,Math.round(span/1.16));
  box(m,oak,0,.51,0,.982,.94,.90);
  box(m,iron,0,.064,0,1,.128,1);
  box(m,brass,0,.974,0,.996,.052,.999);
  for(const side of [-1,1]){
    const p=panel(m,0,0,side*.45,side);
    for(let i=0;i<bays;i++){
      const x=(i+.5)/bays-.5,w=.911/bays;
      p.rect(ink,x,.535,w,.748,2);
      for(let j=0;j<3;j++){
        const y=.184+j*.244;
        let u=x-w*.46;
        for(let n=0;n<6;n++){
          const h=.143+.017*((n*7+index+j)%4),size=w*[.14,.19,.09,.12,.19,.19][n];
          const color=[jade,wine,brass,blue,paper,pine,oak][(n+j*3+i+index)%7];
          p.rect(color,u+size*.475,y+h/2,size*.95,h,5);
          if(n!==2)p.rect(color===paper?ink:paper,u+size*.47,y+h*.73,size*.67,.017,7);
          u+=size;
        }
        p.rect(oak,x,y-.008,w,.016,9);
      }
      for(const s of [-1,1]){
        const u=x+w*.35*s;
        box(m,iron,u,.539,.469*side,.046/bays,.809,.038);
        p.rect(brass,u,.571,.082/bays,.085,41);
        p.rect(black,u,.57,.045/bays,.046,44);
      }
    }
    box(m,steel,side*.492,.536,0,.016,.813,.945);
  }
  return m;
}

function windowBay(p,x,damaged){
  const top=2.26,r=1.22;
  p.rect(ink,x,1.404,2*r,1.713,20);
  for(let j=0;j<10;j++){
    const angle=j*Math.PI/10;
    const arch=(rad,t)=>[x+rad*Math.cos(angle+t*Math.PI/10),top+rad*Math.sin(angle+t*Math.PI/10)];
    p.fill(j%2?oak:rust,22,[arch(r,0),arch(r+.212,0),arch(r+.212,.969),arch(r,.969)]);
    p.fill(j%3===0?brass:jade,26,[[x,top],arch(r-.035,.05),arch(r-.035,.95)]);
  }
  p.rect(ink,x,top,2.6,.117,39);
  for(let i=0;i<4;i++){
    const u=x+(i-1.5)*.582;
    for(let j=0;j<3;j++){
      const v=.878+j*.52,broken=damaged&&i+j===2;
      p.rect(broken?black:j===0?glass:i%3===0?blue:pine,u,v,.523,.474,26);
      if(broken)p.fill(jade,30,[[u-.256,v+.233],[u-.238,v-.21],[u+.067,v+.22]]);
      else p.rect(j===0?brass:jade,u-.202,v,.034,.436,29);
    }
  }
  p.rect(oak,x,.53,2.89,.154,59);
  for(const s of [-1,1]){
    p.rect(oak,x+s*1.326,1.412,.184,1.69,47);
    p.rect(brass,x+s*1.326,2.252,.278,.117,62);
  }
  if(damaged){
    p.line(oak,[x-1.317,.851],[x+1.21,1.883],.199,65);
    p.line(oak,[x-1.258,2.029],[x+1.23,1.054],.21,70);
    for(const s of [-1,1])p.disc(brass,x+s*1.176,1.541-s*.448,.05,75,6);
  }
}

function folio(p,x,y,r){
  // Open pages with a bookmark. One symbol ties the rescued stock to the bindery.
  for(const s of [-1,1]){
    const local=(u,v)=>[x+s*r*u,y+r*v];
    p.fill(brass,38,[local(.02,-.43),local(.951,-.243),local(.951,.419),local(.026,.149)]);
    p.fill(paper,42,[local(.05,-.321),local(.83,-.172),local(.83,.578),local(.05,.329)]);
    for(let j=0;j<3;j++)p.line(oak,local(.171,.2-.141*j),local(.68,.353-.141*j),r*.042,45);
  }
  p.fill(rust,51,[[x-.061*r,y+.37*r],[x+.061*r,y+.37*r],[x+.061*r,y-.546*r],[x-.061*r,y-.665*r]]);
}

function archive(m,detail,drum){
  // The library's brick frontage follows the original barrel vault. The
  // opening at x=-6 retains all four metres of the old south door.
  const front=panel(detail,0,0,-10.20,-1);
  for(const [x,width] of [[-10,4],[2,12]]){
    front.rect(iron,x,.222,width,.444,21);
    front.rect(brass,x,.454,width,.044,25);
    front.rect(iron,x,4.035,width,.225,29);
    front.rect(oak,x,3.872,width,.091,28);
  }
  for(const x of [-10,-2,2,6])windowBay(front,x,x===2);
  for(const x of [-11.91,-8.143,-3.857,0,4,7.91]){
    front.rect(oak,x,2.154,.234,3.94,32);
    for(let j=0;j<7;j++)front.rect(j%2?brass:rust,x,.694+j*.473,.201,.398,35);
  }
  box(m,iron,-6,4.097,-10.28,4.631,.585,.455);
  box(m,brass,-6,4.45,-10.29,4.81,.143,.524);
  const badge=panel(m,-6,4.68,-10.579,-1);
  badge.disc(ink,0,0,1.048,1,20);
  badge.disc(pine,0,0,.947,8,20);
  folio(badge,0,0,.865);

  // Three splayed listening vanes scour the hall. The resistance mast
  // hangs from a repaired cable and leans away from the powered receiver.
  const cx=1.4,cy=8.053,cz=-5.77;
  for(const s of [-1,1]){
    strut(m,steel,[cx+2.48*s,5.201,cz],[cx+1.023*s,cy,cz],.276);
    box(m,iron,cx+2.48*s,5.492,cz,1.04,.18,1.693);
    strut(m,iron,[cx+1.154*s,cy,cz],[cx+s*1.56,5.61,cz+2.4],.244);
  }
  for(let i=0;i<3;i++){
    const center=-Math.PI/2+i*tau/3;
    const cone=(t,r,lift)=>[cx+r*Math.cos(center+t),cy+r*.764*Math.sin(center+t),cz+lift];
    for(let j=0;j<6;j++){
      const a=(j-3)*.299,b=a+.299;
      const strip=(mat,r,h,r2,h2)=>face(m,mat,[cone(a,r,h),cone(b,r,h),cone(b,r2,h2),cone(a,r2,h2)]);
      strip(iron,1.19,0,2.99,-.85);
      strip(j%2?glass:pine,1.26,-.07,2.95,-.878);
      strip(j%3?zinc:frost,2.97,-.88,3.174,-.934);
      strut(m,steel,cone(a,1.2,-.13),cone(a,3.17,-.979),.066);
    }
  }
  for(const [mat,r,l] of [[iron,1.52,1.49],[brass,1.311,1.62],[black,1.174,1.76],[frost,.779,1.81],[glass,.57,1.95],[frost,.205,2.04]])
    drum(m,mat,cx,cy,cz,r,r,l,18);
  const mast=[-8.92,8.589,-6.9];
  strut(m,iron,[-9.4,4.9,-7.2],mast,.183);
  strut(m,oak,[-10.57,4.628,-5.34],[-9.11,7.752,-6.975],.141);
  for(let j=0;j<4;j++){
    const y=mast[1]-j*.468;
    strut(m,j===3?brass:steel,[-10.38,y-.278,-6.984],[-7.43,y+.241,-6.81],.094);
  }
  const wire=t=>[mast[0]+9.27*t,mast[1]-.577*t-1.671*Math.sin(Math.PI*t),mast[2]+.775*t];
  for(let j=0;j<12;j++)strut(m,black,wire(j/12),wire((j+1)/12),.047);
  // Brass press wheel above the working bindery. A bookplate inside shows
  // the printer's swift and the last three sheets of hand-marbled stock.
  const y=6.316,z=15.37;
  for(const s of [-1,1]){
    strut(m,oak,[16+1.566*s,4.148,z],[16+.85*s,6.199,z],.255);
    box(m,iron,16+1.452*s,4.426,z,.6,.216,1.241);
  }
  for(let j=0;j<20;j++){
    const point=(i,r)=>[16+r*Math.cos(i*tau/20),y+r*Math.sin(i*tau/20),z];
    strut(m,brass,point(j,1.689),point(j+1,1.689),.186);
    if(j%2===0)strut(m,oak,point(j,.19),point(j,1.639),.101);
  }
  drum(m,iron,16,y,z,.557,.557,.579,14);
  drum(m,brass,16,y,z,.314,.314,.726,12);
  box(m,pine,16,4.157,14.757,5.347,.878,.269);
  for(const x of [13.514,18.486])box(m,brass,x,4.162,14.594,.147,.762,.114);
  folio(panel(m,16,4.1,14.594,-1),0,0,.731);

  const print=panel(detail,20.8,1.871,20,-1,true);
  print.rect(oak,0,0,4.448,2.822,21);
  print.rect(brass,0,0,4.307,2.694,27);
  print.rect(ink,0,0,4.22,2.606,30);
  print.disc(rust,0,.085,1.013,33,28);
  for(const s of [-1,1]){
    const wing=pts=>pts.map(([u,v])=>[s*u,v]);
    print.fill(paper,39,wing([[.016,.113],[.499,.568],[1.637,.745],[.39,.085]]));
    for(let j=0;j<3;j++){
      const u=.393+j*.232;
      print.fill(honey,44,wing([[u,.119+j*.122],[u+.52,.319+j*.113],[u+.226,-.203+j*.15]]));
    }
    print.fill(paper,49,wing([[0,-.31],[.409,-.749],[.092,-.162]]));
    for(let j=0;j<3;j++)print.rect(j===1?jade:brass,s*(1.318+j*.214),-.703,.153,.493-j*.097,37);
  }
  print.fill(paper,52,[[0,-.51],[.213,.05],[0,.413],[-.213,.05]]);
  print.disc(ink,0,.217,.063,61,10);
}

// A mounted drum keeps its rim and outward lid. The reverse lid is either
// inside its mount or, on the tug's fenders, hidden from the entire quay.
function mountedDrum(m,drum,side,...dimensions){
  drum(m,...dimensions);
  // The final two faces are the positive and negative Z lids, respectively.
  m.faces.splice(m.faces.length-(side>0?1:2),1);
}

// Only remove solid faces enclosed by adjoining pieces. The box face order
// is -Z, +Z, -X, +X, bottom, top. On struts the first two faces are ends.
function omitInsetFaces(m,first,count=1){
  m.faces.splice(m.faces.length-6+first,count);
}

// The three shore connections are narrow enough to read as vertical hose
// stations. Their cap, base and side rails describe the full server envelope.
export function waterPost(key,block,index){
  const m=mesh("frontline-screen-"+index);
  box(m,iron,0,.5,0,.948,.965,.948);
  omitInsetFaces(m,4,2);
  box(m,black,0,.051,0,1,.102,1);
  box(m,jade,0,.953,0,1,.094,1);
  box(m,paper,0,.89,0,.973,.029,.973);
  for(const s of [-1,1]){
    for(const alongZ of [true,false]){
      const span=alongZ?Math.min(block.w,block.d):Math.max(block.w,block.d);
      const p=panel(m,alongZ?s*.474:0,0,alongZ?0:s*.474,s,alongZ);
      p.rect(ink,0,.58,.775,.514,2);
      p.rect(steel,0,.576,.619,.451,4);
      p.rect(pine,0,.576,.508,.408,6);
      const r=span/block.h;
      for(const [mat,w,d]of [[black,.382,8],[brass,.298,10],[glass,.204,12]]){
        p.fill(mat,d,loop(12,a=>[w*Math.cos(a),.683+r*w*Math.sin(a)]));
      }
      for(let i=0;i<3;i++)p.rect(i===index%3?frost:steel,(i-1)*.147,.452,.091,.039,11);
      for(let j=0;j<3;j++)p.rect(j===2?brass:ink,0,.165+j*.049,.696,.027,5);
    }
    box(m,brass,s*.48,.51,s*.48,.04,.749,.04);
  }
  return m;
}

function harborTug(m,drum){
  // The flared bow faces the old pilot boat. Even the tyre fenders and
  // transfer pump stay seaward of the solid quay at z=-15.
  const z=-18.462;
  const stations=[[-16.61,1.3,.3],[-15.7,1.822,.288],[-13.1,2.14,.309],
    [-9.15,2.24,.373],[-7.62,1.939,.562],[-6.482,1.149,.836],[-5.846,.188,1.122]];
  for(let j=1;j<stations.length;j++){
    const left=stations[j-1],right=stations[j];
    for(const side of [-1,1]){
      const pt=([x,w,y],k,r)=>[x,y-k,z+side*w*r];
      const band=(mat,k,r,k2,r2)=>face(m,mat,[pt(left,k,r),pt(right,k,r),pt(right,k2,r2),pt(left,k2,r2)]);
      band(j===4?jade:pine,.44,.987,1.98,.88);
      band(rust,1.978,.88,2.81,.715);
      band(black,.29,1.038,.57,1.035);
      band(steel,.279,1,.292,1.038);
      band(paper,0,1,.291,1);
      band(iron,.003,1,.003,0);
      strut(m,ink,pt(left,0,1),pt(right,0,1),.086);
      if(side>0&&j<6){
        const [x,y,u]=pt(left,0,1);
        strut(m,zinc,[x,y,u],[x,y+.721,u],.053);
        strut(m,zinc,[x,y+.721,u],pt(right,-.721,1),.058);
      }
    }
  }
  for(const [x,w,y] of [stations[0],stations.at(-1)])
    face(m,pine,[[x,y,z-w],[x,y,z+w],[x,-1.773,z+w*.84],[x,-1.773,z-w*.84]]);
  for(const [x,w] of [[-14.876,2.03],[-12.466,2.247],[-9.977,2.348],[-7.823,2.03]]){
    strut(m,black,[x,.493,z+w-.029],[x,-.5,z+w+.129],.092);
    omitInsetFaces(m,1);
    mountedDrum(m,drum,1,black,x,-.402,z+w,.493,.493,.35,14);
    mountedDrum(m,drum,1,steel,x,-.402,z+w,.244,.244,.371,14);
    mountedDrum(m,drum,1,ink,x,-.402,z+w,.167,.167,.386,12);
  }
  // Angled wheelhouse glazing, radar, exhaust stack and a striped lifebuoy.
  box(m,rust,-10.869,.944,z,4.846,1.308,2.809);
  omitInsetFaces(m,5);
  box(m,paper,-10.83,1.624,z,5.021,.205,3.097);
  box(m,glass,-10.502,2.2,z,3.882,1.147,2.767);
  omitInsetFaces(m,4,2);
  for(const x of [-12.572,-11.46,-10.42,-9.39,-8.34]){
    for(const side of [-1,1]){
      strut(m,paper,[x-.112,1.657,z+side*1.431],[x+.014,2.73,z+side*1.581],.133);
      omitInsetFaces(m,0,2);
    }
  }
  for(const s of [-1,1]){
    for(let j=0;j<4;j++){
      const x=-12.624+j*1.056;
      face(m,j===1?blue:glass,[[x,1.72,z+s*1.411],[x+.97,1.72,z+s*1.411],
        [x+1.1,2.717,z+s*1.56],[x+.13,2.717,z+s*1.56]]);
    }
  }
  box(m,ink,-10.413,2.79,z,4.877,.186,3.453);
  box(m,honey,-10.413,2.926,z,4.793,.102,3.419);
  omitInsetFaces(m,4);
  box(m,iron,-13.539,1.767,z,.972,3.091,1.37);
  omitInsetFaces(m,5);
  box(m,rust,-13.539,2.701,z,1.012,.535,1.403);
  box(m,black,-13.539,3.342,z,1.187,.346,1.597);
  for(const s of [-1,1]){
    strut(m,steel,[-10.952+s*.73,2.98,z],[-10.952,4.662,z],.12);
    omitInsetFaces(m,1);
  }
  box(m,black,-10.952,4.187,z,.134,2.594,.134);
  omitInsetFaces(m,4,2);
  box(m,zinc,-10.952,4.551,z,2.437,.194,.148);
  box(m,ember,-10.952,5.481,z,.207,.241,.207);
  mountedDrum(m,drum,1,paper,-10.01,.998,z+1.48,.449,.449,.174,16);
  mountedDrum(m,drum,1,rust,-10.01,.998,z+1.48,.325,.325,.197,16);
  mountedDrum(m,drum,1,ink,-10.01,.998,z+1.48,.24,.24,.201,16);
  for(const x of [-12.68,-11.94,-11.18,-8.991]){
    mountedDrum(m,drum,1,brass,x,1.115,z+1.42,.204,.204,.09,12);
    mountedDrum(m,drum,1,glass,x,1.115,z+1.42,.142,.142,.109,12);
  }
}

function desalination(m,detail,drum){
  harborTug(m,drum);
  // The transfer hose rises on the tug's stern and crosses high above the
  // signed lane. A pair of straps takes the load at the loft roof.
  const line=t=>[-14.64+4.34*t,6.113+1.074*t-1.457*Math.sin(Math.PI*t),-17.109+15.55*t];
  for(let j=0;j<18;j++)
    strut(m,j%5===0?paper:jade,line(j/18),line((j+1)/18),.169);
  omitInsetFaces(m,1); // Only the last hose section enters the tank.
  strut(m,iron,[-14.64,.236,-17.109],line(0),.202);
  strut(m,iron,[-15.87,.321,-18.464],[-14.64,5.28,-17.109],.148);
  omitInsetFaces(m,1);
  for(let i=0;i<7;i++)box(m,brass,-14.64,.981+i*.71,-17.109,.232,.145,.245);
  const x=-10.05;
  for(const t of [-1,1]){
    box(m,iron,x+1.264*t,5.024,0,.236,1.547,2.86);
    omitInsetFaces(m,5);
    strut(m,steel,[x+1.264*t,4.914,1.524],[x+1.264*t,4.298,2.19],.157);
  }
  drum(m,pine,x,6.063,0,1.534,1.543,3.38,20);
  for(const z of [-1.537,0,1.537])drum(m,zinc,x,6.063,z,1.597,1.597,.127,20);
  for(const s of [-1,1]){
    mountedDrum(m,drum,s,brass,x,6.063,s*1.7,1.38,1.38,.126,20);
    mountedDrum(m,drum,s,ink,x,6.063,s*1.763,1.207,1.207,.07,20);
    const p=panel(m,x,6.063,s*1.813,s);
    p.disc(jade,0,-.291,.547,5,18);
    p.fill(jade,8,[[-.524,-.143],[0,.939],[.524,-.143]]);
    p.line(paper,[-.334,-.072],[-.089,.422],.107,17);
    p.disc(paper,-.337,-.226,.079,17);
    for(let j=0;j<8;j++)p.disc(zinc,Math.cos(j*tau/8)*1.293,Math.sin(j*tau/8)*1.293,.044,12,6);
  }
  // An automated valve controller intercepts the outgoing pipe.
  box(m,iron,-8.304,5.138,.354,.741,2.088,1.223);
  for(let j=0;j<5;j++){
    box(m,j===3?ember:frost,-7.919,4.621+j*.235,.414,.046,.067,.76);
    omitInsetFaces(m,2);
  }
  strut(m,steel,[-8.324,5.948,-.23],[-7.021,3.994,-.163],.168);

  // Brass tide clock on the east-facing shed door, with a manual shutoff.
  const p=panel(detail,-7,1.395,0,1,true);
  p.rect(ink,0,.027,1.212,1.681,33);
  p.rect(brass,0,.027,1.147,1.611,39);
  p.rect(pine,0,.027,1.089,1.548,41);
  p.disc(ink,0,.232,.482,52,24);
  p.disc(paper,0,.232,.422,58,24);
  for(let i=0;i<15;i++){
    const a=i*.32-.677;
    const tick=r=>[r*Math.cos(a),.232+r*Math.sin(a)];
    p.line(i<3?rust:ink,tick(.331),tick(.394),.023,66);
  }
  p.line(wine,[.097,.141],[-.241,.457],.048,69);
  p.disc(brass,0,.232,.069,73);
  p.rect(black,0,-.439,.898,.281,58);
  for(let i=-3;i<=3;i++)p.rect(i<2?jade:rust,i*.112,-.442,.071,.167,64);
  for(const u of [-.466,.466])for(const v of [-.658,.715])p.disc(zinc,u,v,.034,61,8);
}

function switchboard(m,detail,drum){
  // Paired track signals are above the outside rails. The eastern relay has
  // seized one spectacle plate. Its mate still shows the old manual setting.
  for(const s of [-1,1]){
    const x=5.818*s,y=7.481,z=s*1.093;
    box(m,iron,x,7.62,z,.265,2.127,.284);
    for(const t of [-1,1]){
      strut(m,steel,[x+t*.89,6.891,z],[x,7.55,z],.096);
      box(m,brass,x+t*.86,6.99,z,.165,.165,.485);
    }
    for(const dy of [0,.917]){
      const h=y+dy;
      const angle=(s===1)===(dy===0) ? .73 : 0;
      const arm=(u,v,d=0)=>[x-s*(u*Math.cos(angle)-v*Math.sin(angle)),
        h+u*Math.sin(angle)+v*Math.cos(angle),z+d];
      strut(m,rust,arm(.02,0),arm(2.658,0),.396,.134);
      strut(m,paper,arm(1.919,0),arm(2.287,0),.412,.146);
      strut(m,ink,arm(.004,0),arm(-.496,0),.28,.188);
      for(const u of [0,-.515]){
        const [a,b]=arm(u,0);
        drum(m,black,a,b,z,.287,.287,.292,12);
        drum(m,u===0?brass:angle?frost:ember,a,b,z,.159,.159,.309,12);
      }
      strut(m,steel,arm(.487,0,.027),[x-s*.684,6.866,z+.087],.053);
    }
    // Routes are schematic prints on the four traction cabinet doors.
    // The red break and the two working lamps match the overhead equipment.
    for(const t of [-1,1]){
      const p=panel(detail,4*s,1.317,10*t,-t);
      p.rect(brass,0,0,1.13,1.257,68);
      p.rect(ink,0,0,1.069,1.182,71);
      p.rect(paper,0,.414,.901,.076,75);
      for(const j of [-1,0,1]){
        const u=j*.327;
        p.line(j===0?rust:paper,[u,-.329],[u,.25],.029,77);
        p.disc(j===0?ember:frost,u,.231,.058,83,10);
        p.disc(paper,u,-.326,.052,83,10);
      }
      for(const k of [-1,1]){
        p.line(paper,[k*.327,.017],[0,-.19],.028,79);
        p.line(rust,[k*.082,-.029],[-k*.082,.132],.038,85);
      }
      for(let j=0;j<7;j++)p.rect(j<3?brass:steel,j*.128-.384,-.472,.093,.044,78);
    }
  }
  // A two-sided station clock hangs from the cross-brace. Leave the
  // centre track clear beneath the broken glass and the stopped hands.
  const h=4.738;
  box(m,iron,0,5.939,0,.226,.187,2.425);
  box(m,iron,0,5.81,0,.164,.491,.301);
  drum(m,iron,0,h,0,1.05,1.05,.488,24);
  for(const s of [-1,1]){
    const dial=panel(m,0,h,s*.246,s);
    dial.disc(brass,0,0,.982,3,32);
    dial.disc(paper,0,0,.898,7,32);
    for(let j=0;j<12;j++){
      const a=j*tau/12;
      const tick=r=>[r*Math.cos(a),r*Math.sin(a)];
      dial.line(ink,tick(j%3 ? .711 : .622),tick(.839),j%3 ? .061 : .098,11);
    }
    dial.line(black,[0,0],[s*.58,.407],.054,17);
    dial.line(black,[0,0],[-s*.492,.209],.097,19);
    dial.line(rust,[s*.041,.197],[-s*.154,-.705],.028,21);
    dial.disc(ink,0,0,.108,27,12);
    const crack=[[-.7,-.551],[-.42,-.414],[-.461,-.316],[-.112,-.165]];
    for(let j=1;j<crack.length;j++)dial.line(steel,crack[j-1],crack[j],.021,30);
  }
  // A slack length of line suspended from the transfer frame.
  const cable=t=>[-5.684+t*4.64,5.941-1.262*Math.sin(Math.PI*t)-t*.336,-1.427];
  for(let i=0;i<9;i++)strut(m,black,cable(i/9),cable((i+1)/9),.064);
  for(const u of [0,1]){
    const [x,y,z]=cable(u);
    box(m,steel,x,y,z+.13,.2,.277,.497);
  }
}

// Folded bedding and a medic's satchel are attached to the existing cab.
// Work in normalised coordinates, including the old sloping windscreen.
export function evacCab(m){
  for(const s of [-1,1]){
    box(m,oak,-.308,.388,.463*s,.224,.259,.042);
    const p=panel(m,0,0,s*.486,s);
    p.rect(paper,-.308,.394,.213,.242,3);
    p.rect(wine,-.308,.394,.049,.182,5);
    p.rect(wine,-.308,.394,.141,.067,6);
    p.rect(ink,-.308,.263,.218,.019,7);
    for(const x of [-.389,-.228])p.rect(steel,x,.279,.024,.084,8);
    p.line(paper,[.239,.309],[.324,.402],.024,4);
    p.line(paper,[.324,.402],[.237,.486],.024,4);
    p.rect(paper,.214,.404,.162,.022,4);
    // Folded bedding on the case opposite the existing grab rails.
    box(m,jade,.066,.971,s*.192,.226,.053,.243);
    for(const x of [.001,.142])box(m,brass,x,.973,s*.192,.021,.054,.252);
  }
}

const sites={"cinder-library":archive,harbor:desalination,depot:switchboard};
export function addFolioSite(scene,key,drum){
  const build=sites[key];
  if(!build)return;
  for(const [id,color] of Object.entries(colours))scene.materials[id]={color};
  const m=mesh("frontline-folio"),detail=mesh("frontline-workbench");
  build(m,detail,drum);
  scene.meshes.push(m,detail);
  scene.instances.push(instance(m.id,0,0,0),instance(detail.id,0,0,0));
}
