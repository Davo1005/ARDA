// Study overlay for Reedline. Keep ?rush-base on the shipped scene when intercepting the scene URL.
import {worldScene as garden} from "/assets/worlds/reedline-conservatory/scene.js?rush-base";
import {mesh,box,face,strut,instance} from "/assets/depot/geometry.js";
import study from "./route-study.json" with {type:"json"};

const colors={timber:"#775f49",worn:"#a18a66",brace:"#4a5c51",slate:"#495650",warp:"#7e9565",willow:"#9baa74",
  straw:"#dbc38b",honey:"#caaa6d",red:"#bc7954",outer:"#e3c68e",binding:"#837052",rim:"#c3b487",cut:"#665a43",
  fiber:"#ecd8a6",freeEnd:"#bd7951"};
const coat=k=>"rush-"+k;
const materials=Object.fromEntries(Object.entries(colors).map(([k,color])=>[coat(k),{color}]));
const cols=11, rows=7, pitch=.108;
const warpX=i=>(i-(cols-1)/2)*pitch, weftY=j=>(j-(rows-1)/2)*pitch;
const available=(j,open)=>open&&j>=4 ? [8,7,6][j-4] : cols;
const upper=(i,j)=>(i+j)%2===0;
const high=.041,low=.015;
const sine=.938,cosine=Math.sqrt(1-sine*sine);

// Each bent, split rush has a slightly crowned face, a cut edge and two bevels.
function ribbon(m,at,k,nodes,head=true,end=true){
  const profile=n=>{const [u,v,h,ax,ay]=n;
    return [[-1,-.005],[-1,0],[-.79,.0015],[.77,.0015],[1,0],[1,-.005]]
      .map(([w,depth])=>at(u+w*ax,v+w*ay,h+depth));};
  let a=profile(nodes[0]);
  if(head)face(m,coat("cut"),a);
  for(const node of nodes.slice(1)){
    const b=profile(node);
    // Two narrow side cuts shade the edge where one rush ducks below its neighbour.
    for(let kx=0;kx<5;kx++)face(m,coat(kx===0||kx===4?"cut":k),[a[kx],b[kx],b[kx+1],a[kx+1]]);
    a=b;
  }
  if(end)face(m,coat("cut"),a.slice().reverse());
}
function weave(m,at,open){
  for(let i=0;i<cols;i++){
    const x=warpX(i),w=.034+(i%3)*.0014,nodes=[];
    for(let j=0;j<rows;j++){
      const y=weftY(j),placed=i<available(j,open);
      const level=placed?(upper(i,j)?low:high):.028;
      if(j===0)nodes.push([x,y-.074,level,w,0]);
      nodes.push([x,y-.030,level,w,0],[x,y+.030,level,w,0]);
      if(j===rows-1){
        const tip=open&&i>=6?.123+.017*(i%3):.071;
        nodes.push([x+(open&&i>=6?.015*(i%3-1):0),y+tip,level,w*.79,0]);
      }
    }
    ribbon(m,at,i%4===0?"willow":"warp",nodes);
  }
  for(let j=0;j<rows;j++){
    const y=weftY(j),w=j===rows-1?.037:.035+.001*(j%2),count=available(j,open),nodes=[];
    const ink=j===rows-1?"red":j%3===1?"honey":"straw";
    for(let i=0;i<count;i++){
      const x=warpX(i),level=upper(i,j)?high:low;
      if(i===0)nodes.push([x-.072,y,level,0,w]);
      nodes.push([x-.030,y,level,0,w],[x+.030,y,level,0,w]);
      if(i===count-1&&!(open&&j===rows-1))nodes.push([x+.066,y,level,0,w*.83]);
    }
    ribbon(m,at,ink,nodes,true,!(open&&j===rows-1));
    if(open&&j===rows-1){
      // The unworked end springs away from the lower picks, leaving the warp ends exposed.
      const last=nodes.at(-1);
      const tail=[last,[last[0]+.10,y+.017,.067,-.007,w],[last[0]+.20,y+.073,.104,-.015,.032],
        [last[0]+.29,y+.145,.116,-.019,.027],[last[0]+.39,y+.188,.092,-.007,.031],
        [last[0]+.50,y+.19,.051,.001,.024]];
      // Preserve the developed length of the free strip when it is woven into the finished sample.
      const installed=[last];
      for(let i=count;i<cols;i++){
        const x=warpX(i),h=upper(i,j)?high:low;
        installed.push([x-.030,y,h],[x+.030,y,h]);
        if(i===cols-1)installed.push([x+.066,y,h]);
      }
      const length=path=>path.slice(1).reduce((n,p,i)=>n+Math.hypot(...p.slice(0,3).map((c,k)=>c-path[i][k])),0);
      const tip=tail.at(-1),before=tail.at(-2),scale=(length(installed)-length(tail.slice(0,-1)))/length([before,tip]);
      for(let k=0;k<3;k++)tip[k]=before[k]+(tip[k]-before[k])*scale;
      ribbon(m,at,"freeEnd",tail,false);
      const end=tail.at(-1);
      face(m,coat("fiber"),[at(end[0]-.039,end[1]+.007,end[2]+.016),at(end[0]-.002,end[1]-.009,end[2]+.0028),at(end[0]-.002,end[1]-.001,end[2]+.0028)]);
    }
  }
  // A doubled selvedge catches the finished row ends; the last three ties are still absent on the open piece.
  function boundSide(dir,last){
    const x=dir*(warpX(cols-1)+.069),a=weftY(0)-.043,b=weftY(last)+.04;
    strut(m,coat("binding"),at(x,a,.029),at(x,b,.029),.021);
    for(let j=0;j<=last;j++){
      const y=weftY(j);
      ribbon(m,at,"outer",[[x-dir*.033,y-.024,.048,.006,-dir*.007],[x+dir*.003,y+.002,.054,.006,-dir*.007],
        [x+dir*.021,y+.016,.032,.006,-dir*.007]]);
    }
  }
  boundSide(-1,rows-1);boundSide(1,open?3:rows-1);
}

function mat(m,x,z,open){
  const at=(u,v,h)=>[x+u,1.49+sine*v+cosine*h,z+cosine*v-sine*h];
  const panel=(k,u,v,w,h,d)=>face(m,coat(k),[at(u-w/2,v-h/2,d),at(u+w/2,v-h/2,d),at(u+w/2,v+h/2,d),at(u-w/2,v+h/2,d)]);
  panel("slate",0,.035,1.50,1.16,0);
  for(const s of [-1,1]){
    strut(m,coat("rim"),at(s*.75,-.545,-.007),at(s*.75,.615,-.007),.033);
    strut(m,coat("timber"),at(-.767,.035+s*.58,-.004),at(.767,.035+s*.58,-.004),.040);
    strut(m,coat("brace"),[x+s*.49,.885,z+.35],at(s*.49,.45,-.045),.051);
  }
  weave(m,at,open);
}
export function buildRushBench(b){
  const m=mesh("reedline-rush-weave-study"),x=b.x,z=b.z;
  for(const u of [-2.25,0,2.25])for(const v of [-.42,.39])box(m,coat("timber"),x+u,.42,z+v,.13,.84,.12);
  box(m,coat("brace"),x,.70,z-.42,b.w-.06,.17,.085);
  for(let i=0;i<5;i++)box(m,coat(i%3===0?"worn":"timber"),x,.845,z-.45+i*.218,b.w-.03,.083,.215);
  mat(m,x-1.27,z-.073,true);mat(m,x+1.27,z-.073,false);
  // The packing comb rests between the two working boards.
  const comb=uv=>[x+uv[0]*.95-uv[1]*.28,.908,z+uv[0]*.28+uv[1]*.95];
  strut(m,coat("worn"),comb([-.25,-.04]),comb([.22,-.04]),.042,.085);
  for(let i=0;i<7;i++){const u=-.20+i*.060;strut(m,coat("rim"),comb([u,-.025]),comb([u+.014,.118]),.018);}
  // A light, slatted awning shelters the clamped mats. All uprights sit in the bank footprint.
  for(const u of [-2.43,2.43]){
    box(m,coat("brace"),x+u,1.68,z+.44,.083,1.68,.086);
    strut(m,coat("timber"),[x+u,2.48,z+.49],[x+u,2.31,z-.51],.059);
    strut(m,coat("worn"),[x+u,2.06,z+.43],[x+u,2.365,z-.18],.039);
  }
  for(let i=0;i<9;i++){
    const d=-.47+i*.114;
    box(m,coat(i%3===0?"binding":"worn"),x,2.34+.17*(d+.47),z+d,b.w-.024,.041,.104);
  }
  return m;
}
function shelter(study){
  const m=mesh("reedline-rush-shelter-study"),fixture=study.addedBlocks.filter(w=>w.id!=="rush-weaving-bench");
  for(const w of fixture){
    box(m,coat("brace"),w.x,w.h/2,w.z,w.w,w.h,w.d);
    box(m,coat("worn"),w.x,w.h-.032,w.z,w.w,.064,w.d);
  }
  return m;
}
const b=study.addedBlocks.find(v=>v.id==="rush-weaving-bench"),bench=buildRushBench(b),yard=shelter(study);
const decorate=s=>({...s,materials:{...s.materials,...materials},meshes:[...s.meshes,yard,bench],
  instances:[...s.instances,instance(yard.id,0,0,0),instance(bench.id,0,0,0)]});
export const worldScene=decorate(garden);
if(garden.prepareBackground)worldScene.prepareBackground=async()=>decorate(await garden.prepareBackground());
