import {box,face,mesh,solid,strut} from "/assets/depot/geometry.js";

const palette={
  pilotPlank:"#ab8c68",pilotPale:"#b59c7b",pilotGrey:"#988e79",pilotHoney:"#ac906d",
  pilotJoist:"#76624e",pilotSawn:"#a18666",pilotEdge:"#a08a70",pilotIron:"#465350",
  pilotBolt:"#a3aaa0",pilotZinc:"#889b99",pilotSignal:"#ddba72",pilotFender:"#475253",
  pilotTar:"#3c4847",pilotRust:"#925c43",pilotInk:"#36595a",pilotLetter:"#e4d7b7"
};
export const landingShellMaterials=Object.fromEntries(Object.entries(palette).map(([k,color])=>[k,{color}]));

function surfaceGeometry(s) {
  const l=s.x-s.width/2,r=s.x+s.width/2,n=s.z-s.depth/2,f=s.z+s.depth/2;
  const y=(x,z)=>s.startY+(s.endY-s.startY)*(s.axis==="x"?(x-l)/s.width:(z-n)/s.depth);
  return {l,r,n,f,y};
}

function plank(m,material,l,r,n,f,y){
  const low=(x,z)=>[x,y(x,z)-.081,z],top=(x,z)=>[x,y(x,z),z];
  solid(m,material,[low(l,n),low(r,n),top(r,n),top(l,n),low(l,f),low(r,f),top(r,f),top(l,f)]);
}

function furnishSurface(m,s) {
  const {l,r,n,f,y}=surfaceGeometry(s),alongX=s.axis==="x",length=alongX?s.width:s.depth;
  const count=Math.ceil(length/.238),pace=length/count;
  plank(m,"pilotTar",l+.008,r-.008,n+.008,f-.008,(x,z)=>y(x,z)-.011);
  const colors=["pilotPlank","pilotPale","pilotGrey","pilotPlank","pilotHoney","pilotGrey"];
  for(let j=0;j<count;j++){
    const a=(alongX?l:n)+j*pace+(j===0?0:.003),b=(alongX?l:n)+(j+1)*pace-(j===count-1?0:.003);
    plank(m,colors[j%colors.length],alongX?a:l,alongX?b:r,alongX?n:a,alongX?f:b,y);
    for(const side of [-1,1]){
      const x=alongX?(a+b)/2:s.x+side*(s.width/2-.117),z=alongX?s.z+side*(s.depth/2-.117):(a+b)/2;
      box(m,"pilotIron",x,y(x,z)+.0015,z,.022,.003,.022);
    }
  }
  const at=(u,v,h)=>{const x=alongX?l+u:s.x+v,z=alongX?s.z+v:n+u;return [x,y(x,z)+h,z];};
  const wide=alongX?s.depth:s.width;
  for(const v of [-wide/2+.07,0,wide/2-.07]){
    strut(m,"pilotJoist",at(.012,v,-.145),at(length-.012,v,-.145),.112,.164);
  }
  for(const sign of [-1,1]){
    const v=sign*(wide/2-.039);
    strut(m,"pilotEdge",at(.03,v,-.061),at(length-.03,v,-.061),.075,.116);
  }
}

function guard(m,b,s) {
  const {l,r,n,f,y}=surfaceGeometry(s),alongX=b.w>b.d,length=alongX?b.w:b.d;
  const at=(u,h)=>{
    const x=b.x+(alongX?u:0),z=b.z+(alongX?0:u);
    return [x,y(Math.min(r,Math.max(l,x)),Math.min(f,Math.max(n,z)))+h,z];
  };
  const bays=Math.ceil(length/1.33);
  for(let i=0;i<=bays;i++){
    const u=(i/bays-.5)*(length-.063),bottom=at(u,-.027),point=at(u,.765);
    strut(m,"pilotIron",bottom,point,.055,.059);
    const sole=at(u,.023);
    box(m,"pilotBolt",...sole,alongX?.075:.065,.044,alongX?.065:.075);
  }
  strut(m,"pilotZinc",at(-length/2+.031,.765),at(length/2-.031,.765),.062,.064);
  strut(m,"pilotIron",at(-length/2+.031,.41),at(length/2-.031,.41),.026,.025);
}

const glyphs={P:["110","101","110","100","100"],I:["111","010","010","010","111"],
  L:["100","100","100","100","111"],O:["010","101","101","101","010"],T:["111","010","010","010","010"]};
function landingPlate(m,point){
  const rect=(k,l,r,b,t,d)=>face(m,k,[point(l,b,d),point(l,t,d),point(r,t,d),point(r,b,d)]);
  rect("pilotRust",-.34,.34,-.109,.109,.001);rect("pilotInk",-.315,.315,-.09,.09,.003);
  const unit=.029,x0=-.275;
  for(const [i,ch] of [..."PILOT"].entries()){
    glyphs[ch].forEach((row,j)=>{
      for(let k=0;k<row.length;k++)if(row[k]==="1"){
        const u=x0+(4*i+k)*unit,v=(2.5-j)*unit;
        rect("pilotLetter",u,u+unit,v-unit,v,.006);
      }
    });
  }
}

function threshold(m,x,z,y,width,alongX) {
  const point=(u,v)=>[x+(alongX?u:v),y,z+(alongX?v:u)];
  const cut=width/2;
  const top=[point(-cut,-.040),point(-cut,.040),point(cut,.040),point(cut,-.040)];
  face(m,"pilotZinc",alongX?top:top.reverse());
  for(const u of [-cut+.09,-cut+.22,cut-.22,cut-.09]){
    const bolt=point(u,0);
    box(m,"pilotIron",bolt[0],y+.001,bolt[2],.021,.002,.021);
  }
}

function quayFender(m,deck){
  const {l,r,n,y}=surfaceGeometry(deck),cy=y(deck.x,n);
  // Cantilevered timber knees carry a rubbing face outside the original stone quay.
  const front=-15.39;
  for(let x=l+.35;x<r-.07;x+=.96){
    strut(m,"pilotJoist",[x,cy-.142,n+.27],[x,cy-.142,front],.095,.141);
    strut(m,"pilotIron",[x,-.48,-15.015],[x,cy-.15,front],.064,.073);
  }
  box(m,"pilotJoist",deck.x,cy-.28,front,deck.width-.16,.40,.14);
  for(const x of [l+.75,r-.75]){
    box(m,"pilotFender",x,-.44,front-.12,.275,1.84,.16);
    box(m,"pilotTar",x,-.44,front-.212,.137,1.66,.037);
    for(const h of [.29,-1.12])box(m,"pilotBolt",x,h,front-.241,.076,.075,.026);
  }
}

export function buildLandingShell(study) {
  const m=mesh("harbor-pilot-landing-study"),runs=study.addedWalkSurfaces;
  for(const s of runs)furnishSurface(m,s);
  const main=runs.find(s=>s.id==="pilot-main-gangway"),deck=runs.find(s=>s.id==="pilot-landing-deck"),east=runs.find(s=>s.id==="pilot-east-return");
  for(const b of study.addedBlocks.filter(b=>b.kind==="rail")){
    guard(m,b,b.id.startsWith("pilot-gangway")?main:b.id.startsWith("pilot-return")?east:deck);
  }
  const northGuide=study.addedBlocks.find(b=>b.id==="pilot-gangway-east");
  const eastGuide=study.addedBlocks.find(b=>b.id==="pilot-return-north");
  // These enamel plates sit in the existing handrail lines. Their normals face approaching walkers.
  const ng=surfaceGeometry(main),eg=surfaceGeometry(east);
  landingPlate(m,(u,v,d)=>[northGuide.x-.034-d,.46+v,ng.f-.58-u]);
  landingPlate(m,(u,v,d)=>[eg.r-.55+u,.47+v,eastGuide.z-.034-d]);
  threshold(m,main.x,ng.n,main.startY+.002,main.width-.13,true);
  threshold(m,main.x,ng.f,main.endY+.002,main.width-.13,true);
  threshold(m,eg.l,east.z,east.startY+.002,east.depth-.13,false);
  threshold(m,eg.r,east.z,east.endY+.002,east.depth-.13,false);
  quayFender(m,deck);
  return m;
}
