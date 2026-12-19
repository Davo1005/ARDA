import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};

const [cart,lock]=lines.stockholm.cover;
const paint={
  swClay:{color:"#a65537"},
  swPitch:{color:"#131d23"}, swEdge:{color:"#edbc71"}, swEnamel:{color:"#142e3e"},
  swSun:{color:"#ffcb24"}, swRay:{color:"#fff592"}, swSeed:{color:"#6e361c"},
  swPine:{color:"#2ccc8c"}, swTip:{color:"#a7ffb4"}, swStem:{color:"#80c54d"}
};

// Porters clipped the same enamel samples to the finger pulls, the lever
// ticket and the sling pulleys. The outlines work even in the cold shade.
function plant(p,pine){
  if(pine){
    p.rect("swEdge",0,-.23,.013,.09,.23);
    for(const [i,w] of [.327,.252,.168].entries()){
      const y=-.23+i*.181,h=.285;
      p.patch("swPine",[[-w,y,.016+i*.006],[w,y,.016+i*.006],[0,y+h,.016+i*.006]]);
      p.patch("swTip",[[-w,y,.019+i*.006],[-.09,y+.013,.019+i*.006],[0,y+h,.019+i*.006]]);
    }
  }else{
    p.brace("swStem",0,-.36,-.024,.055,.053,.012);
    for(const s of [-1,1]){
      p.patch("swStem",[[0,-.305,.014],[s*.15,-.292,.014],[s*.249,-.158,.033]]);
      p.patch("swTip",[[0,-.305,.014],[s*.093,-.18,.017],[s*.249,-.158,.033]]);
    }
    p.disk("swSun",0,.106,.017,.234,12);
    for(let i=0;i<8;i++){
      const a=i*Math.PI/4,c=Math.cos(a),s=Math.sin(a);
      p.brace(i%2?"swSun":"swRay",.123*c,.106+.123*s,.279*c,.106+.279*s,.112,.02);
    }
    p.disk("swSeed",0,.106,.027,.136,10);
    p.disk("swRay",-.045,.154,.031,.039,6);
  }
}

function pin(p,pine){
  p.disk("swPitch",0,0,0,.512,10);
  p.band("swEdge",0,0,.48,.424,.002,.01,10);
  p.disk("swEnamel",0,0,.01,.424,10);
  plant(p,pine);
}

export function withSeedwake(scene){
  const ferry=scene.meshes.find(m=>m.id==="rime-ferry");
  for(const s of [1,-1]){
    const x=-.35+s*1.19;
    pin(panel(ferry,([u,v,d])=>[x-u*.56,2.694+v*.56,-41.8+d],1),s<0);
  }
  return {...scene,materials:{...scene.materials,...paint},
    fitNursery(m){
      scene.fitNursery(m);
      for(const s of [1,-1]){
        for(const i of [0,1]){
          pin(panel(m,([x,y,d])=>[.21-s*x*.176/cart.d,.63+i*.121+y*.176/cart.h,s*(.423+d)],s),!!i);
        }
        // The porters coax a cutting of each species from a pair of waxed
        // pockets below the buckle, keeping the gaps between the tall leaves.
        const pocket=panel(m,([u,v,d])=>[-.124-s*u/cart.d,.659+v/cart.h,s*d],s);
        pocket.rect("swPitch",0,-.044,.448,.338,.133);
        for(const [u,pine] of [[-.08,false],[.08,true]]){
          pocket.patch("swClay",[[u-.069,.005,.453],[u+.069,.005,.453],[u+.05,-.102,.453],[u-.05,-.102,.453]]);
          pocket.rect("swEdge",u,.002,.46,.15,.026);
          pocket.rect("swEnamel",u,-.035,.461,.117,.023);
          plant(panel(m,([x,y,d])=>[-.124-s*(u+.244*x)/cart.d,.659+(y+.34)*.244/cart.h,
            s*(.44+d)],s),pine);
        }
      }
    },
    fitReceiver(m){
      scene.fitReceiver(m);
      for(const s of [1,-1]){
        for(const i of [0,1]){
          pin(panel(m,([x,y,d])=>[-s*(.645+i*.17+x*.15)/lock.d,(.688+y*.15)/lock.h,
            s*(.431+d)],s),!!i);
        }
      }
    }
  };
}
