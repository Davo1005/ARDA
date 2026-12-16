// Import this verification scene directly, or intercept the exact (query-free)
// /assets/worlds/cinder-library/scene.js request. The query loads the live base.
import {worldScene as library} from "/assets/worlds/cinder-library/scene.js?base-scene";
import {mesh,box,face,strut,instance} from "/assets/depot/geometry.js";

const m=mesh("cinder-endpaper-marbling-study");
const paints=["inkIndigo","inkMadder","inkIvory","inkTeal","inkGold"];
const materials={...library.materials,
  inkIndigo:{color:"#263f54"},inkMadder:{color:"#c45948"},inkIvory:{color:"#f1deb4"},
  inkTeal:{color:"#41867b"},inkGold:{color:"#c9954f"}
};
const tau=2*Math.PI;
const stops=[0,.183,.392,.506,.807,.873,1],tones=[0,1,2,3,4,0];
function curve(u,v){
  const phase=6.58*u+.230*Math.sin(tau*(.89*u+.24*v))+.52*v;
  const plume=Math.cos(tau*phase),split=Math.sin(tau*(1.47*u-.63*v));
  return v+Math.sin(Math.PI*v)*(.071*plume+.040*plume**3+.024*split);
}

// All sheets come from the same trough. Each rack carries the left and right
// half of the same comb pull. Keep the phase in vat coordinates across cuts.
function marbling(surface,lo,hi){
  const stepCount=Math.ceil((hi-lo)*62);
  for(let band=0;band<7;band++)for(let line=0;line<tones.length;line++){
    const v0=(band+stops[line])/7,v1=(band+stops[line+1])/7;
    for(let i=0;i<stepCount;i++){
      const a=i/stepCount,b=(i+1)/stepCount,ua=lo+(hi-lo)*a,ub=lo+(hi-lo)*b;
      face(m,paints[tones[line]],[surface(a,curve(ua,v0)),surface(a,curve(ua,v1)),
        surface(b,curve(ub,v1)),surface(b,curve(ub,v0))]);
    }
  }
}

const bathX=4.4,bathZ=22.2;
for(const dx of [-1.00,1.00])for(const dz of [-.40,.40]){
  box(m,"bindHeartwood",bathX+dx,.334,bathZ+dz,.11,.622,.11);
  box(m,"bindEndgrain",bathX+dx,.074,bathZ+dz,.139,.113,.139);
}
for(const dz of [-.42,.42]){
  box(m,"bindHeartwood",bathX,.315,bathZ+dz,2.12,.083,.07);
  box(m,"bindOak",bathX,.657,bathZ+dz,2.62,.126,.109);
}
box(m,"bindPitch",bathX,.714,bathZ,2.65,.108,1.25);
for(const side of [-1,1]){
  box(m,"bindBronze",bathX,.792,bathZ+side*.592,2.65,.096,.066);
  box(m,"bindBronze",bathX+side*1.287,.792,bathZ,.076,.096,1.13);
}
marbling((u,v)=>[bathX+(u-.5)*2.504,.774,bathZ+(v-.5)*1.126],0,1);
const combX=5.31;
strut(m,"bindEndgrain",[combX,.818,bathZ-.475],[combX-.09,.818,bathZ+.473],.061,.038);
strut(m,"bindHeartwood",[combX-.043,.803,bathZ],[5.66,.820,bathZ+.048],.092,.031);
for(let t=0;t<17;t++){
  const a=t/16,xx=combX-a*.09,zz=bathZ-.435+.877*a;
  strut(m,"bindBronze",[xx-.013,.81,zz],[xx-.217,.777,zz-.019],.016);
}

function hungPaper(x,z,lo,hi,variant){
  // Hanging stocks bow as a sheet. A faceted bottom edge stays lifted.
  const pt=(u,v,front=0)=>[x+1.17*(u-.5),.515+1.345*v+.023*Math.sin(tau*u)*Math.cos(v*Math.PI/2),
    z-.107+.052*Math.cos(tau*u+variant)*Math.sin((1-v)*1.72)-front];
  for(let i=0;i<12;i++)for(let j=0;j<7;j++){
    const a=i/12,b=(i+1)/12,c=j/7,d=(j+1)/7;
    face(m,"bindDeckle",[pt(a,c),pt(a,d),pt(b,d),pt(b,c)]);
  }
  marbling((u,v)=>pt(.033+.934*u,.031+.932*v,.014),lo,hi);
  for(const side of [-1,1]){
    const px=x+side*.425;
    strut(m,"bindPitch",[px,1.889,z-.103],[px,2.055,z-.017],.014);
    box(m,"bindOak",px,1.871,z-.113,.054,.119,.044);
    box(m,"bindBronze",px,1.899,z-.140,.056,.025,.014);
  }
}
function rack(x,z,w){
  for(const side of [-1,1]){
    box(m,"bindHeartwood",x+side*(w/2-.065),1.066,z,.108,2.13,.126);
    box(m,"bindOak",x+side*(w/2-.071),.068,z,.142,.136,.36);
  }
  box(m,"bindOak",x,2.107,z,w,.185,.109);
  for(const sign of [-1,1]){
    const center=x+sign*.71;
    hungPaper(center,z,sign===-1?0:.5,sign===-1?.5:1,sign===-1?0:.53);
    strut(m,"bindBronze",[center-.50,2.009,z-.035],[center+.50,2.009,z-.035],.025);
  }
}
rack(-.6,24.8,3.60);rack(4.1,26.6,3.50);
export const worldScene={...library,materials,meshes:[...library.meshes,m],
  instances:[...library.instances,instance(m.id,0,0,0)]};
