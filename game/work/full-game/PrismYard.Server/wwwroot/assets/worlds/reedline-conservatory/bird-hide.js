import {box, face, mesh, strut} from "../../depot/geometry.js";

const colours = {
  hideCedar:"#957453", hideSapwood:"#b49b73", hideWeathered:"#8f9780",
  hideDeckLight:"#aaa18a", hideDeckBrown:"#9d917a", hideSpruce:"#667967", hideBoard:"#738672", hideDark:"#394f48",
  hideBrass:"#c7a267", hideSteel:"#778786", hideTin:"#72837a",
  hidePaper:"#e9debd", hideShade:"#675a48"
};
export const hideMaterials=Object.fromEntries(Object.entries(colours).map(([id,color])=>[id,{color}]));

function plankRun(model,x0,x1,z0,z1,alongX,surface) {
  const w=x1-x0, d=z1-z0, count=Math.ceil((alongX?w:d)/.245);
  // Single top faces sit over a continuous dark edge. The boards are flush with the existing trail.
  box(model,"hideShade",(x0+x1)/2,surface-.055,(z0+z1)/2,w,.092,d);
  const finishes=["hideWeathered","hideDeckLight","hideWeathered","hideDeckBrown","hideDeckLight"];
  for(let i=0;i<count;i++) {
    const l=alongX?x0+w*i/count+.005:x0, r=alongX?x0+w*(i+1)/count-.005:x1;
    const n=alongX?z0:z0+d*i/count+.005, f=alongX?z1:z0+d*(i+1)/count-.005;
    face(model,finishes[(i*3)%finishes.length],[[l,surface,n],[l,surface,f],[r,surface,f],[r,surface,n]]);
  }
}

function walkways(m,southDoor,westDoor) {
  const left=southDoor.x-1.10,right=southDoor.x+1.10;
  // Turn east directly off the broad original deck and then north through the entrance.
  plankRun(m,4.90,right,31.70,33.90,true,-.030);
  plankRun(m,left,right,33.90,southDoor.z+.05,false,-.030);
  // The second branch extends the old deck's north end and turns back into the west door.
  plankRun(m,.90,3.10,36.5,40.02,false,-.030);
  plankRun(m,3.10,westDoor.x+.03,westDoor.z-1.10,westDoor.z+1.10,true,-.030);
  for(const [x,z,w,d] of [
    [(4.9+left)/2,33.90,left-4.9,.073],[(4.9+right)/2,31.7,right-4.9,.073],
    [right,(31.7+southDoor.z)/2,.073,southDoor.z-31.7],[.90,38.26,.073,3.52],
    [(westDoor.x+.90)/2,40.02,westDoor.x-.90,.073]
  ]) box(m,"hideSpruce",x,-.012,z,w,.055,d);
}

function timberWall(m,b,exterior,alongX) {
  const long=alongX?b.w:b.d, thick=alongX?b.d:b.w;
  const at=(u,y,d)=>alongX?[b.x+u,y,b.z+exterior*d]:[b.x+exterior*d,y,b.z+u];
  const part=(mat,u,y,d,w,h,t)=>box(m,mat,...at(u,y,d),alongX?w:t,h,alongX?t:w);
  part("hideDark",0,b.h/2,0,long,b.h,thick-.026);
  const boards=Math.ceil(long/.255), pitch=long/boards;
  for(let i=0;i<boards;i++) {
    const u=(i+.5)*pitch-long/2;
    part(i%5===2?"hideBoard":"hideSpruce",u,b.h/2,thick/2,pitch-.009,b.h,.045);
    part(i%4===1?"hideCedar":"hideSapwood",u,b.h/2,-thick/2,pitch-.009,b.h,.032);
  }
  for(const y of [.18,b.h-.17]) {
    part("hideDark",0,y,thick/2+.025,long,.091,.056);
    part("hideCedar",0,y,-thick/2-.024,long,.072,.062);
  }
}

const letters={
  A:["010","101","111","101","101"], D:["110","101","101","101","110"],
  E:["111","100","110","100","111"], H:["101","101","111","101","101"],
  I:["111","010","010","010","111"], K:["101","110","100","110","101"],
  L:["100","100","100","100","111"], W:["10001","10001","10101","11011","10001"]
};
function sign(m,word,at,pitch) {
  const width=[...word].reduce((total,ch)=>total+letters[ch][0].length+1,-1);
  let start=-width*pitch/2;
  for(const ch of word) {
    for(const [r,line] of letters[ch].entries()) for(const run of line.matchAll(/1+/g)) {
      const u=start+run.index*pitch,v=(2.5-r)*pitch,end=u+run[0].length*pitch;
      face(m,"hidePaper",[[u,v],[end,v],[end,v-pitch],[u,v-pitch]].map(([x,y])=>at(x,y)));
    }
    start+=(letters[ch][0].length+1)*pitch;
  }
}

function doorway(m,d) {
  const south=d.axis==="x", width=d.width;
  const at=(u,y,v)=>south?[d.x+u,y,d.z-v]:[d.x-v,y,d.z-u];
  const part=(mat,u,y,v,w,h,t)=>box(m,mat,...at(u,y,v),south?w:t,h,south?t:w);
  for(const side of [-1,1]) {
    const u=side*(width/2+.06);
    part("hideCedar",u,d.height/2,0,.119,d.height,.25);
    part("hideDark",u,.145,.014,.13,.29,.268);
    part("hideBrass",u,2.34,.132,.104,.037,.025);
  }
  part("hideDark",0,(d.height+2.85)/2,0,width+.25,2.85-d.height,.25);
  part("hideCedar",0,d.height+.051,.15,width+.30,.10,.071);
  for(const side of [-1,1]) {
    const h=d.height+.175;
    part("hideSpruce",0,h,side*.15,1.04,.255,.054);
    part("hideBrass",0,h+.106,side*.18,.96,.015,.015);
    sign(m,side===1?"HIDE":"WALK",(u,y)=>at(side*u,h+y,side*.187),.032);
  }
  part("hideCedar",0,-.008,0,width,.046,.30);
}

function tradeMark(m,x,z) {
  // A cream heron is cut into the painted face of the boardwalk entrance plaque.
  const at=(u,v,d=0)=>[x+u,1.60+v,z-d];
  box(m,"hideCedar",...at(0,0,.024),1.06,1.23,.095);
  box(m,"hideDark",...at(0,0,.086),.98,1.14,.05);
  for(const dy of [-.514,.514]) box(m,"hideBrass",...at(0,dy,.12),.884,.019,.012);
  const shape=(mat,p,depth)=>face(m,mat,p.map(([u,v])=>at(u,v,depth)));
  shape("hidePaper",[[-.36,-.10],[-.18,-.025],[.032,.087],[.143,.092],[.104,.015],[-.037,-.102],[-.19,-.14]],.12);
  shape("hidePaper",[[.013,.066],[.156,.195],[.096,.260],[.13,.341],[.233,.352],[.264,.310],[.202,.281],[.197,.204],[.112,.052]],.124);
  shape("hideBrass",[[.234,.348],[.414,.308],[.229,.303]],.126);
  for(const [x0,x1] of [[-.12,-.13],[-.048,-.018]]) strut(m,"hideBrass",at(x0,-.10,.13),at(x1,-.21,.13),.014);
  strut(m,"hideWeathered",at(-.25,-.215,.128),at(.07,-.215,.128),.018);
  sign(m,"HIDE",(u,y)=>at(u,-.354+y,.128),.035);
}

function shutters(m,b) {
  const west=b.x-b.w/2, east=b.x+b.w/2, z=b.z;
  box(m,"hideCedar",b.x,b.h-.044,z,b.w,.088,.236);
  // Four frames around three open apertures leave a single broad central view.
  const posts=[west+.092,b.x-1.64,b.x+1.64,east-.092];
  for(const x of posts) box(m,"hideCedar",x,1.925,z,.124,1.85,.18);
  box(m,"hideDark",b.x,2.79,z,b.w,.12,.20);
  for(let i=1;i<posts.length;i++) {
    const l=posts[i-1]+.077,r=posts[i]-.077;
    const panelZ=z+.07, far=panelZ+.595;
    // The lifted lids hinge at the header and slope out over the pool.
    const points=[[l,2.705,panelZ],[l,2.625,far],[r,2.625,far],[r,2.705,panelZ]];
    face(m,"hideBoard",points);
    face(m,"hideWeathered",points.map(([x,y,s])=>[x,y-.048,s]).reverse());
    box(m,"hideCedar",(l+r)/2,2.603,far,r-l,.048,.04);
    for(const x of [l+.072,r-.072]) {
      strut(m,"hideSteel",[x,2.46,z+.06],[x,2.636,far-.063],.025);
      box(m,"hideBrass",x,2.72,panelZ,.105,.034,.085);
    }
  }
  for(const x of [west+.54,east-.62]) {
    box(m,"hideSteel",x,1.10,z-.133,.089,.151,.035);
    box(m,"hideBrass",x,1.11,z-.17,.124,.023,.045);
  }
}

function roof(m,screen,eastWall,southZ) {
  const cx=screen.x, near=southZ-.45, far=screen.z+.54, half=screen.w/2+.36;
  const ridge=3.57,eave=2.85,cz=(near+far)/2;
  for(const side of [-1,1]) {
    const edge=cx+half*side;
    const top=[[edge,eave,near],[edge,eave,far],[cx,ridge,far],[cx,ridge,near]];
    face(m,"hideTin",side<0?top:top.reverse());
    face(m,"hideCedar",top.map(([x,y,z])=>[x,y-.065,z]).reverse());
    box(m,"hideDark",edge,eave-.036,cz,.087,.117,far-near);
    for(const z of [near+.025,near+1.62,cz,far-1.62,far-.025]){
      strut(m,"hideSteel",[edge,eave+.025,z],[cx,ridge+.025,z],.038);
      strut(m,"hideSapwood",[edge,eave-.115,z],[cx,ridge-.115,z],.098);
    }
    for(const z of [near+.05,far-.05]) strut(m,"hideDark",[edge,eave-.028,z],[cx,ridge-.028,z],.105);
  }
  box(m,"hideDark",cx,ridge+.02,cz,.157,.090,far-near+.035);
  // A king post carries each open gable. No solid infill closes the viewing end.
  for(const z of [southZ,screen.z]) {
    box(m,"hideCedar",cx,2.87,z,screen.w,.09,.115);
    box(m,"hideCedar",cx,3.15,z,.083,.57,.105);
    for(const side of [-1,1]) strut(m,"hideSapwood",[cx+side*1.44,2.90,z],[cx+side*.58,3.30,z],.068);
  }
  box(m,"hideSteel",eastWall.x+.152,1.52,screen.z-.40,.051,2.8,.064);
}

export function buildBirdHide(plan) {
  const m=mesh("reedline-boardwalk-bird-hide");
  const block=id=>plan.blocks.find(b=>b.id===id);
  const b=block("hide-pool-screen"), east=block("hide-east");
  const south=plan.doors.find(d=>d.id==="hide-boardwalk-door"),west=plan.doors.find(d=>d.id==="hide-garden-door");
  walkways(m,south,west);
  for(const w of plan.blocks.filter(b=>b.id.startsWith("hide-")&&b.kind==="wall")) {
    const alongX=w.w>w.d, sign=w.id==="hide-east"||w.id==="hide-pool-screen"?1:-1;
    timberWall(m,w,sign,alongX);
  }
  plankRun(m,b.x-b.w/2+.08,b.x+b.w/2-.08,south.z+.035,b.z-.065,false,.012);
  doorway(m,south);doorway(m,west);
  tradeMark(m,south.x-1.82,south.z-.14);
  shutters(m,b);
  roof(m,b,east,south.z);
  return m;
}
