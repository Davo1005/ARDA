import {box,face,mesh,strut} from "../../depot/geometry.js";

const tau=2*Math.PI;

const veloLetters={V:[[0,1,.45,0],[.45,0,.90,1]],E:[[.05,0,.05,1],[.05,0,.78,0],[.05,.5,.65,.5],[.05,1,.78,1],[.35,1.16,.65,1.36]],
    L:[[.06,1,.06,0],[.06,0,.78,0]],O:[[.06,.12,.06,.86],[.06,.86,.23,1],[.23,1,.68,1],[.68,1,.84,.86],[.84,.86,.84,.12],[.84,.12,.68,0],[.68,0,.23,0],[.23,0,.06,.12]]};

function workshopDirections(m) {
  // The west sign hangs from the existing iron market canopy. On the opposite
  // side, a matching enamel sign is bolted to the north market wall.
  for(const [x,y,z,front,turn] of [[-1.59,2.58,.65,-1,"right"],[12.78,1.91,7.32,1,"ahead-left"]]){
    const at=(u,v,d=0)=>[x-front*u,y+v,z+front*d];
    const poly=(mat,points,d)=>face(m,mat,points.map(([u,v])=>at(u,v,d)));
    const plate=(ink,u0,v0,u1,v1,d)=>poly(ink,[[u0,v0],[u0,v1],[u1,v1],[u1,v0]],d);
    const line=(ink,u,v,a,b,w,d)=>{
      const h=Math.hypot(a-u,b-v),ox=(v-b)*w/(2*h),oy=(a-u)*w/(2*h);
      poly(ink,[[u+ox,v+oy],[a+ox,b+oy],[a-ox,b-oy],[u-ox,v-oy]],d);
    };
    if(front<0){
      box(m,"darkIron",-1.49,3.46,z,2.52,.09,.11);
      for(const px of [-2.42,-.66])box(m,"iron",px,3.196,z,.045,.50,.055);
      strut(m,"darkIron",[-.36,3.08,z],[-1.03,3.44,z],.07);
    }
    box(m,"darkIron",x,y,z,2.51,.84,.077);
    plate("cream",-1.219,-.38,1.219,.38,.042);
    plate("cherry",-1.177,-.341,1.177,.341,.047);
    const d=.056;
    // Hand-painted step-through city bicycle with raised handlebar.
    for(const cx of [-.97,-.53]){
      for(let i=0;i<12;i++){
        const a=Math.PI*i/6,b=Math.PI*(i+1)/6;
        line("white",cx+.135*Math.cos(a),-.079+.135*Math.sin(a),cx+.135*Math.cos(b),-.079+.135*Math.sin(b),.024,d);
      }
    }
    const frame=[[-.97,-.079,-.84,.13],[-.84,.13,-.75,-.074],[-.75,-.074,-.97,-.079],[-.75,-.074,-.58,.133],[-.58,.133,-.53,-.079],[-.58,.133,-.61,.21],[-.61,.21,-.53,.22],[-.90,.15,-.79,.15]];
    for(const [u,v,a,b] of frame)line("white",u,v,a,b,.031,d);
    for(const [i,ch] of [..."VELO"].entries()){
      const cursor=-.30+i*.219;
      for(const [u,v,a,b] of veloLetters[ch])
        line("white",cursor+u*.17,-.126+v*.245,cursor+a*.17,-.126+b*.245,.030,d);
    }
    if(turn==="right"){
      plate("white",.61,-.049,.95,.049,d);
      poly("white",[[1.075,0],[.873,.165],[.873,-.165]],d+.002);
    } else {
      // Up the street (-Z), then turn left (+X) to the south-facing carriage arch.
      plate("white",.91,-.219,1.015,.147,d);
      plate("white",.731,.043,1.015,.147,d);
      poly("white",[[.567,.096],[.780,.249],[.780,-.056]],d+.002);
    }
    for(const u of [-1.135,1.135])for(const v of [-.293,.293])
      plate("brass",u-.013,v-.013,u+.013,v+.013,d);
  }
}



function carriageShell(m,layout) {
  for(const b of layout.blocks.filter(b=>b.id.startsWith("velo-")&&b.kind==="building"))
    box(m,"brick",b.x,b.h/2,b.z,b.w,b.h,b.d);
  box(m,"brick",22.15,4.18,7.58,3.36,3.64,.16);
  box(m,"brick",23.62,4.25,16.42,1.94,3.50,.16);
  box(m,"slate",22.15,6.12,12,6.34,.28,9.34);
  box(m,"courtStone",22.15,.01,12,5.99,.035,8.98);
  for(let i=0;i<10;i++)box(m,"granite",22.15,.029,7.72+i*.90,5.87,.004,.017);
  // Removable rubber grids carry salty wheels through the carriage arch.
  for(const z of [7.49,7.91,8.33]) {
    box(m,"darkIron",22.15,.040,z,2.65,.03,.405);
    for(let i=0;i<12;i++)box(m,"iron",20.96+i*.215,.057,z,.037,.006,.37);
  }
  for(const z of [7.80,10.53,13.26,16.14]) {
    box(m,"timberDark",22.15,3.26,z,5.87,.18,.16);
    for(const x of [19.42,24.88])
      strut(m,"timber",[x,2.62,z],[x+(x<22?.71:-.71),3.19,z],.111);
  }
  box(m,"timber",22.15,3.41,12,5.84,.10,8.65);
  for(const x of [20.6,23.75]){
    strut(m,"darkIron",[x,3.35,11.70],[x,2.79,11.70],.034);
    box(m,"enamel",x,2.745,11.7,.55,.087,.37);
    box(m,"warm",x,2.687,11.70,.45,.043,.30);
  }
  for(const z of [9.43,12.22,14.89]){
    box(m,"windowDark",24.96,2.55,z,.08,.93,2.04);
    for(const dz of [-.48,.48])box(m,"glassLight",24.905,2.54,z+dz,.041,.76,.86);
  }
  // Washable tongue-and-groove boards wrap the splash zone behind the lifted wheels.
  box(m,"sillStone",19.327,1.08,12.01,.034,1.96,8.59);
  for(let i=0;i<24;i++)
    box(m,"ashlar",19.347,1.08,7.91+i*.355,.008,1.96,.014);
  box(m,"canopyEdge",19.364,.17,12.01,.077,.20,8.60);
  box(m,"canopyEdge",19.364,2.09,12.01,.078,.068,8.60);
  box(m,"sillStone",20.12,1.08,16.316,1.55,1.96,.047);
  box(m,"canopyEdge",20.12,2.09,16.28,1.55,.068,.071);
  // Lettering sits on the inner face of the restored stone arch's fanlight.
  box(m,"canopyEdge",22.15,2.59,7.225,2.12,.32,.04);

  for(const [i,ch] of [..."VELO"].entries()){
    const left=21.41+i*.400;
    for(const [u,v,a,b] of veloLetters[ch])
      strut(m,"white",[left+u*.30,2.486+v*.183,7.194],[left+a*.30,2.486+b*.183,7.194],.026,.016);
  }
  for(const x of [22.65,24.59])box(m,"enamel",x,1.25,16.43,.10,2.50,.26);
  box(m,"enamel",23.62,2.52,16.43,2.04,.13,.26);
}

function ring(m,x,cy,cz,r,material,width,start=0,end=tau,segments=32){
  const at=a=>[x,cy+r*Math.sin(a),cz+r*Math.cos(a)];
  for(let i=0;i<segments;i++)
    strut(m,material,at(start+(end-start)*i/segments),at(start+(end-start)*(i+1)/segments),width);
}

function wheel(m,x,y,z,r) {
  ring(m,x,y,z,r,"darkIron",.065);
  ring(m,x,y,z,r-.038,"copperLight",.019);
  for(let i=0;i<16;i++){
    const a=tau*i/16,hubAngle=a+(i%2?1:-1)*.65;
    strut(m,"iron",[x+(i%2?.028:-.028),y+.038*Math.sin(hubAngle),z+.038*Math.cos(hubAngle)],
      [x,y+(r-.039)*Math.sin(a),z+(r-.039)*Math.cos(a)],.011);
  }
  box(m,"iron",x,y,z,.18,.079,.079);
}

function hangingWheel(m) {
  // The bracket projects into the market approach so either side reads from the lane.
  const x=19.91, y=2.62, z=6.49, radius=.41;
  box(m,"darkIron",x,3.02,7.39,.16,.74,.10);
  strut(m,"darkIron",[x,3.29,7.41],[x,3.29,z-.3],.065);
  strut(m,"iron",[x,2.82,7.36],[x,3.27,6.75],.048);
  for(const side of [-1,1]) {
    const offset=side*.21;
    strut(m,"brass",[x,3.27,z+offset],[x,y+Math.sqrt(radius*radius-offset*offset),z+offset],.026);
  }
  ring(m,x,y,z,radius,"brass",.062);
  ring(m,x,y,z,radius-.053,"enamel",.031);
  for(let i=0;i<12;i++) {
    const a=tau*i/12;
    strut(m,"cream",[x,y,z],[x,y+(radius-.05)*Math.sin(a),z+(radius-.05)*Math.cos(a)],.018);
  }
  box(m,"cherry",x,y,z,.11,.13,.13);
}

function yardDoor(m) {
  const x=23.62,z=16.5;
  // The stable door folds back against the brick. Its blue-green panels can be
  // seen from the repair floor while the entire central opening remains clear.
  const leaf=x-1.91;
  box(m,"enamel",leaf,1.17,z-.21,1.70,2.34,.11);
  box(m,"glassGreen",leaf,1.68,z-.277,1.42,1.00,.035);
  box(m,"canopyEdge",leaf,1.68,z-.31,.060,1.03,.045);
  box(m,"canopyEdge",leaf,1.67,z-.31,1.45,.060,.045);
  for(const side of [-1,1]) {
    box(m,"canopyEdge",leaf+side*.38,.57,z-.277,.61,.85,.035);
    box(m,"enamel",leaf+side*.38,.57,z-.305,.53,.76,.025);
  }
  box(m,"brass",leaf+.70,1.07,z-.32,.15,.045,.07);
  for(const side of [-1,1]) {
    const bx=x+side*.88;
    strut(m,"darkIron",[bx,2.52,z+.02],[bx,2.86,z+.66],.055);
  }
  // Shallow standing-seam canopy above the rear entrance.
  const awning=(xx,zz)=>[xx,2.99-(zz-z)*.19,zz];
  const points=[awning(x-1.23,z-.01),awning(x-1.23,z+.76),awning(x+1.23,z+.76),awning(x+1.23,z-.01)];
  face(m,"copper",points);
  face(m,"canopyEdge",points.slice().reverse().map(([px,py,pz])=>[px,py-.044,pz]));
  for(let i=0;i<5;i++) {
    const bx=x-1.18+i*.59;
    strut(m,"copperLight",awning(bx,z+.01),awning(bx,z+.76),.029);
  }
  box(m,"canopyEdge",x,2.79,z+.76,2.51,.115,.065);
  // Amber coach lamp on the jamb, visible on the way to the delivery yard.
  const lamp=x-1.27;
  box(m,"darkIron",lamp,2.30,z-.27,.20,.13,.18);
  box(m,"warm",lamp,2.19,z-.33,.17,.21,.16);
  box(m,"darkIron",lamp,2.06,z-.33,.21,.045,.20);
}

export function repairStand() {
  const m=mesh("montreal-mounted-commuter");
  const x=0,z=0;
  for(const [dx,dz] of [[-.39,-.6],[-.36,.61],[.40,.09]])
    strut(m,"darkIron",[x-.14,.195,z-.09],[x+dx,.065,z+dz],.086);
  strut(m,"iron",[x-.16,.096,z-.10],[x-.16,1.71,z-.10],.074);
  strut(m,"enamel",[x-.16,1.65,z-.10],[x+.136,1.65,z-.294],.102);
  box(m,"darkIron",x+.135,1.65,z-.293,.095,.076,.095);
  box(m,"darkIron",x-.12,.91,z-.1,.13,.11,.13);
  // A red winter commuter hangs with both wheels off the floor. The tubes are
  // independent from the spokes, crank, rack and fenders at oblique angles.
  const bx=x+.135;
  const back=[bx,.97,z-.61],front=[bx,.97,z+.66];
  const bottom=[bx,.91,z-.045],seat=[bx,1.53,z-.25],steer=[bx,1.57,z+.37];
  const tube=(a,b,c="commuterRed",w=.057)=>strut(m,c,a,b,w);
  wheel(m,...back,.325);wheel(m,...front,.325);
  tube(bottom,seat);tube(seat,steer);tube(steer,bottom);
  for(const side of [-1,1]) {
    const dropout=[bx+side*.071,back[1],back[2]];
    tube(dropout,seat,"commuterRed",.034);tube(dropout,bottom,"commuterRed",.034);
    tube([bx+side*.066,front[1],front[2]],steer,"commuterRed",.043);
  }
  tube(seat,[bx,1.70,z-.31],"iron",.044);
  box(m,"timberDark",bx,1.735,z-.32,.16,.055,.26);
  tube(steer,[bx,1.72,z+.33],"iron",.04);
  tube([bx-.20,1.755,z+.48],[bx,1.72,z+.33],"iron",.031);
  tube([bx,1.72,z+.33],[bx+.20,1.755,z+.48],"iron",.031);
  for(const side of [-1,1])tube([bx+side*.20,1.755,z+.48],[bx+side*.22,1.755,z+.54],"timberDark",.051);
  ring(m,bx+.068,.91,z-.045,.102,"iron",.022,0,tau,18);
  tube([bx+.078,.995,z-.085],[bx+.078,1.026,z-.604],"darkIron",.014);
  tube([bx+.078,.826,z-.085],[bx+.078,.915,z-.604],"darkIron",.015);
  tube([bx+.079,.91,z-.045],[bx+.079,.79,z+.066],"iron",.027);
  box(m,"darkIron",bx+.119,.79,z+.066,.12,.035,.075);
  for(const centre of [back,front])
    ring(m,bx,centre[1],centre[2],.38,"slate",.043,.14,Math.PI-.15,18);
  box(m,"iron",bx,1.392,z-.63,.18,.031,.45);
  for(const dz of [-.21,.19])tube(back,[bx,1.382,z-.63+dz],"iron",.022);
  box(m,"cream",bx,1.43,z+.56,.085,.084,.093);
  box(m,"warm",bx,1.43,z+.614,.067,.057,.016);
  // Ivory pump clipped below the top tube and a reflector on the rear rack.
  tube([bx+.035,1.45,z-.18],[bx+.035,1.49,z+.18],"linen",.041);
  box(m,"cherry",bx,1.38,z-.877,.105,.075,.028);
  return m;
}

function wheelBench(m) {
  const x=24.45,z=11.88;
  for(const dx of [-.38,.38])for(const dz of [-1.19,1.19])
    box(m,"enamel",x+dx,.43,z+dz,.085,.86,.085);
  box(m,"timber",x,.894,z,.98,.12,2.70);
  box(m,"darkIron",x,.997,z-.43,.41,.081,.68);
  wheel(m,x,1.43,z-.43,.288);
  for(const dx of [-.12,.12]){
    strut(m,"iron",[x+dx,.99,z-.68],[x+dx,1.43,z-.43],.047);
    strut(m,"iron",[x+dx,.99,z-.18],[x+dx,1.43,z-.43],.047);
  }
  box(m,"copperLight",24.93,1.76,12.62,.10,1.03,2.85);
  for(let i=0;i<6;i++){
    const gz=11.57+i*.38, y=1.87;
    box(m,"iron",24.86,y,gz,.13,.048,.043);
    strut(m,i%2===0?"darkIron":"timberDark",[24.804,y-.02,gz],[24.804,y-.27-i*.025,gz-.036],.044);
    const base=y-.27-i*.025;
    for(const side of [-1,1])strut(m,"iron",[24.80,base,gz-.036],[24.80,base-.09,gz-.036+side*.052],.035);
  }
  for(const [i,c] of ["wine","enamel","warm"].entries()){
    const bz=12.50+i*.23;
    box(m,c,24.51,1.076,bz,.14,.238,.14);
    box(m,"iron",24.51,1.206,bz,.105,.028,.105);
  }
}

function winterKit(m) {
  // A spare studded tire, a hanging lock and a snow shovel flank the bench.
  ring(m,19.42,1.95,14.05,.35,"darkIron",.073);
  for(let i=0;i<9;i++){
    const a=tau*i/9;box(m,"iron",19.46,1.95+.354*Math.sin(a),14.05+.354*Math.cos(a),.028,.025,.024);
  }
  for(const x of [19.397,19.445])ring(m,x,1.68,14.91,.16,"enamel",.025);
  box(m,"timberDark",20.11,.36,15.56,1.08,.68,.68);
  box(m,"slate",20.11,.73,15.56,1.12,.06,.72);
  strut(m,"timber",[19.58,.22,15.35],[19.58,1.60,15.65],.045);
  box(m,"iron",19.58,.23,15.35,.12,.34,.36);
  box(m,"enamel",19.58,1.65,15.66,.10,.10,.21);
}

export function winterCycleWorkshop(layout) {
  const m=mesh("montreal-atelier-du-velo");
  carriageShell(m,layout);
  workshopDirections(m);
  hangingWheel(m);
  yardDoor(m);
  wheelBench(m);
  winterKit(m);
  return m;
}
