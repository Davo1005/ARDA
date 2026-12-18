import {face} from "./depot/geometry.js";

// Service diagrams sit on the two long faces of a machine. A dim line is
// the installed circuit, a bright one is live, and an amber one is isolated.
// Use the existing district light colour. No extra light sources or animation.
const live="flGlow", muted="flSteel", trip="flLamp", label="flPlaster",
  glass="flGlass", bezel="flIron", well="flRubber", edge="flAluminium";

// Each display has a 100 × 20 drawing area with Y increasing upwards.
// Paths may turn corners. Filled patches are convex and face the reader.
const diagrams={
  depot({line,rect}){
    line(live,5,5,94,5);
    line(live,24,5,43,15,62,15);
    line(muted,72,15,94,15);
    for(const x of [12,52,86])rect(label,x,3,2,4);
    rect(trip,65,10,4,9);
  },
  observatory({line,rect,spot}){
    for(const y of [4,10,16])line(live,6,y,30,y,58,10);
    rect(label,29,2,3,16);
    spot(trip,58,10,4);
    line(muted,61,10,80,16);
    line(muted,61,10,80,4);
    rect(label,85,4,6,12);
  },
  harbor({line,rect}){
    for(const x of [7,23,39])rect(muted,x,3,11,14);
    for(const [x,h] of [[8,11],[24,7],[40,3]])rect(live,x,4,9,h);
    line(live,50,11,60,11,65,6,82,6,87,11,95,11);
    rect(trip,70,9,5,8);
  },
  "kiln-arcade"({line,rect,spot}){
    for(const x of [9,23,37])rect(live,x,4,9,6);
    line(label,4,2,50,2);
    line(live,92,4,80,15,58,10);
    spot(label,80,15,3);
    line(trip,53,4,58,10,63,4);
  },
  "rain-gardens"({line,rect}){
    for(const x of [8,20,32,44]){
      rect(live,x,3,8,5);
      rect(x===20?trip:muted,x,11,8,5);
    }
    line(live,62,4,67,10,77,16,93,10,85,4,62,4);
    rect(label,76,6,4,7);
  },
  "salt-archive"({line,rect}){
    for(const x of [7,15,23,38,46])rect(live,x,3,5,14);
    rect(trip,30,6,5,8);
    line(muted,58,16,68,16,74,5,93,5);
    rect(label,82,9,11,3);
    rect(label,82,14,11,3);
  },
  "tideglass-works"({line,rect}){
    for(const x of [7,38,69]){
      line(muted,x,3,x,17,x+23,17,x+23,3);
      rect(x===38?trip:live,x+3,x===38?8:13,17,x===38?7:2);
    }
    line(live,3,5,27,5,36,3,62,3,72,5,96,5);
  },
  "reedline-conservatory"({line,rect}){
    line(live,6,4,28,4,38,14,53,14);
    line(muted,53,14,65,3,94,3);
    for(const x of [14,24,74,84])rect(x===74?trip:label,x,7,3,8);
    rect(trip,44,3,5,8);
  },
  "opal-viaduct"({line,rect}){
    line(live,4,12,38,12,46,6);
    line(trip,54,7,62,12);
    line(live,62,12,96,12);
    for(const x of [9,30,67,88])rect(muted,x,2,4,9);
    rect(label,24,14,12,4);
  },
  "cinder-library"({line,rect}){
    for(const x of [6,16,26,36])rect(live,x,3,6,14);
    line(trip,47,4,54,16);
    line(label,63,5,78,2,93,5);
    line(live,63,15,78,12,93,15);
    rect(live,77,4,2,8);
  },
  "saffron-tideworks"({line,rect,spot}){
    line(live,5,4,10,16,58,16);
    rect(muted,16,4,4,10);
    line(trip,49,15,49,9,54,6);
    rect(label,44,2,15,4);
    spot(live,79,10,8);
    rect(well,74,9,10,2);
    rect(well,78,5,2,10);
  },
  "cloudbell-conservatory"({line,rect}){
    line(live,4,3,13,14,29,17,45,14,54,3);
    rect(muted,27,3,3,12);
    line(trip,61,7,70,7,74,16,81,3,85,9,95,9);
  },
  "kestrel-cableway"({line,rect}){
    line(live,4,6,93,17);
    for(const x of [10,84])rect(label,x,2,3,x===10?5:13);
    rect(trip,52,8,3,6);
    rect(trip,45,2,16,7);
    rect(well,48,5,10,2);
  },
  "cape-town"({line,rect,spot}){
    line(live,7,5,7,15,34,15,34,10);
    rect(label,16,4,3,10);
    rect(trip,29,4,10,5);
    for(const i of [0,1,2])line(i===2?trip:live,59+10*i,3,68+10*i,10,59+10*i,17);
    spot(label,54,10,3);
  },
  gyumri({line,rect}){
    // Shuttered fireboxes, cut feed and the five cells above this display.
    for(const x of [4,18,32]){
      line(muted,x,3,x,13,x+5,17,x+10,13,x+10,3);
      rect(muted,x+2,7,6,2);
    }
    line(trip,48,4,53,16);
    line(live,57,10,66,10,62,14);
    line(live,62,6,66,10);
    for(let i=0;i<5;i++)rect(live,71+i*5,4,3,12);
  },
  lisbon({line,rect}){
    line(live,5,3,34,3,67,16,94,16);
    line(muted,35,3,67,3,67,15);
    rect(trip,43,7,12,8);
    rect(label,12,8,12,3);
    rect(label,16,4,4,12);
    rect(live,82,4,9,9);
  },
  marrakesh({line,rect,spot}){
    for(const x of [7,28]){
      rect(muted,x,2,15,15);
      rect(live,x+2,4,11,x===7?10:5);
    }
    line(trip,46,10,58,10);
    spot(label,73,10,7);
    spot(well,73,10,4);
    line(live,79,10,94,10);
  },
  melbourne({line,rect}){
    for(const x of [7,16,25])rect(label,x,4,6,12);
    rect(well,9,11,20,2);
    line(trip,36,3,44,17);
    line(live,51,10,61,10,65,16,71,4,77,16,83,4,87,10,95,10);
  },
  montreal({line,rect,spot}){
    spot(live,20,10,8);
    spot(well,20,10,4);
    line(live,28,10,47,10,52,16,73,16);
    rect(label,57,11,11,5);
    rect(trip,54,7,17,4);
    for(const x of [47,60,73,86])rect(muted,x,2,9,3);
  },
  "rio-de-janeiro"({line,rect}){
    line(live,4,10,9,10,14,16,19,3,24,11,30,5,37,14,42,10);
    for(const x of [52,62,72,82])rect(trip,x,5,5,10);
    rect(label,91,2,3,16);
  },
  seoul({line,rect}){
    line(live,6,16,34,16,26,5,14,5,6,16);
    rect(label,15,2,10,2);
    for(const x of [53,68,83]){
      rect(muted,x,3,11,14);
      rect(x===68?trip:live,x+2,6,7,7);
    }
  },
  stockholm({line,rect}){
    // The service strip follows the same bank order as the receiver above.
    for(const x of [6,16])rect(trip,x,2,6,16);
    rect(label,4,8,20,3);
    line(muted,28,10,35,10);
    for(const [x,h] of [[37,6],[44,11],[51,16]])rect(live,x,10-h/2,4,h);
    line(muted,57,10,64,10);
    line(label,67,8,73,4,88,4,95,8);
    rect(label,71,10,20,3);
    for(const x of [74,84])rect(live,x,13,4,4);
  },
  tokyo({line,rect}){
    for(const x of [6,34,62]){
      const tone=x===34?trip:live;
      rect(tone,x,3,22,14);
      line(well,x+1,16,x+11,8,x+21,16);
    }
    rect(label,89,2,3,16);
  },
  yerevan({line,rect,spot}){
    spot(live,16,10,8);
    spot(well,16,10,6);
    line(label,16,14,16,10,20,8);
    line(trip,29,10,43,10,47,4,55,16,64,4,70,10,76,10);
    for(const x of [81,87,93])rect(live,x,3,3,14);
  }
};

// Both screens and the stamped end labels remain inside the unit volume.
// Shallow paint and vents need only their exposed faces.
export function instrumentFaces(model,world){
  for(const side of [-1,1]){
    let layer=0;
    const patch=(material,depth,points)=>{
      const vertices=points.map(([x,y])=>[-side*(x-50)*.0055,.153+y*.0095,side*depth]);
      const [[a,b],[c,d],[e,f]]=vertices;
      if(((c-a)*(f-b)-(d-b)*(e-a))*side<0)vertices.reverse();
      face(model,material,vertices);
    };
    const pane=(mat,z,x,y,w,h)=>patch(mat,z,[[x,y],[x+w,y],[x+w,y+h],[x,y+h]]);
    // Recessed lit glass with a lipped sill and two side catches.
    pane(bezel,.454,-5,-2,110,24);
    pane(edge,.456,-4,21,108,1);
    pane(glass,.458,-2,-1,104,22);
    pane(well,.460,0,0,100,20);
    for(const x of [-4,102]){
      pane(edge,.462,x,4,2,12);
      pane(trip,.464,x,4,2,3);
    }
    const depth=()=>.464+.0016*layer++;
    function line(mat,...coords){
      const z=depth();
      for(let i=0;i+3<coords.length;i+=2){
        const [x,y,u,v]=coords.slice(i,i+4);
        const len=Math.hypot(u-x,v-y),dx=(u-x)/len,dy=(v-y)/len;
        const a=x-.4*dx,b=y-.4*dy,c=u+.4*dx,d=v+.4*dy;
        patch(mat,z,[[a-dy,b+dx],[c-dy,d+dx],[c+dy,d-dx],[a+dy,b-dx]]);
      }
    }
    function spot(mat,x,y,r){
      patch(mat,depth(),Array.from({length:10},(_,i)=>{
        const a=i*Math.PI/5;
        return [x+r*Math.cos(a),y+r*Math.sin(a)];
      }));
    }
    diagrams[world]({line,spot,rect:(mat,x,y,w,h)=>pane(mat,depth(),x,y,w,h)});
    for(let i=0;i<7;i++){
      const z=(i-3)*.083;
      const points=[[.2015,z-.013],[.3245,z-.013],[.3245,z+.013],[.2015,z+.013]];
      if(side<0)points.reverse();
      face(model,i===3?live:muted,points.map(([y,t])=>[side*.493,y,t]));
    }
  }
}
