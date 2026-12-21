import {face,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};

const ink="sfInk",sea="sfEnamel",light="sfRim",paint="sfPaint",ice="sfStripe",
  brass="sfBrass",iron="sfIron",red="sfLatch",gold="sfLamp",steel="sfSteel",
  foam="sfFoam",brine="sfBrine",shadow="sfShadow";
const materials={
  [ink]:{color:"#17242d"},[sea]:{color:"#14646b"},[light]:{color:"#70d5ce"},
  [paint]:{color:"#d67c2f"},[ice]:{color:"#fff6d5"},[brass]:{color:"#f6bd54"},
  [iron]:{color:"#394a52"},[red]:{color:"#ef4524"},[gold]:{color:"#ffd269"},
  [steel]:{color:"#9db1ae"},[foam]:{color:"#d5f1de"},[brine]:{color:"#408688"},
  [shadow]:{color:"#256368"}
};

// Two diagonal white bars identify hardware the medics took off the automatic line.
function stripes(p,x,y,z,w,h){
  for(const sign of [-1,1]){
    const u=x+sign*w*.259;
    p.patch(ice,[[u-w*.201,y-h*.5,z],[u+w*.054,y-h*.5,z],
      [u+w*.201,y+h*.5,z],[u-w*.054,y+h*.5,z]]);
  }
}

// The medics tore the carry strap free under the open catch. The two
// frayed ends stay on their own parcels, clear of the gaps between them.
function tornStrap(p){
  p.rect(ink,.071,.855,.425,.032,.043);
  p.rect(brass,.071,.855,.427,.026,.031);
  p.rect(iron,.071,.855,.429,.018,.016);
  p.rect(steel,.071,.854,.431,.005,.019);
  p.rect(light,.071,.874,.433,.025,.005);

  // A red pull tab hangs to one side of the wet, green parcel.
  const flap=(mat,x,y,z,w,h)=>{
    const xy=(u,v)=>[x+u*w+v*.014,y+v*h-u*.049,z];
    p.patch(mat,[xy(0,0),xy(1,0),xy(1,1),xy(0,1)]);
  };
  flap(ink,.004,.754,.4,.055,.039);
  flap(red,.006,.754,.402,.053,.034);
  p.brace(paint,.008,.754,.057,.709,.004,.404);
  for(const i of [0,1]){
    const x=.016+i*.012,y=.751-i*.011;
    p.brace(ice,x,y,x+.009,y+.021,.005,.406);
  }
  p.rect(ink,.07,.721,.408,.032,.033);
  p.rect(brass,.07,.721,.41,.025,.024);
  p.rect(iron,.07,.721,.412,.016,.012);
  for(const [x,y,h] of [[.006,.762,.012],[.013,.773,.019],[.02,.778,.011]]){
    p.brace(x===.013?ice:brass,x,y,x-.006,y+h,.003,.408);
  }

  p.rect(ink,.071,.655,.374,.03,.04);
  p.rect(red,.071,.656,.376,.023,.037);
  p.rect(brass,.071,.645,.378,.02,.005);
  for(const [x,y] of [[.062,.677],[.069,.681],[.077,.675]]){
    p.brace(x===.069?ice:paint,x,.665,x+.002,y,.003,.38);
  }
}

function caseLift(p){
  // Follow each package individually. Filling the two seams blocks players behind the lift.
  p.rect(ink,.214,.631,.362,.407,.089);
  p.patch(sea,[[.059,.593,.364],[.369,.593,.364],[.401,.665,.364],[.027,.665,.364]]);
  p.rect(paint,.214,.626,.366,.297,.038);
  p.rect(brass,.214,.613,.368,.282,.01);
  p.rect(ink,.21,.747,.387,.386,.09);
  p.rect(sea,.21,.747,.389,.357,.082);
  p.rect(light,.21,.785,.391,.348,.009);
  stripes(p,.208,.742,.394,.134,.063);
  for(const u of [.071,.31]){
    p.rect(iron,u,.747,.395,.04,.089);
    p.rect(steel,u,.754,.397,.015,.054);
    p.rect(ink,u,.837,.414,.071,.046);
    p.rect(brass,u,.837,.416,.056,.033);
    p.rect(ink,u,.836,.418,.031,.015);
    p.rect(brass,u,.711,.399,.05,.023);
    p.rect(iron,u,.631,.37,.038,.09);
    p.rect(brass,u,.625,.372,.042,.033);
  }
  p.rect(steel,.071,.856,.421,.026,.068);
  p.rect(ink,.071,.88,.423,.042,.024);
  p.brace(ink,.309,.835,.366,.88,.036,.421);
  p.brace(red,.31,.835,.366,.88,.024,.424);
  p.rect(brass,.31,.835,.426,.016,.024);
  p.rect(ink,.37,.88,.428,.045,.047);
  p.rect(red,.37,.88,.43,.031,.025);
  tornStrap(p);
  // Fasteners stop short of the clinic cross and the original label.
  for(const u of [-.389,-.17])for(const y of [.641,.88])p.rect(brass,u,y,.47,.017,.03);
}

function hoist(p){
  // The jammed tackle is visible through the middle of the five charge cells.
  p.rect(iron,0,.949,.431,.448,.082);
  p.rect(ink,0,.949,.434,.422,.064);
  for(const s of [-1,1]){
    for(let j=0;j<4;j++)p.rect(j===3?red:gold,s*(.085+j*.032),.949,.438,.017,.032);
    p.rect(ink,s*.034,.86,.388,.017,.133);
    p.rect(steel,s*.034,.86,.39,.006,.133);
  }
  p.rect(sea,0,.95,.441,.116,.066);
  stripes(p,0,.95,.444,.08,.05);
  p.rect(ink,0,.771,.391,.111,.14);
  p.rect(red,0,.775,.392,.09,.114);
  p.rect(ink,0,.775,.393,.059,.075);
  p.rect(brass,0,.775,.394,.029,.045);
  p.brace(ink,0,.706,0,.665,.014,.392);
  p.brace(ink,0,.665,.025,.633,.014,.392);
  p.brace(ink,.025,.633,.048,.671,.014,.392);
  p.rect(brass,.045,.667,.394,.015,.02);
}

function winch(p){
  // Leave the handwheel, cable end, release and back panel clear on both faces.
  p.rect(ink,.29,.398,.461,.19,.094);
  p.rect(sea,.29,.398,.465,.17,.078);
  stripes(p,.29,.398,.469,.156,.062);
  for(const x of [-.438,.438]){
    p.rect(ink,x,.526,.493,.068,.244);
    for(const y of [.447,.605])p.rect(brass,x,y,.496,.048,.028);
  }
}

function paddles(m){
  const p=panel(m,pt=>pt,1);
  // Retain the whole drive ring. Nineteen folded buckets project beyond it.
  // At twelve o'clock only a foot and two empty bolt holes remain.
  // Start in the lower quadrant to keep neighboring scoops in one culling range.
  for(let step=0;step<19;step++){
    const i=(11+step)%19+1;
    const a=i*Math.PI/10,c=Math.cos(a),s=Math.sin(a);
    const point=(u,r,d)=>[u*c-r*s,6.55+u*s+r*c,d];
    const scoop=panel(m,([u,r,d])=>point(u,r,d),1);
    scoop.rect(ink,0,8.097,.14,.733,.781);
    scoop.rect(brass,0,7.941,.18,.449,.26);
    const corners=[[-.745,8.301],[.745,8.301],[1.094,9.33],[-1.094,9.33]];
    scoop.patch(sea,corners.map(([u,r])=>[u,r,.29]));
    face(m,iron,[point(-1.094,9.33,.29),point(1.094,9.33,.29),point(1.094,9.33,-.64),point(-1.094,9.33,-.64)]);
    for(const side of [-1,1]){
      const a=side*.745,b=side*1.094;
      const edge=[point(a,8.301,.29),point(b,9.33,.29),point(b,9.33,-.64),point(a,8.301,-.37)];
      face(m,side<0?iron:ink,side<0?edge:edge.reverse());
      scoop.brace(ink,side*.622,8.312,side*.975,9.28,.13,.318);
    }
    scoop.rect(light,0,9.262,.35,2.131,.139);
    scoop.rect(paint,0,8.576,.326,1.201,.265);
    scoop.rect(brass,0,8.497,.339,1.075,.074);
  }
  p.rect(ink,0,14.518,.2,2.137,.831);
  p.rect(sea,0,14.518,.239,1.81,.636);
  stripes(p,0,14.52,.26,.847,.46);
  for(const s of [-1,1]){
    p.rect(red,s*.853,14.65,.245,.437,1.009);
    p.disk(ink,s*.853,14.86,.27,.14,8);
  }
  // A toothed brake holds the axle between the existing support legs.
  for(let j=0;j<12;j++){
    const a=j*Math.PI/6,b=a+.39;
    const ring=(t,r)=>[Math.cos(t)*r,6.55+Math.sin(t)*r,.84];
    p.patch(j%3===0?brass:sea,[ring(a,1.48),ring(a,2.03),ring(b,2.03),ring(b,1.48)]);
  }
  for(const s of [-1,1]){
    const x=s*13;
    p.rect(ink,x,3.535,.64,3.39,1.112);
    for(let j=-2;j<=2;j++)p.rect(j===0?brass:steel,x+j*.56,3.535,.69,.255,.76);
    p.rect(sea,x,5.42,.61,3.14,.23);
  }
}

function channel(m){
  // Water and salt foam start past the north wall. No surfaces enter the walkable channel.
  function strip(mat,x,z,w,d,h,skew){
    face(m,mat,[[x-w/2,h,z],[x-w/2+skew,h,z+d],[x+w/2+skew,h,z+d],[x+w/2,h,z]]);
  }
  strip(brine,15,48.18,59,21,0,0);
  for(let i=-14;i<=14;i++){
    const x=15+i*1.72,z=49.05+((i+15)*7%13)*.524;
    strip(i%4?light:foam,x,z,.53+Math.abs(i%4)*.267,.135,.012,.154);
    strip(shadow,x,z+2.9,1.397,.243,.011,-.084);
  }
  for(let i=0;i<8;i++){
    const w=13.72-i*.917;
    strip(shadow,15,55.13-i*.61,w,.397,.018,.1);
    for(const s of [-1,1])strip(i%3===0?foam:light,15+s*w*.44,55.18-i*.61,.82,.095,.024,s*.18);
  }
}

export function withHandHoist(scene){
  const meshes=[...scene.meshes],instances=[...scene.instances];
  const mounts=lines["saffron-tideworks"].cover;
  function install(m,x,y,z,angle,scale){
    meshes.push(m);
    instances.push(instance(m.id,x,y,z,angle,scale));
  }
  const wheel=mesh("saffron-scoops"),pool=mesh("saffron-brine");
  paddles(wheel);
  channel(pool);
  install(wheel,15,0,56,Math.PI,[1.33,1.33,1.33]);
  install(pool,0,0,0,0,[1,1,1]);
  // Keep the north wheel and water together ahead of equipment on the quay.
  for(const [i,id,make] of [[1,"hoist",hoist],[4,"winch",winch],[0,"case",caseLift]]){
    const {x,z,w,d,h}=mounts[i],m=mesh("saffron-"+id);
    for(const s of [-1,1])make(panel(m,([u,v,depth])=>[u,v,s*depth],s));
    install(m,x,0,z,0,[w,h,d]);
  }
  return {...scene,materials:{...scene.materials,...materials},meshes,instances};
}
