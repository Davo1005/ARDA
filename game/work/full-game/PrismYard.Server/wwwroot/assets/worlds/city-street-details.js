import {box, face, instance, mesh, strut} from "../depot/geometry.js";
import {cityScenicViews} from "./city-scenic-views.js";

const pigments = {
  soot:"#263336", iron:"#46555b", zinc:"#a1b2ac", ivory:"#f5e4bd", porcelain:"#fff2d8",
  gold:"#e7ae55", brass:"#a9723f", ochre:"#c88c52", copper:"#a15336", russet:"#894731",
  wood:"#764837", walnut:"#523b36", charcoal:"#493d46", stone:"#af8573", tuff:"#c59990",
  sage:"#6c8d78", teal:"#317f7e", blue:"#245593", sky:"#65aabe", indigo:"#293954",
  vermilion:"#bb5142", plum:"#814662", honey:"#fac86b", amber:"#d8923e"
};
const detailMaterials = Object.fromEntries(Object.entries(pigments).map(([key,color]) => ["streetArt_"+key,{color}]));
const tau = Math.PI*2;

// u runs right as seen from the street. Projection is measured out from the wall.
function elevation(model, x, z, nx, nz, scale = 1, lift = 0) {
  const at = (u,y,d) => [x+(-nz*u+nx*d)*scale,y*scale+lift,z+(nx*u+nz*d)*scale];
  const material = key => "streetArt_"+key;
  function slab(key,u,y,d,w,h,t) {
    box(model,material(key),...at(u,y,d),(nx?t:w)*scale,h*scale,(nx?w:t)*scale);
  }
  function rod(key,a,b,width) {
    strut(model,material(key),at(...a),at(...b),width*scale);
  }
  function facet(key,points) {
    const area = points.reduce((sum,[u,y],i) => {
      const [v,h]=points[(i+1)%points.length];
      return sum+u*h-v*y;
    },0);
    face(model,material(key),(area>0?[...points].reverse():points).map(point=>at(...point)));
  }
  function cut(key,points,d) {
    facet(key,points.map(point=>[...point,d]));
  }
  function ellipse(key,u,y,rx,ry,d,n=20) {
    cut(key,Array.from({length:n},(_,i)=>[u+rx*Math.cos(tau*i/n),y+ry*Math.sin(tau*i/n)]),d);
  }
  function stroke(key,points,d,width) {
    for(let i=1;i<points.length;i++) rod(key,[...points[i-1],d],[...points[i],d],width);
  }
  function profile(u,y,d,levels,n=12) {
    const ring = ([h,r]) => Array.from({length:n},(_,i)=>at(u+r*Math.cos(tau*i/n),y+h,d+r*Math.sin(tau*i/n)));
    for(let j=1;j<levels.length;j++) {
      const low=ring(levels[j-1]), high=ring(levels[j]);
      for(let i=0;i<n;i++) {
        const next=(i+1)%n;
        face(model,material(levels[j][2]),[low[i],low[next],high[next],high[i]]);
      }
    }
    face(model,material(levels[1][2]),ring(levels[0]).reverse());
    face(model,material(levels.at(-1)[2]),ring(levels.at(-1)));
  }
  return {slab,rod,cut,facet,ellipse,stroke,profile};
}

function wingedWheel(a) {
  const y=1.91;
  for(const u of [-1.21,1.21]) {
    a.rod("soot",[u,2.56,.045],[u,3.74,.045],.025);
    a.rod("iron",[u,3.74,-.58],[u,3.74,.07],.05);
  }
  a.slab("iron",0,y,.01,3.25,1.28,.11);
  a.slab("indigo",0,y,.083,3.12,1.15,.045);
  for(const side of [-1,1]) {
    for(let i=0;i<3;i++) {
      const h=y+.22-.155*i, end=1.45-.23*i;
      a.cut(i===1?"ivory":"gold",[[.23,h],[end,h+.23],[end-.11,h+.055],[.29,h-.13]].map(([x,z])=>[side*x,z]),.13);
    }
    for(const h of [y-.48,y+.48]) a.ellipse("brass",side*1.43,h,.035,.035,.13,8);
  }
  a.ellipse("brass",0,y,.48,.48,.15);a.ellipse("gold",0,y,.43,.43,.16);
  a.ellipse("indigo",0,y,.335,.335,.17);
  for(let i=0;i<8;i++) a.stroke("gold",[[0,y],[.34*Math.cos(tau*i/8),y+.34*Math.sin(tau*i/8)]],.18,.044);
  a.ellipse("ivory",0,y,.125,.125,.22);a.ellipse("copper",0,y,.06,.06,.23);
}

function basaltRosette(a) {
  const y=1.79;
  a.slab("charcoal",0,y,.015,1.95,1.95,.16);
  a.slab("stone",0,y,.115,1.82,1.82,.07);
  a.slab("russet",0,y,.165,1.61,1.61,.04);
  a.ellipse("tuff",0,y,.765,.765,.20,32);
  a.ellipse("charcoal",0,y,.70,.70,.21,32);
  for(let i=0;i<12;i++) {
    const t=tau*i/12;
    const p=(r,v)=>[r*Math.cos(t+v),y+r*Math.sin(t+v)];
    const foot=[...p(.09,0),.226], tip=[...p(.665,0),.226], ridge=[...p(.405,0),.38];
    const left=[...p(.43,-.19),.228], right=[...p(.41,.19),.228];
    a.facet("stone",[foot,left,ridge]);a.facet("tuff",[left,tip,ridge]);
    a.facet("copper",[tip,right,ridge]);a.facet("russet",[right,foot,ridge]);
  }
  a.ellipse("ivory",0,y,.098,.098,.25,12);
  for(const u of [-.67,.67]) for(const h of [-.67,.67])
    a.cut("tuff",[[u-.085,y+h],[u,y+h+.085],[u+.085,y+h],[u,y+h-.085]],.21);
}

function teaLanterns(a) {
  for(const u of [-1.12,1.12]) {
    a.rod("walnut",[u,2.78,.01],[u,2.78,.49],.09);
    a.rod("wood",[u,2.48,.015],[u,2.76,.45],.055);
  }
  a.rod("walnut",[-1.23,2.76,.47],[1.23,2.76,.47],.075);
  for(const [u,y,color] of [[-.76,1.96,"vermilion"],[0,2.07,"ivory"],[.76,1.96,"vermilion"]]) {
    a.rod("soot",[u,y+.36,.47],[u,2.74,.47],.024);
    a.profile(u,y,.47,[[-.37,.14],[-.32,.17,"soot"],[-.25,.245,color],[-.13,.28,color],[.14,.28,color],[.25,.245,color],[.32,.17,color],[.365,.145,"soot"]],16);
    for(const h of [-.20,-.065,.065,.20]) {
      const rad=Math.abs(h)>.13?.267:.284;
      a.profile(u,y+h,.47,[[0,rad],[.016,rad,"brass"]],16);
    }
    a.ellipse(color==="ivory"?"indigo":"ivory",u,y,.088,.088,.764);
    a.cut(color==="ivory"?"ivory":"vermilion",[[u-.055,y],[u,y+.055],[u+.055,y],[u,y-.055]],.769);
  }
}

function choroSign(a) {
  a.slab("walnut",0,1.81,.04,2.08,1.87,.13);
  a.slab("teal",0,1.81,.121,1.98,1.77,.046);
  for(const h of [.98,2.65]) a.slab("honey",0,h,.151,1.87,.033,.019);
  const letters = [
    [[[-.13,0],[-.13,.25],[.045,.25],[.13,.20],[.13,.147],[.045,.112],[-.12,.112]],[[.023,.112],[.141,0]]],
    [[[-.075,0],[-.142,.055],[-.142,.199],[-.075,.255],[.073,.255],[.14,.199],[.14,.056],[.073,0],[-.075,0]]],
    [[[-.13,0],[-.13,.25],[.04,.25],[.13,.176],[.13,.072],[.04,0],[-.13,0]]],
    [[[-.145,0],[-.025,.25],[.022,.25],[.145,0]],[[-.092,.093],[.09,.093]]]
  ];
  for(const [i,paths] of letters.entries()) for(const path of paths)
    a.stroke("porcelain",path.map(([x,y])=>[x+(i-1.5)*.37,y+2.32]),.159,.030);
  const u=-.35;
  a.slab("wood",0,2.17,.02,1.86,.115,.09);
  for(const x of [-.35,.49]) a.rod("brass",[x,2.17,.06],[x,2.17,.22],.045);
  a.cut("walnut",[[u-.08,1.73],[u-.20,1.66],[u-.23,1.54],[u-.17,1.43],[u-.29,1.28],[u-.29,1.09],[u-.17,.99],[u+.1,.98],[u+.27,1.08],[u+.29,1.26],[u+.17,1.42],[u+.22,1.56],[u+.17,1.67],[u+.07,1.73]],.18);
  a.ellipse("ochre",u,1.24,.253,.232,.20);
  a.ellipse("ochre",u,1.53,.193,.181,.20);a.slab("ochre",u,1.405,.20,.297,.25,.012);
  a.ellipse("ivory",u,1.51,.087,.087,.219);a.ellipse("soot",u,1.51,.067,.067,.223);
  a.slab("walnut",u,1.81,.215,.111,.45,.042);
  a.cut("wood",[[u-.054,2.02],[u-.083,2.22],[u+.075,2.24],[u+.057,2.02]],.24);
  a.slab("walnut",u,1.22,.239,.18,.04,.018);
  for(const dx of [-.036,-.012,.012,.036]) a.stroke("ivory",[[u+dx,1.23],[u+dx,2.16]],.249,.006);
  for(const h of [2.08,2.17]) for(const dx of [-.091,.091]) a.ellipse("zinc",u+dx,h,.033,.018,.25,8);
  a.ellipse("walnut",.49,1.81,.368,.368,.16);
  a.ellipse("brass",.49,1.81,.339,.339,.20);
  a.ellipse("ivory",.49,1.81,.293,.293,.205);
  for(let i=0;i<8;i++) a.ellipse("zinc",.49+.337*Math.cos(tau*i/8),1.81+.337*Math.sin(tau*i/8),.045,.028,.225,8);
}

function caravelTiles(a) {
  const y=1.72;
  a.slab("blue",0,y,.035,2.75,1.77,.09);
  const tile=.26;
  for(let i=0;i<10;i++) for(let j=0;j<6;j++) {
    const u=(i-4.5)*tile, h=y+(j-2.5)*tile;
    a.slab((i+j)%3?"porcelain":"ivory",u,h,.095,.255,.255,.04);
    if(i===0||i===9||j===0||j===5) {
      a.cut("sky",[[u-.093,h],[u,h+.09],[u+.093,h],[u,h-.09]],.121);
      a.ellipse("blue",u,h,.036,.036,.124,8);
    }
  }
  a.cut("blue",[[-.82,y-.19],[-.53,y-.40],[.52,y-.40],[.84,y-.12],[.35,y-.19],[-.29,y-.19]],.13);
  a.stroke("blue",[[-.19,y-.22],[-.19,y+.49]],.142,.039);
  a.stroke("blue",[[.31,y-.21],[.31,y+.36]],.142,.032);
  a.cut("sky",[[-.24,y+.43],[-.66,y-.07],[-.22,y-.02]],.15);
  a.cut("blue",[[-.125,y+.42],[.176,y+.02],[-.10,y+.055]],.151);
  a.cut("sky",[[.356,y+.30],[.655,y-.087],[.356,y-.055]],.15);
  for(const x of [-.59,-.18,.23,.64]) a.stroke("sky",[[x-.17,y-.43],[x-.08,y-.47],[x+.035,y-.47],[x+.14,y-.43]],.14,.025);
}

function floatRack(a) {
  for(const h of [1.29,1.96]) a.slab("wood",0,h,.055,2.67,.14,.14);
  for(const x of [-1.12,1.12]) a.slab("walnut",x,1.63,.07,.11,1.13,.15);
  for(const [i,x] of [-.96,-.48,0,.48,.96].entries()) {
    const y=1.42+.09*(i%3), color=["vermilion","sage","ivory","teal","amber"][i];
    a.rod("brass",[x,2.02,.14],[x,2.02,.35],.045);
    a.rod("ivory",[x,2.01,.33],[x,y+.272,.33],.023);
    a.profile(x,y,.33,[[-.29,.035],[-.24,.075,"wood"],[-.135,.116,color],[-.052,.13,color],[.045,.13,"ivory"],[.147,.11,color],[.259,.055,color],[.286,.035,"wood"]],10);
  }
  for(const x of [-1.22,1.22]) for(const h of [1.29,1.96]) a.ellipse("zinc",x,h,.035,.035,.15,8);
}

function tideStaff(a) {
  a.slab("iron",0,1.49,.04,.74,2.36,.14);
  a.slab("ivory",-.11,1.49,.135,.40,2.2,.05);
  for(let i=0;i<21;i++) {
    const y=.46+i*.101, w=i%5===0?.29:i%2?.13:.19;
    a.slab(i>14?"vermilion":"indigo",-.29+w/2,y,.17,w,.031,.016);
  }
  for(const x of [.135,.285]) a.rod("zinc",[x,.44,.18],[x,2.53,.18],.027);
  a.slab("vermilion",.21,1.21,.22,.255,.20,.08);
  a.cut("vermilion",[[.11,1.15],[-.04,1.2],[.11,1.28]],.269);
  for(const h of [.42,2.56]) a.slab("brass",.20,h,.19,.29,.058,.07);
  a.slab("teal",.81,1.7,.04,.67,.62,.10);
  a.stroke("ivory",[[.60,1.76],[.70,1.8],[.80,1.76],[.91,1.8],[1.02,1.76]],.11,.029);
  a.stroke("ivory",[[.60,1.63],[.70,1.67],[.80,1.63],[.91,1.67],[1.02,1.63]],.11,.029);
}

function wheelClock(a) {
  const y=2.02;
  a.ellipse("soot",0,y,.71,.71,.09,36);
  a.ellipse("zinc",0,y,.666,.666,.12,36);
  a.ellipse("teal",0,y,.598,.598,.135,36);
  for(let i=0;i<24;i++) {
    const t=tau*i/24, c=Math.cos(t), s=Math.sin(t);
    a.stroke(i%2?"zinc":"ivory",[[.155*Math.cos(t+.22),y+.155*Math.sin(t+.22)],[.56*c,y+.56*s]],.15,.016);
    if(i%2===0) a.stroke("gold",[[.465*c,y+.465*s],[.568*c,y+.568*s]],.169,.046);
  }
  a.ellipse("zinc",0,y,.126,.126,.17);
  a.stroke("porcelain",[[0,y],[-.245,y+.18]],.197,.057);
  a.stroke("ivory",[[0,y],[.198,y+.37]],.201,.042);
  a.ellipse("copper",0,y,.065,.065,.238,12);
}

function foldedCranes(a) {
  a.slab("walnut",0,2.78,.06,2.80,.09,.12);
  for(const [u,y,s,c1,c2] of [[-.85,1.95,.84,"porcelain","sky"],[.04,2.17,1,"honey","ochre"],[.88,1.85,.82,"porcelain","plum"]]) {
    a.rod("wood",[u,2.76,.06],[u,2.76,.42],.052);
    a.rod("vermilion",[u,2.76,.42],[u,y+.068,.42],.012);
    const tri=(color,p,d)=>a.cut(color,p.map(([x,h])=>[u+x*s,y+h*s]),d);
    tri(c1,[[-.05,-.066],[-.48,.31],[-.22,-.09]],.44);
    tri(c2,[[-.48,.31],[-.13,.047],[-.05,-.066]],.445);
    tri(c1,[[-.21,-.078],[.06,-.18],[.251,.32]],.452);
    tri(c2,[[-.21,-.078],[.251,.32],[-.03,.01]],.454);
    tri(c1,[[.055,-.15],[.282,.137],[.343,.073]],.46);
    tri(c2,[[.282,.137],[.414,.042],[.326,.058]],.463);
    tri(c2,[[-.17,-.105],[-.48,-.042],[-.24,.027]],.447);
  }
}

function typeSampler(a) {
  const y=1.76;
  a.slab("walnut",0,y,.02,2.65,1.35,.15);
  for(const [i,u] of [-.81,0,.81].entries()) {
    a.slab(["copper","teal","charcoal"][i],u,y,.13,.76,1.08,.065);
    for(const h of [y-.46,y+.46]) a.ellipse("brass",u-.29,h,.022,.022,.17,8);
  }
  const at=(u,p)=>p.map(([x,h])=>[u+x,y+h]);
  a.stroke("ivory",at(-.81,[[-.25,-.32],[-.017,.33],[.24,-.32]]),.2,.098);
  a.stroke("ivory",at(-.81,[[-.13,-.09],[.14,-.09]]),.2,.077);
  for(const u of [-1.033,-.598]) a.slab("ivory",u,y-.32,.2,.193,.075,.07);
  for(const h of [y-.24,y-.12,y,y+.12,y+.24]) a.slab("honey",0,h,.19,.48,.044,.042);
  a.stroke("porcelain",at(.81,[[-.19,-.32],[-.19,.32],[.065,.32],[.208,.226],[.20,.067],[.07,-.018],[-.16,-.018]]),.21,.086);
  a.stroke("porcelain",at(.81,[[.03,-.018],[.235,-.32]]),.21,.09);
}

function brassLanterns(a) {
  for(const [u,y,s] of [[-.75,1.68,.84],[0,1.92,1.15],[.75,1.74,.91]]) {
    a.rod("soot",[u,2.78,.02],[u,2.78,.50],.055);
    a.rod("brass",[u,2.48,.02],[u,2.76,.47],.038);
    a.rod("soot",[u,2.77,.49],[u,y+.32*s,.49],.022);
    a.profile(u,y,.49,[[-.40*s,.022],[-.35*s,.072,"brass"],[-.21*s,.224*s,"brass"],[-.13*s,.242*s,"copper"],[.13*s,.242*s,"honey"],[.21*s,.205*s,"brass"],[.32*s,.081*s,"copper"],[.36*s,.046,"brass"]],8);
    for(let i=0;i<8;i++) {
      const t=tau*i/8, v=tau*(i+1)/8;
      const p=(angle,h)=>[u+.244*s*Math.cos(angle),y+h*s,.49+.244*s*Math.sin(angle)];
      a.rod("brass",p(t,-.135),p(t,.135),.021);
      a.rod("brass",p(t,-.115),p(v,.115),.015);
    }
    a.rod("brass",[u,y-.4*s,.49],[u,y-.48*s,.49],.022);
  }
}

// Origins follow existing public-facing wall surfaces. The prop depths are in metres.
const details = {
  yerevan: [-9.37,14,1,0,wingedWheel,.9,.17],
  gyumri: [-12.682,-3.97,0,-1,basaltRosette,.48,.82],
  tokyo: [34.4,5.78,0,-1,teaLanterns],
  "rio-de-janeiro": [-25.53,-3.0,-1,0,choroSign],
  lisbon: [6.27,-17.05,1,0,caravelTiles],
  "cape-town": [-20.16,-2,-1,0,floatRack],
  stockholm: [-14.35,-20.55,0,-1,tideStaff],
  montreal: [24.60,7.33,0,-1,wheelClock,.74,.38],
  seoul: [-6.55,-4.32,0,-1,foldedCranes],
  melbourne: [16.92,4.2,-1,0,typeSampler],
  marrakesh: [-3.95,-6,-1,0,brassLanterns]
};

export function withCityStreetDetail(scene,worldKey) {
  const [x,z,nx,nz,draw,scale,lift] = details[worldKey];
  const model = mesh("city-detail-"+worldKey);
  draw(elevation(model,x,z,nx,nz,scale,lift));
  const placed = instance(model.id,0,0,0);
  const scenicView = cityScenicViews[worldKey];
  const furnish = base => ({...base, scenicView,
    materials:{...base.materials,...detailMaterials},
    meshes:[...base.meshes,model], instances:[...base.instances,placed]
  });
  const decorated = furnish(scene);
  if (scene.prepareBackground) decorated.prepareBackground = async () => furnish(await scene.prepareBackground());
  return decorated;
}
