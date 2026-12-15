// Yerevan Station · material and light study by UX/UI 07.
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {addUmberPassenger, umberPassengerMaterials} from "../../mechanics/umber-passenger.js";

const atlas = new URL("./station-materials.webp", import.meta.url).href;
const bays = [[-15.65,2.4],[-12.35,2.4],[-9.05,2.4],[-5.75,2.4],[-2.58,2.12],[4.06,1.54],[7,2.78],[10.35,2.44],[13.06,1.68],[18.42,1.52]];
const lampStations = [-22,-15,-9,-3,4,11,18];
const stone = (color,metres=1.05) => ({color,surface:{kind:"limestone",cell:0,metres,strength:.76,roughness:.92,specular:.025}});
const slate = color => ({color,surface:{kind:"wet-tile",cell:1,metres:1.68,strength:.68,roughness:.48,specular:.16}});
const metal = color => ({color,surface:{kind:"brushed-metal",cell:2,metres:1.7,strength:.42,roughness:.53,specular:.18}});
const glass = color => ({color,surface:{kind:"glass",cell:3,metres:.76,strength:.63,roughness:.35,specular:.19}});
const paints = {
  tuff:stone("#b8846a"), rose:stone("#aa715c"), apricot:stone("#c9977c"), dusk:stone("#976e64"),
  mortarBed:stone("#78655f"), archShade:stone("#453c40"), sill:slate("#948473"),
  slabShade:slate("#6f665e"), joint:slate("#484448"), pavement:slate("#82766e"), slabWarm:slate("#948171"),
  bracket:metal("#35464b"), postEdge:metal("#6c756d"), brass:metal("#b5905e"),
  fascia:metal("#4f5a61"), underRoof:metal("#414549"), soffit:metal("#4c5356"),
  enamel:metal("#283d53"), ivory:{color:"#ffdf9e"}, lampGlass:{color:"#fff2c9"},
  coach:metal("#294a4b"), coachDark:metal("#283e40"), coachLip:metal("#647875"),
  lining:metal("#9e8968"), stripe:metal("#ac864e"), roof:metal("#556364"), cabin:{color:"#343b3d"},
  windowA:glass("#333e43"), windowB:glass("#41464a"), fog:glass("#57636a"),
  fogMiddle:glass("#414e54"), fogRim:glass("#384248"), drip:glass("#84918e"),
  lampRim:metal("#8d653c"), lampBody:{color:"#f6bc75"}, lampCore:{color:"#fff0c5"},
  recess:metal("#273941"), carriageTimber:metal("#735344"), seatTop:metal("#856d55"),
  coatMoss:{color:"#525749"}, coatUmber:{color:"#69554a"}, coatIndigo:{color:"#485564"},
  hat:{color:"#443f3c"}, shadedFace:{color:"#a37d66"}, shirtLight:{color:"#aa9681"},
  trackShadow:{color:"#34383d"}, dampStone:slate("#726b65"),
  cutEdge:stone("#b68e76"), oxidisedEdge:metal("#927454"),
  transom:glass("#554b42"), transomLit:glass("#9a7755"), transomCool:glass("#3d494d"),
  paneRail:metal("#877e6e"), ceilingAmber:{color:"#cc9557"},
  rimEnamel:metal("#455757"), rimShadow:metal("#333d3c"), rimOxide:metal("#895d45"),
  rimBright:metal("#b19e83"), rimSteel:metal("#857f72"), glassSeal:{color:"#2b302f"},
  hairUmber:{color:"#483a34"}, skinLight:{color:"#b39371"}, lapelShade:{color:"#474746"}
};

// Use actual lamp positions to tint the stone. The texture represents pores
// and tooling; the warm pool and the cool daylight are independent of it.
function lampWeight(x,y,z) {
  let strongest=0;
  for (const station of lampStations) {
    const dx=Math.min(Math.abs(x+5.2),Math.abs(x-.9));
    const dz=z-station;
    const dy=y-3.96;
    strongest=Math.max(strongest,Math.exp(-dx*dx/26-dz*dz/8-dy*dy/37));
  }
  return strongest;
}

const localPaint = new Set(["tuff","rose","apricot","dusk","pavement","slabWarm","sill","archShade"]);
const clamp01=n=>Math.max(0,Math.min(1,n));

function floorGain(x,z) {
  // Trace a low side ray back through the existing arcade. Only the arched
  // opening transmits warm light; the masonry between adjacent bays stays cool.
  const height=(x+8.78)/1.72;
  const intercept=z-.53*height;
  const bay=Math.round((intercept+19)/6.6);
  const span=Math.abs(intercept-(-19+bay*6.6));
  const top=Math.max(0,height-2.85);
  const aperture=bay>=0 && bay<=6 && height>.42 ?
    clamp01((2.03-Math.hypot(span,top))/.32)*clamp01((height-.42)/.45) : 0;
  const sky=clamp01((x-1.45)/4);
  const lamp=lampWeight(x,0,z);
  return [.64+1.01*aperture+.27*lamp+.27*sky,.70+.73*aperture+.17*lamp+.30*sky,
    .78+.44*aperture+.08*lamp+.35*sky];
}

function vertexGain(x,y,z,normal) {
  if (normal[1]>.75 && y>=-.04 && y<.12 && x>=-9.1 && x<6 && Math.abs(z)<25)
    return floorGain(x,z).map(gain=>.72+.28*gain);
  return [1,1,1];
}

function divideSlabs(model) {
  if (model.id!=="station-platform")return model;
  const result={...model,vertices:[...model.vertices],faces:[]};
  for(const f of model.faces) {
    const points=f.indices.map(i=>model.vertices[i]);
    if(!["pavement","slabWarm"].includes(f.material) || !points.every(p=>Math.abs(p[1])<.0001)) {
      result.faces.push(f);continue;
    }
    const [p,q,,s]=points,steps=5,first=result.vertices.length;
    for(let v=0;v<=steps;v++)for(let u=0;u<=steps;u++) {
      result.vertices.push(p.map((a,i)=>a+(q[i]-a)*u/steps+(s[i]-a)*v/steps));
    }
    for(let v=0;v<steps;v++)for(let u=0;u<steps;u++) {
      const a=first+v*(steps+1)+u;
      result.faces.push({material:f.material,indices:[a,a+1,a+steps+2,a+steps+1]});
    }
  }
  return result;
}

function lightStone(model,materials) {
  const faces=model.faces.map(f=>{
    if (!localPaint.has(f.material)) return f;
    let x=0,y=0,z=0;
    for (const index of f.indices) {
      const p=model.vertices[index]; x+=p[0]; y+=p[1]; z+=p[2];
    }
    const count=f.indices.length;
    const floor=f.material==="pavement" || f.material==="slabWarm";
    const field=floor ? floorGain(x/count,z/count) : null;
    const level=floor ? Math.round(21*field[0]) : Math.round(6*lampWeight(x/count,y/count,z/count));
    const id=f.material+"-lamplight-"+level;
    if (!materials[id]) {
      const base=materials[f.material], w=level/6;
      const rgb=[1,3,5].map((start,i)=>{
        const channel=parseInt(base.color.slice(start,start+2),16);
        // Bake most of the broad illumination into the slab itself. The optional
        // vertex light only modulates the final fraction between adjacent samples.
        const gain=floor ? .28+.72*field[i] : [.79+.47*w,.76+.34*w,.80+.17*w][i];
        return Math.min(255,Math.round(channel*gain)).toString(16).padStart(2,"0");
      });
      materials[id]={...base,color:"#"+rgb.join("")};
    }
    return {...f,material:id};
  });
  return {...model,faces};
}

// Each seated body is built around its own chair in the aisle. Turning the
// local profile exposes the temple and nose as the player passes the window.
function commuter(m,x,y,z,scale,cloth,heading) {
  const c=Math.cos(heading),s=Math.sin(heading);
  const point=(front,height,across)=>[x-scale*(front*c+across*s),y+height*scale,z+scale*(front*s-across*c)];
  function form(material,levels,segments=12) {
    const rings=levels.map(([height,front,radius,halfWidth])=>Array.from({length:segments},(_,i)=>{
      const a=i*2*Math.PI/segments;
      return point(front+radius*Math.cos(a),height,halfWidth*Math.sin(a));
    }));
    for(let j=1;j<rings.length;j++)for(let i=0;i<segments;i++){
      const next=(i+1)%segments;
      face(m,material,[rings[j-1][i],rings[j-1][next],rings[j][next],rings[j][i]]);
    }
  }
  form(cloth,[[0,.04,.20,.24],[.28,-.015,.18,.27],[.45,-.01,.16,.29],[.55,.005,.10,.18],[.58,.018,.075,.085]]);
  form("shadedFace",[[.51,.035,.068,.065],[.64,.045,.072,.082],[.66,.04,.065,.072]]);
  form("shadedFace",[[.59,.09,.067,.062],[.63,.071,.112,.091],[.70,.053,.134,.11],[.80,.044,.138,.115],[.87,.02,.112,.10],[.90,.018,.066,.066]]);
  form("hairUmber",[[.805,.014,.137,.121],[.87,.006,.137,.119],[.926,-.001,.107,.096],[.945,-.01,.02,.024]]);
  for(const side of [-1,1]) {
    const patch=(mat,coords)=>face(m,mat,coords.map(([f,h,a])=>point(f,h,side*a)));
    patch("lapelShade",[[.147,.49,.23],[.090,.558,.102],[.17,.44,.05],[.186,.313,.082]]);
    patch("hairUmber",[[.00,.82,.118],[.13,.815,.094],[.10,.742,.099],[-.08,.74,.104]]);
    patch("skinLight",[[.048,.754,.117],[.023,.765,.119],[.012,.722,.115],[.044,.71,.113]]);
    patch("hairUmber",[[.153,.794,.076],[.178,.788,.042],[.172,.78,.045],[.15,.782,.079]]);
    patch("skinLight",[[.177,.780,.020],[.207,.713,0],[.170,.704,.028]]);
  }
  face(m,"shirtLight",[point(.103,.55,-.071),point(.105,.55,.071),point(.172,.442,.012)]);
}

// Rolled rim, flange and recessed gasket are separate curved sections. The
// scuffs follow the exposed sill; the rubber and the glass stay unpainted.
function windowFrame(m) {
  const outline=[];
  const radius=.12,halfWidth=1.405,halfHeight=.704;
  for(let corner=0;corner<4;corner++){
    const cornerAngle=corner*Math.PI/2;
    const centreZ=(corner===0||corner===3?1:-1)*(halfWidth-radius);
    const centreY=(corner<2?1:-1)*(halfHeight-radius);
    for(let i=0;i<=8;i++){
      const a=cornerAngle+i*Math.PI/16, nz=Math.cos(a),ny=Math.sin(a);
      outline.push({z:centreZ+radius*nz,y:centreY+radius*ny,nz,ny});
    }
  }
  function point(p,x,offset){return [x,1.88+p.y+offset*p.ny,7+p.z+offset*p.nz];}
  const bevel=[
    [6.226,.079,"rimShadow"],[6.205,.072,"rimEnamel"],[6.198,.052,"rimEnamel"],
    [6.188,.042,"rimSteel"],[6.190,.034,"rimBright"],[6.210,.022,"rimOxide"],
    [6.225,.015,"glassSeal"],[6.246,.004,"glassSeal"],[6.287,-.014,"rimShadow"]
  ];
  for(let i=0;i<outline.length;i++){
    const p=outline[i],q=outline[(i+1)%outline.length];
    for(let j=1;j<bevel.length;j++){
      const [x1,r1]=bevel[j-1],[x2,r2,material]=bevel[j];
      face(m,material,[point(p,x1,r1),point(q,x1,r1),point(q,x2,r2),point(p,x2,r2)]);
    }
  }
  function blemish(z,y,width,height,material,tilt=0){
    face(m,material,[[6.196,y,z],[6.196,y+height,z+width*.31],
      [6.196,y+height*.52+tilt,z+width],[6.196,y+tilt,z+width*.87]]);
  }
  // Salt and oxidation collect by the ends of the sill and beneath fasteners.
  for(const side of [-1,1])for(let i=0;i<37;i++){
    const t=(i+.4)/37, len=.009+.053*Math.sin(i*14.6+side)**2;
    const z=7+side*(1.18-.88*t*t)+.029*Math.sin(i*7.3);
    blemish(z,1.119+.019*Math.cos(i*9.3),len,.0025+.004*Math.sin(i*3.4)**2,
      i%4===0?"rimBright":"rimOxide",.0018*Math.sin(i));
  }
  for (const z of [5.63,6.27,7.71,8.37])for(const y of [1.108,2.65]){
    const head=(angle,r,x)=>[x,y+r*Math.sin(angle),z+r*Math.cos(angle)];
    for(let i=0;i<10;i++){
      const a=i*Math.PI/5,b=(i+1)*Math.PI/5;
      face(m,"rimShadow",[head(a,.014,6.195),head(b,.014,6.195),head(b,.010,6.185),head(a,.010,6.185)]);
      face(m,"rimSteel",[head(a,.010,6.185),head(b,.010,6.185),[6.184,y,z]]);
    }
    face(m,"rimShadow",[[6.182,y-.006,z-.004],[6.182,y-.005,z-.006],[6.182,y+.006,z+.004],[6.182,y+.005,z+.006]]);
  }
}

function ceilingLamp(m,x,y,z,r) {
  for (let k=0;k<10;k++) {
    const a=k*Math.PI/5,b=(k+1)*Math.PI/5;
    const ring=(angle,radius,height)=>[x+Math.cos(angle)*radius,y+height,z+Math.sin(angle)*radius];
    face(m,"lampRim",[ring(a,r*.56,.16),ring(b,r*.56,.16),ring(b,r*1.65,.06),ring(a,r*1.65,.06)]);
    face(m,"lampBody",[ring(a,r,.055),ring(b,r,.055),ring(b,r*.58,-.093),ring(a,r*.58,-.093)]);
    face(m,"lampCore",[ring(a,r*.58,-.093),ring(b,r*.58,-.093),[x,y-.115,z]]);
  }
}

function transom(m,z) {
  const radius=1.94, x=-8.865, y=2.84;
  const rim=a=>[x,y+radius*Math.sin(a),z+radius*Math.cos(a)];
  for(let i=0;i<16;i++) {
    const a=i*Math.PI/16,b=(i+1)*Math.PI/16;
    const material=i<3?"transomLit":i>9?"transomCool":"transom";
    face(m,material,[[x,y,z],rim(a),rim(b)]);
    if(i%4===0)strut(m,"bracket",[x+.016,y,z],[x+.016,...rim(a).slice(1)],.046);
  }
  strut(m,"paneRail",[x+.034,y,z-radius],[x+.034,y,z+radius],.065);
}

function wornBase(m,z,side) {
  // Shallow losses in the exposed corner of the lowest course, not a uniform overlay.
  const edge=z+side*2.19;
  for(let i=0;i<8;i++) {
    const y=.08+i*.108, pos=edge+side*(.16+.025*Math.sin(i*5+z));
    face(m,"cutEdge",[[-8.532,y,pos],[-8.532,y+.028,pos-.041],[-8.532,y+.071,pos+.014]]);
  }
}

function wetPatch(m,x,z,length,width,seed) {
  const roofline=[];
  for(let i=0;i<24;i++) {
    const a=i*Math.PI/12, waviness=.87+.1*Math.sin(5*a+seed)+.07*Math.cos(9*a+seed);
    roofline.push([x+width*Math.cos(a)*waviness,.007,z+length*Math.sin(a)*waviness]);
  }
  for(let i=0;i<roofline.length;i++)face(m,"dampStone",[[x,.007,z],roofline[(i+1)%roofline.length],roofline[i]]);
}

function addTransomPanels(m) {
  for(let z=-19;z<=22;z+=6.6) {
    transom(m,z);
    for(const side of [-1,1]) {
      wornBase(m,z,side);
      const edge=z+side*2.19;
      box(m,"dusk",-8.51,.21,edge,.18,.42,.45);
      box(m,"apricot",-8.50,2.79,edge,.24,.10,.54);
      box(m,"tuff",-8.52,2.69,edge,.20,.065,.48);
      for(let inc=-1;inc<=1;inc++) {
        const mid=edge+inc*.11;
        strut(m,"dusk",[-8.39,2.62,mid-.045],[-8.39,2.73,mid],.024);
        strut(m,"dusk",[-8.39,2.73,mid],[-8.39,2.62,mid+.045],.024);
      }
    }
    for (const offset of [-.96,.96]) {
      box(m,"recess",-8.869,1.65,z+offset,.024,3.09,1.75);
      box(m,"lampRim",-8.838,2.01,z+offset,.032,.022,1.72);
      box(m,"carriageTimber",-8.827,.59,z+offset,.041,.79,1.69);
    }
  }
}

function stationDetails(platform) {
  const m=mesh("yerevan-station-material-details");
  windowFrame(m);
  // The recessed arcade supplies its own glass, sill and stone reveals.
  if (!platform.meshes.some(mesh => mesh.id === "yerevan-tuff-arcade")) addTransomPanels(m);
  for(const z of lampStations) {
    for(const x of [-5.2,.9])ceilingLamp(m,x,3.89,z,.185);
    wetPatch(m,-4.95,z+.72,1.84,.61,z);
    wetPatch(m,.82,z+1.22,1.53,.38,z+2);
  }
  // Foreground, middle and opposite-side layers share a single aperture.
  // The artist's animated passenger and her wiping arm occupy the near layer.
  for (const z of [4.28,5.71,7.11,8.56,9.98]) {
    box(m,"recess",9.395,2.04,z,.042,.92,1.23);
    box(m,"paneRail",9.363,2.25,z,.028,.032,1.26);
    box(m,"carriageTimber",9.354,2.05,z+.64,.052,1.22,.076);
    box(m,"carriageTimber",9.33,1.52,z,.10,.105,1.3);
  }
  for(const z of [4.95,6.30,7.73,9.08]) {
    box(m,"seat",8.52,1.36,z,.79,.33,.20);
    box(m,"seatTop",8.52,1.54,z,.81,.055,.21);
    strut(m,"lampRim",[7.64,2.50,z],[9.30,2.50,z],.029);
  }
  for(const [x,z,size,coat,heading] of [[8.12,7.99,.88,"coatMoss",-.86],[8.61,6.76,.86,"coatUmber",.64],[9.06,5.92,.93,"coatIndigo",1.06]]) {
    box(m,"seat",x+.13,1.43,z,.24,.46,.49);
    if(coat==="coatUmber") addUmberPassenger(m,x,1.32,z,size,heading);
    else commuter(m,x,1.32,z,size,coat,heading);
  }
  for(const z of [5.77,7.95,9.84])ceilingLamp(m,8.90,2.34,z,.092);
  for(const [z,width] of bays) {
    for(let i=0;i<5;i++) {
      const pos=z+width*(i/5-.48), span=.024+.03*(.5+.5*Math.sin(z+i));
      face(m,"oxidisedEdge",[[6.229,1.158,pos],[6.229,1.164,pos+span],[6.229,1.17,pos+.017]]);
    }
  }
  // People beyond the far concourse keep the walking platform and signs clear.
  for(const [x,z,h,coat] of [[-6.55,29.8,1.04,"coatMoss"],[-7.23,30.2,.99,"coatUmber"],[2.50,34.9,1.03,"coatIndigo"]]) {
    box(m,coat,x,.83*h,z,.36,.81*h,.27);
    box(m,"hat",x,1.54*h,z,.23,.19,.23);
    box(m,"shadedFace",x,1.40*h,z-.035,.18,.19,.19);
    for(const dx of [-.105,.105])box(m,"trackShadow",x+dx,.30*h,z,.12,.60*h,.15);
  }
  return m;
}

export function applyStationMaterials(platform) {
  const materials={...platform.materials,...paints,...umberPassengerMaterials};
  const button=umberPassengerMaterials.travellerButton;
  materials.travellerButton={...button,surface:{kind:"brushed-metal",cell:2,metres:.05,
    strength:.16,roughness:.58,specular:.16}};
  const detail=stationDetails(platform);
  return {...platform,materials, meshes:[...platform.meshes,detail].map(m=>lightStone(divideSlabs(m),materials)),
    instances:[...platform.instances,instance(detail.id,0,0,0)],
    lighting:{direction:[.69,.59,-.42],color:"#ffdaaa",ambient:"#c3c9d3",vertexGain},
    surfaceAtlas:{url:atlas}};
}

const glassPlane=6.288;

// Height of the lower and upper edges of a broad palm sweep across the pane.
// The lower edge bows towards the seated passengers; the upper one rises
// sooner and thins out above the pointing hand.
function wipeEdges(u) {
  const wave=u*Math.PI;
  return [
    1.38+.14*Math.sin(wave+.20)+.068*Math.sin(2.7*wave-.66)-.049*Math.sin(4.3*wave+.17),
    2.12+.20*Math.sin(wave+.39)+.080*Math.sin(2.34*wave-.92)+.035*Math.sin(4.8*wave+.25)
  ];
}

function condensationFilm() {
  const left=5.61,width=2.78,bottom=1.18,top=2.58;
  const pane=(u,y)=>[6.306,y,left+width*u];
  const ease=t=>{const v=clamp01(t);return v*v*(3-2*v);};
  const strips=[],beads=[];
  function section(u) {
    const [lower,upper]=wipeEdges(u);
    const rows=[{y:bottom,density:1}];
    const feather=.11+.045*Math.sin(4.2*u+.9)**2;
    const featherSteps=18;
    for(let i=0;i<=featherSteps;i++){
      const t=i/featherSteps;
      rows.push({y:lower+feather*(2*t-1),density:1-ease(t)});
    }
    for(let i=0;i<=featherSteps;i++){
      const t=i/featherSteps;
      rows.push({y:upper+feather*(2*t-1),density:ease(t)});
    }
    rows.push({y:top,density:1});
    return rows;
  }
  const columns=27;
  for(let col=0;col<columns;col++){
    const u0=col/columns,u1=(col+1)/columns,u=(u0+u1)/2;
    const a=section(u0),b=section(u1);
    for(let j=1;j<a.length;j++){
      const y=(a[j-1].y+b[j-1].y+a[j].y+b[j].y)/4;
      const d=(a[j-1].density+a[j].density)/2;
      const cool=.35+.05*Math.sin(5.3*u+1.7*y)+.04*Math.cos(8*u-4*y);
      const rim=.10*Math.exp(-15*Math.min(u,1-u));
      const missed=.12*Math.exp(-((u-.10)**2)/.016-((y-1.68)**2)/.081)
        +.08*Math.exp(-((u-.91)**2)/.009-((y-2.16)**2)/.048);
      const rested=.025+(cool+rim)*d+missed*(1-d);
      const initial=.37+.14*d+.04*Math.cos(3.3*y-5*u);
      const arrival=.12+.70*(1-u)+.05*Math.sin(3.9*y+6*u);
      const points=[pane(u0,a[j-1].y),pane(u1,b[j-1].y),pane(u1,b[j].y),pane(u0,a[j].y)];
      strips.push({points,color:[142,157,160],initial,rested,arrival});
    }
  }
  // Broken capillary runs sit against the upper rubber. A few longer rivulets
  // catch the light; the centre remains clear enough to read the passenger.
  for(let i=0;i<72;i++){
    const seed=i*42.79, u=(i+.5+.25*Math.sin(seed))/72;
    const width=.0005+.0012*Math.sin(seed*2)**2;
    const y=top-.007-.18*Math.sin(seed+.7)**2, length=.011+.102*Math.sin(seed*.47)**6;
    const drift=.0018*Math.cos(seed),base=pane(u,y-length);
    beads.push({color:[179,195,197],opacity:.07+.11*Math.sin(seed*1.7)**2,points:[
      pane(u+.001,y),pane(u+width+drift,y-length*.77),base,pane(u-width+drift,y-length*.75)]});
  }
  function render(progress) {
    return strips.map(({points,color,initial,rested,arrival})=>{
      const swept=ease((progress-arrival+.1)/.24);
      return {points,color,opacity:initial+(rested-initial)*swept};
    }).concat(beads);
  }
  const closed=render(0),clear=render(1);
  return progress=>progress<=0?closed:progress>=1?clear:render(progress);
}
const windowFilm=condensationFilm();

// The ground silhouette follows the same arch radius, piers, and transom
// mullions as the geometry overhead. It is resident world-space geometry.
function arcadeShadows() {
  const faces=[];
  for(let z=-19;z<=22;z+=6.6) {
    const project=(height,offset)=>[-8.78+height*1.72,.014,Math.max(-24.96,Math.min(24.96,z+offset+.53*height))];
    const shadow=(points,opacity)=>faces.push({points,color:[31,37,46],opacity});
    for(const side of [-1,1]) {
      const near=side*1.99,far=side*2.31;
      shadow([project(.28,near),project(2.85,near),project(2.85,far),project(.28,far)],.29);
    }
    for(let i=0;i<19;i++) {
      const a=Math.PI*i/19,b=Math.PI*(i+1)/19;
      const ring=(angle,r)=>project(2.85+r*Math.sin(angle),r*Math.cos(angle));
      shadow([ring(a,1.99),ring(b,1.99),ring(b,2.31),ring(a,2.31)],.27);
      if(i%5===0)
        shadow([project(2.85,-.023),ring(a-.013,1.99),ring(a+.013,1.99),project(2.85,.023)],.20);
    }
    for(const bar of [-1.3,0,1.3])
      shadow([project(.32,bar-.035),project(2.84,bar-.035),project(2.84,bar+.035),project(.32,bar+.035)],.23);
    shadow([project(2.45,-1.98),project(2.45,1.98),project(2.50,1.98),project(2.50,-1.98)],.23);
  }
  return faces;
}
const castShadows=arcadeShadows();

function puddleGlints(camera,eye) {
  const faces=[];
  const t=eye/(eye+3.89);
  for(const station of lampStations)for(const pendant of [-5.2,.9]) {
    const x=camera.x+(pendant-camera.x)*t, z=camera.z+(station-camera.z)*t;
    const distance=Math.hypot(x-camera.x,z-camera.z);
    if(distance<.9 || distance>11 || x< -6.35 || x>3.3)continue;
    const ux=(x-camera.x)/distance,uz=(z-camera.z)/distance;
    const onGround=(along,across)=>[x+along*ux-across*uz,.019,z+along*uz+across*ux];
    const wet=.48+.52*Math.sin(x*1.35+z*.51)**2;
    for(let i=-5;i<=5;i++){
      const spread=i/5,center=spread*(.22+.042*distance);
      const uneven=Math.sin(17*i+station);
      const half=(.028+.038*(1-spread*spread))*(1+.22*uneven);
      const across=.019*uneven;
      faces.push({color:[242,183,115],opacity:wet*(.28-.17*Math.abs(spread)),points:[
        onGround(center-.014,across-half),onGround(center+.014,across-half*.63),
        onGround(center+.023,across+half),onGround(center-.009,across+half*.67)]});
    }
  }
  return faces;
}
function paneReflection(faces,bay,width,z,y,rx,ry,color,opacity) {
  const low=bay-width/2+.012,high=bay+width/2-.012;
  if(z+rx<low || z-rx>high || y+ry<1.20 || y-ry>2.56)return;
  const points=[];
  for(let i=0;i<14;i++){
    const angle=i*2*Math.PI/14;
    points.push([glassPlane,Math.min(2.56,Math.max(1.20,y+ry*Math.sin(angle))),
      Math.min(high,Math.max(low,z+rx*Math.cos(angle)))]);
  }
  faces.push({color,opacity,points});
}

function windowReflections(faces,camera,eye) {
  const distance=glassPlane-camera.x, oblique=Math.atan2(Math.abs(camera.z-7),distance);
  const fresnel=.035+.32*(1-Math.cos(oblique))**2;
  const low=5.623,high=8.377;
  const pane=(y,z)=>[glassPlane,y,Math.min(high,Math.max(low,z))];
  faces.push({color:[52,76,89],opacity:fresnel,points:[pane(1.188,low),pane(2.57,low),pane(2.57,high),pane(1.188,high)]});

  // Reflect the actual side arcade in the wipe. Its reflection moves relative
  // to the independently positioned passengers, including on an oblique approach.
  const scale=distance/(distance+glassPlane+8.78);
  for(let station=-19;station<=22;station+=6.6){
    const reflected=(angle,radius)=>pane(eye+scale*(2.84+radius*Math.sin(angle)-eye),
      camera.z+scale*(station+radius*Math.cos(angle)-camera.z));
    const centre=camera.z+scale*(station-camera.z);
    if(centre+2.25*scale<=low || centre-2.25*scale>=high)continue;
    for(let i=0;i<14;i++){
      const a=Math.PI*i/14,b=Math.PI*(i+1)/14;
      const points=[reflected(a,1.94),reflected(b,1.94),reflected(b,2.14),reflected(a,2.14)];
      if(points.every(p=>p[1]>2.57 || p[1]<1.19))continue;
      points.forEach(p=>{p[1]=Math.max(1.19,Math.min(2.57,p[1]));});
      faces.push({points,color:[143,108,84],opacity:.021+fresnel*.42});
    }
  }
  for(const lamp of lampStations){
    const portion=distance/(distance+glassPlane+5.2);
    const z=camera.z+(lamp-camera.z)*portion, y=eye+(3.89-eye)*portion;
    paneReflection(faces,7,2.78,z,y,.058,.088,[217,154,90],.045+fresnel*.24);
    paneReflection(faces,7,2.78,z,y,.026,.030,[239,188,120],.13+fresnel*.60);
  }
}

// Intersect the eye-to-virtual-lamp ray with the pane. The reflected lamps
// move across the glass as the player walks; the seats behind it do not.
export function stationGlassFaces(camera,eye=1.33,wipeProgress=1) {
  const distance=glassPlane-camera.x;
  if(distance<=.05 || distance>18)return [];
  const faces=castShadows.concat(puddleGlints(camera,eye),windowFilm(wipeProgress));
  if(Math.abs(camera.z-7)<18)windowReflections(faces,camera,eye);
  for(const [bay,width] of bays){
    if(Math.abs(camera.z-bay)>25)continue;
    for(const lampZ of lampStations) {
      const proportion=distance/(distance+glassPlane-.9);
      const z=camera.z+(lampZ-camera.z)*proportion;
      const y=eye+(3.88-eye)*proportion;
      paneReflection(faces,bay,width,z,y,.115,.085,[245,163,82],.042);
      paneReflection(faces,bay,width,z,y,.074,.048,[248,170,87],.085);
      paneReflection(faces,bay,width,z,y,.043,.028,[255,210,143],bay===7?.19:.29);
      paneReflection(faces,bay,width,z,y,.033,.012,[255,237,195],bay===7?.48:.70);
      const nearPost=distance/(distance+glassPlane-4.1);
      const postZ=camera.z+(lampZ-camera.z)*nearPost, half=.087*nearPost;
      const left=Math.max(bay-width/2,postZ-half), right=Math.min(bay+width/2,postZ+half);
      if(right>left)faces.push({color:[35,49,55],opacity:.12,points:[
        [glassPlane,1.20,left],[glassPlane,2.56,left],[glassPlane,2.56,right],[glassPlane,1.20,right]]});
    }
  }
  return faces;
}
