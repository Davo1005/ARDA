import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

export const linePaint={
  hlSling:{color:"#28ad9c"},hlKnot:{color:"#91e3bf"},hlWhip:{color:"#ffd376"},
  hlParcel:{color:"#f1d29a"},hlEdge:{color:"#204656"},hlFold:{color:"#aa7042"},
  hlLock:{color:"#f35736"},hlCut:{color:"#f5e6c0"}
};

// A flat-strand braid has two visible edges and a raised centre. Bevel the
// bends of the cord in panel space so it sits against the cloth and stone.
function braid(p,points,w,d,mat="hlSling"){
  const edges=points.map(([x,y],i)=>{
    const a=points[Math.max(0,i-1)],b=points[Math.min(points.length-1,i+1)];
    const n=w*.5/Math.hypot(b[0]-a[0],b[1]-a[1]),dx=(a[1]-b[1])*n,dy=(b[0]-a[0])*n;
    return [[x-dx,y-dy,d],[x,y,d+.0005],[x+dx,y+dy,d]];
  });
  for(let i=1;i<edges.length;i++)for(let j=0;j<2;j++){
    const a=edges[i-1],b=edges[i];
    p.patch(j===1?mat:"hlEdge",[a[j],b[j],b[j+1],a[j+1]]);
  }
}

// Two interlocking bights, with the second coming back over the first.
function knot(p,x,y,s,d){
  const trace=(points,w,z,mat)=>braid(p,points.map(([u,v])=>[x+s*u,y+s*v]),s*w,d+z,mat);
  trace([[-.77,.05],[-.48,.34],[-.16,.34],[.26,-.23],[.48,-.27],[.76,-.05]],.25,0,"hlSling");
  trace([[-.75,-.08],[-.47,-.31],[-.22,-.27],[.17,.24],[.46,.29],[.76,.05]],.24,.0009,"hlKnot");
  trace([[-.15,.27],[.11,-.09],[.25,-.21]],.2,.0017,"hlSling");
}

export function bindChest(p){
  // These are the actual depths of the lowest and middle dressing rolls.
  // The full-size brass badge and black packing straps pass in front.
  braid(p,[[.095,1.36],[.135,1.277],[.215,1.224],[.444,1.208],
    [.989,1.208],[1.113,1.243],[1.178,1.334]],.041,.4165);
  braid(p,[[1.179,1.438],[1.153,1.496],[1.107,1.530],[1.087,1.552],
    [1.093,1.602]],.044,.4448);
  braid(p,[[.99,1.583],[1.059,1.536],[1.122,1.52],[1.192,1.482],[1.2,1.448]],
    .031,.4456);
  knot(p,1.103,1.534,.112,.447);
  for(const y of [1.454,1.470])p.brace("hlWhip",1.185,y,1.210,y-.003,.011,.449);
}

export function stopLine(p){
  const y=.792,d=.4679;
  p.patch("hlEdge",[[-.49,y-.054,d],[.327,y-.054,d],[.357,y-.025,d],
    [.357,y+.054,d],[-.465,y+.054,d],[-.49,y+.025,d]]);
  braid(p,[[-.645,y+.014],[-.469,y+.012],[-.317,y-.006],[-.108,y],
    [.055,y],[.205,y+.005],[.381,y-.003]],.031,d+.001);
  for(const s of [-1,1]){
    const z=d+.0022,pt=(u,v)=>[u,y+s*v,z];
    p.patch("hlLock",[pt(-.245,.024),pt(-.195,.051),pt(.14,.052),pt(.21,.032),
      pt(.135,.013),pt(-.129,.014)]);
    for(const x of [-.102,-.023,.056])p.patch("flAluminium",[
      [x,y+s*.026,z+.001],[x+.038,y+s*.026,z+.001],[x+.019,y+s*.006,z+.001]]);
    p.disk("flRubber",-.166,y+s*.031,z+.001,.013,8);
  }
  for(const u of [.32,.342])p.rect("hlWhip",u,y+.001,d+.003,.01,.034);
  for(const v of [-.024,0,.025])p.brace("hlCut",.372,y+.001,.435,y+v,.007,d+.0035);
}

export function hangingParcel(){
  const m=mesh("handline-lintel");
  // Inset on the solid lintel across the east arch. The existing cornice
  // projects farther; the market gateway and its floor stay entirely clear.
  const p=panel(m,([u,y,d])=>[6.211+d,5.14+y,-12.46-u],1);
  p.patch("hlEdge",[[-.53,-.251,.002],[.43,-.251,.002],[.55,-.173,.002],
    [.55,.085,.002],[-.44,.134,.002],[-.53,.069,.002]]);
  p.patch("hlParcel",[[-.49,-.218,.004],[.36,-.218,.004],[.36,.071,.004],[-.49,.065,.004]]);
  p.patch("hlFold",[[.36,-.218,.004],[.514,-.151,.004],[.514,.064,.004],[.36,.071,.004]]);
  p.patch("hoistBone",[[-.49,.065,.006],[-.382,.104,.006],[.512,.073,.006],[.36,.044,.006]]);
  for(const sign of [-1,1]){
    const x=.321*sign;
    braid(p,[[x,-.175],[x*1.19,-.223],[x*1.39,-.183],[x*1.38,.087],
      [x*.54,.207],[x*.16,.351]],.049,.008);
  }
  braid(p,[[-.427,-.152],[-.325,-.235],[.325,-.235],[.427,-.152]],.046,.009);
  for(const x of [-.108,.108])p.rect("hlFold",x,-.085,.007,.018,.255);
  p.rect("hoistRed",0,-.078,.009,.047,.171);
  p.rect("hoistRed",0,-.078,.010,.162,.05);
  p.disk("flIron",0,.356,.003,.063,10);p.disk("hoistBrass",0,.356,.005,.035,8);
  knot(p,0,.271,.165,.011);
  for(const u of [.117,.139])p.brace("hlWhip",u,.207,u+.017,.228,.012,.014);
  return m;
}
