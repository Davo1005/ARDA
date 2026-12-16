import {box, face, mesh, strut} from "../../depot/geometry.js";
import {materials} from "./materials.js";

export const loomFittingsMaterials = {
  loomCedar:materials.cedar, loomMadder:materials.madder, loomOchre:materials.saffron,
  loomLinen:materials.linen, loomIndigo:materials.indigo, loomPlum:materials.plum,
  loomWalnut:{color:"#553d32"}, loomEndGrain:{color:"#bd8858"},
  loomCord:{color:"#d9b786"}, loomWarpShadow:{color:"#98724d"}, loomGreen:{color:"#406e65"},
  loomInk:{color:"#283e50"}, loomBone:{color:"#f0dfb4"}, loomPin:{color:"#a67d4e"}
};

const tau=2*Math.PI;

// The warp rises back from the breast beam to the upper beam. The cloth and its
// ornament share this plane so their edges follow the loom even in side views.
const warpZ=y=>-.185+.148*(y-.43);
const onWarp=(x,y,layer=0)=>[x,y,warpZ(y)-layer];

function beam(m,mat,a,b,r,sides=14) {
  const v=b.map((n,i)=>n-a[i]), len=Math.hypot(...v), [x,y,z]=v.map(n=>n/len);
  const l=Math.hypot(x,z);
  const u=l>0?[z/l,0,-x/l]:[1,0,0];
  const w=[y*u[2]-z*u[1],z*u[0]-x*u[2],x*u[1]-y*u[0]];
  const rim=p=>Array.from({length:sides},(_,i)=>p.map((n,j)=>
    n+r*(Math.cos(tau*i/sides)*u[j]+Math.sin(tau*i/sides)*w[j])));
  const lo=rim(a),hi=rim(b);
  face(m,mat,lo.slice().reverse()); face(m,mat,hi);
  for(let i=0;i<sides;i++){const j=(i+1)%sides;face(m,mat,[lo[i],lo[j],hi[j],hi[i]]);}
}

function stand(m) {
  for(const x of [-1.18,1.18]){
    box(m,"loomCedar",x,.058,0,.30,.116,.97);
    box(m,"loomEndGrain",x,.076,-.452,.29,.13,.052);
    strut(m,"loomCedar",[x,.10,-.28],[x,1.98,.125],.130,.152);
    strut(m,"loomWalnut",[x,.095,.395],[x,1.34,.055],.092,.11);
    for(const [y,z] of [[.38,-.222],[1.32,.034],[1.9,.112]]){
      beam(m,"loomPin",[x-.089,y,z],[x+.089,y,z],.036,10);
    }
    // Beech wedges lock each through-tenon in place.
    box(m,"loomEndGrain",x,1.965,.12,.168,.125,.165);
    box(m,"loomBone",x,.59,-.20,.134,.023,.161);
  }
  strut(m,"loomWalnut",[-1.22,.215,.29],[1.22,.215,.29],.095,.13);
  for(const [y,z,r] of [[1.872,.088,.074],[.455,-.17,.091]]){
    beam(m,"loomCedar",[-1.35,y,z],[1.35,y,z],r);
    for(const x of [-1.31,1.31]){
      beam(m,"loomEndGrain",[x-.029,y,z],[x+.029,y,z],r+.012);
    }
  }
  for(const x of [-.93,.93]){
    for(let i=0;i<4;i++) beam(m,"loomCord",[x-.035+i*.019,1.872,.088],
      [x-.024+i*.019,1.872,.088],.079,12);
  }
}

function carpet(m) {
  function patch(mat,coords,layer){
    const direction=coords.reduce((sum,[x,y],i)=>{
      const next=coords[(i+1)%coords.length];return sum+x*next[1]-y*next[0];
    },0);
    const pts=coords.map(([x,y])=>onWarp(x,y,layer));
    face(m,mat,direction>0?pts.reverse():pts);
  }
  const span=(mat,x0,y0,x1,y1,layer)=>patch(mat,[[x0,y0],[x1,y0],[x1,y1],[x0,y1]],layer);
  const diamond=(mat,x,y,w,h,layer)=>patch(mat,[[x-w,y],[x,y+h],[x+w,y],[x,y-h]],layer);
  const columns=[[-.905,-.66,1.257],[-.66,-.36,1.278],[-.36,-.04,1.304],
    [-.04,.31,1.326],[.31,.61,1.35],[.61,.905,1.37]];
  for(const [left,right,edge] of columns){
    span("loomMadder",left,.415,right,edge,.009);
    span("loomOchre",left,edge-.011,right,edge,.013);
  }
  // The design is built from rows of flat weft colour, including the stepped
  // outlines. The open ends to either side are deliberate at the working edge.
  for(const [mat,lo,hi] of [["loomIndigo",.426,.462],["loomBone",.467,.481],
    ["loomOchre",.498,.516],["loomInk",.537,.562],["loomOchre",1.137,1.151],
    ["loomIndigo",1.164,1.202],["loomBone",1.215,1.225]]){
    span(mat,-.898,lo,.898,hi,.016);
  }
  for(const side of [-1,1]){
    const x=.808*side;
    span("loomInk",x-.070,.562,x+.070,1.136,.017);
    for(let row=0;row<5;row++){
      const y=.620+row*.111;
      diamond("loomOchre",x,y,.053,.047,.019);
      diamond("loomMadder",x,y,.022,.019,.021);
    }
  }
  const colours=["loomBone","loomInk","loomOchre","loomGreen"];
  for(let i=0;i<3;i++){
    const cx=(i-1)*.476;
    for(let row=-4;row<=4;row++){
      const n=5-Math.abs(row),y=.831+row*.051;
      for(let layer=0;layer<Math.min(4,n);layer++){
        const radius=(n-layer)*.042;
        span(colours[layer],cx-radius,y-.0256,cx+radius,y+.0256,.018+layer*.0024);
      }
    }
    for(const sign of [-1,1]){
      diamond("loomOchre",cx+sign*.199,.662,.030,.037,.020);
      diamond("loomBone",cx+sign*.199,1.022,.030,.037,.020);
    }
  }
  // Paired wraps have a broad enough silhouette to read inside the shaded room.
  for(let i=0;i<50;i++){
    const x=-.89+i*1.78/49;
    const edge=columns.find(([,right])=>x<=right)[2];
    const width=i%5===0?.012:.0083;
    patch(i%3===0?"loomWarpShadow":"loomCord",[[x-width/2,edge],[x+width/2,edge],
      [x+width/2,1.88],[x-width/2,1.88]],.001);
    if(i%2===0){
      const tip=x+.007*Math.sin(i*1.7);
      patch("loomLinen",[[x-.008,.425],[x+.008,.425],[tip+.006,.347+(i%3)*.010],
        [tip-.006,.347+(i%3)*.010]],.018);
    }
  }
  beam(m,"loomEndGrain",[-1.025,1.55,.010],[1.025,1.565,.010],.022);
  for(const x of [-.68,.68]){
    strut(m,"loomCord",[x,1.56,.005],[x,1.834,.075],.012);
  }
}

function shuttle(m) {
  // A boat shuttle rests on a small shelf in front of the lower roller.
  box(m,"loomCedar",-.09,.365,-.342,1.66,.070,.232);
  for(const x of [-.72,.53])strut(m,"loomWalnut",[x,.19,-.13],[x,.33,-.40],.040);
  const at=(x,y,z)=>[-.29+x*.98-z*.17,y+.55*z,-.338+x*.17+z*.98];
  function cheek(side){
    const outside=[[-.394,.006],[-.26,.091],[.21,.089],[.395,.007]];
    const inside=[[-.394,.002],[-.26,.052],[.21,.052],[.395,.002]];
    for(let i=0;i<3;i++){
      const points=[outside[i],outside[i+1],inside[i+1],inside[i]];
      const high=points.map(([x,z])=>at(x,.477,side*z));
      const low=points.map(([x,z])=>at(x,.438,side*z));
      face(m,"loomEndGrain",high);
      face(m,"loomCedar",[low[0],low[1],high[1],high[0]]);
      face(m,"loomWalnut",[low[2],low[3],high[3],high[2]]);
    }
  }
  cheek(-1);cheek(1);
  beam(m,"loomPin",at(-.30,.468,0),at(.255,.468,0),.016);
  beam(m,"loomInk",at(-.166,.470,0),at(.146,.470,0),.041);
  for(let i=0;i<7;i++)beam(m,"loomOchre",at(-.146+i*.044,.470,0),at(-.135+i*.044,.470,0),.042);
}

function hangingHanks(m) {
  // Twisted hanks hang from the front uprights, on either side of the weaving.
  for(const [x,top,mat,lit] of [[-1.035,1.43,"loomMadder","loomPlum"],[-1.258,1.40,"loomOchre","loomLinen"],
    [1.087,1.44,"loomGreen","loomIndigo"]]){
    beam(m,"loomEndGrain",[x,top-.015,-.01],[x,top+.013,-.243],.034,10);
    for(let strand=0;strand<4;strand++){
      const at=t=>{
        const a=t*tau, twist=3*a+strand*1.37;
        return [x+.099*Math.sin(2*a)+.016*Math.sin(twist),top-.285+.285*Math.cos(a),
          -.217+.022*Math.cos(a)+.018*Math.cos(twist)];
      };
      for(let j=0;j<20;j++)strut(m,strand===3?lit:mat,at(j/20),at((j+1)/20),.021);
    }
    box(m,"loomCord",x,top-.285,-.217,.065,.034,.086);
  }
  for(const x of [-1.16,1.15])box(m,"loomCedar",x,1.42,-.013,.36,.096,.109);
}

export function buildLoomFittings(){
  const m=mesh("marrakesh-souk-carpet-loom");
  stand(m);carpet(m);shuttle(m);hangingHanks(m);
  m.vertices=m.vertices.map(([x,y,z])=>[x-13.60,y,z+1.68]);
  return m;
}
