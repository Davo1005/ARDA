import {addScenicDetail} from "../scenic-detail-geometry.js";

const finishes={"case":"#616d70","lining":"#46535b","pink":"#c59a88","salt":"#e8d9c1","clear":"#c3c7bc","rim":"#b5a490"};

export function withLandmark(scene) {
  return addScenicDetail(scene,"salt-archive",[12.34,-8.4,-1.5707963267948966],finishes,({panel,block,bar})=>{
    block("case",0,1.49,-.018,1.82,1.32,.135);
    block("lining",0,1.49,-.093,1.68,1.18,.021);
    for(const [x,y,k,t,col] of [[-.40,1.29,.42,.16,"pink"],[-.28,1.59,.36,-.19,"clear"],[-.49,1.72,.27,.13,"salt"],[.18,1.30,.34,-.24,"clear"],[.38,1.50,.42,.22,"salt"],[.32,1.78,.23,-.12,"pink"]]){
     const point=(u,v,z)=>[x+u*Math.cos(t)-v*Math.sin(t),y+u*Math.sin(t)+v*Math.cos(t),z];
     const s=k/2, corners=[[-s,-s],[-s,s],[s,s],[s,-s]];
     const back=corners.map(([u,v])=>point(u+.04,v+.055,-.113));
     const front=corners.map(([u,v])=>point(u,v,-.221));
     panel(col,front);
     for(let i=0;i<4;i++){const j=(i+1)%4;panel(i%2?"clear":"pink",[front[i],back[i],back[j],front[j]]);}
     bar("salt",point(-s,-s,-.227),point(-s,s,-.227),.012);
     bar("salt",point(-s,s,-.227),point(s,s,-.227),.012);
    }
    block("rim",0,.92,-.14,1.70,.054,.18);
  });
}
