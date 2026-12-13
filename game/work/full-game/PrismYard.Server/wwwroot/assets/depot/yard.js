import {box, face, mesh, strut} from "./geometry.js";

export function makeTrack(){
  const t=mesh("embedded-track");
  for(const x of [-.76,.76]){
    // Black flangeway, oxidised web and the bright running edge are different widths.
    box(t,"tar",x,.007,0,.142,.014,4);
    box(t,"railWeb",x,.019,0,.095,.024,4);
    box(t,"railHead",x,.037,0,.057,.016,4);
    for(const z of [-1.42,.32])box(t,"millScale",x+.052,.018,z,.06,.013,.21);
  }
  return t;
}

export function makeApron() {
  const m=mesh("concrete-apron");
  // The floor sits just below the server's walk plane. Joint gaps reveal the sub-slab.
  face(m,"mortar",[[-17,-.048,-16],[-17,-.048,27],[17,-.048,27],[17,-.048,-16]]);
  for(let i=-4;i<4;i++)for(let j=-4;j<7;j++){
    const x=i*4, z=j*4, d=.014;
    face(m,"concrete",[[x+d,-.040,z+d],[x+d,-.040,z+4-d],[x+4-d,-.040,z+4-d],[x+4-d,-.040,z+d]]);
    if((i*19+j*7+1000)%8===0){
      const cx=x+2,cz=z+2;
      face(m,"concreteShade",[[cx-.56,-.032,cz-.25],[cx-.68,-.032,cz+.10],
        [cx+.19,-.032,cz+.36],[cx+.63,-.032,cz+.16],[cx+.34,-.032,cz-.16]]);
    }
  }
  for(const z of [-11.6,-4.1,3.1,11.2]){
    box(m,"basaltDark",2.14,-.021,z,.48,.036,.93);
    for(let i=0;i<7;i++)box(m,"steel",2.14,.002,z-.36+i*.12,.39,.016,.045);
  }
  return m;
}

export function makeSideBench(){
  const m=mesh("service-bench");
  box(m,"basaltDark",0,.12,0,3.02,.24,1.51);
  box(m,"steel",0,.86,0,2.97,1.26,1.49);
  for(const sign of [-1,1]){
    for(const x of [-.98,0,.98]){
      box(m,"lattice",x,.88,sign*.754,.94,1.11,.035);
      box(m,"zinc",x+.23,1.22,sign*.783,.21,.035,.043);
      for(let j=0;j<3;j++)box(m,"millScale",x,1.09-j*.065,sign*.777,.49,.020,.02);
    }
  }
  box(m,"pine",0,1.55,0,3.03,.10,1.52);
  return m;
}

export function makeSwitchCabinet(){
  const m=mesh("traction-cabinet");
  box(m,"basalt",0,.15,0,1.51,.30,2.01);
  box(m,"steel",0,1.31,0,1.49,2.02,1.99);
  for(const side of [-1,1]){
    box(m,"lattice",0,1.34,side*1.003,1.34,1.86,.038);
    box(m,"zinc",.43,1.21,side*1.035,.046,.21,.053);
    box(m,"tramIvory",-.37,1.70,side*1.032,.27,.16,.015);
    for(let k=0;k<4;k++)box(m,"millScale",0,1.89+k*.07,side*1.029,.98,.032,.021);
  }
  box(m,"zinc",0,2.36,0,1.53,.097,2.04);
  return m;
}

export function makeBoundaryRail(){
  const m=mesh("yard-guard");
  for(const x of [-1.40,1.40]){
    box(m,"basalt",x,.08,0,.23,.16,.23);
    box(m,"steel",x,.45,0,.07,.9,.07);
  }
  for(const y of [.49,.84])box(m,"steel",0,y,0,2.83,.045,.05);
  return m;
}

export function makeCanopy(){
  const m=mesh("maintenance-canopy");
  for(const x of [-7.17,7.17]){
    for(const z of [-3.50,3.50]){
      box(m,"basaltLight",x,.20,z,.56,.40,.56);
      box(m,"lattice",x,2.92,z,.16,5.5,.17);
      box(m,"steel",x,2.92,z-.08,.29,5.5,.044);
      strut(m,"steel",[x,4.66,z],[x-Math.sign(x)*.80,5.63,z],.10);
    }
    box(m,"lattice",x,5.66,0,.17,.22,7.42);
  }
  // An open ridge and two longitudinal skylight gaps break up the deep steel roof.
  for(const s of [-1,1]){
    for(const [a,b] of [[.20,3.95],[5.15,7.51]]){
      const ya=7.98-.311*a,yb=7.98-.311*b;
      const sheet=[[s*a,ya,-3.78],[s*a,ya,3.78],[s*b,yb,3.78],[s*b,yb,-3.78]];
      face(m,"zinc",s===1?sheet:[...sheet].reverse());
      const soffit=sheet.map(([x,y,z])=>[x,y-.065,z]);
      face(m,"steel",s===1?soffit.reverse():soffit);
      for(const z of [-3.80,3.80])strut(m,"zinc",[s*a,ya,z],[s*b,yb,z],.075);
    }
    for(const x of [1.52,3.91,5.17,6.6]){
      box(m,"steel",s*x,7.78-.311*x,0,.074,.11,7.48);
    }
  }
  return m;
}
