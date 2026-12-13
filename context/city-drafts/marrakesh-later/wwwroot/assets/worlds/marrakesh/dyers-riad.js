import {box, face, mesh, strut} from "../../depot/geometry.js";

export const homeMaterials = {
  cushion: {color:"#4a737c",surface:{kind:"limestone",tileUrl:new URL("./woven-cloth.png",import.meta.url).href,metres:.31,strength:.40}},
  pomegranate: {color:"#9b483d",surface:{kind:"limestone",tileUrl:new URL("./woven-cloth.png",import.meta.url).href,metres:.34,strength:.43}},
  agedLime: {color:"#dfc5a0",surface:{kind:"limestone",cell:0,metres:1.72,strength:.41}},
  loaf: {color:"#ce9968",surface:{kind:"limestone",cell:0,metres:.31,strength:.42}}
};

function tile(model, material, left, near, right, far, y) {
  face(model,material,[[left,y,near],[left,y,far],[right,y,far],[right,y,near]]);
}

function homeFloor(model,surfaces) {
  for(const surface of surfaces) {
    const {id,x,z,width,depth,startY,endY,axis}=surface;
    const left=x-width/2, right=x+width/2, near=z-depth/2, far=z+depth/2;
    if(id==="home-stair") {
      const steps=15;
      for(let i=0;i<steps;i++) {
        const front=near+i*depth/steps, back=near+(i+1)*depth/steps;
        const low=startY+(endY-startY)*i/steps, high=startY+(endY-startY)*(i+1)/steps;
        tile(model,"agedLime",left,front,right,back,high);
        tile(model,"seaGlaze",left,front,right,front+.033,high+.003);
        face(model,"sunEarth",[[right,low,front],[left,low,front],[left,high,front],[right,high,front]]);
      }
      strut(model,"cedar",[left+.085,startY+.76,near],[left+.085,endY+.76,far],.085);
      for(let i=0;i<steps;i+=3) {
        const t=(i+.45)/steps;
        box(model,"cedar",left+.085,startY+(endY-startY)*t+.40,near+depth*t,.065,.74,.065);
      }
    } else {
      // Keep enough vertices on each slab for window light and furniture shadows.
      const height=(u,v)=>startY+(endY-startY)*(axis==="x"?(u-left)/width:(v-near)/depth);
      for(let v=near;v<far-.0001;v+=.45)for(let u=left;u<right-.0001;u+=.45) {
        const u1=Math.min(u+.45,right),v1=Math.min(v+.45,far);
        face(model,id==="home-balcony"?"seaGlaze":id==="home-entry"?"courtStone":"marketBrick",
          [[u,height(u,v),v],[u,height(u,v1),v1],[u1,height(u1,v1),v1],[u1,height(u1,v),v]]);
      }
    }
  }
}

function westWindows(model) {
  const left=-22.70, sill=1.41, lintel=3.39;
  const strip=(start,end,low,high,finish)=>box(model,finish,left,(low+high)/2,(start+end)/2,.36,high-low,end-start);
  strip(2.82,13.42,0,sill,"ochre");
  strip(2.82,13.42,lintel,4.48,"ochre");
  for(const [a,b] of [[2.82,5.46],[7.12,10.53],[12.61,13.42]])strip(a,b,sill,lintel,"ochre");
  for(const [a,b] of [[5.46,7.12],[10.53,12.61]]) {
    box(model,"seaGlaze",left+.04,sill,(a+b)/2,.57,.12,b-a+.22);
    box(model,"cedar",left+.04,lintel,(a+b)/2,.46,.13,b-a+.20);
    for(let z=a+.15;z<b;z+=.34)box(model,"cedar",left,(sill+lintel)/2,z,.09,lintel-sill,.045);
  }
}

function passageHeaders(model) {
  // Solid head and deep reveals sit above the same clear width as their map door.
  box(model,"rose",-14,3.96,11.33,.80,1.08,2.30);
  box(model,"cedar",-14,3.36,11.33,.91,.17,2.51);
  for(const z of [10.08,12.58]) {
    box(model,"lime",-14,1.81,z,.87,2.91,.15);
    box(model,"seaGlaze",-13.97,.81,z,.92,.88,.19);
  }
  box(model,"lime",-19.53,3.79,9.95,2.26,1.06,.30);
  box(model,"cedar",-19.53,3.185,9.95,2.39,.16,.38);
  for(const x of [-20.735,-18.325])box(model,"agedLime",x,1.76,9.95,.15,2.80,.37);
  // The balcony frame is legible from the entrance court and from the landing.
  box(model,"cedar",-14,5.68,8.63,.70,.19,2.62);
  for(const z of [7.53,9.73])box(model,"cedar",-14,4.28,z,.24,2.68,.15);
  box(model,"seaGlaze",-13.98,3.0,8.63,.98,.14,2.54);
  box(model,"cedar",-14.18,3.55,8.63,.11,.10,2.35);
  for(let z=7.66;z<9.69;z+=.24)box(model,"cedar",-14.18,3.27,z,.064,.53,.05);
}

function teaRoom(model,pottery) {
  // Low divan on a plinth, facing the brass tea tray rather than the entrance.
  box(model,"cedar",-19.35,.56,12.64,3.52,.40,.75);
  for(const x of [-20.48,-19.35,-18.22]) {
    box(model,"cushion",x,.84,12.62,1.08,.20,.74);
    box(model,"pomegranate",x,1.15,12.91,.99,.53,.17);
    box(model,"honeyGlaze",x,1.14,12.81,.49,.055,.025);
  }
  for(const x of [-19.61,-18.75])for(const z of [11.48,11.96])
    box(model,"cedar",x,.56,z,.095,.40,.095);
  box(model,"cedar",-19.18,.775,11.72,1.10,.10,.69);
  pottery(model,-19.18,.829,11.72,[[.39,0],[.41,.024,"copper"],[.39,.05,"brass"],[.36,.043,"brass"]]);
  pottery(model,-19.25,.877,11.73,[[.094,0],[.138,.10,"brass"],[.11,.18,"copper"],[.074,.207,"brass"],[.038,.239,"brass"]]);
  strut(model,"brass",[-19.13,.975,11.73],[-19.03,1.07,11.73],.046);
  for(const [x,z] of [[-19.44,11.65],[-19.05,11.87],[-19.07,11.59]])
    pottery(model,x,.879,z,[[.028,0],[.043,.087,"jade"],[.036,.089,"chalk"],[.032,.077,"umber"]]);
  const left=-21.61,right=-16.87,near=10.40,far=12.90;
  tile(model,"pomegranate",left,near,right,far,.374);
  for(const x of [left+.11,right-.18])tile(model,"linen",x,near,x+.07,far,.379);
  for(let x=left+.36;x<right-.20;x+=.46) {
    for(const z of [near+.22,far-.22])face(model,"honeyGlaze",
      [[x-.12,.382,z],[x,.382,z+.085],[x+.12,.382,z],[x,.382,z-.085]]);
  }
  box(model,"sunEarth",-19.34,1.90,13.024,3.85,1.20,.14);
  box(model,"agedLime",-19.34,1.91,12.93,3.52,.96,.06);
  for(const x of [-20.46,-19.34,-18.22]){
    box(model,"cedar",x,1.71,12.86,.83,.083,.22);
    pottery(model,x,1.76,12.84,[[.092,0],[.152,.13,"ivory"],[.111,.21,"jade"],[.066,.27,"ivory"]]);
  }
}

function kitchen(model,pottery) {
  box(model,"brick",-21.65,.82,4.42,1.39,.92,1.48);
  pottery(model,-21.63,1.28,4.43,[[.63,0],[.65,.17,"ochre"],[.54,.39,"clay"],[.33,.57,"sunEarth"],[.14,.64,"ochre"]]);
  box(model,"umber",-20.991,1.24,4.43,.06,.45,.57);
  box(model,"chalk",-20.974,1.005,4.43,.23,.065,.66);
  box(model,"cedar",-21.96,1.24,7.20,1.11,.12,2.65);
  for(const z of [6.42,6.74,7.08])pottery(model,-21.82,1.303,z,
    [[.085,0],[.132,.064,"loaf"],[.085,.128,"loaf"],[.012,.144,"loaf"]]);
  pottery(model,-21.93,1.30,7.82,[[.19,0],[.25,.20,"copper"],[.26,.29,"copper"],[.21,.30,"umber"]]);
  for(const z of [6.60,7.48]) {
    box(model,"seaGlaze",-22.48,1.65,z,.07,.55,.82);
    box(model,"cedar",-22.36,2.18,z,.28,.09,.89);
    pottery(model,-22.32,2.23,z,[[.081,0],[.14,.14,"clay"],[.111,.22,"ivory"],[.084,.26,"jade"]]);
  }
  box(model,"cedar",-21.58,2.68,3.24,1.65,.10,.23);
  for(const x of [-22.05,-21.54,-21.03]) {
    strut(model,"brass",[x,2.65,3.31],[x,2.25,3.32],.038);
    pottery(model,x,1.97,3.34,[[.13,0],[.155,.06,"copper"],[.147,.21,"copper"],[.104,.26,"brass"]]);
  }
}

export function furnishRiad(surfaces,pottery) {
  const model=mesh("marrakesh-dyers-family-house");
  homeFloor(model,surfaces);
  westWindows(model);
  passageHeaders(model);
  teaRoom(model,pottery);
  kitchen(model,pottery);
  // Pergola strips and two offset roof planes leave daylight above the court-facing landing.
  box(model,"sunEarth",-18.42,4.53,11.61,8.70,.23,3.54);
  box(model,"sunEarth",-19.91,4.52,6.49,5.77,.24,6.85);
  for(let z=3.42;z<10;z+=1.08) {
    const rise=Math.min(1,Math.max(0,(z-4.93)/3.58));
    box(model,"cedar",-15.88,4.46+1.22*rise,z,3.04,.14,.12);
  }
  for(const x of [-21.66,-20.51,-19.36,-18.21,-17.06,-15.91,-14.76])
    box(model,"cedar",x,4.34,11.66,.14,.17,3.62);
  return model;
}
