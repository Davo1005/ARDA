import {panel} from "../../depot/panel.js";
import layout from "../../maps/yerevan.json" with {type:"json"};
import {box, face, instance, mesh} from "../../depot/geometry.js";

function ring(m,material,at,x,y,r,thickness,front){
  const p=(i,d)=>at(x+d*Math.sin(i*Math.PI/12),y+d*Math.cos(i*Math.PI/12),front);
  for(let i=0;i<24;i++)face(m,material,[p(i,r),p(i+1,r),p(i+1,r-thickness),p(i,r-thickness)]);
}
function watchDirection(m){
  const wall=layout.blocks.find(b=>b.id==="waiting-room-front-right");
  const x=wall.x-.58,y=1.37,z=wall.z-wall.d/2-.09,at=(u,v,front)=>[x+u,y+v,z-front];
  box(m,"districtBrass",x,y,z,1.67,.75,.07);
  box(m,"clock-deepgreen",x,y,z-.044,1.60,.68,.029);
  // Brass tabs fasten the enamel sign to the platform facade.
  for(const u of [-.56,.56]){
    box(m,"districtIron",x+u,1.18,z+.05,.074,.36,.075);
    for(const v of [-.26,.26])box(m,"districtBrass",x+u*1.31,y+v,z-.067,.043,.043,.018);
  }
  const dialX=.34,r=.235,front=.066;
  ring(m,"districtBrass",at,dialX,0,r,.033,front);
  for(const a of [0,Math.PI/2,Math.PI,3*Math.PI/2]){
    const u=dialX+.165*Math.sin(a),v=.165*Math.cos(a);
    face(m,"clock-enamel",[[u-.014,v-.020],[u+.014,v-.020],[u+.014,v+.020],[u-.014,v+.020]].map(([u,v])=>at(u,v,front)));
  }
  face(m,"clock-enamel",[[.235,.077],[.235,.111],[.34,.024],[.463,.13],[.483,.119],[.348,-.022]].map(([u,v])=>at(u,v,front)));
  face(m,"districtBrass",[[-.61,0],[-.34,.175],[-.34,.069],[-.015,.069],[-.015,-.069],[-.34,-.069],[-.34,-.175]].map(([u,v])=>at(u,v,front)));
}

function potteryDirection(m){
  const wall=layout.blocks.find(b=>b.id==="market-cooperative");
  const x=wall.x+wall.w/2,y=1.72,z=33.97,at=(u,v,front)=>[x+front,y+v,z+u];
  box(m,"districtPale",x+.039,y,z,.075,1.24,1.69);
  // Four blue glazed tiles share one white slip motif across their grout.
  for(const u of [-.399,.399])for(const v of [-.28,.28])
    box(m,"houseStudio-indigo",x+.084,y+v,z+u,.035,.545,.782);
  const front=.107;
  function silhouette(points,mat="clock-enamel"){
    face(m,mat,points.map(([u,v])=>at(u,v,front)));
  }
  const profile=[[-.45,-.34],[-.24,-.34],[-.23,-.29],[-.17,-.23],[-.135,-.13],[-.14,-.045],
    [-.17,.035],[-.26,.12],[-.28,.17],[-.27,.23],[-.23,.27],[-.23,.30],
    [-.43,.30],[-.43,.27],[-.40,.22],[-.40,.15],[-.44,.09],[-.53,.042],
    [-.567,-.062],[-.552,-.15],[-.52,-.23],[-.46,-.29]];
  silhouette(profile);
  ring(m,"clock-enamel",at,-.19,.076,.095,.030,front);
  // The dark band follows the widest part of the jug.
  face(m,"districtCopper",[[-.542,-.126],[-.145,-.126],[-.154,-.18],[-.53,-.18]].map(([u,v])=>at(u,v,front+.004)));
  silhouette([[.025,-.061],[.39,-.061],[.39,.061],[.025,.061]]);
  silhouette([[.36,-.185],[.64,0],[.36,.185]]);
  for(const u of [-.69,.69])for(const v of [-.45,.45]){
    silhouette([[u-.028,v],[u,v+.035],[u+.028,v],[u,v-.035]],"clock-honey");
  }
}
// Returning along the lane, the original jug is nearly edge-on. Across
// the corner a second enamel plate points back to the shelter and station.
function returnClock(){
  const m=mesh("rosevault-return-clock");
  const wall=layout.blocks.find(b=>b.id==="market-cooperative");
  const x=wall.x+wall.w/2-1.03,z=wall.z+wall.d/2,y=2.26;
  const p=panel(m,([u,v,d])=>[x-u,y+v,z+d],-1);
  const cream="clock-enamel",blue="houseStudio-indigo",gold="clock-honey";
  box(m,"districtBrass",x,y,z+.032,1.82,1.34,.064);
  for(const u of [-.426,.426])for(const v of [-.306,.306])
    box(m,blue,x-u,y+v,z+.076,.838,.596,.024);
  for(const u of [-.77,.77])for(const v of [-.53,.53])p.disk(gold,u,v,.094,.032,8);
  p.disk(gold,.313,0,.092,.392,40);
  p.disk(cream,.313,0,.095,.349,40);
  for(let j=0;j<12;j++){
    const a=j*Math.PI/6;
    p.brace("clock-ink",.313+.31*Math.sin(a),.31*Math.cos(a),
      .313+.247*Math.sin(a),.247*Math.cos(a),.027,.098);
  }
  p.brace("clock-ink",.313,0,.185,.104,.048,.100);
  p.brace("clock-ink",.313,0,.497,.142,.041,.101);
  p.disk("clock-vermilion",.313,0,.104,.047);
  p.rect(cream,-.329,0,.095,.375,.11);
  p.patch(cream,[[-.734,0,.096],[-.437,-.204,.096],[-.437,.204,.096]]);
  for(const s of [-1,1]){
    p.patch(gold,[[-.466,.326,.096],[-.412,.326+s*.155,.096],[-.358,.326,.096]]);
    p.patch(cream,[[-.412,.283,.100],[-.412+s*.134,.326,.100],[-.412,.369,.100]]);
  }
  return m;
}

export function addStationWalkSigns(city){
  const m=mesh("yerevan-station-walk-signs");
  watchDirection(m);potteryDirection(m);
  const clock=returnClock();
  return {...city,meshes:[...city.meshes,m,clock],
    instances:[...city.instances,instance(m.id,0,0,0),instance(clock.id,0,0,0)]};
}
