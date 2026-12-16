// Preview beside the existing imprint hall in the native renderer.
import {worldScene as archive} from "/assets/worlds/salt-archive/scene.js?previous";
import {box,face,instance,mesh} from "/assets/depot/geometry.js";

const study=mesh("salt-core-section-study");
const tones={
  coreSlate:"#5b6261",coreBrass:"#bda576",corePaint:"#535959",coreCard:"#dfd3b8",
  coreMilk:"#f2e7d0",coreRose:"#dbbca9",coreClear:"#dbd3c2",coreSilt:"#a79585",
  coreRust:"#ad4f3d",coreAmber:"#ce9473",coreGrain:"#ebe0c9",coreCream:"#f6efdb"
};
const sampleXs=[3.5,6.6,9.7];
const sectionX=x=>(x-2.5)/8.2;
function markerHeight(t){
  return .57-.22*Math.cos(1.45*Math.PI*t)+.065*Math.sin(3*Math.PI*t);
}
function boundary(t,k){
  const seam=markerHeight(t);
  return [0,.095+.018*Math.sin(t*8),seam*.51,seam-.034,seam+.032,
          seam+.073,seam+(1-seam)*.52,1][k];
}
const beds=["coreSilt","coreMilk","coreRose","coreRust","coreAmber","coreClear","coreMilk"];

function tally(x,y,z,count,width){
  for(let i=0;i<count;i++)
    box(study,"coreBrass",x+width*(i-(count-1)/2),y,z,width*.40,width*2.6,.014);
}
function core(x,number){
  const z=22.9,r=.315,base=.658,height=1.32;
  box(study,"coreSlate",x,.22,z,.94,.44,.79);
  box(study,"coreBrass",x,.452,z,.87,.024,.72);
  box(study,"coreCard",x,.524,z,.82,.12,.68);
  box(study,"coreSlate",x,.621,z,.72,.074,.64);
  tally(x,.26,z-.407,number,.070);

  function point(dx,dz,k){return [x+dx,base+height*boundary(sectionX(x+dx),k),z+dz];}
  const segments=18;
  for(let k=0;k<beds.length;k++){
    // The sawn face samples the same depositional surfaces as the exposed round edge.
    for(let i=0;i<segments;i++){
      const l=-r+2*r*i/segments,h=-r+2*r*(i+1)/segments;
      face(study,beds[k],[point(l,0,k),point(l,0,k+1),point(h,0,k+1),point(h,0,k)]);
      const a=i*Math.PI/segments,b=(i+1)*Math.PI/segments;
      const at=(t,layer)=>point(r*Math.cos(t),r*Math.sin(t),layer);
      face(study,beds[k],[at(a,k),at(b,k),at(b,k+1),at(a,k+1)]);
    }
  }
  face(study,"coreCream",Array.from({length:segments+1},(_,i)=>point(r*Math.cos(i*Math.PI/segments),r*Math.sin(i*Math.PI/segments),7)));
  // Small angular cleavage marks remain within the pale halite bands.
  for(let i=0;i<16;i++){
    const dx=.22*Math.sin(i*2.43+number),t=sectionX(x+dx);
    const y=base+height*(boundary(t,6)+(.12+.74*((i*7)%19)/18)*(1-boundary(t,6)));
    const length=.014+.017*(i%3);
    face(study,"coreGrain",[[x+dx,y,z-.001],[x+dx+length,y+.006,z-.001],
      [x+dx+length+.013,y+.025,z-.001],[x+dx+.016,y+.018,z-.001]]);
  }
}
sampleXs.forEach((x,i)=>core(x,i+1));

function section(){
  const x=6.6,z=26.8,w=4.70,h=1.29,bottom=.855;
  for(const dx of [-2.34,2.34]){
    box(study,"coreSlate",x+dx,1.21,z,.18,2.42,.43);
    box(study,"coreBrass",x+dx,.08,z,.32,.16,.51);
  }
  box(study,"corePaint",x,1.48,z,5.22,1.89,.18);
  box(study,"coreCard",x,1.48,z-.102,5.10,1.78,.027);
  const at=(t,k)=>[x+(t-.5)*w,bottom+h*boundary(t,k),z-.122];
  for(let i=0;i<80;i++){
    const a=i/80,b=(i+1)/80;
    for(let k=0;k<beds.length;k++)
      face(study,beds[k],[at(a,k),at(a,k+1),at(b,k+1),at(b,k)]);
  }
  for(const [i,sampleX] of sampleXs.entries()){
    const cx=x+(sectionX(sampleX)-.5)*w;
    for(let dash=0;dash<11;dash++)
      box(study,"corePaint",cx,bottom+.055+dash*.12,z-.129,.013,.061,.008);
    tally(cx,.72,z-.148,i+1,.064);
  }
  for(let k=0;k<=10;k++)
    box(study,"corePaint",x-w/2-.075,bottom+h*k/10,z-.131,k%5?.065:.12,.012,.008);
}
section();
const materials=Object.fromEntries(Object.entries(tones).map(([name,color])=>[name,{color}]));
export const worldScene={...archive,materials:{...archive.materials,...materials},
  meshes:[...archive.meshes,study],instances:[...archive.instances,instance(study.id,0,0,0)]};
