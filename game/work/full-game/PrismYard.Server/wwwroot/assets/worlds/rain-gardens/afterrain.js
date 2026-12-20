import {seedSites,underleafFaces} from "./underleaf.js";
import {flowerHead,flowerAt,pollinationFaces} from "./sunshower.js";
import {box,face,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const navy=[10,31,49],iron=[39,60,69],brass=[213,124,49],sun=[255,191,73],cream=[255,239,185];
const teal=[13,101,109],water=[46,211,245],mist=[191,254,255],red=[225,58,43],rust=[109,36,37];
const moss=[34,125,69],lime=[172,233,91],jade=[34,178,109],pink=[246,70,124],wine=[157,31,72],blush=[255,173,172];
const ease=u=>u<=0?0:u>=1?1:u*u*(3-2*u);
const tau=Math.PI*2;

// The survey station has locked a single outlet. The hand pump can send
// collected rain around it without changing the station's inventory.
function valve(m,stage,t){
  const p=panel(m,([x,y,z])=>[-12+x,y,10.574-z],-1);
  const good=stage==="fill", bad=stage==="vent";
  const angle=good?ease(t/1.13)*tau*.42:bad?-Math.sin(Math.PI*ease(t/1.24))*1.14:0;
  const pressure=good?ease((t-.26)/1.1):bad?.14*Math.sin(12*t)*(1-ease(t/1.24)):0;
  // A second face on the gauge carries a mechanical needle. Cover only
  // the printed dial and spoke area while the visitor operates the pump.
  p.disk(cream,0,1.152,.029,.266,28);
  for(let i=-6;i<=6;i++){
    const a=i*.35,x=Math.sin(a),y=Math.cos(a);
    p.brace(i>=3?teal:i<=-3?red:iron,x*.168,1.152+y*.168,x*.242,1.152+y*.242,.022,.033);
  }
  const a=-1.48+pressure*3.12;
  p.brace(red,0,1.152,.205*Math.sin(a),1.152+.205*Math.cos(a),.028,.038);
  p.disk(navy,0,1.152,.041,.043);
  p.disk(brass,0,1.152,.044,.024);
  p.rect(iron,0,1.004,.047,.207,.059);
  for(let j=0;j<3;j++)p.rect(pressure>(j+1)*.3?water:bad?red:navy,(j-1)*.058,1.004,.05,.039,.04);
  p.disk(navy,0,.593,.022,.234,24);
  p.band(rust,0,.593,.238,.168,.025,.064,24);
  p.band(red,0,.593,.221,.178,.06,.072,24);
  for(let i=0;i<3;i++){
    const v=angle+i*tau/3,x=Math.sin(v),y=Math.cos(v);
    p.brace(red,0,.593,.19*x,.593+.19*y,.046,.07);
    p.disk(i===0?cream:brass,.198*x,.593+.198*y,.077,.023,7);
  }
  p.disk(iron,0,.593,.077,.071);
  p.disk(sun,0,.593,.081,.053,6);
  p.brace(navy,-.031*Math.sin(angle),.593-.031*Math.cos(angle),.031*Math.sin(angle),.593+.031*Math.cos(angle),.013,.084);
  // The arrow faces right when viewed from the aisle.
  p.brace(sun,-.117,.846,.071,.846,.022,.088);
  p.patch(sun,[[.068,.89,.09],[.143,.846,.09],[.068,.802,.09]]);
  for(const s of [-1,1]){
    for(let j=0;j<3;j++){
      const y=.729+j*.03;
      p.rect(pressure>(j+1)*.3 ? mist : bad ? red : teal,s*.743,y,.041,.077,.013);
    }
    p.rect(navy,s*.408,1.12,.033,.078,.461);
    p.rect(good?water:bad?red:teal,s*.408,.93+.19*pressure,.035,.054,.046+.38*pressure);
    for(let i=0;i<5;i++)p.rect(cream,s*.427,.94+i*.09,.04,.022,.009);
  }
}

function flower(p,x,h,r,lean,phase){
  const y=1.98+h;
  p.brace(moss,x,1.94,x+lean,y,.019,.026);
  for(const k of [-1,1]){
    const v=1.98+h*(k>0?.48:.26),u=x+lean*(k>0?.48:.26);
    const tip=[u+.171*k,v+.109,.034];
    p.patch(jade,[[u,v,.027],tip,[u+.083*k,v+.121,.03]]);
    p.patch(lime,[[u,v,.027],[u+.104*k,v+.029,.029],tip]);
  }
  for(let i=0;i<8;i++){
    const a=tau*i/8+.33+phase;
    const at=(u,v,d)=>[x+lean+r*(u*Math.cos(a)-v*Math.sin(a)),y+r*(v*Math.cos(a)+u*Math.sin(a)),d];
    p.patch(i%3?pink:wine,[at(.093,0,.041),at(.86,-.335,.064),at(1,.19,.07),at(.47,.21,.058)]);
    p.patch(blush,[at(.27,0,.053),at(.79,-.22,.067),at(.94,.025,.072)]);
  }
  p.disk(sun,x+lean,y,.077,r*.32,10);
  p.disk(cream,x+lean-.009,y+.006,.079,r*.14,6);
}

function nursery(m,t,stage){
  // Mount the manifold on the existing planter. All spray and petals are
  // drawn in world coordinates and share the normal depth test.
  const p=panel(m,([x,y,z])=>[-5.5+x,y,11.16+z],1);
  const clock=stage==="bloom"?4.4:t;
  const growth=ease((clock-1.2)/2.8);
  box(m,navy,-5.5,1.917,11,2.86,.132,.523);
  p.rect(teal,0,1.92,.107,2.72,.087);
  p.rect(sun,0,1.964,.111,2.78,.018);
  for(let k=-1;k<=1;k++)p.rect(cream,k*.069,1.916,.113,.023,.056);
  for(const s of [-1,1]){
    const x=-5.5+s*1.253;
    strut(m,brass,[x,1.858,11.19],[x,2.664,11.19],.084);
    strut(m,brass,[x,2.637,11.19],[x-.176*s,2.637,11.19],.085);
    for(const y of [2.056,2.544]){
      p.rect(iron,s*1.253,y,.082,.164,.08);
      p.rect(sun,s*1.253,y,.086,.151,.024);
    }
    p.rect(navy,s*1.072,2.637,.082,.111,.139);
    p.rect(cream,s*1.057,2.637,.087,.037,.124);
    // Drops leave each nozzle horizontally and accelerate down to the soil.
    for(let j=0;j<22;j++){
      const age=(clock*.94+j/22)%1;
      if(clock*.94<age)continue;
      const at=u=>[s*(1.012-u*(.59+.11*(j%5))),2.637+.28*u-.934*u*u,.094+.019*Math.sin(12*u+j)];
      const [u,v]=at(age),[a,b]=at(Math.min(1,age+.04));
      p.brace(j%4?water:mist,u,v,a,b,.014+j%3*.006,at(age)[2]);
    }
    for(let i=0;i<5;i++){
      const age=(clock*2+i*.2)%1;
      if(clock<.96)continue;
      p.disk(i%2?mist:water,s*(.158+.105*i+.055*age),1.997+.235*age*(1-age),.11,.014,5);
    }
  }
  for(let i=-2;i<=2;i++){
    const [x,y]=flowerHead(i,clock,growth);
    flower(p,i*.416,y-1.98,(.042+.144*growth)*(1-Math.abs(i)*.083),x-i*.416,i*.21);
  }
}

const frames=new WeakMap();
function irrigate({player,canvas}){
  const {stage,elapsed,still}=player.irrigation;
  const end=stage==="water" ? 110 : (stage==="idle" || stage==="bloom" ? 0 : 36);
  const tick=still ? end : Math.min(end,Math.round(elapsed*.025));
  const last=frames.get(canvas);
  if(last?.stage===stage && last.tick===tick)return last.faces;
  const m=mesh("afterrain");
  if(stage==="water"||stage==="bloom")nursery(m,tick/25,stage);
  else valve(m,stage,tick/25);
  const faces=m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])}));
  frames.set(canvas,{stage,tick,faces});
  return faces;
}

export function withAfterrain(scene){
  return {...scene,flowerAt,seedSites,viewFaces(camera,eye,context){
    const prior=scene.viewFaces?.(camera,eye,context);
    if(context.active)return prior;
    if(context.player?.underleaf){
      const bed=underleafFaces(context);
      return prior?.length?prior.concat(bed):bed;
    }
    if(!context.player?.irrigation)return prior;
    const garden=irrigate(context);
    const {irrigation}=context.player;
    const faces=irrigation.pollen ? garden.concat(pollinationFaces(context.canvas,irrigation)) : garden;
    return prior?.length?prior.concat(faces):faces;
  }};
}
