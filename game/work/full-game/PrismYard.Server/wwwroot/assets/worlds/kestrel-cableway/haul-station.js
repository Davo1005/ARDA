import {box,mesh,strut} from "../../depot/geometry.js";

// In the rescue view the near face of the line is south (negative Z).
// The foot of the carriage runs 4.29 m below the carrying strand.
function strand(segment){
  const t=segment/48;
  return [3+49*t,8.9+t*6.7-4.54*t*(1-t),-6.7-18*t];
}
// The rear sill must stay clear of the old hipped roof as the car brakes.
export const landingSegment=6;
const [dock,lineY]=strand(landingSegment),floor=lineY-4.29-.06;
const [mast,wire,span]=strand(11),optic=wire+1.22,lens=span-1.93;
const ink=[14,31,47],iron=[34,55,72],steel=[70,99,113],silver=[153,184,193];
const oak=[130,69,41],bark=[78,46,39],plank=[187,101,47],brass=[211,115,30];
const gold=[255,183,57],sun=[255,223,109],ice=[178,213,224],snow=[245,251,241];
const cold=[72,204,226],green=[117,255,193],red=[242,56,45],hot=[255,151,81];
const tau=Math.PI*2,keeperX=dock-3.039,keeperZ=-9.212;
const ease=t=>t<=0?0:t>=1?1:t*t*(3-2*t);

function painter(faces){
  const patch=(color,z,pts,opacity=1)=>faces.push({color,opacity,points:pts.map(([x,y])=>[x,y,z])});
  function rect(c,x,y,z,w,h,a){
    const u=w/2,v=h/2;
    patch(c,z,[[x-u,y-v],[x+u,y-v],[x+u,y+v],[x-u,y+v]],a);
  }
  function slash(c,x,y,u,v,z,w){
    const r=.5*w/Math.hypot(x-u,y-v),a=(v-y)*r,b=(x-u)*r;
    patch(c,z,[[x+a,y+b],[u+a,v+b],[u-a,v-b],[x-a,y-b]]);
  }
  function disc(c,x,y,z,r,n){
    // Two spokes per facet keep the glints round even on a small screen.
    const at=i=>[x+r*Math.cos(i*tau/n),y+r*Math.sin(i*tau/n)];
    for(let i=0;i<n;i+=2)patch(c,z,[[x,y],at(i),at(i+1),at(i+2)]);
  }
  return {patch,rect,slash,disc};
}

// The same high passes and survey star as the hand-painted car door.
function shield(faces,x,y,z){
  const {patch,rect}=painter(faces);
  const crest=(c,d,...ps)=>patch(c,z-d,ps.map(([a,b])=>[x+a,y+b]));
  rect(gold,x,y,z,2.52,1.17);
  rect(ink,x,y,z-.025,2.40,1.048);
  for(const s of [-1,1]){
    crest(gold,.044,[s*.11,-.25],[s*.64,.296],[s*1.087,-.25]);
    crest(brass,.054,[s*.64,.296],[s*.74,-.25],[s*1.087,-.25]);
    crest(snow,.063,[s*.408,.058],[s*.64,.296],[s*.653,.138]);
    crest(snow,.063,[s*.64,.296],[s*.843,.047],[s*.653,.138]);
    crest(sun,.075,[0,.457],[s*.113,.182],[s*.327,.103],[0,.103]);
    crest(sun,.075,[0,.103],[s*.327,.103],[s*.113,.032],[0,-.224]);
  }
  for(const i of [-1,0,1])rect(gold,x+i*.587,y-.379,z-.05,i?.225:.502,.092);
}

function build(){
  const m=mesh("emergency-landing"),faces=[];
  const {rect,slash,patch}=painter(faces);
  const bar=(c,x,y,z,w,h,d)=>box(m,c,x,y,z,w,h,d);
  const beam=(c,a,b,w)=>strut(m,c,a,b,w);
  // Bearers stop just short of the eave. The snow lip sits below the
  // lowest point of the incoming car with an open gap for boarding.
  const front=-10.86,post=front+.31;
  bar(ink,dock,floor-.411,-9.623,6.34,.55,2.47);
  bar(oak,dock,floor-.195,-9.626,6.47,.207,2.53);
  bar(ice,dock,floor-.093,-9.625,6.5,.067,2.56);
  bar(snow,dock,floor-.067,front-.007,6.51,.085,.17);
  for(const s of [-1,1]){
    const x=dock+s*2.48;
    for(const z of [post,-8.83]){
      bar(iron,x,.37,z,.65,.84,.65);
      bar(silver,x,.77,z,.739,.17,.74);
      bar(bark,x,2.55,z,.347,3.491,.343);
      bar(oak,x+.025,2.54,z-.184,.245,3.411,.065);
      bar(iron,x,floor-.82,z,.501,.417,.551);
      beam(steel,[x,2.79,z],[x-s*.976,floor-.51,z],.234);
    }
    // A folded diagonal and bright steel toe cap on each trestle.
    beam(plank,[x,.87,post+.081*s],[dock-s*2.47,3.775,post+.081*s],.13);
    bar(steel,x,1.025,post,.414,.553,.452);
    rect(ice,x,1.215,post-.246,.394,.074);
    for(const y of [1.023,3.84])rect(gold,x,y,post-.287,.119,.119);
    for(let j=0;j<3;j++){
      const u=dock+s*(1.71+.489*j),y=floor-.464;
      for(const k of [-1,1])slash(gold,u,y+k*.178,u-s*.238,y,front-.041,.128);
    }
    for(const [a,l] of [[1.55,.137],[2.064,.248],[2.915,.178]]){
      const u=dock+s*a;
      patch(ice,front-.095,[[u-.098,floor-.084],[u+.078,floor-.092],[u+.031,floor-.102-l]]);
    }
  }
  shield(faces,dock,floor-.906,front-.119);
  // Keep the raised guard rail beyond the car's
  // envelope. A ladder climbs to the keeper's narrow shelf.
  const x=keeperX;
  for(const z of [-10.593,-8.72])bar(iron,x,floor+.479,z,.109,1.132,.109);
  for(const h of [.52,.969])bar(brass,x,floor+h,-9.654,.109,.114,1.987);
  for(const s of [-1,1])bar(ink,dock+2.501+s*.308,2.3,front-.153,.092,4.70,.112);
  for(let i=0;i<11;i++)bar(i%3?steel:gold,dock+2.501,.27+.382*i,front-.183,.66,.07,.097);
  bar(iron,x,floor+.689,keeperZ,.178,1.441,.178);
  // A low berth signal across the open side changes with the lamp.
  bar(steel,dock+2.501,floor-.516,-10.974,.445,.434,.202);
  bar(ink,x,floor+1.28,keeperZ,.53,.139,.48);
  bar(steel,x,floor+1.839,keeperZ,.523,.137,.507);
  bar(snow,x,floor+1.926,keeperZ,.567,.078,.537);
  for(const s of [-1,1])bar(iron,x+s*.196,floor+1.56,keeperZ,.046,.49,.369);
  // Single-sided cantilever behind the sweep. Nothing stands between
  // the carrying strand and the car at the crossing.
  const rear=span+2.904;
  bar(ink,mast,.44,rear,1.18,1.052,1.16);
  bar(steel,mast,.978,rear,1.242,.204,1.22);
  for(const s of [-1,1]){
    beam(iron,[mast+s*.489,.972,rear],[mast+s*.276,optic+.782,rear],.248);
    const u=mast+s*.356;
    for(let i=0;i<3;i++){
      const y=1.17+i*3.202;
      beam(steel,[u,y,rear],[mast-s*.356,y+3.21,rear],.101);
    }
  }
  for(const y of [2.37,6.06,9.72]){
    bar(ink,mast,y,rear,1.174,.411,.751);
    rect(cold,mast,y,rear-.381,.77,.093);
  }
  bar(iron,mast,optic+.913,span+.568,.754,.388,5.235);
  bar(silver,mast,optic+1.118,span+.568,.804,.068,5.267);
  beam(steel,[mast,optic-1.112,rear],[mast,optic+.878,span+.71],.227);
  bar(steel,mast,optic,span-1.543,1.413,1.846,.597);
  for(const s of [-1,1])bar(steel,mast,optic+s*.397,lens+.051,3.155,.151,.129);
  return faces.concat(m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])})));
}

function light(faces,progress){
  const {patch,rect}=painter(faces);
  const x=keeperX,y=floor+1.559,z=keeperZ-.24;
  const lit=progress>.988?green:gold;
  rect(lit,x,y,z,.311,.42);
  rect(snow,x-.038,y,z-.011,.103,.362);
  rect(lit,x,y,z-.022,1.082,.052,.71);
  for(const r of [.54,.381]){
    patch(lit,z-.037,[[x-r,y],[x,y+r],[x+r,y],[x,y-r]],.16);
  }
  rect(progress>.988?green:ink,dock+2.501,floor-.516,-11.087,.368,.34);
}

function scanner(faces,{stage,elapsed=0,still}){
  const {patch,rect,disc,slash}=painter(faces);
  const off=stage==="clear"?still?1:ease(elapsed/850):
    stage==="travel"||stage==="home"?1:0;
  const hazard=stage==="alarm";
  const clock=still?0:Math.min(elapsed,4500)/1000;
  // The pupil, driven by the slotted rim, leads the fan on each swing.
  const angle=still ? .11 : .17*Math.sin(clock*2.97);
  const a=angle*(1-off);
  const y=optic,x=mast,z=lens;
  const light=off>.67?cold:hazard?hot:red;
  disc(ink,x,y,z,1.054,20);
  disc(steel,x,y,z-.026,.946,20);
  disc(ink,x,y,z-.044,.821,20);
  disc(light,x,y,z-.057,.733,20);
  disc(ink,x,y,z-.073,.629,20);
  for(let i=0;i<8;i++){
    const point=(n,r)=>[x+Math.cos(n)*r,y+Math.sin(n)*r];
    const h=i*tau/8+off*.483+a;
    patch(i%2?iron:silver,z-.09,[point(h,.968),point(h+.346,.968),
      point(h+.586,.801),point(h+.353,.801)]);
  }
  disc(light,x+.96*a,y-.061,z-.102,.415,14);
  disc(ink,x+a,y-.064,z-.113,.216,12);
  rect(snow,x+.948*a+.115,y+.052,z-.126,.11,.112);
  // Opposing steel shutters close over the glass, replacing the exposed
  // red iris with a cool double slash that also works without colour.
  for(const k of [-1,1]){
    const b=x+k*(1.297-.859*off),cy=y+k*.016;
    rect(ink,b,cy,z-.135,.861,1.36);
    rect(iron,b,cy,z-.153,.79,1.205);
    for(const j of [-1,1])rect(steel,b,cy+j*.449,z-.163,.633,.09);
    slash(light,b-.161,cy-.279,b+.161,cy+.279,z-.179,.148);
  }
  if(off>=1)return;
  const reach=(6.58-off*4.3),low=y-reach;
  const u=x+a*reach;
  const power=(hazard?1:.65)*(1-off);
  // Keep all the transparent faces in front of the scan path. The
  // transparent fan shortens as the mechanical shutter moves across it.
  for(const [width,alpha] of [[1.521,.17],[.627,.18],[.088,.78]]){
    const v=width*(1-off*.78);
    patch(red,z-.216,[[x+a-.063,y-.222],[u-v,low],[u+v,low],[x+a+.063,y-.222]],alpha*power);
  }
  rect(hot,u,low,z-.228,3.15-off*2.24,.077,.81*power);
}

let fixed;
export function stationFaces(state){
  fixed??=build();
  const faces=fixed.slice();
  light(faces,state.progress??0);
  scanner(faces,state);
  return faces;
}
