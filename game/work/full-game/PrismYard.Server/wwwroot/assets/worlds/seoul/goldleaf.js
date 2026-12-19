import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

export const goldleafPaint={
  glLeaf:{color:"#55c6a1"},glVein:{color:"#ffd064"},glSocket:{color:"#492f32"},
  glClamp:{color:"#c2dee2"},glVent:{color:"#82d0a6"},glEdge:{color:"#204c59"}
};

// Sections across a hand-cut leaf. Each joins the neighbouring section so
// the glaze and its gilded centre line can follow the vessel's curved skin.
const sections=[
  [.025,.068,.006],[.061,.082,.02],[.094,.092,.026],
  [.133,.101,.028],[.165,.111,.021],[.19,.127,.010],[.209,.142,0]
];

function shard(p,side,colour,empty=false){
  for(let i=1;i<sections.length;i++){
    const [a,b,h]=sections[i-1],[x,y,k]=sections[i];
    const strip=(mat,v,w,t,u,z)=>p.patch(mat,[[side*a,b+v,z],[side*x,y+w,z],
      [side*x,y+t,z],[side*a,b+u,z]]);
    strip(empty?"seedLacquer":"glEdge",-h,-k,k,h,.0008);
    strip(colour,-h*.76,-k*.76,k*.76,h*.76,.0025);
    if(empty)continue;
    strip("glVein",-h*.14,-k*.14,k*.14,h*.14,.0043);
    if(i===2||i===4)p.patch("glVein",[[side*a,b,.0044],[side*(a+.009),b,.0044],
      [side*(x-.008),y+k*.67,.0044]]);
  }
}

// A repaired firing mark has a tiny forked stem between its two glass shards.
function joinedStem(p){
  const z=.0046;
  for(const s of [-1,1])p.patch("glVein",[[s*.032,.073,z],[s*.025,.074,z],[0,.061,z],[0,.051,z]]);
  p.patch("glVein",[[-.005,.053,z],[.005,.053,z],[.004,.043,z],[-.005,.043,z]]);
}

export function fitBowlGold(m,cast,rim,growing){
  // Project onto the actual triangulated glaze rather than a plane through
  // the bowl. Limit the search to its front three bands, before adding relief.
  const skin=[];
  for(let j=1;j<=3;j++)for(let i=0;i<8;i++){
    const a=rim[j],b=rim[j+1],k=i+1;
    for(const tri of [[a[i],b[i],b[k]],[a[i],b[k],a[k]]])
      skin.push(tri.map(index=>m.vertices[index]));
  }
  function surface(x,y){
    for(const [a,b,c] of skin){
      const bx=b[0]-a[0],by=b[1]-a[1],cx=c[0]-a[0],cy=c[1]-a[1],det=bx*cy-by*cx;
      if(Math.abs(det)<1e-12)continue;
      const u=((x-a[0])*cy-(y-a[1])*cx)/det,v=(bx*(y-a[1])-by*(x-a[0]))/det;
      if(u>=-.000001&&v>=-.000001&&u+v<=1.000001)return a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
    }
    throw Error("Goldleaf inlay outside the bowl");
  }
  for(const s of [-1,1]){
    const p=panel(m,([x,y,z])=>{
      const [u,v]=cast([x,y,0]);return [u,v,s*(surface(u,v)+.0024+z/1.2)];
    },s);
    shard(p,-1,"glLeaf");shard(p,1,growing?"glLeaf":"glSocket",!growing);
    if(growing)joinedStem(p);
  }
}

export function seizedShard(p){
  // The old red verdict stays in the middle; a pair of steel fingers holds
  // the missing tessera on the black bezel just inside its right-hand bolt.
  const transform=([x,y,d])=>[.674+x*.73,1.507+y*.99,.372+d*.45];
  const local={patch:(mat,points)=>p.patch(mat,points.map(transform))};
  shard(local,1,"glLeaf");
  for(const [x,y,sign] of [[.712,1.566,1],[.812,1.664,-1]]){
    p.rect("glEdge",x,y,.375,.039,.043);
    p.rect("glClamp",x,y+sign*.009,.38,.031,.026);
    p.rect("glClamp",x-sign*.011,y+sign*.022,.381,.010,.028);
  }
}

export function firingStamp(){
  const m=mesh("goldleaf-firing-stamp");
  for(const s of [-1,1]){
    const p=panel(m,([x,y,d])=>[x,y,s*d],s);
    p.patch("seedCobalt",[[-.309,1.425,.323],[.285,1.425,.323],[.309,1.449,.323],
      [.309,1.565,.323],[-.27,1.565,.323],[-.309,1.529,.323]]);
    const stamp={patch:(mat,points)=>p.patch(mat,points.map(([x,y,z])=>[x*1.29,1.37+y*1.24,.324+z*.55]))};
    shard(stamp,-1,"glVent");shard(stamp,1,"glVent");joinedStem(stamp);
    for(const x of [-.275,.275])p.disk("bronze",x,1.481,.325,.011,6);
  }
  return m;
}
