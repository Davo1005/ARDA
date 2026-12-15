import {box, face, mesh, strut} from "../../depot/geometry.js";

export const iceFittingsMaterials = {
  scaleFrame:{color:"#3f645e"}, scaleEdge:{color:"#81a198"}, scaleFoot:{color:"#344547"},
  scaleSteel:{color:"#74888d"}, scaleDeck:{color:"#9ca8a4"}, scaleDial:{color:"#f3e3be"},
  scaleInk:{color:"#263d41"}, scaleNeedle:{color:"#bb503b"}, scaleBrass:{color:"#cc9a5b"},
  binPaint:{color:"#527c87"}, binBoard:{color:"#678e94"}, binRail:{color:"#ba9671"},
  binCork:{color:"#977555"}, binLiner:{color:"#a6c1c5"}, binShadow:{color:"#466673"},
  iceCore:{color:"#7eb4c4"}, iceDeep:{color:"#6199ae"}, iceAqua:{color:"#a3d0d7"},
  iceMilk:{color:"#d6e5e2"}, iceFrost:{color:"#e8efdf"}, iceFracture:{color:"#c3dfe0"}
};

// Chamfered blocks show blue cores below a white saw-cut surface. Each block
// has its own chipped corner so neighbouring pieces remain distinct at eye level.
function cutIce(m,x,y,z,width,height,depth,yaw,chip) {
  const half=width*.5, side=depth*.5, cut=Math.min(half,side)*chip;
  const outline=[[-half+cut,-side],[-half, -side+cut],[-half,side-cut],
    [-half+cut,side],[half-cut*1.4,side],[half,side-cut*1.4],
    [half,-side+cut*.7],[half-cut*.7,-side]];
  const cos=Math.cos(yaw), sin=Math.sin(yaw);
  const point=(u,v,h)=>[x+u*cos-v*sin,y+h,z+u*sin+v*cos];
  const ring=(at,scale)=>outline.map(([u,v])=>point(u*scale,v*scale,at));
  const base=ring(0,.91), mid=ring(height*.15,1), shoulder=ring(height*.90,.98), lid=ring(height,.91);
  const walls=["iceCore","iceDeep","iceAqua","iceAqua","iceCore","iceDeep","iceAqua","iceCore"];
  for(let i=0;i<outline.length;i++) {
    const j=(i+1)%outline.length;
    face(m,"iceDeep",[base[i],base[j],mid[j],mid[i]]);
    face(m,walls[i],[mid[i],mid[j],shoulder[j],shoulder[i]]);
    face(m,i%3===1?"iceFrost":"iceMilk",[shoulder[i],shoulder[j],lid[j],lid[i]]);
  }
  face(m,"iceMilk",lid);
  for(const u of [-.43,-.19,.22]) {
    const x0=u*half, h=height+.0012;
    face(m,"iceFracture",[point(x0,-side*.73,h),point(x0+width*.023,side*.52,h),
      point(x0+width*.030,side*.52,h),point(x0+width*.008,-side*.73,h)]);
  }
}

// Dial strokes are painted directly on the enamel, using its own local axes.
function scaleHead(m,x,y,z) {
  const at=(u,v,out)=>[x+u,y+v,z-out];
  const circle=(angle,r,out)=>at(Math.sin(angle)*r,Math.cos(angle)*r,out);
  const rim=(r,depth)=>Array.from({length:48},(_,i)=>circle(i*Math.PI/24,r,depth));
  const rings=[[.283,0],[.309,.043],[.309,.117],[.287,.143]];
  for(let j=1;j<rings.length;j++) {
    const a=rim(...rings[j-1]), b=rim(...rings[j]);
    for(let i=0;i<a.length;i++) {
      const n=(i+1)%a.length;
      face(m,j===3?"scaleBrass":"scaleFrame",[a[i],a[n],b[n],b[i]]);
    }
  }
  face(m,"scaleFrame",rim(.283,0).reverse());
  face(m,"scaleFoot",rim(.287,.143));
  face(m,"scaleDial",rim(.271,.145));
  const stroke=(mat,u,v,s,t,w,depth)=>{
    const len=Math.hypot(s-u,t-v), dx=(v-t)*w/(2*len), dy=(s-u)*w/(2*len);
    face(m,mat,[at(u+dx,v+dy,depth),at(s+dx,t+dy,depth),at(s-dx,t-dy,depth),at(u-dx,v-dy,depth)]);
  };
  const tick=(mat,angle,r0,r1,width,out)=>stroke(mat,Math.sin(angle)*r0,Math.cos(angle)*r0,
    Math.sin(angle)*r1,Math.cos(angle)*r1,width,out);
  const digits=["abcdef","bc","abdeg","abcdg","bcfg","acdfg","acdefg","abc","abcdefg","abcdfg"];
  const seg={a:[0,2,1,2],b:[1,2,1,1],c:[1,1,1,0],d:[1,0,0,0],e:[0,0,0,1],f:[0,1,0,2],g:[0,1,1,1]};
  for(let i=0;i<=40;i++) {
    const angle=(-128+6.4*i)*Math.PI/180;
    tick(i>=35?"scaleNeedle":"scaleInk",angle,i%5===0?.195:.222,.246,i%5===0?.009:.004,.147);
    if(i%10===0) {
      const label=String(i);
      for(let n=0;n<label.length;n++) {
        const u=.164*Math.sin(angle)-label.length*.014+n*.028, v=.164*Math.cos(angle)-.020;
        for(const s of digits[Number(label[n])]) {
          const [a,b,c,d]=seg[s];
          stroke("scaleInk",u+a*.021,v+b*.020,u+c*.021,v+d*.020,.0048,.148);
        }
      }
    }
  }
  // Small KG legend below the axle.
  const letters=[[-.041,-.080,-.041,-.117],[-.041,-.101,-.020,-.080],[-.041,-.101,-.019,-.117],
    [.021,-.081,.003,-.081],[.003,-.081,-.004,-.089],[-.004,-.089,-.004,-.110],
    [-.004,-.110,.004,-.117],[.004,-.117,.022,-.117],[.022,-.117,.022,-.100],[.022,-.100,.012,-.100]];
  for(const [a,b,c,d] of letters)stroke("scaleInk",a,b,c,d,.005,.149);
  tick("scaleNeedle",-.61,-.040,.202,.012,.151);
  face(m,"scaleBrass",rim(.020,.153));
}

function platformScale(m) {
  const x=-17.65,z=17.80;
  for(const dx of [-.59,.59]) for(const dz of [-.46,.46]) {
    box(m,"scaleFoot",x+dx,.052,z+dz,.235,.104,.20);
    box(m,"scaleFrame",x+dx,.145,z+dz,.164,.105,.135);
  }
  box(m,"scaleFrame",x,.205,z,1.42,.15,1.12);
  box(m,"scaleFoot",x,.299,z-.092,1.28,.080,.91);
  box(m,"scaleSteel",x,.356,z-.105,1.50,.085,.985);
  box(m,"scaleDeck",x,.402,z-.105,1.455,.027,.94);
  for(let i=-6;i<=6;i++) box(m,"scaleSteel",x+i*.104,.418,z-.105,.012,.007,.84);
  for(const dx of [-.47,.47]) {
    strut(m,"scaleFrame",[x+dx,.27,z+.45],[x+dx*.27,1.20,z+.46],.087,.091);
    box(m,"scaleEdge",x+dx,.333,z+.447,.159,.135,.17);
  }
  box(m,"scaleFrame",x,1.15,z+.45,.55,.105,.14);
  scaleHead(m,x,1.27,z+.498);
  cutIce(m,x-.12,.422,z-.13,.60,.32,.43,-.12,.21);
}

function doubleChest(m) {
  const x=-16.35,z=12.15;
  const front=z+.60, back=z-.60;
  box(m,"binShadow",x,.055,z,2.29,.11,1.19);
  box(m,"binCork",x,.403,z,2.29,.65,1.23);
  for(const dz of [-.602,.602]) {
    for(let i=0;i<12;i++) {
      const u=x-1.15+(i+.5)*2.30/12;
      box(m,i%4===0?"binBoard":"binPaint",u,.507,z+dz,.184,.826,.072);
    }
  }
  for(const dx of [-1.135,1.135]) box(m,"binPaint",x+dx,.508,z,.08,.825,1.22);
  for(const u of [-1.109,-.527,.059,.529,1.109]) {
    box(m,"scaleFoot",x+u,.50,front+.038,.057,.83,.016);
    for(const v of [.218,.77])box(m,"scaleBrass",x+u,v,front+.047,.020,.019,.004);
  }
  box(m,"binLiner",x,.741,z,2.21,.025,1.17);
  for(const dz of [back,front]) box(m,"binRail",x,.925,dz,2.35,.089,.095);
  for(const dx of [-1.119,.0,1.119]) box(m,"binRail",x+dx,.927,z,.081,.084,1.16);
  for(const dx of [-1.087,-.05,.05,1.087])box(m,"binLiner",x+dx,.833,z,.027,.179,1.10);
  for(const dz of [-.548,.548]) box(m,"binLiner",x,.833,z+dz,2.18,.18,.028);
  // An open ice well and a short slatted lid rolled back over the second bay.
  cutIce(m,x-.79,.753,z-.22,.42,.385,.48,-.08,.28);
  cutIce(m,x-.72,.753,z+.262,.48,.272,.366,.11,.33);
  cutIce(m,x-.254,.753,z+.078,.37,.335,.53,.13,.24);
  cutIce(m,x+.29,.753,z+.140,.42,.32,.49,-.12,.31);
  for(let i=0;i<5;i++)box(m,i%2?"binRail":"binCork",x+.621+i*.093,.972,z,.088,.048,1.135);
  for(const dz of [-.42,.42])box(m,"scaleSteel",x+.819,1.00,z+dz,.432,.018,.043);
  for(const dx of [.745,.893])box(m,"scaleFoot",x+dx,1.034,z+.24,.027,.078,.035);
  box(m,"scaleSteel",x+.819,1.079,z+.24,.18,.033,.036);
}

export function buildIceFittings() {
  const fittings=mesh("cape-ice-house-fittings");
  platformScale(fittings);
  doubleChest(fittings);
  return fittings;
}
