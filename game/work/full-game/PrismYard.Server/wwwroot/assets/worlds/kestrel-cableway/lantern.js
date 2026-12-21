import {box,instance,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const creamPaint="relayCanvas";
const coal="flRubber",iron="flIron",steel="flSteel",rim="flAluminium",snow="flFrost";
const gold="ltBrass",coat="ltCoat",glove="ltGlove",light="ltAmber";
const colours={
  [gold]:{color:"#efa33e"},[coat]:{color:"#112936"},[glove]:{color:"#d46a36"},
  [light]:{color:"#ffaf28"},ltRidge:{color:"#718597"},ltCrag:{color:"#485e70"},
  llShutter:{color:"#9b532b"},llIvory:{color:"#fff1b1"},
  llTrace:{color:"#9de6e3"},llCopper:{color:"#c98147"},
  ltSun:{color:"#edd9bf"},ltShade:{color:"#b3cbd7"}
};

// The three marks record the last transmission. A static pattern stays
// readable with the sound muted and with the camera stopped on either side.
function code(p,x,y,z,r){
  p.rect(coal,x,y,z,1.13*r,.356*r);
  for(const k of [-1,0,1]){
    const u=x+k*.382*r,w=(k?.161:.381)*r;
    p.rect(light,u,y,z+.003,w,.199*r);
    p.rect("flSignal",u,y+.014*r,z+.005,w*.78,.065*r);
  }
}

function passenger(p,x,y){
  // A coat, cap and raised mitten behind the boarded pane's neighbour.
  p.patch(coat,[[x-.263,y-.41,1.181],[x-.25,y-.168,1.181],[x-.12,y-.032,1.181],
    [x+.061,y-.066,1.181],[x+.246,y-.309,1.181],[x+.252,y-.41,1.181]]);
  p.disk(coat,x-.073,y+.074,1.184,.167,12);
  p.rect(iron,x-.074,y+.158,1.186,.373,.077);
  p.brace(glove,x+.033,y-.084,x+.289,y-.203,.099,1.188);
  p.brace(coat,x+.288,y-.202,x+.455,y+.017,.12,1.189);
  p.disk(glove,x+.458,y+.025,1.192,.085,8);
}

// The hand shutter, the transmitter and the rescue case carry the same die.
// Tile their existing enamel faces edge to edge at their original depth.
function shutter(p,x,y,z,w,h){
  const outer=[[-.5,-.5],[0,-.5],[.5,-.5],[.5,0],[.5,.5],[0,.5],[-.5,.5],[-.5,0]];
  const inner=outer.map((_,i)=>{
    const a=(i-2.65)*Math.PI/4;
    return [.24*Math.cos(a),.24*Math.sin(a)];
  });
  const point=([u,v])=>[x+w*u,y+h*v,z];
  for(let i=0;i<8;i++){
    const next=(i+1)%8;
    p.patch(i%2?gold:"llShutter",[outer[i],outer[next],inner[i]].map(point));
    p.patch(i%2?"llShutter":"flSignal",[outer[next],inner[next],inner[i]].map(point));
  }
  p.patch("llIvory",inner.map(point));
}

function shutterPlate(p,x,y,z,w,h,wing){
  p.rect(gold,x,y,z,w-2*wing,h);
  for(const s of [-1,1]){
    const cx=x+s*(w-wing)/2;
    const tileHeight=h*.73;
    for(const v of [-1,1])p.rect(gold,cx,y+v*(h+tileHeight)/4,z,wing,(h-tileHeight)/2);
    shutter(p,cx,y,z,wing,tileHeight);
  }
}

// Sample-and-hold trace of the same short, long, short transmission.
// Each column shares the original readout plane with its dark margin.
function tracePlate(p,x,y,z){
  const width=.494,height=.516,min=.038,max=.107,thickness=.014;
  p.rect(iron,x,y+(min-height/2)/2,z,width,min+height/2);
  p.rect(iron,x,y+(max+height/2)/2,z,width,height/2-max);
  const edges=[-.247,-.194,-.137,-.083,.082,.138,.194,.247];
  for(let i=1;i<edges.length;i++){
    const a=edges[i-1],b=edges[i],mid=x+(a+b)/2;
    const line=i%2?min+.014:max-.013;
    p.rect(iron,mid,y+(min+line-thickness/2)/2,z,b-a,line-thickness/2-min);
    p.rect(i%2?"llCopper":"llTrace",mid,y+line,z,b-a,thickness);
    p.rect(iron,mid,y+(max+line+thickness/2)/2,z,b-a,max-line-thickness/2);
  }
}

// Split the survey lens's original two glass caps into iris blades. Reuse
// their perimeter indices, including the original winding on the back.
function surveyIris(m){
  const result=[];
  for(const f of m.faces){
    if(f.material!=="flGlass" || f.indices.length!==14){result.push(f);continue;}
    const ring=f.indices;
    const centre=ring.reduce((a,j)=>a.map((n,k)=>n+m.vertices[j][k]/ring.length),[0,0,0]);
    const inside=ring.map((_,i)=>{
      const v=m.vertices[ring[(i+1)%ring.length]];
      return m.vertices.push(v.map((n,k)=>k===2?n:centre[k]+(n-centre[k])*.59))-1;
    });
    for(let i=0;i<ring.length;i++){
      const j=(i+1)%ring.length;
      result.push({material:i%2?"llCopper":"flGlass",indices:[ring[i],ring[j],inside[i]]},
        {material:i%2?"flGlass":"llTrace",indices:[ring[j],inside[j],inside[i]]});
    }
    result.push({material:"flGlass",indices:inside});
  }
  m.faces=result;
}

function handLamp(p,x,y){
  for(const s of [-1,1]){
    p.brace(iron,x+s*.168,y+.105,x+s*.125,y+.294,.049,1.189);
    p.brace(gold,x+s*.125,y+.294,x,y+.314,.038,1.19);
  }
  p.rect(coal,x,y-.005,1.192,.445,.461);
  p.rect(light,x,y,1.197,.37,.373);
  shutter(p,x,y+.012,1.2,.25,.311);
  for(const k of [-1,1]){
    p.rect(gold,x,y+k*.234,1.202,.464,.061);
    p.brace(iron,x+k*.15,y-.17,x+k*.15,y+.17,.024,1.203);
  }
  p.rect(coal,x,y-.284,1.205,.335,.048);
}

function cabin(m,x,foot,z){
  for(const s of [-1,1]){
    const p=panel(m,([u,v,d])=>[x+u,foot+v,z+s*d],s);
    passenger(p,0,1.63);
    handLamp(p,.744,1.618);
    code(p,.958,.656,1.179,1.121);
    // Weather seals, enamel fasteners and the old lower edge of the door.
    for(const k of [-1,1]){
      p.rect(iron,k*1.093,.222,1.155,1.626,.068);
      p.rect(creamPaint,k*1.764,.685,1.158,.046,.525);
      for(const u of [.419,1.599])p.disk(rim,k*u,.224,1.164,.042,6);
      p.rect(steel,k*1.507,1.044,1.178,.311,.043);
    }
    // The end windows are visible from the field radio along the cable.
    const end=panel(m,([u,v,d])=>[x+s*d,foot+v,z-s*u],1);
    end.rect(iron,0,1.611,1.916,.103,1.018);
    end.rect(snow,0,1.048,1.965,2.12,.102);
    code(end,0,.624,1.966,1.194);
    for(const k of [-1,1])end.rect("flLamp",k*.839,.548,1.969,.143,.123);
  }
  // The lower sill carries two steel runners. Keep the underside at the
  // original cabin height and the hanger attached to the existing cable.
  for(const k of [-1,1]){
    box(m,steel,x,foot+.108,z+k*1.076,3.422,.145,.11);
    m.faces.pop(); // The cabin shell encloses the runner top.
  }
}

// The crew painted the passenger's mitten and lamp on the strapped radio case.
// Keep the handle, shutter and two brass rims in the same order as the real lamp.
function rescueBadge(m,side){
  // Face the same way from either walkway. Stay between the two rubber straps.
  const p=panel(m,([u,v,d])=>[(-.82-side*.72*u)/3.25,(1.09+.9*v)/1.45,side*d/1.15],side);
  const patch=(material,d,points)=>p.patch(material,points.map(([u,v])=>[u,v,d]));
  function plate(material,d,w,h,r){
    patch(material,d,[[-w+r,-h],[w-r,-h],[w,-h+r],[w,h-r],[w-r,h],[-w+r,h],[-w,h-r],[-w,-h+r]]);
  }
  function rect(material,u,v,w,h,d){
    p.rect(material,u,v,d,w,h);
  }
  plate("llCopper",.491,.34,.19,.038);
  plate(coat,.493,.324,.175,.032);
  for(const u of [-.292,.292]){
    for(const v of [-.142,.142])p.disk(rim,u,v,.495,.012,6);
  }

  // Bent arm with a pale cuff and a thumb hooked around the lantern handle.
  patch(snow,.495,[[-.3,-.061],[-.215,-.137],[-.125,-.068],[-.197,.011]]);
  patch(iron,.497,[[-.277,-.063],[-.216,-.116],[-.169,-.078],[-.22,-.019]]);
  patch(glove,.496,[[-.194,.025],[-.109,-.058],[-.049,-.012],[-.039,.075],[-.102,.112],[-.155,.086]]);
  patch(glove,.498,[[-.111,.018],[-.034,.009],[.006,.07],[-.035,.094],[-.084,.072]]);
  patch("llIvory",.499,[[-.162,.067],[-.113,.085],[-.104,.102],[-.147,.09]]);

  const x=.119;
  for(const s of [-1,1]){
    p.brace(gold,x+s*.078,.055,x+s*.052,.123,.021,.496);
    p.brace(gold,x+s*.052,.123,x,.144,.021,.496);
    rect(gold,.119,s*.102-.021,.243,.028,.498);
  }
  rect(light,.119,-.021,.192,.161,.496);
  shutter(p,x,-.021,.501,.156,.157);
  rect("llIvory",.119,-.144,.112,.012,.5);
}

function fittings(models,side){
  function plate(id,w,h,d){
    return panel(models.find(m=>m.id===id),([x,y,z])=>[x/w,y/h,side*z/d],side);
  }
  const p=plate("frontline-salvage",3.25,1.45,1.15);
  rescueBadge(models.find(m=>m.id==="frontline-salvage"),side);
  shutterPlate(p,.492,1.119,.467,1.066,.264,.137);
  code(p,.492,1.119,.469,.682);
  for(const x of [.146,.39,.878]){
    p.band(rim,x,.916,.081,.063,.466,.471,12);
    p.brace(snow,x,.916,x+.026,.957,.016,.474);
  }
  const lens=plate("frontline-foundry",3.6,1.9,1.15);
  for(const k of [-1,1]){
    tracePlate(lens,k*.889,1.383,.459);
    lens.rect("flGlow",k*.889,1.51,.462,.364,.041);
    for(const u of [-1,1])lens.disk(rim,k*.889+u*.199,1.592,.462,.026,6);
    code(lens,k*.889,1.316,.465,.405);
  }
  lens.band(steel,0,1.389,.458,.403,.456,.472,24);
  for(let i=0;i<8;i++){
    const a=i*Math.PI/4;
    lens.disk(gold,.43*Math.cos(a),1.389+.43*Math.sin(a),.475,.019,6);
  }
  // Bay zero is the only powered section of this three-part rescue case.
  const battery=plate("frontline-screen-1",3.8,1.85,.75);
  shutterPlate(battery,-1.14,1.422,.367,.668,.191,.051);
  code(battery,-1.14,1.422,.368,.492);
  for(const k of [-1,1]){
    battery.brace(rim,-1.14+k*.267,1.264,-1.14+k*.267,.671,.035,.369);
    battery.disk(iron,-1.14+k*.267,.671,.372,.044,8);
  }
}

// Two receding ridges sit beyond the existing fir line. Winding faces the
// plateau. Cut the snowline into unequal spurs instead of a horizontal cap.
function ridge(m,east){
  // Neighbouring facets share the base, snowline and summit vertices.
  const vertex=(u,h,r)=>m.vertices.push(east?[r,h,u]:[u,h,-r])-1;
  const triangle=(material,a,b,c)=>m.faces.push({material,indices:[a,b,c]});
  const top=[],edge=[],base=[];
  for(let j=0;j<=26;j++){
    const u=(j-13)*7.6,t=j+(east?7:0),r=73+5*Math.sin(t*2.017);
    const h=11+3*Math.sin(t*.93)+4*Math.cos(t*1.84)+4*Math.cos(t*2.7);
    top.push(vertex(u,h,r));
    edge.push(vertex(u+1.9*Math.sin(t),h*(j%2?.88:.45),r-3.1));
    base.push(vertex(u,-2,59+3*Math.cos(t*1.47)));
  }
  for(let j=0;j<26;j++){
    const k=j+1;
    triangle(j%3?"ltRidge":"ltCrag",base[j],base[k],edge[k]);
    triangle(j%2?"ltCrag":"ltRidge",base[j],edge[k],edge[j]);
    const sunward=m.vertices[top[j]][1]>m.vertices[top[k]][1];
    triangle(sunward?"ltSun":"ltShade",edge[j],edge[k],top[j]);
    triangle(j%3?"ltShade":"ltSun",top[j],edge[k],top[k]);
  }
}

function fitLantern(m,models,x,foot,z){
  cabin(m,x,foot,z);
  surveyIris(models.find(m=>m.id==="frontline-foundry"));
  for(const s of [-1,1])fittings(models,s);
}

export function withLantern(scene){
  const materials={...scene.materials,...colours};
  for(const [key,color] of Object.entries({scree:"#bbcbd5",dust:"#e1e6e2",rubble:"#869eab",
    shale:"#778999",gravel:"#9eacb0",ledge:"#667888"}))
    materials[key]={...materials[key],color};
  const peaks=mesh("kestrel-snow-ridges");
  ridge(peaks,false);
  ridge(peaks,true);
  return {...scene,fitLantern,materials,meshes:[...scene.meshes,peaks],
    instances:[...scene.instances,instance(peaks.id,0,0,0)]};
}
