import plan from "../../maps/opal-viaduct.json" with {type:"json"};
import lines from "../../frontlines.json" with {type:"json"};
import {instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const {cover}=lines["opal-viaduct"];
const ink="wpInk",ivory="wpLight",gold="wpAmber",red="wpRed",sky="wpSky",foam="wpFoam";

// A pair of enamel instructions on each side of the crew's field cabinet.
// From the south, rescue crews descend by rope. From the north, a scanner
// is still announcing a continuous track. A cut and a solid span repeat below.
function cabinetPanel(m,b,side,leaf){
  const p=panel(m,([x,y,d])=>[b.x-side*(leaf*.5358+x),1.093+y,b.z+side*(.359+d*.001)],-1);
  const line=(mat,x,y,u,v,w,d)=>p.brace(mat,x,y,u,v,w,d);
  const tri=(mat,d,...pts)=>p.patch(mat,pts.map(([x,y])=>[x,y,d]));
  const cool=side>0;
  const light=cool?foam:gold;
  for(const [i,mat] of [ink,light,ink].entries())p.rect(mat,0,0,i,.792-i*.03,.904-i*.03);
  p.rect(cool?"wpDeep":sky,0,.041,3,.696,.699);
  p.disk(cool?"wpSurf":gold,-.072,.161,4,.202,28);
  for(let j=0;j<8;j++){
    const x=-.299+j*.085;
    const h=.06+.023*((j*5+3)%7);
    p.rect(ink,x,-.128+h/2,5,.089,h);
    if(j%3!==1)p.rect(light,x,h-.156,6,.046,.013);
  }
  // A loose cable and the inspection cradle hang below the track.
  const gap=cool?0:.063;
  for(const s of [-1,1]){
    p.rect(ivory,s*(.172+gap/2),-.141,7,.344-gap,.035);
    p.rect(ink,s*.225,-.235,7,.042,.151);
    line(ink,.225*s,-.234,.126*s,-.16,.032,7);
    line(ink,.225*s,-.234,.325*s,-.16,.032,7);
    p.rect(red,s*.294,-.142,8,.057,.032);
  }
  if(leaf<0){
    // The two watch rotors and the articulated camera's concentric iris.
    for(const s of [-1,1]){
      line(ink,s*.06,.144,s*.264,.234,.048,7);
      p.rect(ink,s*.242,.241,8,.105,.069);
      p.rect(cool?red:ivory,s*.242,.241,9,.051,.022);
      p.rect(ivory,s*.242,.295,8,.169,.011);
    }
    for(const [i,mat] of [ink,ivory,ink,red,"wpCoral",ivory].entries())
      p.disk(mat,0,.156,7+i,.148-i*.023,20);
    if(cool){
      line(foam,-.042,.05,-.169,-.13,.015,13);
      line(foam,.042,.05,.169,-.13,.015,13);
      p.rect("wpScan",0,-.138,13,.329,.032);
    }else{
      line(ink,-.245,-.075,.247,.347,.072,13);
      line(red,-.245,-.075,.247,.347,.039,14);
    }
  }else{
    const y=cool?.102:.04;
    for(const s of [-1,1]){
      line(ink,s*.142,.38,s*.115,y,.017,7);
      line(light,s*.137,.38,s*.110,y,.006,8);
      p.disk(ink,s*.114,y-.093,8,.046,12);
    }
    p.rect(ink,0,y,8,.434,.178);
    p.rect(ivory,0,y+.02,9,.38,.116);
    for(let j=-1;j<=1;j++)p.rect(sky,j*.116,y+.019,10,.095,.076);
    p.rect(red,0,y-.06,9,.376,.03);
    p.rect(red,0,y+.107,9,.462,.029);
    if(!cool){
      for(const s of [-1,1])line(ivory,s*.116,y-.119,s*.081,-.241,.012,10);
      tri(red,11,[-.096,-.21],[.096,-.21],[.059,-.273],[-.059,-.273]);
      for(const s of [-1,1])p.rect(ivory,s*.031,-.238,12,.015,.046);
    }
  }
  for(const s of [-1,1]){
    p.disk(ivory,.325*s,-.36,4,.014,8);
    line(light,.20*s,-.34,.081*s,-.389,.021,4);
    line(light,.20*s,-.389,.081*s,-.34,.021,4);
  }
  p.rect(light,0,-.364,4,.062,.052);
}

function gauge(m,b,s,hand,van){
  const post=b.d>b.w;
  const center=van ? b.w/2-.837 : post ? b.w*.32 : b.w*.472;
  const z=van ? .452 : post ? .493 : .487;
  const p=panel(m,([u,y,d])=>[b.x+hand*center-s*u,1.21+y,b.z+s*(b.d*z+d*.00078)],-1);
  const w=van ? .213 : Math.min(.155,post ? b.w*.158 : b.w*.032);
  p.rect(ink,0,0,0,w,.164);
  p.rect("wpCoral",0,0,1,w*.79,.144);
  p.rect(ink,0,0,2,w*.79,.101);
  for(const h of [-1,1]){
    p.rect(ivory,0,h*.067,3,w*.41,.01);
    p.brace(gold,-.23*w*s*hand,0,.22*w*s*hand,.029*h,.014,3);
  }
}

// Survey lamps project the limits of cover without placing a solid bar
// across a sightline. Light passes the original depth test in both renderers.
function readings(){
  const light=[];
  const amber=[255,172,36],pale=[255,249,194];
  for(const [index,hands] of [[0,[1]],[2,[1]],[3,[1]],[4,[-1,1]],[5,[1]],[7,[-1,1]]]){
    const b=cover[index];
    for(const side of [-1,1])for(const hand of hands){
      const x=b.x+hand*b.w/2,z=b.z+side*b.d/2;
      const length=index===0 ? .765 : index>4 ? .083 : b.w*.028;
      const ray=(u,v,y,height,color,opacity)=>{
        const point=(a,h)=>[x-a*hand,1.21+h,z];
        light.push({rivet:plan.blocks.length+index,color,opacity,points:[point(u,y),point(v,y),point(v,y+height),point(u,y+height)]});
      };
      ray(0,length,-.026,.052,amber,.23);
      ray(0,length,-.006,.012,pale,.72);
      ray(0,.012,-.066,.132,amber,.78);
      for(const k of [-1,1])ray(0,.042,k*.065-.005,.010,pale,.63);
      if(index===0)for(let i=1;i<=14;i++)ray(i*.05,i*.05+.009,-.039,i%5 ? .018 : .04,pale,.66);
    }
  }
  return light;
}
export const surveyLights=readings();

export function withRivetline(scene){
  const m=mesh("rivetline-trim");
  m.decoration=true;
  for(const side of [-1,1]){
    for(const hand of [-1,1]){
      cabinetPanel(m,cover[4],side,hand);
      gauge(m,cover[4],side,hand,false);
      gauge(m,cover[7],side,hand,false);
    }
    for(const i of [0,2,3,5])gauge(m,cover[i],side,1,i===0);
  }
  return {...scene,meshes:[...scene.meshes,m],instances:[...scene.instances,instance(m.id,0,0,0)],
    viewFaces(camera,eye,context){
      const rest=scene.viewFaces(camera,eye,context);
      return rest.length?surveyLights.concat(rest):surveyLights;
    }
  };
}
