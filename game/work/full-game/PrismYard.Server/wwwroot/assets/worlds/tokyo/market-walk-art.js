import {box, face, strut} from "../../depot/geometry.js";

const counterFinish=name=>"tokyo-district-art-"+name;

// The fish rest on one side. Rings across the body describe the pointed head,
// belly and narrow tail stock. Fins, gill, eye and lateral markings sit above it.
function marketFish(m,at,length,width,depth,bream){
  const stations=[[0,.035],[.08,.46],[.21,.82],[.36,1],[.58,.93],[.76,.60],[.86,.25],[.91,.16]];
  const sides=12, r=(t,radius,i)=>{
    const a=i*Math.PI*2/sides;
    return at(width*radius*Math.cos(a),depth*radius*Math.sin(a),(t-.5)*length);
  };
  const back=bream?"clay":"night", flank=bream?"red":"slate";
  for(let j=1;j<stations.length;j++)for(let i=0;i<sides;i++){
    const [s,a]=stations[j-1],[t,b]=stations[j],band=Math.cos((i+.5)*Math.PI*2/sides);
    const finish=band<-.55?back:band<.15?flank:bream?"paper":"silver";
    face(m,counterFinish(finish),[r(s,a,i),r(t,b,i),r(t,b,i+1),r(s,a,i+1)]);
  }
  function fin(points,finish=flank){
    face(m,counterFinish(finish),points.map(([t,u,y])=>at(u*width,y*depth,(t-.5)*length)));
  }
  fin([[.86,-.19,0],[1.09,-.85,-.06],[1.01,0,.03],[.90,.08,.02]]);
  fin([[.88,0,.02],[1.01,0,.03],[1.10,.74,-.07],[.88,.22,0]]);
  fin([[.33,-.94,.08],[.41,-1.44,.07],[.47,-1.18,.12],[.59,-1.30,.06],[.65,-.82,.03]]);
  fin([[.30,.38,.78],[.42,.91,.53],[.39,.34,.91]],bream?"clay":"slate");
  // A silvery crescent around the eye and dark pupil stay visible from the aisle.
  const eye=(s,dx,y)=>Array.from({length:12},(_,i)=>{
    const a=i*Math.PI/6;
    return at(width*.12+s*Math.cos(a),depth*.77+y,(-.359*length)+s*Math.sin(a)+dx);
  });
  face(m,counterFinish("silver"),eye(length*.035,0,.005));
  face(m,counterFinish("ink"),eye(length*.022,0,.008));
  for(const [t,u,v] of [[.17,.40,.69],[.19,.67,.45]]){
    strut(m,counterFinish(flank),at(u*width,v*depth,(t-.5)*length),
      at((u+.17)*width,(v-.14)*depth,(t-.485)*length),.008);
  }
  if(!bream){
    for(let i=0;i<5;i++){
      const t=.29+i*.077,h=1-Math.max(0,t-.55)*1.4;
      fin([[t,-.73,h*.65],[t+.068,-.16,h*1.02],[t+.032,-.23,h*1.015],[t-.013,-.73,h*.65]],"night");
    }
  }
}
export function stockFishCounter(m,counter){
  const {x,z,h}=counter;
  for(const [index,offset] of [-1.35,0,1.35].entries()){
    const centre=z+offset,top=h+.29;
    box(m,counterFinish("ice"),x,top+.014,centre,.78,.030,.99);
    for(const side of [-1,1]){
      box(m,counterFinish("oak"),x+side*.402,top+.04,centre,.038,.095,1.06);
      box(m,counterFinish("oak"),x,top+.04,centre+side*.515,.83,.095,.04);
    }
    for(let i=0;i<12;i++){
      const xx=x+((i*17%19)/18-.5)*.70,zz=centre+((i*11%23)/22-.5)*.89;
      const y=top+.030,s=.043+(i%3)*.013;
      const corners=[[xx-s,y,zz],[xx,y,zz+s*.7],[xx+s,y,zz],[xx,y,zz-s*.75]];
      for(let j=0;j<4;j++)face(m,counterFinish((i+j)%3===0?"silver":"ice"),[corners[j],corners[(j+1)%4],[xx+.012,y+s*.55,zz+.005]]);
    }
    const layout=index===1?[[-.163,1],[.15,-1]]:[[.005,index===2?-1:1]];
    for(const [dx,dir] of layout){
      const width=index===1?.124:.18,depth=index===1?.069:.083;
      // The fish are propped against the ice, with their eyes and flank
      // markings facing the aisle. The belly rests on the bed.
      const at=(u,v,t)=>[x+dx+.50*u+.866*v+.07*dir*t,
        top+.038+width*.866-.866*u+.50*v,centre+dir*t];
      marketFish(m,at,index===1?.73:.90,width,depth,index===0);
    }
    // The auction lot tag is clipped into the far rim above the ice.
    box(m,counterFinish("brass"),x-.31,top+.128,centre+.29,.026,.18,.024);
    box(m,counterFinish("paper"),x-.302,top+.246,centre+.29,.026,.129,.177);
    box(m,counterFinish("red"),x-.287,top+.27,centre+.252,.007,.035,.035);
    for(let i=0;i<3;i++)box(m,counterFinish("ink"),x-.286,top+.218,centre+.248+i*.031,.008,.017,.015);
  }
}

const cloth=name=>"soba-"+name;
export function hangMarketCurtains(m,entrance,planter,lamp){
  const x=entrance.x,z=entrance.z,top=2.99;
  // Both feet sit inside existing solid fittings. Cantilevered brackets carry
  // a bamboo pole over the street opening without adding posts in the aisle.
  for(const [px,pz,foot] of [[planter.x+.45,planter.z-.06,planter.h],[lamp.x+.25,lamp.z-.12,lamp.h]]){
    box(m,cloth("beam"),px,(top+foot)/2,pz,.097,top-foot,.097);
    strut(m,cloth("cedar"),[px,top-.48,pz],[px,top,z+.04],.067);
    strut(m,cloth("cedar"),[px,top,pz],[px,top,z+.06],.087);
  }
  strut(m,cloth("end"),[planter.x+.31,top,z],[lamp.x+.34,top,z],.079);
  for(const offset of [-1.58,-.93,.93,1.58]){
    const w=.60,drop=Math.abs(offset)>1.3?.95:.82,segments=6,cx=x+offset;
    const sheet=(u,t,front=0)=>[cx+(u-.5)*w+t*.034,
      top-.042-t*(drop-.045*Math.sin(u*Math.PI)),
      z+.038+.044*Math.sin(3*Math.PI*u+offset)*(.35+.65*t)+t*.044+front];
    for(let i=0;i<segments;i++){
      const u=i/segments,v=(i+1)/segments;
      face(m,cloth("blue"),[sheet(u,0),sheet(v,0),sheet(v,1),sheet(u,1)]);
      for(const t of [.90,.94])face(m,cloth("cream"),[sheet(u,t,.005),sheet(v,t,.005),sheet(v,t+.012,.005),sheet(u,t+.012,.005)]);
    }
    // Hand-dyed fan of three nested wave crests on each panel.
    for(const radius of [.135,.225,.32]){
      for(let i=0;i<8;i++){
        const a=Math.PI*i/8,b=Math.PI*(i+1)/8;
        const mark=(q,r)=>sheet(.5+Math.cos(q)*r,.58-Math.sin(q)*r*w/drop,.012);
        face(m,cloth("cream"),[mark(a,radius),mark(b,radius),mark(b,radius-.034),mark(a,radius-.034)]);
      }
    }
    for(const u of [.14,.86])box(m,cloth("blue"),cx+(u-.5)*w,top,z,.072,.109,.088);
  }
}

export function markFishHall(m,door){
  const x=door.x+door.width/2+.53,z=door.z-.188,y=1.70;
  box(m,counterFinish("oak"),x,y,z,.94,.76,.070);
  box(m,cloth("blue"),x,y,z-.048,.85,.67,.038);
  const symbol=(points,mat)=>face(m,cloth(mat),points.map(([u,v])=>[x+u,y+v,z-.072]));
  symbol([[-.32,.01],[-.20,.117],[-.01,.139],[.174,.078],[.216,0],[.11,-.062],[-.023,-.092],[-.22,-.069]],"cream");
  symbol([[.12,.006],[.31,.13],[.28,.016],[.327,-.097]],"cream");
  symbol([[-.07,.111],[.008,.222],[.080,.110]],"cream");
  symbol([[-.220,.052],[-.193,.079],[-.164,.052],[-.192,.024]],"ink");
  for(const u of [-.36,.36])for(const v of [-.27,.27])box(m,cloth("brass"),x+u,y+v,z-.073,.027,.027,.016);
}

export function frameSideGate(m,door){
  const x=door.x,z=door.z;
  // The jambs stand on the existing low fence, outside the surveyed opening.
  for(const side of [-1,1]){
    const zz=z+side*(door.width/2+.13);
    box(m,cloth("cedar"),x,1.99,zz,.15,1.42,.14);
    strut(m,cloth("end"),[x,2.37,zz],[x,2.68,zz-side*.30],.071);
  }
  box(m,cloth("beam"),x,2.72,z,.20,.17,door.width+.59);
  box(m,cloth("tile"),x,2.85,z,.43,.09,door.width+.87);
  const xx=x-.23,zz=z+.84;
  strut(m,cloth("iron"),[x,2.72,zz],[xx,2.60,zz],.023);
  const sections=[[.062,2.28],[.11,2.31],[.143,2.38],[.15,2.46],[.12,2.55],[.067,2.57]];
  for(let i=1;i<sections.length;i++)for(let j=0;j<14;j++){
    const p=([r,y],k)=>[xx+r*Math.cos(k*Math.PI/7),y,zz+r*Math.sin(k*Math.PI/7)];
    face(m,cloth(i===1||i===5?"iron":"cream"),[p(sections[i-1],j),p(sections[i],j),p(sections[i],j+1),p(sections[i-1],j+1)]);
  }
}
