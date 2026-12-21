import {box,face,mesh,strut} from "../../depot/geometry.js";

const tau=2*Math.PI,bathX=4.4,bathZ=22.2;
const wetWidth=2.488,wetDepth=1.112,inkLevel=.768;
const indigo="marbleIndigo",madder="marbleMadder",chalk="marbleChalk",teal="marbleTeal",ochre="marbleOchre";

export const marblingMaterials={
  marbleIndigo:{color:"#294153"},marbleMadder:{color:"#c45648"},marbleChalk:{color:"#f0deb6"},
  marbleTeal:{color:"#3e8077"},marbleOchre:{color:"#cd994e"},marbleTin:{color:"#86928b"},
  marbleSeam:{color:"#526561"},marbleWire:{color:"#a69570"},marbleCord:{color:"#ac9670"}
};

// Seven combed bands. The narrow cream and gold bands follow the same drag
// through the size as their neighbouring pigments. All coordinates are vat UV.
const edges=[0,.175,.370,.476,.727,.766,.847,1];
const ribbons=[indigo,madder,chalk,teal,chalk,ochre,indigo];
const columns=96;
function rakePhase(u,v){return 6.58*u+.23*Math.sin(tau*(.89*u+.24*v))+.52*v;}
function wake(u,v){
  const plume=Math.cos(tau*rakePhase(u,v)),split=Math.sin(tau*(1.47*u-.63*v));
  return v+Math.sin(Math.PI*v)*(.071*plume+.040*plume**3+.024*split);
}

function layInk(m,point,first,last,paper){
  // Shared rows keep adjacent colours exactly touching, including where a
  // cut sheet meets its neighbour, without emitting four vertices per patch.
  const levels=[0];
  for(let course=0;course<7;course++){
    for(const edge of edges.slice(1))levels.push((course+edge)/7);
  }
  const start=m.vertices.length,stride=last-first+1;
  for(const level of levels){
    for(let col=first;col<=last;col++)
      m.vertices.push(point((col-first)/(last-first),wake(col/columns,level)));
  }
  for(let row=0;row<levels.length-1;row++){
    for(let i=0;i<stride-1;i++){
      const a=start+row*stride+i,b=a+stride,c=b+1,d=a+1;
      m.faces.push({material:ribbons[row%ribbons.length],indices:paper?[a,d,c,b]:[a,b,c,d]});
    }
  }
}
function bench(m){
  for(const sx of [-1,1])for(const sz of [-1,1]){
    const x=bathX+sx*1.06,z=bathZ+sz*.448;
    box(m,"bindHeartwood",x,.313,z,.133,.570,.128);
    box(m,"bindOakLate",x,.081,z,.153,.109,.148);
    box(m,"bindPitch",x,.024,z,.156,.048,.150);
    strut(m,"bindOak",[x,.480,z],[x-sx*.238,.637,z],.075,.064);
  }
  for(const side of [-1,1]){
    const z=bathZ+side*.448;
    box(m,"bindHeartwood",bathX,.290,z,2.33,.091,.065);
    box(m,"bindOak",bathX,.615,z,2.57,.171,.114);
    box(m,"bindOakRay",bathX,.660,z+side*.058,2.44,.009,.007);
    for(const sx of [-1,1]){
      const x=bathX+sx*1.072;
      box(m,"bindRubbedOak",x,.598,z+side*.061,.143,.078,.01);
      box(m,"bindPitch",x,.604,z+side*.069,.036,.026,.012);
    }
    box(m,"bindEndgrain",bathX+side*1.208,.604,bathZ,.103,.144,1.064);
  }
  // Folded tin liner, hemmed rails and riveted patches wrap a shallow open pan.
  box(m,"marbleSeam",bathX,.711,bathZ,2.65,.083,1.25);
  for(const s of [-1,1]){
    box(m,"marbleTin",bathX,.787,bathZ+s*.592,2.65,.084,.066);
    box(m,"marbleTin",bathX+s*1.287,.787,bathZ,.076,.084,1.118);
    box(m,"marbleSeam",bathX,.833,bathZ+s*.591,2.65,.014,.048);
    box(m,"marbleSeam",bathX+s*1.288,.833,bathZ,.061,.014,1.119);
    for(const end of [-1,1]){
      const x=bathX+end*1.22,rz=bathZ+s*.619;
      box(m,"bindBronze",x,.782,rz,.170,.061,.010);
      for(const dx of [-.054,.054])box(m,"bindEndgrain",x+dx,.783,rz+s*.004,.016,.018,.004);
    }
  }
  const ink=(u,v)=>[bathX+(u-.5)*wetWidth,inkLevel,bathZ+(v-.5)*wetDepth];
  layInk(m,ink,0,columns,false);
}

function comb(m){
  // Two staggered ranks of pins follow the crests and troughs of the final
  // pass. Solve for their lateral positions on the same nonuniform drag curve.
  const v=.780,zTip=bathZ+(v-.5)*wetDepth,zBar=zTip+.148;
  box(m,"bindOak",bathX,.808,zBar,2.457,.054,.055);
  box(m,"bindEndgrain",bathX,.828,zBar,2.424,.014,.060);
  box(m,"bindOakLate",bathX,.797,zBar-.031,2.424,.013,.008);
  for(const s of [-1,1]){
    box(m,"bindBronze",bathX+s*1.174,.807,zBar,.072,.059,.067);
    strut(m,"bindHeartwood",[bathX+s*.335,.799,zBar+.019],[bathX+s*.303,.810,zBar+.096],.057);
  }
  strut(m,"bindRubbedOak",[bathX-.326,.817,zBar+.100],[bathX+.326,.817,zBar+.100],.046,.045);
  const phase0=rakePhase(0,v),phase1=rakePhase(1,v);
  for(let index=Math.ceil(phase0*2);index<=Math.floor(phase1*2);index++){
    let lo=0,hi=1;
    for(let i=0;i<19;i++){
      const mid=(lo+hi)/2;
      if(rakePhase(mid,v)<index/2)lo=mid;else hi=mid;
    }
    const x=bathX+((lo+hi)/2-.5)*wetWidth;
    const z=index%2?zTip+.020:zTip;
    strut(m,"marbleWire",[x,.807,zBar-.017],[x,inkLevel+.001,z],.016,.015);
    box(m,"marbleCord",x,.830,zBar,.021,.010,.061);
  }
}

// A binder's die, printed over the dry ink on the leaf that faces the yard.
// Coordinates are millimetres from the sheet centre, with page Y pointing down.
// Slice wide facets along the curl so the stamp follows the paper at grazing angles.
function radioStamp(m,surface,width){
  function clip(points,x,side,axis=0){
    const out=[];
    let a=points.at(-1);
    for(const b of points){
      if((a[axis]-x)*(b[axis]-x)<0){
        const t=(x-a[axis])/(b[axis]-a[axis]);
        out.push(axis?[a[0]+t*(b[0]-a[0]),x]:[x,a[1]+t*(b[1]-a[1])]);
      }
      if(side*(b[axis]-x)>=0)out.push(b);
      a=b;
    }
    return out;
  }
  function patch(colour,layer,...points){
    points=points.map(pair=>pair.map(n=>Math.round(n*1000)/1000));
    const xs=points.map(p=>p[0]),stride=width*1000/24;
    const end=Math.max(...xs);
    for(let i=Math.floor(Math.min(...xs)/stride);i*stride<end;i++){
      const strip=clip(clip(points,i*stride,1),(i+1)*stride,-1);
      if(strip.length<3)continue;
      const ys=strip.map(p=>p[1]),bottom=Math.max(...ys);
      for(let j=Math.floor(Math.min(...ys)/104);j*104<bottom;j++){
        place(clip(clip(strip,j*104,1,1),(j+1)*104,-1,1));
      }
    }
    function place(tile){
      if(tile.length<3)return;
      let area=0;
      for(let j=0;j<tile.length;j++){
        const [x,y]=tile[j],[u,v]=tile[(j+1)%tile.length];
        area+=x*v-y*u;
      }
      if(Math.abs(area)<.01)return;
      if(area<0)tile.reverse();
      face(m,colour,tile.map(([x,y])=>surface(.5+x/(1000*width),.5+y/(1000*wetDepth),.0109+layer*.0005)));
    }
  }
  const ink="veInk",paper="veCream",gold="veGold",red="veRed",sea="veJade";
  function disc(colour,layer,x,y,r,n=12){
    patch(colour,layer,...Array.from({length:n},(_,i)=>[x+r*Math.cos(tau*i/n),y+r*Math.sin(tau*i/n)]));
  }
  function star(x,y,r){
    const step=r*.26;
    for(const s of [-1,1]){
      patch(gold,4,[x,y],[x-step,y+s*step],[x,y+s*r],[x+step,y+s*step]);
      patch(gold,4,[x,y],[x+s*step,y-step],[x+s*r,y],[x+s*step,y+step]);
    }
  }
  // Use a hollow ring to avoid extra layers of paint under the book.
  disc(ink,0,0,0,350,16);
  const rim=(i,r)=>[r*Math.cos(tau*i/16),r*Math.sin(tau*i/16)];
  for(let i=0;i<16;i++)
    patch(gold,1,rim(i,309),rim(i,331),rim(i+1,331),rim(i+1,309));
  for(const s of [-1,1]){
    patch(ink,2,[-48,327*s],[0,397*s],[48,327*s],[0,286*s]);
    patch(gold,3,[-24,331*s],[0,366*s],[24,331*s],[0,301*s]);
    star(s*256,-26,21);
    // Concentric waves radiate from the aerial on the fifth volume.
    for(const r of [81,143,205]){
      const edge=(i,d)=>[s*d*Math.cos(i*.163),-79+d*Math.sin(i*.163)];
      for(let i=-5;i<3;i++)patch(r===143?sea:gold,3,edge(i,r),edge(i,r+26),edge(i+1,r+26),edge(i+1,r));
    }
    // The two halves share a spine. Echo the folded corners of the pages.
    const leaf=(c,z,...pts)=>patch(c,z,...pts.map(([x,y])=>[s*x,y]));
    leaf(red,3,[0,102],[218,34],[206,152],[0,227]);
    leaf(gold,4,[0,88],[205,22],[198,134],[0,201]);
    leaf(ink,5,[0,71],[189,29],[188,123],[0,186]);
    leaf(paper,6,[6,75],[91,35],[174,24],[174,112],[92,141],[6,168]);
    leaf("veReef",7,[174,24],[144,62],[174,53]);
    for(let i=0;i<2;i++)leaf(ink,7,[34,86+27*i],[111,58+27*i],[111,70+27*i],[34,98+27*i]);
  }
  patch(red,3,[-11,-88],[11,-88],[17,68],[0,78],[-17,68]);
  disc(paper,4,0,-79,43);
  disc(red,5,0,-79,27);
  star(0,-230,39);
  patch(red,7,[-40,160],[-17,150],[-17,245],[-40,232]);
}

function sheet(m,cx,cz,first,last,north,hangingHeight,curl){
  // Pigment touches the underside of the stock. When lifted by the near edge
  // that edge hangs at the top. A north-facing leaf has also turned around.
  const sign=north?-1:1,printedWidth=wetWidth*(last-first)/columns;
  const surface=(u,v,depth=0)=>[cx+sign*(u-.5)*printedWidth,hangingHeight-v*wetDepth,
    cz+sign*(-.076+.042*Math.sin(v*1.5)*Math.cos(tau*u+curl)-depth)];
  const across=.023/printedWidth,along=.024/wetDepth;
  const stock=(u,v)=>{
    const p=surface(u,v);
    if(v>1)p[1]+=.006*Math.sin(13*u+.8)+.004*Math.cos(29*u);
    return p;
  };
  for(let i=0;i<12;i++)for(let j=0;j<8;j++){
    const a=-across+(1+2*across)*i/12,b=-across+(1+2*across)*(i+1)/12;
    const c=-along+(1+2*along)*j/8,d=-along+(1+2*along)*(j+1)/8;
    face(m,"bindDeckle",[stock(a,c),stock(b,c),stock(b,d),stock(a,d)]);
  }
  layInk(m,(u,v)=>surface(u,v,.010),first,last,true);
  if(north)radioStamp(m,surface,printedWidth);
  // One timber pin per corner: separate cheeks, brass spring and a linen loop.
  for(const s of [-1,1]){
    const x=cx+s*printedWidth*.354,z=cz-sign*.073;
    strut(m,"marbleCord",[x,2.048,cz],[x,hangingHeight+.03,z],.015);
    for(const k of [-1,1]){
      const a=[x,hangingHeight-.010,z+k*.019],b=[x,hangingHeight+.087,z+k*.031];
      strut(m,"bindOak",a,b,.036,.025);
    }
    box(m,"marbleWire",x,hangingHeight+.042,z,.047,.018,.065);
  }
}

function rack(m,x,z,width,northRack){
  for(const side of [-1,1]){
    const u=x+side*(width/2-.066);
    box(m,"bindHeartwood",u,1.053,z,.108,2.106,.112);
    box(m,"bindOak",u,.065,z,.132,.13,.36);
    box(m,"bindRubbedOak",u,.107,z,.132,.044,.216);
    strut(m,"bindOakLate",[u,1.735,z],[u-side*.285,2.070,z],.068,.062);
    box(m,"bindBronze",u,1.935,z,.113,.048,.120);
  }
  box(m,"bindOak",x,2.109,z,width,.182,.119);
  box(m,"bindOakRay",x,2.138,z-.062,width-.21,.012,.009);
  strut(m,"marbleCord",[x-width*.46,2.049,z-.014],[x+width*.46,2.049,z-.014],.031);
  for(const s of [-1,1]){
    const center=x+s*.718;
    const north=northRack&&s===1;
    // North-facing stock presents its inked face to players returning from the yard.
    sheet(m,center,z,s<0?0:columns/2,s<0?columns/2:columns,north,northRack?1.916:1.861,northRack?.72:.13);
    const ringZ=z-.065;
    box(m,"bindBronze",center,2.137,ringZ,.21,.065,.013);
    for(let i=0;i<(s<0?1:2);i++)box(m,"bindDeckle",center-.020+i*.040,2.138,ringZ-.009,.014,.042,.006);
  }
}

// A flush inlay only needs its decorated face. The timber or the clasp
// immediately behind it already supplies depth, sides and the reverse.
function inlay(m,colour,x,y,z,side,w,h){
  const l=x-side*w/2,r=x+side*w/2,b=y-h/2,t=y+h/2;
  face(m,colour,[[l,b,z],[r,b,z],[r,t,z],[l,t,z]]);
}

// The binders hang a strip of book cloth over the joint. Five diamond
// stitches echo the five volumes. Keep the folds behind both curled leaves.
function linenJoin(m,x,z){
  box(m,"bindCloth",x,1.395,z,.192,1.272,.028);
  for(const side of [-1,1]){
    function weave(colour,layer,...path){
      face(m,colour,path.map(([u,y])=>[x+side*u,y,z+side*(.015+.001*layer)]));
    }
    for(const s of [-1,1]){
      const u=s*.065;
      weave("veGold",0,[u-.005,.76],[u+.005,.76],[u+.005,2.016],[u-.005,2.016]);
    }
    weave("veRed",0,[-.052,.759],[.052,.759],[.052,2.016],[-.052,2.016]);
    const tip=[x,.672,z],corner=(u,d)=>[x+side*u,.759,z+side*d];
    face(m,"veRed",[tip,corner(.052,.015),corner(-.052,.015)]);
    face(m,"bindCover",[tip,corner(.052,-.015),corner(.052,.015)]);
    for(let i=0;i<5;i++){
      const y=.913+i*.227;
      const diamond=(c,k,w,h)=>weave(c,k,[0,y-h],[w,y],[0,y+h],[-w,y]);
      diamond("veGold",1,.041,.083);
      diamond("veInk",2,.027,.054);
      diamond("veCream",3,.012,.026);
    }
    for(const y of [.797,1.935]){
      box(m,"bindBronze",x,y,z+side*.023,.176,.038,.012);
      for(const u of [-.062,.062])inlay(m,"bindRubbedOak",x+u,y,z+side*.03,side,.016,.016);
    }
  }
}

// The edge boards meet the cover boundary along the ends. Recess the
// taller fluted panels to leave the face of the paper and its pins clear.
function oakEnds(m,x,z,width){
  for(const s of [-1,1]){
    const edge=x+s*width/2;
    box(m,"bindOakLate",edge-s*.016,1.059,z,.032,1.858,.36);
    box(m,"bindOak",edge-s*.243,1.359,z,.354,1.182,.064);
    for(const side of [-1,1]){
      const u=edge-s*.082;
      box(m,"bindHeartwood",u,1.059,z+side*.093,.102,1.858,.116);
      inlay(m,"bindOakRay",u,1.059,z+side*.152,side,.071,1.846);
      for(const y of [.765,1.924]){
        box(m,"bindBronze",u,y,z+side*.162,.116,.083,.012);
        inlay(m,"bindRubbedOak",u,y,z+side*.169,side,.04,.04);
      }
      for(const offset of [.164,.246,.328]){
        const v=edge-s*offset;
        inlay(m,"bindOakLate",v,1.329,z+side*.033,side,.039,1.003);
        inlay(m,"bindOakRay",v+s*.025,1.33,z+side*.033,side,.011,.995);
      }
      for(const y of [.78,1.881])
        inlay(m,"bindHeartwood",edge-s*.261,y,z+side*.034,side,.276,.048);
    }
  }
}

// The two prints come from one bath. The binders stitch the halves back
// together and put one star on each end, matching the moth's pair of wings.
function stitchWest(m,x,z,width,depth){
  box(m,"bindCloth",x,1.357,z,.178,1.33,.026);
  for(const side of [-1,1]){
    // A repeated herringbone seam on both faces of the green tape.
    for(const s of [-1,1]){
      inlay(m,"veJade",x+s*.054,1.36,z+side*.014,side,.012,1.30);
      for(let i=0;i<9;i++){
        const y=.766+i*.137;
        const point=(u,h)=>[x+u*s*side,y+h,z+side*.015];
        const stitch=[point(0,0),point(.048,.049),point(.048,.071),point(0,.022)];
        face(m,i===4?"veRed":"veGold",s>0?stitch:stitch.reverse());
      }
    }
    for(const y of [.73,1.937])
      inlay(m,"bindBronze",x,y,z+side*.016,side,.176,.045);
  }
  for(const s of [-1,1]){
    const edge=x+s*width/2,centre=edge-s*.279;
    box(m,"bindOakLate",edge-s*.015,1.058,z,.03,1.856,depth);
    box(m,"bindHeartwood",edge-s*.069,1.058,z,.082,1.856,depth-.006);
    box(m,"bindOak",centre,1.302,z,.366,1.184,.052);
    for(const side of [-1,1]){
      inlay(m,"bindOakRay",edge-s*.069,1.059,z+side*(depth/2-.001),side,.061,1.82);
      inlay(m,"veInk",centre,1.304,z+side*.027,side,.288,1.07);
      for(const y of [.806,1.8])
        inlay(m,"veGold",centre,y,z+side*.028,side,.234,.012);
      mothPanel(m,centre,z,side);
    }
  }
}

function mothPanel(m,x,z,side){
  // The folded corners leave a dark crease between the upper and lower wings.
  for(const s of [-1,1]){
    function fold(colour,layer,...points){
      const wing=points.map(([u,y])=>[x+side*s*u,y,z+side*(.028+layer*.001)]);
      face(m,colour,s>0?wing:wing.reverse());
    }
    fold("veJade",0,[0,1.246],[.078,1.043],[.121,1.231],[.083,1.31]);
    fold("veCream",1,[.011,1.266],[.078,1.117],[.09,1.203]);
    fold("veRed",0,[0,1.275],[.108,1.36],[.133,1.535],[.02,1.437]);
    fold("veGold",1,[0,1.293],[.094,1.382],[.133,1.535],[.047,1.415]);
    fold("veCream",2,[.042,1.42],[.078,1.385],[.133,1.535]);
    fold("veGold",0,[0,1.568],[.023,1.633],[.023,1.68],[0,1.749]);
    fold("veGold",0,[.023,1.633],[.081,1.657],[.023,1.68]);
  }
  inlay(m,"veGold",x,1.292,z+side*.032,side,.021,.265);
  inlay(m,"veRed",x,.92,z+side*.029,side,.039,.039);
}

export function buildMarbling(){
  const m=mesh("cinder-endpaper-marbling");
  bench(m);
  comb(m);
  rack(m,-.6,24.8,3.60,false);
  rack(m,4.1,26.6,3.50,true);
  linenJoin(m,4.1,26.6);
  oakEnds(m,4.1,26.6,3.50);
  stitchWest(m,-.6,24.8,3.60,.38);
  return m;
}
