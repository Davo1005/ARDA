import {box,face,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import {karasYardBounds} from "./karas-yard-bounds.js";

const ink="clock-ink",green="clock-deepgreen",jade="districtCopper",sun="ffBrass";
const rose="districtRose",sand="districtPale",slate="districtShale",red="districtMadder";
const clay="districtRusset",brass="districtBrass",pine="districtWood";

// Leave the existing yard flags at 23–29 mm. The return is a level walk.
// The masonry starts outside the arena, beyond every player and shot.
function terraceFloor(m,limit){
  const {north,west}=karasYardBounds;
  function tile(mat,x0,x1,z0,z1,y){
    face(m,mat,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
  }
  tile("districtRoad",-limit,-6,north,limit,-.016);
  tile("districtRoad",-limit,west,38.95,north,-.016);
  for(let j=0;j<4;j++){
    const z=north+j;
    for(let x=-49-.82*(j%2);x<-33;x+=1.64){
      tile(j%2?"districtRibbon":"districtClay",x+.014,x+1.625,z+.012,z+.988,.001);
    }
  }
  // Two amber feathers turn towards the plinths at the end of the return.
  const inlay=panel(m,([u,v,d])=>[-42.6+u,.034+d*.001,61.25+v],-1);
  inlay.disk("karasBlue",0,0,0,.66,16);
  for(const dz of [-.14,.16]){
    for(const s of [-1,1])inlay.brace(sun,0,dz-.12,s*.34,dz+.10,.10,1);
  }
  // The dark expansion joint leads to the left turn, parallel to the old flags.
  tile(slate,-49,-33,62.34,62.69,.004);
  tile(brass,-49,-33,62.39,62.44,.005);
  for(let x=-48.4;x<-33.6;x+=.88){
    const v=[[0,.10],[.12,0],[0,-.10],[-.12,0]];
    face(m,"districtCream",v.map(([dx,dz])=>[x+dx,.006,62.545+dz]));
  }
}

function parapet(m,x,z,alongWest){
  const beam=(mat,u,y,d,w,h,t)=>box(m,mat,...(alongWest?[x-d,y,z+u,t,h,w]:[x+u,y,z+d,w,h,t]));
  const bay=2.14;
  for(let i=alongWest?-7:-12;i<=7;i++){
    const u=i*bay;
    beam(i%2?rose:clay,u,.30,0,bay-.018,.64,.36);
    beam(sand,u,.685,0,bay-.012,.12,.45);
    if((i-2)%3===0){
      beam("districtApricot",u-bay*.5,.42,0,.4,.86,.47);
      beam("districtCream",u-bay*.5,.89,0,.49,.095,.53);
    }
  }
  beam("districtReveal",alongWest?0:-2.5*bay,.57,-.176,(alongWest?15:20)*bay,.035,.018);
  if(alongWest)return;
  const p=panel(m,([u,y,d])=>[x+u,.114+y*.9,z-.19-d*.001],-1);
  p.rect(ink,0,.338,0,1.94,.525);
  p.rect(brass,0,.338,1,1.87,.47);
  p.rect("karasBlue",0,.338,2,1.84,.435);
  for(const u of [-.5,.51]){
    p.patch(sun,[[u-.16,.338,3],[u+.04,.485,3],[u+.04,.191,3]]);
    p.rect(sun,u+.174,.338,3,.268,.076);
  }
  const pot=[[.22,.115],[.369,.213],[.44,.10],[.486,.10]];
  for(let i=1;i<pot.length;i++){
    const [b,l]=pot[i-1],[t,r]=pot[i];
    p.patch("ffIvory",[[-l/2,b,3],[l/2,b,3],[r/2,t,3],[-r/2,t,3]]);
  }
  p.rect(sun,0,.49,4,.16,.038);
  p.rect(jade,0,.336,4,.178,.043);
}

// Low buildings on the next hillside share a foundation. Keep the distant
// foothills above the roofline and the opening in front of the north gate.
function rooftops(m){
  const hill=(x,z,w,h,body,roof)=>{
    const b=h-.32,d=3.2;
    box(m,body,x,b/2-.2,z,w,b+.4,d);
    box(m,"districtReveal",x,b-.03,z,w+.12,.11,d+.14);
    const l=x-w/2-.15,r=x+w/2+.15,f=z-d/2-.18,k=z+d/2+.18;
    const a=[l,b,f],c=[r,b,f],e=[r,b,k],g=[l,b,k],u=[l+.8,h+.57,z],v=[r-.8,h+.57,z];
    face(m,roof,[a,u,v,c]);face(m,roof,[c,v,e]);face(m,roof,[g,e,v,u]);face(m,roof,[a,g,u]);
    const wall=panel(m,([u,y,t])=>[x+u,y,z-d/2-t],-1);
    const n=Math.floor(w/1.4);
    for(let j=0;j<n;j++){
      const u=(j+.5-n/2)*1.19;
      wall.rect(ink,u,b-.72,.02,.51,.82);
      wall.rect(j%3?jade:"districtCanvas",u,b-.68,.032,.39,.63);
      wall.rect(sand,u,b-1.15,.04,.67,.079);
      wall.rect(pine,u,b-.69,.05,.039,.71);
      for(const s of [-1,1])wall.rect(green,u+s*.389,b-.72,.02,.20,.78);
    }
    // Recessed doors and a timber awning below the upper windows.
    wall.rect("districtReveal",0,.18,.012,w,.36);
    wall.rect(sand,0,.81,.03,1.31,1.62);
    wall.rect(ink,0,.76,.045,1.1,1.52);
    for(const s of [-1,1]){
      wall.rect(pine,s*.244,.715,.06,.45,1.43);
      wall.rect("districtMadder",s*1.76,.87,.02,.81,.91);
      wall.rect(ink,s*1.76,.87,.04,.62,.78);
    }
    const overhang=Math.min(1.62,b-1.24);
    if(overhang>1.42){
      box(m,pine,x,overhang,z-1.89,3.5,.115,.78);
      box(m,roof,x,overhang+.084,z-1.89,3.66,.07,.89);
      for(const u of [-1.48,1.48])box(m,pine,x+u,overhang*.5,z-2.14,.095,overhang,.095);
    }
    box(m,clay,x-.29*w,h+.31,z+.22,.39,1.56,.43);
    box(m,slate,x-.29*w,h+1.13,z+.22,.49,.12,.55);
  };
  // Keep the projected bounds inside the authored shadow map. A low rise at
  // the horizon meets the panorama behind the houses, even at eye level.
  face(m,"districtJoint",[[-100,-.04,64],[-100,-.04,89],[74,-.04,89],[74,-.04,64]]);
  face(m,"districtJoint",[[-100,-.04,89],[-100,.84,92],[74,.84,92],[74,-.04,89]]);
  face(m,"districtJoint",[[-100,-.04,7],[-100,-.04,64],[-64,-.04,64],[-64,-.04,7]]);
  hill(-52.3,79,6,4.7,sand,red);
  hill(-45.6,77.4,6.3,3.46,rose,slate);
  hill(-40.6,83,5.3,4.69,"districtApricot",red);
  hill(-35,85,5.26,3.66,sand,jade);
  hill(-31,81,4.6,4.23,rose,clay);
  hill(-62.6,86.5,7.85,5.1,sand,clay);
  hill(-55.87,69.5,5.42,4.2,rose,red);
}

function cypress(m,x,z,h){
  const n=7;
  const v=(i,r,y)=>[x+r*Math.cos(i*2*Math.PI/n),y,z+r*Math.sin(i*2*Math.PI/n)];
  box(m,pine,x,.61,z,.16,1.46,.16);
  for(let i=0;i<n;i++){
    const a=v(i,.34,h*.18),b=v(i+1,.34,h*.18),c=v(i+1,.57,h*.42),d=v(i,.57,h*.42);
    face(m,green,[a,d,c,b]);
    face(m,i<3||i===6?"districtPlant":green,[d,[x+.045,h,z],c]);
  }
}

export function northTerrace(limit){
  const m=mesh("claywing-terrace");
  m.decoration=true;
  terraceFloor(m,limit);
  parapet(m,-36.55,limit+.31,false);
  parapet(m,-limit-.31,47.45,true);
  // Close the northwest corner without extending the playable boundary.
  box(m,rose,-63.88,.30,64.31,1.14,.64,.36);
  box(m,sand,-63.88,.685,64.31,1.14,.12,.45);
  box(m,clay,-64.31,.30,63.825,.36,.64,.65);
  box(m,sand,-64.31,.685,63.79,.45,.12,.57);
  rooftops(m);
  for(const args of [[-42.6,69.9,5.5],[-41.37,70.5,4],[-33.56,69.2,3.61],[-46,72,4.8],
                     [-50.2,71,6.8],[-54.2,70,4.1],[-65.2,58,5.8],[-67.1,60.1,4.55],[-57,67,4.2],[-36.9,76.8,2.6]]){
    cypress(m,...args);
  }
  return m;
}
