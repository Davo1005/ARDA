import {box, face, mesh, strut} from "../../depot/geometry.js";

function bench(model, x, z) {
  for(const along of [-.88,.88]) {
    for(const across of [-.22,.22]) {
      box(model,"bracket",x+across,.24,z+along,.07,.43,.075);
      box(model,"postEdge",x+across,.031,z+along,.13,.059,.13);
    }
    strut(model,"bracket",[x-.18,.45,z+along],[x-.36,.89,z+along],.065);
  }
  for(let i=0;i<5;i++)box(model,"woodSeat",x-.23+i*.115,.46,z,.097,.075,2.28);
  for(let i=0;i<3;i++)box(model,"woodSeat",x-.29-i*.034,.64+i*.124,z,.059,.097,2.28);
}

function caseOnPlatform(model,x,z,width,height,depth) {
  box(model,"caseLeather",x,height/2+.015,z,width,height,depth);
  for(const dx of [-.29,.29]) {
    box(model,"brass",x+dx*width,height/2+.018,z,.025,height+.01,depth+.015);
  }
  const y=height+.035;
  for(const dx of [-.069,.069]) box(model,"rubber",x+dx,y+.025,z,.018,.072,.028);
  box(model,"rubber",x,y+.061,z,.145,.022,.028);
}

function clock(model) {
  const x=-4.05,y=3.04,z=-3.6, radius=.67;
  strut(model,"bracket",[-7.54,3.89,z],[x,3.89,z],.12);
  strut(model,"postEdge",[-6.63,3.89,z],[-7.53,3.19,z],.065);
  box(model,"brass",x,3.76,z,.11,.32,.09);
  for(let i=0;i<48;i++) {
    const at=(index,r,depth)=>[x+r*Math.sin(index*Math.PI/24),y+r*Math.cos(index*Math.PI/24),z+depth];
    face(model,"brass",[at(i,radius,-.09),at(i+1,radius,-.09),at(i+1,radius-.055,-.10),at(i,radius-.055,-.10)]);
    face(model,"enamel",[at(i,radius,0),at(i+1,radius,0),at(i+1,radius,-.09),at(i,radius,-.09)]);
    face(model,"clockFace",[[x,y,z-.098],at(i,radius-.055,-.098),at(i+1,radius-.055,-.098)]);
    if(i%4===0)strut(model,"bracket",at(i,.44,-.111),at(i,.54,-.111),.027);
  }
  strut(model,"bracket",[x-.21,y+.19,z-.132],[x+.035,y-.035,z-.132],.045);
  strut(model,"bracket",[x-.033,y-.023,z-.139],[x+.37,y+.23,z-.139],.028);
}

function farConcourse(model) {
  // The east wing and the arches beyond the waiting room frame the track.
  const front=32.3;
  for(const x of [6.3,11.3]) {
    box(model,"dusk",x,2.34,front+.39,4.84,4.68,.83);
    box(model,"archShade",x,1.77,front-.06,3.7,3.54,.16);
    box(model,"brass",x,2.61,front-.16,3.42,.055,.09);
    for(const dx of [-.99,0,.99])box(model,"postEdge",x+dx,1.73,front-.16,.064,3.34,.085);
    for(const dx of [-2.25,2.25]){
      box(model,"tuff",x+dx,2.05,front-.19,.45,4.05,.65);
      box(model,"apricot",x+dx,3.96,front-.21,.66,.22,.78);
    }
  }
  {
    const wing=8.8;
    box(model,"tuff",wing,4.38,front-.26,10,.58,.66);
    box(model,"sill",wing,4.72,front-.26,10.3,.12,.83);
    const x=6.8;
    box(model,"tuff",x,5.66,front+.42,3.32,1.88,2.35);
    box(model,"roof",x,6.64,front+.42,3.60,.16,2.6);
    for(const dx of [-.94,0,.94])box(model,"archShade",x+dx,5.61,front-.78,.41,.93,.10);
  }
  for(const z of [40.3,44.3,48.3]) {
    const center=-1, y=2.45, rad=4.55, edge=.39;
    for(const side of [-1,1])box(model,"tuff",center+side*(rad+edge/2),y/2,z,edge,y,.42);
    for(let i=0;i<21;i++) {
      const p=(index,r,depth)=>[center+r*Math.cos(index*Math.PI/21),
        y+r*Math.sin(index*Math.PI/21),z+depth];
      face(model,i%4===0?"apricot":"tuff",[p(i,rad,-.23),p(i+1,rad,-.23),
        p(i+1,rad+edge,-.23),p(i,rad+edge,-.23)]);
      face(model,"dusk",[p(i,rad,-.23),p(i+1,rad,-.23),p(i+1,rad,.25),p(i,rad,.25)]);
    }
  }
  for(const side of [-1,1]){
    box(model,"postEdge",-1+side*4.68,2.44,44.4,.09,.11,8.6);
    box(model,"apricot",-1+side*4.84,.15,44.4,.63,.28,8.75);
  }
  box(model,"slabWarm",-1,-.037,34.2,10.0,.06,18.5);
  for(const z of [27,30,33,36,39])box(model,"sill",-1,.001,z,9.5,.009,.053);
  // Low lights recede past the walkable platform. The wires dip between masts.
  for(const x of [-3.5,2.1]) {
    for(const z of (x<0?[25.5,47.7,58.8,69.9]:[25.5,36.6,47.7,58.8,69.9])) {
      box(model,"postEdge",x,1.45,z,.095,2.9,.095);
      box(model,"brass",x,2.96,z,.31,.12,.27);
      box(model,"lampGlass",x,2.85,z,.22,.12,.18);
    }
  }
  for(const z of [24,35.5,47,58.5]) {
    box(model,"postEdge",11.4,3.3,z,.17,7.35,.16);
    strut(model,"bracket",[11.4,6.44,z],[6.7,6.44,z],.082);
    strut(model,"postEdge",[11.4,5.39,z],[8.8,6.44,z],.068);
    strut(model,"bracket",[7.05,6.41,z],[7.05,6.02,z+5.75],.034);
    strut(model,"bracket",[7.05,6.02,z+5.75],[7.05,6.41,z+11.5],.034);
  }
}

function portersCart(model,x,z) {
  box(model,"bracket",x,.29,z,.84,.16,1.5);
  for(const off of [-.35,.35]) {
    for(const end of [-.58,.58])box(model,"rubber",x+off,.12,z+end,.12,.19,.21);
    strut(model,"postEdge",[x+off,.29,z+.60],[x+off,.94,z+.78],.048);
  }
  strut(model,"brass",[x-.35,.94,z+.78],[x+.35,.94,z+.78],.058);
  box(model,"caseLeather",x,.60,z-.19,.72,.48,.66);
  for(const dx of [-.24,.24])box(model,"brass",x+dx,.60,z-.19,.026,.49,.67);
  box(model,"woodSeat",x-.05,.99,z-.21,.55,.30,.42);
  for(const dx of [-.17,.17])box(model,"rubber",x-.05+dx,.99,z-.21,.016,.31,.43);
}

export function platformDetails() {
  const model=mesh("platform-clock-benches-and-concourse");
  clock(model);
  // Use the arcade bays between the columns. The central strip carries
  // the raised crossing and both ground approaches, including the cart end.
  for(const z of [-12.8,-5.4,6.1,14.2])bench(model,-7.64,z);
  caseOnPlatform(model,-7.44,-8.1,.80,.53,.35);
  caseOnPlatform(model,-7.83,-7.62,.47,.59,.26);
  portersCart(model,-7.61,2.15);
  farConcourse(model);
  return model;
}
