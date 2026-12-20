import {box,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};

// Two binders' dies survive on the case ends. Only the round one is
// repeated in the reading hall fresco, out of the indexer's sight.
const pigments={
  veInk:"#0f1c36",veNight:"#173252",veReef:"#146063",veJade:"#239886",
  veVerdigris:"#70d9bb",veGold:"#ffc149",veCream:"#fff2bd",veOx:"#762940",
  veRed:"#ed5139",veLens:"#56ecff",veIce:"#d9fdff",veSlate:"#46617a"
};
const finishes=Object.fromEntries(Object.entries(pigments).map(([id,color])=>[id,{color}]));

function surface(m,b,axis,sign,center,layer=.00061){
  return panel(m,([u,y,t])=>axis==="x"
    ? [b.x+sign*(b.w/2+t*layer),y,center+sign*u]
    : [center-sign*u,y,b.z+sign*(b.d/2+t*layer)],-1);
}

function star(p,x,y,r,t){
  for(const s of [-1,1]){
    p.patch("veCream",[[x,y+r*s,t],[x-r*.22,y,t],[x+r*.22,y,t]]);
    p.patch("veCream",[[x+r*s*.71,y,t],[x,y+r*.21,t],[x,y-r*.21,t]]);
  }
}

function die(p,x,y,r,t,round){
  const n=round?20:4;
  p.rect("veGold",x,y-1.82*r,t,.365*r,r*2.67);
  for(const j of [1.16,1.48,2.42,2.98]){
    const width=j<2?.74:1.01;
    p.rect("veGold",x+(j<2?0:.35)*r,y-j*r,t+.5,width*r,.26*r);
  }
  p.rect("veCream",x-.083*r,y-2.12*r,t+1,.063*r,r*1.95);
  p.disk("veGold",x,y,t+1,r,n);
  p.disk("veCream",x,y,t+2,r*.8,n);
  p.disk("veInk",x,y,t+3,r*.64,n);
}

function spine(p,round){
  p.rect("veInk",0,.973,1,.62,1.39);
  p.rect("veGold",0,.973,2,.566,1.329);
  p.rect(round?"veReef":"veOx",0,.973,3,.533,1.29);
  for(const sign of [-1,1]){
    const y=.97+sign*.525;
    p.rect("veGold",0,y,4,.54,.026);
    for(const k of [-1,1]){
      const x=k*.245;
      p.patch("veGold",[[x,y,4],[k*.122,y,4],[x,y-sign*.132,4]]);
      p.disk("veInk",k*.171,y+sign*.06,4,.03,8);
    }
    star(p,0,y+sign*.064,.047,5);
  }
  p.rect("veInk",0,.97,4,.425,.876);
  die(p,0,1.177,.19,5,round);
}

function rail(p,y,w,h){
  p.rect("veInk",0,y,1,w,h);
  for(const s of [-1,1]){
    p.rect("veGold",s*w*.248,y,2,w*.442,.018);
    for(let i=0;i<5;i++){
      const x=s*(.082+i*.089)*w;
      p.disk("veInk",x,y,3,h*.45,8);
      p.disk(i%2?"veGold":"veVerdigris",x,y,4,h*.31,4);
    }
  }
  star(p,0,y,h*.488,5);
}

// A gilded starling lifts the key from an open book. Opposite it the
// optical reader scans only the four volumes still in the catalogue.
function fresco(p){
  const shape=(mat,t,...pts)=>p.patch(mat,pts.map(([x,y])=>[x,y,t]));
  p.rect("veInk",0,2.5,1,6.38,2.99);
  p.rect("veGold",0,2.5,2,6.27,2.87);
  p.rect("veNight",0,2.5,3,6.21,2.806);
  p.disk("veReef",-1.31,2.5,4,1.32,40);
  p.disk("veJade",-1.31,2.5,5,1.18,36);
  for(let i=0;i<19;i++){
    const x=-2.947+i*.326,h=.19+((i*5)%7)*.085;
    p.rect("veInk",x,1.1+h/2,6,.309,h);
    for(let j=0;j<2+(i%3);j++)p.rect("veReef",x-.051,1.176+.087*j,7,.079,.039);
  }
  for(const s of [-1,1]){
    const x=s*2.994;
    for(let j=0;j<6;j++)p.disk("veGold",x,1.34+j*.465,7,.064,4);
    p.brace("veGold",x,3.19,x-s*.51,3.785,.026,6);
    p.rect("veGold",s*2.573,3.785,6,.865,.021);
    p.rect("veGold",s*2.537,1.228,8,.933,.025);
    for(let i=0;i<3;i++){
      const u=-1.399,y=1.344+i*.066;
      shape(i===0?"veGold":i===1?"veOx":"veCream",9+i,
        [u,y],[u+s*.979,y+.267],[u+s*.961,y+.371],[u,y+.143]);
    }
  }
  for(const [x,y,r] of [[-2.75,2.37,.142],[-2.51,3.44,.071],[-.571,3.601,.103],
    [.365,3.565,.15],[.17,2.92,.084],[1.23,3.669,.071],[2.61,2.06,.11]])star(p,x,y,r,9);

  // Fanned primaries, tail, breast and cap. Keep the wing tips sharp.
  shape("veOx",8,[-1.55,2.373],[-2.72,1.82],[-1.87,1.962]);
  shape("veGold",9,[-1.26,2.59],[-2.68,2.072],[-2.01,1.999]);
  for(let i=0;i<5;i++){
    const a=i*.21,tip=-1.19-1.295*Math.sin(a+.08);
    shape(i%2?"veCream":"veGold",9+i,[-1.174,2.42],[tip,3.822-a*.61],[tip-.177,3.328-a*.613],[-1.784,2.486]);
  }
  shape("veRed",14,[-1.262,2.433],[-2.59,2.973],[-2.132,2.465],[-1.794,2.251]);
  shape("veGold",15,[-.504,2.662],[-.916,2.747],[-2.164,2.245],[-1.185,2.073],[-.783,2.206]);
  shape("veCream",16,[-.691,2.564],[-1.143,2.19],[-1.76,2.169],[-1.185,2.073],[-.783,2.206]);
  p.disk("veGold",-.713,2.705,16,.262,16);
  shape("veCream",17,[-.624,2.768],[-.241,2.634],[-.586,2.586]);
  p.disk("veInk",-.681,2.769,18,.071,12);
  p.disk("veCream",-.663,2.795,19,.02,8);
  die(p,-.205,2.399,.246,14,true);

  // Scanning fan, lens and four bars.
  shape("veOx",8,[1.625,2.908],[.693,1.336],[2.557,1.336]);
  for(const s of [-1,1]){
    const x=1.625+s*.964;
    p.brace("veRed",1.625,2.916,x,1.336,.052,9);
    for(const dy of [-1,1])p.brace("veLens",x,2.921,1.625,2.921+dy*.474,.058,10);
  }
  for(const [i,r] of [.42,.362,.241,.124].entries()){
    p.disk(["veInk","veLens","veInk","veRed"][i],1.625,2.921,11+i,r,24);
  }
  p.disk("veIce",1.735,3.042,15,.055,10);
  for(let i=0;i<4;i++){
    const x=1.212+i*.276;
    p.rect("veLens",x,1.66,11,.235,.63);
    for(const y of [1.437,1.854])p.rect("veNight",x,y,12,.226,.052);
  }
  p.rect("veRed",1.625,1.67,13,1.695,.04);
}

function mosaic(m){
  // End the runner before the two lanes along the index. At grazing
  // angles even a millimetre of inlay can cover the edge of a boot.
  const p=panel(m,([x,v,t])=>[x,-.075+t*.00079,-v],1);
  const tiles=["clStone","clPlaster","clSage","clStone","clStone"];
  for(let j=0;j<6;j++)for(let i=0;i<4;i++)
    p.rect(tiles[(i*2+j*j+3)%5],13.404+i*1.42,10.2-1.45*j,1,1.39,1.42);
  p.rect("veReef",15.534,5.86,2,5.65,1.524);
  for(const s of [-1,1]){
    p.rect("veGold",15.534,5.86+s*.652,3,5.65,.052);
    p.rect("veOx",15.534,5.86+s*.872,2,5.65,.108);
  }
  for(let i=0;i<5;i++){
    const x=13.31+i*1.112;
    p.disk("veNight",x,5.86,3,.554,4);
    for(const s of [-1,1])p.brace(i%2?"veGold":"veCream",x-.251,5.86,x+.168,5.86+s*.321,.104,4);
    p.disk("veJade",x+.153,5.86,5,.102,4);
  }
}

// A stamped clasp on the steel corner. Its two pairs of gilt stitches
// fold around the 20.625 mm return between the post and the shelf edge.
function clasp(m,b){
  const x=b.x-b.w/2,z=b.z+b.d/2;
  const p=panel(m,([u,y,d])=>[x+.032+u,y,z-.020625+d],1);
  p.rect("veGold",0,1.06,.00047,.041,.56);
  p.rect("veReef",0,1.06,.00079,.032,.537);
  for(const s of [-1,1]){
    const h=1.06+s*.1725;
    for(const v of [-1,1]){
      const y=h+v*.0175;
      box(m,"veGold",x+.008,y,z-.0105,.01,.003,.021);
      p.rect("veGold",0,y,.00114,.04,.003);
    }
    p.disk("veCream",0,h,.00125,.01,6);
    p.disk("veInk",0,h,.00163,.005,6);
    p.disk("veGold",0,1.06+s*.237,.00115,.012,4);
  }
  p.rect("veGold",0,1.045,.00115,.007,.09);
  p.disk("veGold",0,1.09,.00125,.016,14);
  p.disk("veInk",0,1.09,.00166,.009,12);
  for(const y of [1.003,1.021])p.rect("veGold",.006,y,.00151,.015,.007);
}

export function withVellum(scene,plan){
  const cues=mesh("vellum-cues"),path=mesh("vellum-path");
  cues.decoration=path.decoration=true;
  const [,,reader,shelf,fifth]=lines["cinder-library"].cover;
  for(const [b,depth] of [[shelf,.75],[fifth,.72]]){
    const center=b.z+(b.d-depth)/2;
    for(const s of [-1,1])spine(surface(cues,b,"x",s,center),s<0);
  }
  rail(surface(cues,shelf,"z",-1,shelf.x),1.766,3.714,.135);
  rail(surface(cues,reader,"x",1,reader.z),1.801,3.719,.088);
  spine(surface(cues,reader,"z",1,reader.x),false);
  fresco(surface(cues,plan.blocks.find(b=>b.id==="east-south"),"x",1,-5.86,.0011));
  mosaic(path);
  clasp(cues,shelf);
  return {...scene,materials:{...scene.materials,...finishes},
    meshes:[...scene.meshes,cues,path],
    instances:[...scene.instances,instance(cues.id,0,0,0),instance(path.id,0,0,0)]};
}
