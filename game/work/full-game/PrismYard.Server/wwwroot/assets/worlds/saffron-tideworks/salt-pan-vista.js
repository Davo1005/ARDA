import {box, face, mesh, strut} from "../../depot/geometry.js";

export const saltPanVistaMaterials={
  sluiceIron:{color:"#324c50"},sluiceSeaGreen:{color:"#45756e"},sluiceIronLight:{color:"#6b8980"},
  sluiceBrass:{color:"#c29048"},sluiceOchre:{color:"#c98c3a"},sluiceBolt:{color:"#d7c17f"},
  sluiceTimber:{color:"#655448"},sluiceWetWood:{color:"#425858"},sluiceMud:{color:"#ab9b7d"},
  sluiceSaltShade:{color:"#c7c4ad"},sluiceSalt:{color:"#e5dfc7"},sluiceCrust:{color:"#f3e8d0"},
  sluiceMineral:{color:"#cfb5a0"},sluiceWash:{color:"#baceba"},sluiceRipple:{color:"#deebd8"}
};
const tau=2*Math.PI;

function panEdges(m) {
  // The beds narrow slightly to the north in estuary.js. The soft, shallow
  // deposits follow their actual banks and leave both ramp landings dry.
  for(let n=0;n<8;n++){
    const west=-46+n*3.12,south=-38+(n%3)*3,north=32+(n%4)*2;
    const edge=z=>west-.50*(z-south)/(north-south);
    for(const [z0,z1] of [[south+1,-14.13],[-9.87,Math.min(north-1,19+n*.7)]]){
      const N=Math.ceil((z1-z0)/.76);
      let last;
      for(let i=0;i<=N;i++){
        const z=z0+(z1-z0)*i/N, drift=.045*Math.sin(z*1.97+n)+.04*Math.cos(z*.81+n*2);
        const x=edge(z)+drift,wide=.12+.068*(1+Math.sin(z*2.4+n));
        const row=[[x-.21,-.042,z],[x-.11,.018,z],[x,.045,z],[x+wide,.003,z],[x+wide+.084,-.037,z]];
        if(last)for(let j=0;j<4;j++){
          const mat=j===0?"sluiceMud":j===1?"sluiceSaltShade":j===2?(i%7===3?"sluiceCrust":"sluiceSalt"):"sluiceMineral";
          face(m,mat,[last[j],row[j],row[j+1],last[j+1]]);
        }
        last=row;
      }
    }
    // Short salt tongues and highlights leave plenty of unbroken reflecting water.
    for(let j=0;j<12;j++){
      const z=south+2.7+j*4.12+(n%3)*.26;
      if(z>-14.3&&z<-9.7)continue;
      const x=edge(z)+.14,a=.17+.11*((3*j+n)%5),w=.21+(j%3)*.13;
      face(m,j%3?"sluiceSaltShade":"sluiceCrust",[[x,-.019,z-.26],[x+a*.5,-.019,z-.14],
        [x+a,-.019,z+.03],[x+a*.39,-.019,z+.007],[x+.06,-.019,z+w]]);
      const rx=x+1.44+.24*Math.sin(j+n);
      face(m,j%4?"sluiceWash":"sluiceRipple",[[rx-.54,-.017,z+.47],[rx-.24,-.017,z+.52],
        [rx+.48,-.017,z+.63],[rx+.29,-.017,z+.55]]);
    }
  }
}

function wheel(m) {
  // Standing on the pier, the operator sees the handwheel edge-on from the
  // catwalk and face-on from shore. The shaft passes into the lifting gear.
  const px=-51.64,cz=-12.15,cy=3.82;
  const pt=(r,a,x)=>[x,cy+r*Math.sin(a),cz+r*Math.cos(a)];
  function rim(material,r0,r1,x0,x1,n=48) {
    for(let i=0;i<n;i++){
      const a=tau*i/n,b=tau*(i+1)/n;
      face(m,material,[pt(r0,a,x1),pt(r0,b,x1),pt(r1,b,x1),pt(r1,a,x1)]);
      face(m,material,[pt(r0,a,x0),pt(r1,a,x0),pt(r1,b,x0),pt(r0,b,x0)]);
      face(m,material,[pt(r1,a,x0),pt(r1,a,x1),pt(r1,b,x1),pt(r1,b,x0)]);
      face(m,material,[pt(r0,a,x0),pt(r0,b,x0),pt(r0,b,x1),pt(r0,a,x1)]);
    }
  }
  box(m,"sluiceIron",-52.37,3.91,cz,.62,1.21,.59);
  box(m,"sluiceSeaGreen",-52.34,4.36,cz,.65,.16,.77);
  for(const z of [cz-.32,cz+.32]){
    strut(m,"sluiceIron",[-52.82,2.61,z],[-51.99,3.89,z],.142);
  }
  strut(m,"sluiceBrass",[-52.48,cy,cz],[px+.13,cy,cz],.18);
  rim("sluiceIron",.92,1.12,px-.105,px+.062,64);
  rim("sluiceOchre",.976,1.103,px+.062,px+.096,64);
  rim("sluiceBrass",.18,.28,px-.065,px+.11,28);
  for(let i=0;i<8;i++){
    const a=i*tau/8;
    const start=pt(.15,a,px),elbow=pt(.53,a+.089,px+.036),end=pt(1.015,a+.025,px+.03);
    strut(m,"sluiceSeaGreen",start,elbow,.108,.10);
    strut(m,"sluiceSeaGreen",elbow,end,.09,.09);
    strut(m,"sluiceBolt",pt(1.03,a+.025,px+.10),pt(1.03,a+.025,px+.12),.049);
  }
  rim("sluiceBolt",.055,.178,px+.067,px+.125,20);
  // The projecting handle breaks the even silhouette of the spokes.
  const grip=tau*.093;
  strut(m,"sluiceBrass",pt(.82,grip,px+.07),pt(.82,grip,px+.36),.079);
  strut(m,"sluiceTimber",pt(.82,grip,px+.19),pt(.82,grip,px+.35),.10);
  const crank=pt(.82,grip,px+.072);
  strut(m,"sluiceSeaGreen",pt(.25,grip,px+.062),crank,.082);
  // An arched range plate makes the wheel stand out against the open gate.
  for(let i=0;i<20;i++){
    const a=(i-2)*Math.PI/16,b=(i-1)*Math.PI/16;
    face(m,"sluiceSeaGreen",[pt(1.18,a,px-.155),pt(1.37,a,px-.155),pt(1.37,b,px-.155),pt(1.18,b,px-.155)]);
    if(i%2===0)strut(m,"sluiceBolt",pt(1.205,a,px-.135),pt(1.305,a,px-.135),.033);
  }
}

function gateLeaves(m){
  // Each pair of stone columns belongs to an existing eight-metre sluice.
  // Deliberately staggered lower edges leave three visible outlet heights.
  for(const [z,foot] of [[-24.30,.22],[-16.20,.88],[-8.10,.49],[0,.17],[8.10,.65]]){
    const x=-52.55,h=2.12;
    for(let i=0;i<7;i++){
      const cy=foot+(i+.5)*h/7;
      box(m,i===0?"sluiceWetWood":i%3?"sluiceTimber":"oldWood",x,cy,z,.22,h/7-.018,6.58);
    }
    for(const sign of [-1,1]){
      const q=z+sign*2.08;
      box(m,"sluiceSeaGreen",x+.172,foot+h*.5,q,.093,h+.15,.154);
      strut(m,"sluiceIronLight",[x+.201,foot+.13,z+sign*.19],[x+.201,foot+h-.16,q],.088);
      for(const cy of [foot+.27,foot+h-.22])box(m,"sluiceBolt",x+.238,cy,q,.035,.075,.072);
    }
    box(m,"sluiceSeaGreen",x+.024,foot+h,z,.38,.115,6.71);
    for(const u of [-2.65,-.96,1.05,2.57]){
      const mZ=z+u,L=.21+.37*Math.abs(Math.sin(mZ));
      face(m,"sluiceSaltShade",[[x+.114,foot+.08,mZ-L],[x+.114,foot+.105,mZ+L],[x+.114,foot+.16,mZ+L*.45],[x+.114,foot+.145,mZ-L*.6]]);
    }
    // A narrow vertical stem with widely spaced visible thread collars.
    box(m,"sluiceIronLight",x+.28,(4.46+foot+h)/2,z,.094,4.46-foot-h,.094);
    for(let y=foot+h+.16;y<4.42;y+=.22)box(m,"sluiceBrass",x+.28,y,z,.117,.026,.117);
    box(m,"sluiceSeaGreen",x+.22,4.45,z,.39,.16,.48);
    for(let i=0;i<4;i++){
      const u=z-2.75+i*1.74;
      face(m,"sluiceRipple",[[x+.27,-.408,u-.30],[x+.81,-.408,u-.04],[x+1.13,-.408,u+.36],[x+.63,-.408,u+.24]]);
    }
  }
  box(m,"sluiceIron",-53.08,2.39,-8.1,.85,.19,40.4);
  for(let i=0;i<11;i++){
    const z=-28.15+i*4;
    box(m,"sluiceSeaGreen",-53.41,2.96,z,.078,1.06,.076);
  }
  box(m,"sluiceIronLight",-53.41,3.46,-8.15,.084,.074,40.11);
}

function saltWindrow(m,x,z,rx,rz,h,seed){
  const n=17,rings=[];
  for(const [scale,level] of [[1,-.40],[.84,.06],[.49,h*.52],[.13,h]]){
    const ring=[];
    for(let i=0;i<n;i++){
      const a=tau*i/n,k=1+.085*Math.sin(3*a+seed)+.069*Math.cos(5*a-seed);
      ring.push([x+scale*rx*k*Math.cos(a)-.17*level,level+(scale<.99?.073*Math.sin(2*a+seed):0),z+scale*rz*k*Math.sin(a)]);
    }
    rings.push(ring);
  }
  for(let j=1;j<rings.length;j++)for(let i=0;i<n;i++){
    const k=(i+1)%n,mat=j===1?"sluiceMud":i<5?"sluiceCrust":i<11?"sluiceSaltShade":"sluiceSalt";
    face(m,mat,[rings[j-1][i],rings[j][i],rings[j][k],rings[j-1][k]]);
  }
  face(m,"sluiceCrust",rings.at(-1).slice().reverse());
}

export function buildSaltPanVista(){
  const m=mesh("saffron-west-salt-pan-vista");
  panEdges(m);gateLeaves(m);wheel(m);
  for(const [x,z,rx,rz,h,seed] of [[-49.93,-21.3,1.37,3.42,.99,.3],[-50.15,-25.2,1.40,2.72,.75,2],
    [-49.84,-2.8,1.36,2.72,.91,1.3],[-50.23,1.08,1.12,1.85,.65,4.25],[-57.3,-28.65,2.4,4.4,1.55,2.4]]){
    saltWindrow(m,x,z,rx,rz,h,seed);
  }
  return m;
}
