import lines from "../../frontlines.json" with {type:"json"};
import {panel} from "../../depot/panel.js";
import {box,mesh,strut} from "../../depot/geometry.js";

const mint="pressMint";
const iron="flIron", steel="flSteel", rim="flAluminium", wood="flTimber", soot="flRubber",
  teal="flGlazedDark", lamp="flGlow", ivory="flPlaster", copper="flCopper",
  paper="pressPaper", red="pressRed", gold="pressGold", spoke="pressBronze",
  ink="pressInk", alert="flLamp", bell="pressBell", throat="pressThroat";

export const pressMaterials=Object.fromEntries(Object.entries({
  [mint]:"#73f8d0",[paper]:"#ffedbd",[red]:"#d54323",[gold]:"#ffbd38",[spoke]:"#c78b42",
  bsQuill:"#eab044",bsBarb:"#ffebbf",bsSample:"#b4f8ec",bsPulse:"#f39a57",
  [ink]:"#172e37",[bell]:"#ce954e",[throat]:"#503426"
}).map(([key,color])=>[key,{color}]));

// A printer's split quill. Each barb is cut from the same block; the little
// unprinted gaps between its shoulders survive at the delivery-lane distance.
function quill(p,x,y,z,w,h){
  const patch=(mat,points)=>p.patch(mat,points.map(([u,v])=>[x+u*w,y+v*h,z]));
  patch("bsQuill",[[-.48,-.26],[.34,.27],[.45,.34],[-.28,-.025]]);
  for(let i=0;i<3;i++){
    const a=-.27+i*.174,b=-.105+i*.105;
    patch("bsBarb",[[a,b],[a+.135,b+.092],[a+.21,b+.345],[a+.109,b+.269]]);
    patch("bsQuill",[[a+.061,b-.014],[a+.203,b+.074],[a+.17,b-.188],[a+.091,b-.244]]);
  }
}

// The relay's read head has pulled those three barbs apart into isolated samples.
function samples(p,x,y,z,w,h){
  for(let i=0;i<3;i++){
    const u=x+(i-1)*w*.25,top=y+h*(.11+i*.085),bottom=y-h*.29;
    p.patch("bsSample",[[u-w*.068,bottom,z],[u+w*.068,bottom,z],
      [u+w*.11,top,z],[u-w*.029,top-h*.14,z]]);
    p.rect("bsPulse",u,y-h*.416,z,w*.137,h*.074);
  }
  for(const k of [-1,1])p.brace("bsPulse",x+k*w*.45,y-h*.20,x+k*w*.40,y+h*.25,h*.09,z);
}

export function broadsheetPosters(){
  const m=mesh("broadsheet-posters"),wall=lines.melbourne.cover[4];
  const bay=wall.w*.872/3;
  for(const side of [-1,1]){
    const p=panel(m,([u,v,d])=>[wall.x+u,v,wall.z+side*d],side);
    for(const j of [-1,0,1]){
      // Print within the old masthead, 0.3 mm above its opaque ink and
      // beneath the poster clips; both faces stay inside the existing case.
      quill(p,j*bay,.735*wall.h,.457*wall.d+.0003,bay*.57,.126);
    }
  }
  return m;
}

// The hand-fed impression carries the diamond and wings from the three
// shutters on the approach. The lower corner curls away from the platen.
function impression(p,x,facing){
  const {patch,rect}=p;
  const card=(mat,z,...pairs)=>patch(mat,pairs.map(([u,v])=>[x+u,1.278+v,z]));
  card(paper,.556,[-.138,-.149],[.09,-.149],[.138,-.102],[.138,.171],[-.138,.171]);
  rect(gold,x-.125,1.286,.56,.025,.314);
  rect(ink,x+.009,1.402,.56,.211,.052);
  quill(p,x+.009,1.4,.562,.191,.061);
  for(const sign of [-1,1]){
    card(ink,.564,[0,.006],[.06*sign,.042],[.115*sign,.092],[.01*sign,.065]);
    card(teal,.566,[.008*sign,-.039],[.068*sign,-.009],[.1*sign,.038],[.008*sign,-.006]);
  }
  card(paper,.568,[0,.08],[.053,.028],[0,-.023],[-.053,.028]);
  card(red,.572,[0,.069],[.041,.028],[0,-.013],[-.041,.028]);
  card(ivory,.574,[.09,-.149],[.138,-.102],[.085,-.096]);
  for(let i=0;i<2;i++)rect(ink,x-.019-.018*i,1.206-.027*i,.56,.149-.036*i,.012);
  p.disk(lamp,x,1.306,.574,.021,10);
  for(const [i,colour] of [mint,alert,lamp].entries()){
    rect(colour,x-.03+(i-1)*facing*.048,1.15,.565,.036,.015);
  }
}

// Printed swatches on the van follow the same leaf, eye and sunrise order
// as the courier's portable press, read from either side of the street.
const keyX=.731,keyY=.727;
function colourKey(p,facing){
  const {rect,disk,brace,patch}=p;
  const mid=keyX,y=keyY;
  for(const s of [-1,1]){
    rect(spoke,mid,y+s*.108,.558,.604,.012);
    rect(steel,mid+s*.289,y,.56,.026,.224);
    for(const v of [-.079,.079])disk(rim,mid+s*.289,y+v,.563,.008,6);
  }
  for(let i=0;i<3;i++){
    const x=mid+(i-1)*facing*.177;
    disk(soot,x,y-.006,.561,.087,12);
    disk(spoke,x,y,.564,.083,12);
    disk([mint,alert,lamp][i],x,y,.567,.075,12);
    if(i===0){
      const pt=(u,v)=>[x+u*facing,y+v,.571];
      patch(ink,[pt(-.047,-.046),pt(-.041,.014),pt(.047,.048),pt(.029,-.022)]);
      brace(mint,x-.047*facing,y-.046,x+.022*facing,y+.022,.011,.574);
    }else if(i===1){
      patch(ink,[[x-.069,y,.571],[x,y+.048,.571],[x+.069,y,.571],[x,y-.048,.571]]);
      disk("flSignal",x,y,.574,.03,10);
      disk(ink,x,y,.577,.018,8);
    }else{
      for(let j=0;j<10;j++){
        const a=j*Math.PI/5,u=Math.cos(a),v=Math.sin(a);
        brace(ink,x+.041*u,y+.041*v,x+.064*u,y+.064*v,.013,.571);
      }
      disk(ink,x,y,.571,.03,12);
    }
  }
}

// Polished facets on the flywheel catch the light from the arcade roof.
function machineBrass(p,x,y){
  for(let i=0;i<18;i++){
    const angle=i*Math.PI/9;
    const point=(r,a)=>[x+r*Math.cos(a),y+r*Math.sin(a),.558];
    const end=angle+Math.PI/9;
    const finish=i>=3 && i<=7 ? "flSignal" : i>=12 && i<=14 ? gold : spoke;
    p.patch(finish,[point(.194,angle),point(.206,angle),point(.206,end),point(.194,end)]);
  }
  for(let i=0;i<6;i++){
    const a=i*Math.PI/3+.31,u=Math.cos(a),v=Math.sin(a);
    p.brace(gold,x+.065*u,y+.065*v,x+.183*u,y+.183*v,.008,.546);
    p.disk(i===3?lamp:gold,x+.202*u,y+.202*v,.56,.009,6);
  }
  p.disk(lamp,x,y,.565,.031,6);
  p.disk(ink,x,y,.569,.018,6);
  p.disk("flSignal",x-.156,y-.05,.577,.011,8);
}

function handPress(p,facing){
  colourKey(p,facing);
  const {rect,brace,band,disk}=p;
  rect(ink,-.534,1.362,.506,1.194,.588);
  quill(p,-.819,1.603,.508,.47,.108);
  for(const x of [-1.086,-.562,.024]){
    rect(wood,x,1.36,.516,.049,.583);
    rect(copper,x,1.539,.52,.05,.085);
  }
  rect(teal,-.52,1.358,.527,.093,.505);
  brace(steel,-.78,1.36,-.431,1.514,.058,.534);
  // Six spokes join a turned rim, with a raised crank pin on one spoke.
  const x=-.808,y=1.354;
  for(let i=0;i<3;i++){
    const a=i*Math.PI/3+.31,u=.193*Math.cos(a),v=.193*Math.sin(a);
    brace(spoke,x-u,y-v,x+u,y+v,.024,.54);
  }
  band(copper,x,y,.186,.225,.537,.552,18);
  band(spoke,x,y,.19,.21,.555,.556,18);
  disk(iron,x,y,.55,.067);
  disk(spoke,x,y,.56,.047);
  disk(soot,x,y,.563,.023,6);
  disk(gold,x-.156,y-.05,.565,.026);
  disk(wood,x-.156,y-.05,.576,.017);
  machineBrass(p,x,y);
  for(const u of [-.455,-.09]){
    rect(steel,u,1.342,.535,.029,.47);
    rect(spoke,u,1.502,.539,.052,.13);
  }
  rect(iron,-.27,1.324,.541,.332,.431);
  rect(soot,-.27,1.453,.546,.451,.056);
  rect(copper,-.27,1.477,.549,.443,.014);
  rect(rim,-.27,1.548,.546,.037,.107);
  for(let i=0;i<4;i++)rect(iron,-.27,1.514+.021*i,.55,.056,.011);
  brace(spoke,-.439,1.567,-.108,1.63,.016,.553);
  for(const u of [-.439,-.108])disk(wood,u,u<-.27?1.567:1.63,.557,.021,8);
  impression(p,-.267,facing);
  rect(wood,-.529,1.078,.544,1.21,.074);
  quill(p,-.55,1.071,.5443,.74,.074);
  rect(copper,-.529,1.104,.554,1.21,.017);
  for(const u of [-1.07,-.56,.03])rect(steel,u,1.074,.559,.026,.026);
}

function hijackedRelay(p){
  const {rect,brace,disk,band}=p;
  // Twin take-up reels flank the residual amber waveform. All three
  // silhouettes stay beneath the original frame of the receiver.
  for(const s of [-1,1]){
    const x=s*.74;
    disk(soot,x,.946,.455,.163,16);
    band(steel,x,.946,.104,.15,.46,.468,14);
    for(let i=0;i<3;i++){
      const a=i*Math.PI/3+.4,u=.113*Math.cos(a),v=.113*Math.sin(a);
      brace(copper,x-u,.946-v,x+u,.946+v,.018,.469);
    }
    disk(spoke,x,.946,.474,.044,8);
    disk(rim,x,.946,.477,.017,6);
    rect(iron,x,1.228,.521,.32,.091);
    rect(alert,x,1.228,.526,.147,.036);
    for(let i=0;i<4;i++)rect(ink,s*(.968+.073*i),.328,.575,.027,.206);
    for(let i=0;i<2;i++)rect(rim,s*1.207,.199+i*.26,.576,.035,.021);
    brace(copper,.604*s,.808,.748*s,.775,.02,.47);
  }
  // Both dies are inset on the glass beneath the projecting reels and wave bars.
  for(const s of [-1,1])samples(p,s*.41,1.119,.4366,.46,.148);
  rect(ink,0,1.227,.522,.96,.079);
  for(let i=-3;i<=3;i++)rect(i===0?alert:lamp,.113*i,1.227,.527,.071,.023);
}

export function fitPressEquipment(truck,receiver){
  for(const s of [-1,1]){
    // Seat the case against the door between its latch and the side light.
    box(truck,ink,keyX/2.75,keyY/1.85,s*.548/1.2,.606/2.75,.23/1.85,.014/1.2);
    handPress(panel(truck,([x,y,d])=>[x/2.75,y/1.85,s*d/1.2],s),-s);
    hijackedRelay(panel(receiver,([x,y,d])=>[x/3.1,y/1.3,s*d/1.2],s));
  }
}

// These five letters are cast into one backlit panel under the clock.
function broadcastLamp({rect,brace}){
  rect(soot,0,1.554,.034,1.95,.647);
  rect(copper,0,1.554,.037,1.873,.561);
  rect(ink,0,1.554,.04,1.827,.517);
  const letters=[
    [[0,0,0,1, .7,1, .7,0, 0,0]],
    [[0,0,0,1, .7,0, .7,1]],
    [[0,0,.32,1,.4,1,.72,0],[.15,.4,.58,.4]],
    [[.04,0,.6,0],[.32,0,.32,1],[.04,1,.6,1]],
    [[0,0,0,1,.65,1,.65,.54,0,.54],[.25,.54,.7,0]]
  ];
  letters.forEach((strokes,i)=>{
    const l=[-.776,-.467,-.044,.271,.56][i],at=x=>l+x*.308;
    for(const line of strokes)for(let j=0;j<line.length-2;j+=2){
      brace(alert,at(line[j]),1.39+line[j+1]*.329,at(line[j+2]),1.39+line[j+3]*.329,.056,.046);
    }
  });
}

// Reuse the existing clock plinth. The conical bells sit above head height,
// set back from the eaves. The lower inlays stay tight to the brickwork.
export function clockBroadcast(block){
  const m=mesh("press-clock-broadcast"),front=block.z-block.d/2;
  const p=panel(m,([u,v,d])=>[block.x+u,v,front-d],-1);
  const {rect,disk,brace,band}=p;
  rect(iron,0,1.535,.008,3.28,2.77);
  rect(ink,0,1.535,.011,3.16,2.65);
  rect(steel,0,2.89,.026,3.43,.094);
  rect(copper,0,2.833,.03,3.34,.03);
  rect(steel,0,.183,.026,3.34,.119);
  for(let i=0;i<8;i++)rect(iron,0,.3+i*.098,.016,3.1,.048);
  for(const s of [-1,1]){
    rect(steel,1.446*s,1.537,.021,.053,2.633);
    rect(teal,.721*s,2.348,.02,1.334,.855);
    for(let i=0;i<5;i++)rect(iron,s*(.19+i*.26),2.348,.024,.123,.73);
    const x=.735*s,y=2.35;
    disk(soot,x,y,.035,.399,18);
    band(bell,x,y,.344,.386,.156,.133,18);
    band(copper,x,y,.298,.344,.118,.156,18);
    band(throat,x,y,.102,.298,.06,.118,18);
    disk(ink,x,y,.062,.105);
    disk(steel,x,y,.064,.054,8);
    for(const k of [-1,1]){
      rect(copper,s*(1.258+k*.04),1.523,.032,.019,.93);
      rect(rim,1.447*s,1.56+k*1.16,.035,.076,.072);
    }
    rect(soot,1.131*s,1.56,.032,.238,.669);
    for(let i=0;i<3;i++)rect(i===2?alert:steel,1.131*s,1.407+.154*i,.038,.119,.068);
    brace(steel,s*.05,2.027,s*.27,1.85,.044,.029);
    // Loops of copper feed both columns from the junction box below.
    brace(copper,1.3*s,1.084,.643*s,.588,.026,.029);
    brace(copper,.65*s,.592,.277*s,.594,.026,.029);
  }
  rect(teal,0,.617,.034,.91,.53);
  rect(iron,0,.617,.039,.822,.447);
  for(let j=-4;j<=4;j++)rect(j===0?alert:lamp,j*.077,.633,.046,.039,.074+(j%3)**2*.051);
  samples(p,0,1.082,.0164,1.57,.240);
  broadcastLamp(p);
  return m;
}

// A three-legged aerial stands on the north studio roof beyond the district.
// The tapered angle iron and the cross braces are visible between the houses.
export function radioStudio(){
  const m=mesh("press-radio-studio"),x=9.85,z=36.75;
  const studio=panel(m,([u,v,d])=>[x+u,v,z-2.9-d],-1);
  const {rect}=studio;
  box(m,iron,x,3.2,z,8.2,7.6,5.8);
  m.faces.pop(); // The steel fascia encloses this roof.
  box(m,steel,x,7,z,8.6,.29,6.16);
  for(const y of [2.52,5.08]){
    rect(ink,0,y,.026,7.56,1.99);
    for(let i=-3;i<=3;i++){
      const u=i*1.036;
      rect((y>3 && (i===-2||i===1))?ivory:teal,u,y,.048,.925,1.73);
      rect(iron,u,y+.24,.075,.93,.11);
    }
    rect(steel,0,y-1.03,.11,7.74,.178);
  }
  for(const s of [-1,1]){
    box(m,copper,x+s*3.92,3.46,z-3.035,.143,6.88,.16);
    box(m,soot,x+s*3.35,7.51,z,.82,.87,4.25);
    m.faces.splice(m.faces.length-2,1); // Vent base inside the roof slab.
  }
  const levels=[7.15,9.72,12.29,14.86,17.43];
  function leg(k,i){
    const r=2.4-.453*i,a=(2*k/3+.5)*Math.PI;
    return [x+r*Math.cos(a),levels[i],z+r*Math.sin(a)];
  }
  for(let k=0;k<3;k++){
    strut(m,steel,leg(k,0),leg(k,4),.187);
    for(let i=0;i<4;i++){
      const a=leg(k,i),b=leg(k+1,i),c=leg(k+1,i+1),d=leg(k,i+1);
      strut(m,i%2?iron:copper,a,b,.148);
      // Above the roof, each horizontal rail terminates inside the two legs.
      if(i>0)m.faces.splice(m.faces.length-6,2);
      strut(m,iron,i%2?b:a,i%2?d:c,.106);
      // The two middle stays likewise have fully embedded ends.
      if(i===1 || i===2)m.faces.splice(m.faces.length-6,2);
    }
  }
  box(m,iron,x,17.44,z,1.75,.29,1.75);
  box(m,copper,x,18.95,z,.16,3.03,.16);
  for(const y of [18.12,19.34]){
    box(m,steel,x,y,z,3.65,.15,.17);
    for(const s of [-1,1])box(m,ivory,x+s*1.71,y,z,.158,1.027,.158);
  }
  box(m,alert,x,20.65,z,.364,.438,.364);
  return m;
}
