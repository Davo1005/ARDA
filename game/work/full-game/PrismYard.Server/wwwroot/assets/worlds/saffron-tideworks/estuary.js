// Original shallow tide beds and distant sluice silhouettes, UX/UI 02.
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";

function sandbank(model, x, z, radiusX, radiusZ, crest, seed) {
  const rings = [[],[],[]];
  for (let i=0; i<24; i++) {
    const angle = i*Math.PI/12;
    const drift = 1+.12*Math.sin(3*angle+seed)+.08*Math.cos(5*angle-seed);
    for (const [level,size,height] of [[0,1,-.1],[1,.86,crest*.42],[2,.58,crest]]) {
      rings[level].push([x+radiusX*size*drift*Math.cos(angle),
        height+(level?.42*Math.sin(2*angle+seed):0), z+radiusZ*size*drift*Math.sin(angle)]);
    }
  }
  for (let i=0; i<24; i++) {
    const j=(i+1)%24;
    for(let band=0;band<2;band++) face(model,band?"reedBank":"silt",
      [rings[band][i],rings[band+1][i],rings[band+1][j],rings[band][j]]);
    face(model,"grass",[[x,crest+.45,z],rings[2][j],rings[2][i]]);
  }
}

export function estuary(halfSize) {
  const beds=mesh("saffron-salt-beds");
  const levees=mesh("saffron-horizon");
  const sluice=mesh("saffron-sluice-bent");
  // Thin films on the in-bounds drying pans are level with the walking apron.
  for(let n=0;n<8;n++) {
    const x=-halfSize+2+n*3.12;
    const z0=-38+(n%3)*3, z1=32+(n%4)*2;
    face(beds,n%3===0?"brineLight":"brine",[[x,-.04,z0],[x-.5,-.04,z1],
      [x+2.15,-.04,z1+1.2],[x+2.75,-.04,z0+1.1]]);
    for(let i=0;i<8;i++) {
      const z=z0+4+i*6.9, offset=.22*(i%3);
      face(beds,"wash",[[x+.15+offset,-.028,z],[x+.45+offset,-.028,z+.12],
        [x+1.96,-.028,z+.38],[x+1.72,-.028,z+.21]]);
    }
  }
  const extent=halfSize+90;
  face(levees,"brine", [[-extent,-.45,-extent],[-extent,-.45,extent],
    [extent,-.45,extent],[extent,-.45,-extent]]);
  sandbank(levees,-68,12,15,50,3.6,.3);
  sandbank(levees,16,70,47,14,4.1,2.9);
  sandbank(levees,58,-41,10,32,3.2,.96);
  sandbank(levees,-15,-78,54,12,3.7,4.1);
  // Raised watergate spans sit beyond the playable ground and mark the west tidal margin.
  for(const x of [-3.6,3.6]) {
    box(sluice,"silt",x,1.7,0,.78,3.85,1.2);
    box(sluice,"bottle",x,4.1,0,.33,1.4,.36);
  }
  box(sluice,"charcoal",0,4.65,0,8.15,.32,.54);
  for(let x=-2.8;x<=2.8;x+=1.4) box(sluice,"nickel",x,2.5,0,.12,3.9,.18);
  strut(sluice,"ochre",[-3.60,3.32,.26],[-1.90,4.54,.26],.17);
  strut(sluice,"ochre",[3.60,3.32,.26],[1.90,4.54,.26],.17);
  const placed=[instance(beds.id,0,0,0),instance(levees.id,0,0,0)];
  for(let i=-3;i<=3;i++) placed.push(instance(sluice.id,-halfSize-4.6,0,i*8.1,Math.PI/2));
  return {meshes:[beds,levees,sluice],instances:placed};
}
