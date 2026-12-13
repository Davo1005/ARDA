import { device, slab, strut } from "./forms.js";

const art=device("glide-ribbon",{skinPanel:"#efc856", fold:"#b7783e", piping:"#fff0b5", teal:"#387a77"});
const part=art.mesh;
strut(part,"teal",[-0.006,-0.068,0],[0.006,0.12,0.042],0.062,0.045);
// A split silk pennant doubles back over the wrist; its reverse is lacquer red.
const stations=[[-0.181,0.084,0.008],[-0.117,0.13,0.037],[-0.045,0.168,0.054],
  [0.052,0.184,0.06],[0.144,0.197,0.049],[0.235,0.24,0.033],[0.324,0.329,0.004]];
for(let i=1;i<stations.length;i++) {
  const [a,y,h]=stations[i-1], [b,v,k]=stations[i];
  slab(part,[[a,y-h],[b,v-k],[b,v+k],[a,y+h]],0.046,"skinPanel","fold");
  slab(part,[[a,y+h-0.006],[b,v+k-0.006],[b,v+k],[a,y+h]],0.049,"piping","piping");
}
slab(part,[[0.052,0.142],[0.143,0.169],[0.224,0.119],[0.154,0.108]],0.037,"teal","fold");
slab(part,[[0.154,0.108],[0.224,0.119],[0.29,0.15],[0.222,0.082]],0.035,"teal","fold");
export default art;
