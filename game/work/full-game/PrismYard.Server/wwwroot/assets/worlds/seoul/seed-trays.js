import {firingStamp,fitBowlGold,goldleafPaint,seizedShard} from "./goldleaf.js";
import {box,face,instance,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import {fracture,kilnStory} from "./seedling.js";

const milk="seedPorcelain",cobalt="seedCobalt",repair="seedLacquer",fault="seedFault";
const leaf="seedLeaf",vein="seedVein",clay="seedClay",slip="seedSlip";
const glaze=(color)=>({color,surface:{kind:"wet-tile",cell:2,metres:.74,strength:.14,roughness:.32,specular:.34}});
const finish={
  [milk]:glaze("#fff4d3"),[cobalt]:glaze("#174d92"),[slip]:glaze("#81c4d6"),
  [repair]:{color:"#ffad25"},[fault]:{color:"#ff4432"},[clay]:{color:"#622d20"},
  [leaf]:{color:"#589540"},[vein]:{color:"#c4df66"},seedGlass:{color:"#355456"}
};

// Spin the same chipped blank in both fixtures. Use metres for the profile,
// then compress the buried half of the vessel inside each mounting rail.
function vessel(m,width,height,centre,base,growing){
  // Seat the planter in the cedar rack. The visible lip wraps both rails.
  const cast=([x,y,z])=>[(centre+x)/width,(base+y*(growing?.913:1))/height,
    (growing?Math.sign(z)*(.479+Math.abs(z)*.31):Math.sign(z)*(.322+Math.abs(z)*.64))/1.2];
  const at=(i,r,y)=>cast([r*Math.cos(i*Math.PI/8),y,i%8===0?0:r*Math.sin(i*Math.PI/8)]);
  const scar=i=>i%8===4;
  const lip=i=>.294-(scar(i)?.075:0);
  const rings=[
    [cobalt,i=>at(i,.163,0)],
    [slip,i=>at(i,.166,.042)],
    [milk,i=>at(i,.264,.117)],
    [cobalt,i=>at(i,.332,lip(i)-.034)],
    [milk,i=>at(i,.337,lip(i))],
    [growing?"timber":"indigo",i=>at(i,.308,lip(i))]
  ];
  const rim=rings.map(([,p])=>Array.from({length:16},(_,i)=>m.vertices.push(p(i))-1));
  for(let n=0;n<rim.length-1;n++){
    for(let i=0;i<16;i++){
      const a=rim[n],b=rim[n+1],j=(i+1)%16;
      m.faces.push({material:rings[n][0],indices:[a[i],b[i],b[j],a[j]]});
    }
  }
  // The soil or dark interior sits under the lowest part of the broken rim.
  const inner=rim.at(-1),lining=rings.at(-1)[0];
  const fill=Array.from({length:16},(_,i)=>m.vertices.push(at(i,.302,.207))-1);
  for(let i=0;i<16;i++){
    const j=(i+1)%16;
    m.faces.push({material:lining,indices:[inner[i],fill[i],fill[j],inner[j]]});
  }
  m.faces.push({material:growing?"ink":"granite",indices:fill.reverse()});
  fitBowlGold(m,cast,rim,growing);
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>cast([x,y,z*side]),side);
    // Trace the break down the curved outer wall, including the fork.
    for(const [[x,y,z],[u,v,w]] of fracture){
      const r=growing?.014:.011;
      p.patch(growing?repair:clay,[[x-r,y,z],[x+r,y,z],[u+r,v,w],[u-r,v,w]]);
    }
    for(const s of [-1,1]){
      p.patch(cobalt,[[s*.112,.141,.258],[s*.145,.166,.253],[s*.125,.193,.277],[s*.092,.169,.285]]);
    }
  }
}

function shoots(p){
  // A fan of young leaves above the inset pocket, inside the old silhouette.
  for(const [dx,dy,w] of [[-.235,.139,.046],[.243,.119,.044],[-.109,.214,.054],[.132,.188,.051],[.022,.231,.041]]){
    const root=[.68,1.095,.509],tip=[.68+dx,1.095+dy,.552];
    const ridge=[.68+dx*.53,1.114+dy*.51,.568];
    for(const k of [-1,1]){
      const outer=[ridge[0]+w*k,ridge[1]-.013-(dx*k*.13),.54];
      p.patch(k>0?leaf:vein,[root,outer,ridge]);
      p.patch(k>0?leaf:vein,[ridge,outer,tip]);
    }
  }
}

function fitSeedTray(m,planted=true){
  vessel(m,3.25,1.45,.68,.878,true);
  // The rack uses these colours too. Identify only the new leaves by face identity.
  if(planted)Object.defineProperty(m,"shootFaces",{value:new Set()});
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/3.25,y/1.45,side*z/1.2],side);
    if(planted){
      const first=m.faces.length;
      shoots(p);
      for(let i=first;i<m.faces.length;i++)m.shootFaces.add(m.faces[i]);
    }
    for(const x of [.275,1.085]){
      p.rect("bronze",x,1.004,.497,.067,.247);
      for(const y of [.918,1.091])p.disk("ochre",x,y,.503,.016,6);
    }
    for(const x of [-.85,-.64]){
      p.rect("timber",x,1.08,.52,.18,.395);
      for(let j=0;j<4;j++)p.rect("boards",x,.936+.093*j,.525,.177,.061);
    }
    p.rect("indigo",-.746,1.086,.533,.243,.235);
    p.brace("cotton",-.751,.991,-.751,1.107,.017,.54);
    for(const k of [-1,1])p.patch(vein,[[-.75,1.051,.543],[-.75+k*.076,1.087,.543],
      [-.75+k*.092,1.157,.543],[-.75+k*.026,1.131,.543]]);
  }
}

function fitSorter(m,drum){
  // Preserve the original shoulder pivot and the machine's upper silhouette.
  drum(m,"flRubber",-.183,.856,0,.076,.14,.856);
  drum(m,"flGlow",-.183,.856,0,.046,.085,.894);
  drum(m,"flSteel",-.183,.856,0,.031,.062,.916);
  box(m,"flIron",0,.71,0,.666,.355,.527);
  m.faces.splice(m.faces.length-2,1); // Base inside the drive frame.
  box(m,"flSteel",-.118,.911,0,.494,.155,.58);
  box(m,"flSteel",.168,.864,0,.19,.09,.534);
  // The drive frame and upper housing cover the underside and inner cheek of the jaw.
  const arm=m.faces.length;
  box(m,"flAluminium",.158,.858,0,.082,.175,.288);
  m.faces.splice(arm+4,1);
  m.faces.splice(arm+2,1);
  for(const side of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/3.6,y/1.9,z*side/1.2],side);
    p.rect("flRubber",.506,.974,.496,1.535,.109);
    for(let j=0;j<10;j++){
      const x=-.16+.148*j;
      p.disk("flAluminium",x,.972,.505,.042,8);
      p.disk("flSteel",x,.972,.509,.022,6);
    }
    p.rect("flRubber",-.544,1.335,.331,1.037,.448);
    for(let i=0;i<5;i++)p.rect("flSteel",-.766,1.132+i*.051,.348,.413,.041);
    p.disk("flSteel",-.248,1.407,.389,.179,12);
    p.disk("flRubber",-.248,1.407,.401,.133,12);
    p.disk("flGlow",-.248,1.407,.408,.075,8);
    seizedShard(p);
    p.rect("flRubber",.573,1.594,.366,.744,.248);
    for(const k of [-1,1])p.brace(fault,.49,1.594-.084*k,.656,1.594+.084*k,.051,.375);
    for(const x of [.281,.865])p.rect("flAluminium",x,1.594,.373,.033,.137);
    for(const x of [.192,.953]){
      p.rect("flSteel",x,1.432,.365,.065,.282);
      p.rect("flAluminium",x,1.284,.39,.104,.102);
    }
  }
  vessel(m,3.6,1.9,.573,1.05,false);
}

// The dyers converted their blind gable into a propagation shed. All relief
// stays above the masonry base, within the existing roof overhang.
function nursery(){
  const m=mesh("glaze-propagation");
  const p=panel(m,([x,y,z])=>[x,y,-z],-1);
  p.rect("timber",0,1.964,.013,7.37,2.77);
  p.rect("seedGlass",0,1.966,.019,7.109,2.534);
  for(const x of [-2.66,-.89,.89,2.66]){
    for(let i=0;i<5;i++){
      const u=x-.668+i*.334;
      p.rect("bracket",u,2.362,.028,.301,1.414);
      p.rect("hanji",u,2.662,.033,.287,.753);
      p.rect("celadon",u,2.092,.033,.287,.284);
      p.patch("seedGlass",[[u-.138,2.289,.037],[u+.135,2.289,.037],[u+.135,2.572,.037]]);
    }
    for(let i=0;i<3;i++){
      const u=x-.52+i*.52;
      p.patch(i===1?"jar":"persimmon",[[u-.156,.808,.038],[u+.156,.808,.038],
        [u+.221,1.144,.038],[u-.221,1.144,.038]]);
      p.rect("ochre",u,1.146,.042,.485,.065);
      for(const k of [-1,1])p.patch(k<0?leaf:vein,[[u,1.18,.043],[u+k*.189,1.304,.043],
        [u+k*.233,1.49+.094*(i%2),.043],[u+k*.046,1.432,.043]]);
    }
  }
  for(const x of [-3.55,-1.77,0,1.77,3.55])box(m,"timber",x,1.957,-.054,.116,2.601,.07);
  for(const y of [.733,1.603,2.274,3.154])box(m,"timber",0,y,-.07,7.273,.11,.094);
  for(let i=0;i<13;i++){
    const x=(i-6)*.57;
    face(m,i%2?"indigo":"cotton",[[x-.285,3.52,-.03],[x+.285,3.52,-.03],
      [x+.285,3.289,-.318],[x-.285,3.289,-.318]]);
    p.rect(i%2?"indigo":"cotton",x,3.218,.318,.57,.145);
  }
  for(const x of [-3.6,3.6])strut(m,"bronze",[x,2.68,-.057],[x,3.247,-.303],.047);
  return m;
}

// Keep the rack and bowl materials beside matching architectural finishes.
function trayMaterials(materials){
  const groups=[["timber", "boards"]];
  const grouped={};
  for(const [id,material] of Object.entries(materials)){
    if(Object.hasOwn(grouped,id))continue;
    const group=groups.find(names=>names.includes(id));
    if(group){
      for(const name of group)if(Object.hasOwn(materials,name))grouped[name]=materials[name];
    }else grouped[id]=material;
  }
  return {...grouped,...finish,...goldleafPaint};
}

export function withSeedTrays(city){
  const shed=nursery(),reject=kilnStory(false),grow=kilnStory(true),stamp=firingStamp();
  let joined;
  return {...city,fitSeedTray,fitSorter,materials:trayMaterials(city.materials),
    // Only the repaired bowl awaits seeds. Keep the older plants in the rack.
    // dressSector caches this variant separately from the ordinary combat scene.
    joinedTrayScene(){
      return joined??={...this,fitSeedTray:m=>fitSeedTray(m,false)};
    },
    meshes:[...city.meshes,shed,reject,grow,stamp],
    instances:[...city.instances,instance(shed.id,-12.8,0,-19),
      instance(reject.id,1,0,-6.5),instance(grow.id,.5,0,-11.5),instance(stamp.id,-6.5,0,-18.5,Math.PI/2)]};
}
