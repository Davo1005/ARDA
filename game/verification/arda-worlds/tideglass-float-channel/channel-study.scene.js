// Player-eye study for the gauge crossing, southwest of the float hall.
import {worldScene as works} from "/assets/worlds/tideglass-works/scene.js?original";
import {box,face,instance,mesh,solid,strut} from "/assets/depot/geometry.js";

const model=mesh("tideglass-twin-gauge-study");
const finishes={
  frame:"#455f64",stand:"#6b7971",oak:"#a58660",endGrain:"#8b704f",bolt:"#d2aa6d",
  enamel:"#eadcbb",scaleInk:"#334e55",lowMark:"#287c83",highMark:"#b4613d",
  water:"#739b9f",waterEdge:"#afd0cc",deep:"#547d84",light:"#bcded8",
  jade:"#36837a",seaGlass:"#5ea89b",glint:"#d9e6d0",amber:"#c58d4c",sunlit:"#e6b96e",rope:"#8b7250"
};
const materials=Object.fromEntries(Object.entries(finishes).map(([key,color])=>[key,{color}]));
const siteZ=-20.5, deckX=-26.1;
const tau=2*Math.PI;
const levels=[.60,1.10];
const samples=[{x:-29.15,level:0,glass:"jade",lit:"seaGlass"},{x:-23.05,level:1,glass:"amber",lit:"sunlit"}];
function slab(x,y,z,w,d,mat){
  face(model,mat,[[x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2]]);
}

function digit(character,x,y,z){
  const shapes={"0":"abcdef","1":"bc","6":"acdefg"};
  const segments={a:[0,.052,true],b:[.025,.026,false],c:[.025,-.026,false],
    d:[0,-.052,true],e:[-.025,-.026,false],f:[-.025,.026,false],g:[0,0,true]};
  for(const key of shapes[character]){
    const [u,v,across]=segments[key];
    box(model,"scaleInk",x+u,y+v,z,across?.045:.009,across?.009:.044,.005);
  }
}
function gauge(x,z){
  box(model,"frame",x,.86,z,.62,1.42,.083);
  box(model,"enamel",x,.86,z-.05,.59,1.36,.026);
  for(let cm=20;cm<=150;cm+=5){
    const major=cm%10===0,length=major?.13:.077;
    box(model,"scaleInk",x-.223+length/2,cm/100,z-.069,length,major?.014:.008,.009);
  }
  levels.forEach((level,index)=>{
    box(model,index?"highMark":"lowMark",x-.068,level,z-.074,.30,.024,.009);
    const label=String(Math.round(level*100));
    [...label].forEach((n,i)=>digit(n,x+.16+(i-(label.length-1)/2)*.062,level+.002,z-.079));
  });
}
function glassFloat(x,y,z,glass,lit){
  const radius=.365,meridians=18,parallels=12;
  const at=(lat,az,r=radius)=>[x+r*Math.cos(lat)*Math.cos(az),y+r*Math.sin(lat),z+r*Math.cos(lat)*Math.sin(az)];
  for(let i=0;i<meridians;i++)for(let j=0;j<parallels;j++){
    const a=tau*i/meridians,b=tau*(i+1)/meridians,lo=-Math.PI/2+Math.PI*j/parallels,hi=lo+Math.PI/parallels;
    const points=j===0?[at(lo,a),at(hi,b),at(hi,a)]:
      j===parallels-1?[at(lo,a),at(lo,b),at(hi,a)]:[at(lo,a),at(lo,b),at(hi,b),at(hi,a)];
    const material=(i===11||i===12)&&j>=7&&j<=9?"glint":(i+1)%6<2&&j>=6?lit:glass;
    face(model,material,points);
  }
  for(let i=0;i<meridians;i++){
    const a=tau*i/meridians,b=tau*(i+1)/meridians;
    strut(model,"bolt",at(0,a,radius+.004),at(0,b,radius+.004),.013);
  }
  for(let i=0;i<6;i++){
    for(let j=0;j<8;j++){
      const a=i*tau/6,lo=.05+j*.164;
      strut(model,"rope",at(lo,a,radius+.006),at(lo+.164,a,radius+.006),.011);
    }
  }
  box(model,"bolt",x,y+.359,z,.095,.060,.092);
}
function chamber(sample){
  const {x,level,glass,lit}=sample,y=levels[level],z=siteZ;
  box(model,"stand",x,.095,z,4.14,.19,2.24);
  // A low cutaway lip exposes the sight glass and water surface from the south.
  for(const s of [-1,1]){
    box(model,"stand",x+s*2.027,.62,z,.12,1.10,2.22);
    box(model,"oak",x+s*2.026,1.20,z,.145,.070,2.25);
  }
  box(model,"stand",x,.60,z+1.045,4.03,1.09,.14);
  box(model,"oak",x,1.17,z+1.045,4.11,.065,.145);
  box(model,"frame",x,.285,z-1.045,4.1,.22,.13);
  box(model,"deep",x,(y+.29)/2,z,3.92,y-.29,1.90);
  slab(x,y,z,3.96,1.95,"water");
  box(model,"waterEdge",x,y-.01,z-.959,3.90,.018,.026);
  const fx=x-.35,fz=z-.09;
  for(const r of [.448,.536]){
    for(let i=0;i<24;i++){
      const a=tau*i/24,b=tau*(i+1)/24;
      if(i%7===0)continue;
      const p=(t,spread)=>[fx+(r+spread)*Math.cos(t),y+.006,fz+(r+spread)*.89*Math.sin(t)];
      face(model,"waterEdge",[p(a,-.006),p(a,.006),p(b,.006),p(b,-.006)]);
    }
  }
  glassFloat(fx,y,fz,glass,lit);
  const gx=x+.79,gz=z-.926;
  gauge(gx,gz);
  box(model,"waterEdge",gx-.32,y,gz-.075,.18,.017,.013);
  for(const dx of [-1.84,1.84]){
    box(model,"frame",x+dx,.36,z-.992,.12,.68,.11);
    box(model,"bolt",x+dx,.49,z-1.056,.045,.045,.02);
  }
}
function crossing(){
  const plank=(a,b,heightA,heightB,material)=>{
    const x0=deckX-.81,x1=deckX+.81;
    const at=(x,z,y)=>[x,y,z];
    solid(model,material,[at(x0,a,heightA-.04),at(x1,a,heightA-.04),at(x1,a,heightA),at(x0,a,heightA),
      at(x0,b,heightB-.04),at(x1,b,heightB-.04),at(x1,b,heightB),at(x0,b,heightB)]);
  };
  for(const [start,end,h0,h1] of [[-23.2,-22,0,.24],[-22,-19,.24,.24],[-19,-17.8,.24,0]]){
    const n=Math.round((end-start)/.19);
    for(let i=0;i<n;i++){
      const a=(i+.026)/n,b=(i+.974)/n;
      plank(start+a*(end-start),start+b*(end-start),h0+a*(h1-h0),h0+b*(h1-h0),i%4?"oak":"endGrain");
    }
  }
  for(const x of [deckX-.74,deckX+.74])for(let i=0;i<10;i++)
    box(model,"bolt",x,.242,-21.82+i*.29,.025,.004,.025);
}
samples.forEach(chamber);
crossing();
export const worldScene={...works,materials:{...works.materials,...materials},
  meshes:[...works.meshes,model],instances:[...works.instances,instance(model.id,0,0,0)]};
