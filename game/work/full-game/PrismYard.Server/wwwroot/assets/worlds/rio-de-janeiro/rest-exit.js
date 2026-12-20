import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const night="flRubber",sea="beatOcean",green="beatTeal",blue="wakeShade",chalk="beatIvory";
const gold="beatAmber",aqua="dbTooth",rust="tapeTrack",red="dbCrank",amber="beatBrass";

// The two stencils face in opposite directions across the street. The left
// arrow takes a player west to the boatyard, then east to the maker on return.
function stencil(m,x,z,face,width){
  function paint(scale){
    const p=panel(m,([u,y,d])=>[x-face*(u*scale-width/2)*.01,.79+y*.01,z+face*(.0005+d*.00016)],face);
    const shape=(c,d,...pts)=>p.patch(c,pts.map(([x,y])=>[x,y,d]));
    return {...p,shape};
  }
  const p=paint(1),{shape}=p;
  const edge=(c,d,inset)=>{
    const a=inset,b=width-a,h=166-a,r=13-a/2;
    shape(c,d,[a,a+r],[a+r,a],[b-r,a],[b,a+r],[b,h-r],[b-r,h],[a+r,h],[a,h-r]);
  };
  edge(night,0,0);
  edge(amber,1,2);
  edge(sea,2,4.5);
  for(const u of [18,width-18])for(const v of [18,148]){
    p.disk(green,u,v,3,6,8);
    p.disk(chalk,u,v,4,2.8,6);
  }
  quaver(width<200?paint(.74):p);
  return p;
}

function quaver({shape,disk,rect,brace}){
  // The note's stem interrupts the automatic pulse strip at the fifth beat.
  for(let i=0;i<4;i++){
    const x=44+14*i;
    rect(green,x,132,4,10,23);
    rect(aqua,x,138,5,10,10);
  }
  for(let i=0;i<2;i++)brace(red,93+i*6,116,99+i*6,135,3,6);
  for(const [i,color] of [rust,gold].entries()){
    const d=7+i*2,y=i*4;
    disk(color,98,62+y,d,19,16);
    disk(color,112,69+y,d,19,16);
    brace(color,98,62+y,112,69+y,38,d);
    rect(color,126,101+y,d+1,10,68);
    shape(color,d+1,[121,121+y],[121,144+y],[153,124+y],[158,102+y],[145,105+y]);
    shape(color,d+1,[145,105+y],[158,102+y],[154,91+y],[147,86+y]);
  }
  brace(chalk,114,76,100,69,5,11);
  for(const [i,color] of [amber,chalk].entries()){
    const d=12+i*2,x=14+i*12,w=32-i*13;
    shape(color,d,[x,65],[x+w,65+w],[x+w,65-w]);
    rect(color,64,65,d+1,60,24-i*13);
  }
  for(const [u,v,a,b] of [[88,42,77,34],[104,39,101,27],[122,44,129,33]]){
    brace(gold,u,v,a,b,3.5,12);
  }
}

function boat(p){
  const {shape,rect,disk,brace}=p;
  // The newly mended craft sails beneath the radio signals at dawn.
  disk(amber,247,103,3,46,26);
  disk(gold,247,103,4,41,26);
  for(let i=0;i<3;i++)rect(sea,247,85-i*7,5,85,2.5);
  for(const u of [192,276]){
    brace(chalk,u-12,134,u,128,2.5,6);
    brace(chalk,u,128,u+11,138,2.5,6);
  }
  for(let i=0;i<3;i++){
    const v=16+i*6;
    brace(i===1?green:aqua,165+23*i,v,283+i*13,v,2.5,6);
    brace(green,141+i*16,v,155+i*18,v,2.3,6);
  }
  rect(rust,229,97,7,4,94);
  shape(red,8,[229,149],[229,139],[208,145]);
  shape(blue,8,[226,136],[226,62],[171,62]);
  shape(chalk,9,[224,127],[224,66],[177,66]);
  shape(green,10,[206,103],[224,102],[224,92],[199,93]);
  shape(chalk,8,[233,127],[287,65],[233,65]);
  shape(red,9,[234,102],[255,102],[263,93],[234,93]);
  // A gold line and a row of portholes pick out the hull at eye level.
  shape(rust,10,[148,62],[299,58],[273,28],[185,28]);
  shape(red,11,[157,57],[293,54],[272,32],[186,32]);
  brace(chalk,160,56,290,54,5,12);
  for(let i=0;i<5;i++)disk(night,199+i*16,44,13,4.5,8);
  for(const [u,v] of [[187,19],[263,22],[280,27]])brace(aqua,u,v,u+17,v,3,14);
}

function maker({disk,rect,brace,shape}){
  // Two brass bouts and a tiny sound hole echo the real instrument cradles.
  for(const [i,c] of [rust,amber,chalk].entries()){
    const d=7+i;
    disk(c,144,38,d,24-i*3,16);
    disk(c,144,61,d,17-i*2,14);
    rect(c,144,49,d,31-i*3,14);
  }
  disk(night,144,55,10,8,12);
  rect(rust,144,34,11,20,5);
  rect(night,144,84,11,11,55);
  shape(chalk,12,[139,107],[149,107],[151,124],[137,124]);
  for(const y of [111,120])for(const side of [-1,1]){
    rect(amber,144+side*8,y,11,7,2);
    disk(gold,144+side*11,y,12,2.4,6);
  }
  for(const u of [-3.6,-1.2,1.2,3.6])brace(gold,144+u,36,144+u,114,1.2,13);
}

export function restExit(){
  const m=mesh("resonance-rest-exit");
  m.decoration=true;
  boat(stencil(m,-21.14,12.10,-1,326));
  maker(stencil(m,-24,7.62,1,184));
  return m;
}
