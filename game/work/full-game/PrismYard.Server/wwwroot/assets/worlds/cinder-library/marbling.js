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

export function buildMarbling(){
  const m=mesh("cinder-endpaper-marbling");
  bench(m);
  comb(m);
  rack(m,-.6,24.8,3.60,false);
  rack(m,4.1,26.6,3.50,true);
  return m;
}
