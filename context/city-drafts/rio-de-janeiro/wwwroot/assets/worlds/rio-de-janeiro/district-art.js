import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import layout from "../../maps/rio-de-janeiro.json" with {type:"json"};

const models=[];
function part(name){const m=mesh("rio-district-"+name);models.push(m);return m;}
const tau=2*Math.PI;
const palette={
  granite:"#887f74",stone:"#b2a08c",lane:"#9f9486",grout:"#796f63",paver:"#b4a897",
  sand:"#dcc9aa",white:"#eee1c6",cream:"#dfc99e",gold:"#d6a25c",red:"#b8705a",
  green:"#99b6a2",rose:"#ca9281",blue:"#7aa6b1",tile:"#37687b",tileLight:"#5b909d",
  clay:"#a9674d",roof:"#ac7257",roofLight:"#c48d68",wood:"#8e684d",timber:"#b08d66",
  pitch:"#423f38",steel:"#4c6364",copper:"#887558",shadow:"#635e50",glass:"#506e73",
  glassSky:"#8fa7a6",brass:"#ba9b64",lamp:"#f9dc9b",sage:"#658b76",leaf:"#47765a",
  sail:"#cc9471",sailLight:"#deaa82",sailHem:"#986a51",sailLining:"#a47e66",
  saltWood:"#81715e",endWood:"#665646",bayRender:"#90968a",tileMortar:"#647975",
  bottle:"#396362",tidal:"#4a7772",verdigris:"#5a817a",sunTile:"#9ab598",
  oakDark:"#5d4738",oakMid:"#927454",oakWear:"#ba9b73",sunOak:"#d0ad77",
  bronze:"#94856a",rope:"#baa074",whetstone:"#778584",wetStone:"#777e76",sunStone:"#c7b79a"
};
const materials=Object.fromEntries(Object.entries(palette).map(([id,color])=>[
  "bairro-"+id,{color,surface:{kind:id==="glass"||id==="glassSky"?"glass":
    id==="steel"||id==="copper"?"brushed-metal":"limestone",
    cell:["wood","timber","pitch"].includes(id)?2:3,metres:id==="lane"?1.1:.83,strength:.25}}
]));
const mat=id=>"bairro-"+id;
for(const id of ["bottle","tidal","verdigris","sunTile","wetStone"]){
  materials[mat(id)].surface={kind:"wet-tile",cell:1,metres:.76,strength:.40};
}
const block=(m,id,x,y,z,w,h,d)=>box(m,mat(id),x,y,z,w,h,d);
const quad=(m,id,points)=>face(m,mat(id),points);
const rod=(m,id,a,b,width,depth=width)=>strut(m,mat(id),a,b,width,depth);
function floor(m,id,x0,x1,z0,z1,y){
  quad(m,id,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}
const mapBlocks=layout.blocks.filter(b=>b.id?.startsWith("district-"));
const find=id=>mapBlocks.find(b=>b.id==="district-"+id);
// The stone decks use the collision map's surfaces, including both ramp landings.
// Only the cistern grades use these stone decks. Interior surfaces carry their own flooring.
const cisternSurfaces = layout.walkSurfaces.filter(surface => layout.district.grades.some(grade =>
  surface.x >= grade.minX && surface.x <= grade.maxX &&
  surface.z >= grade.minZ && surface.z <= grade.maxZ));
const grades = cisternSurfaces.map(surface => ({
  minX: surface.x - surface.width / 2,
  maxX: surface.x + surface.width / 2,
  minZ: surface.z - surface.depth / 2,
  maxZ: surface.z + surface.depth / 2,
  southY: surface.startY,
  northY: surface.endY
}));
const square = grades.find(grade => grade.southY === grade.northY);
const ascent = grades.find(grade => grade.southY < grade.northY);
const descent = grades.find(grade => grade.southY > grade.northY);
function gradeY(g,z){
  const t=Math.max(0,Math.min(1,(z-g.minZ)/(g.maxZ-g.minZ)));
  return g.southY+(g.northY-g.southY)*t;
}

const lanes=part("lanes");
floor(lanes,"lane",-46.6,-10.9,-30,30,-.012);
// A pale drainage ribbon runs the length of the lower lane, with cross falls
// into narrow stone gutters at each of the two public crossings.
floor(lanes,"grout",-27.92,-27.44,-29.7,29.7,.005);
floor(lanes,"stone",-27.83,-27.55,-29.7,29.7,.010);
for(const z of [-8.7,9.6]){
  floor(lanes,"grout",-45.9,-10.8,z-1.28,z+1.28,.008);
  for(let j=0;j<2;j++)for(let x=-45.8;x< -11;x+=1.42){
    const a=x+j*.32;
    floor(lanes,"paver",a,Math.min(-10.8,a+1.38),z-1.20+j*1.2,z-.045+j*1.2,.014);
  }
}
for(let i=0;i<15;i++){
  const z=-26+i*3.7;
  floor(lanes,"grout",-26.95,-25.9,z,z+.029,.016);
}
function ceramicStripe(model,x,y,z,w,d){
  block(model,"tile",x,y,z,w,.25,d);
  block(model,"white",x,y+.15,z,w+.013,.04,d+.013);
}

const shop=part("estaleiro");
for(const b of mapBlocks.filter(b=>b.id.startsWith("district-shop-")&&!b.id.endsWith("bench")&&!b.id.endsWith("cradle"))){
  block(shop,b.id.includes("side-")?"bayRender":"cream",b.x,b.h/2,b.z,b.w,b.h,b.d);
  ceramicStripe(shop,b.x,.55,b.z,b.w+.025,b.d+.025);
}
for(const d of layout.district.gates){
  const which=d.x>-20?1:-1;
  block(shop,"gold",d.x,3.65,d.z,.32,1.2,2.52);
  for(const sign of [-1,1]){
    block(shop,"timber",d.x+.045*which,1.54,d.z+sign*1.29,.37,3.08,.13);
    block(shop,"green",d.x+.22*which,1.47,d.z+sign*1.75,.105,2.88,.78);
    for(const v of [.33,1.47,2.57])block(shop,"wood",d.x+.28*which,v,d.z+sign*1.75,.075,.095,.74);
  }
  block(shop,"timber",d.x,3.04,d.z,.43,.15,2.85);
  // Cobalt and ivory fan tiles above each working door mark the passage.
  for(let j=0;j<13;j++){
    const a=j*Math.PI/13,b=(j+1)*Math.PI/13;
    const tile=(angle,r)=>[d.x+which*.181,3.08+Math.sin(angle)*r*.56,d.z+Math.cos(angle)*r];
    quad(shop,j%2?"tile":"white",[tile(a,.91),tile(a,1.23),tile(b,1.23),tile(b,.91)]);
  }
}
floor(shop,"grout",-23.06,-10.94,12.24,18.81,.022);
for(let row=0;row<6;row++){
  for(let j=0;j<10;j++){
    const x=-23.02+j*1.42-(row%2)*.71,z=12.40+row*1.04;
    if(x+1.41<=-23.02||x>=-10.97)continue;
    floor(shop,(j+row)%4===0?"wetStone":"granite",Math.max(-23.02,x),Math.min(-10.97,x+1.41),z,z+1.03,.032);
  }
}
for(let x=-22.5;x<=-11.5;x+=1.85){
  block(shop,"wood",x,3.91,15.53,.16,.29,6.47);
  for(const z of [12.55,18.5])rod(shop,"timber",[x,2.85,z],[x,3.91,15.53+(z-15.53)*.66],.095);
}
// Leave a physical opening in the two roof bays above the repair bench.
const roofLight={left:-21.95,right:-19.75,front:15.18,back:17.85};
const roofY=x=>4.16+.54*(x-(-23.35+Math.floor((x+23.35)/3.16)*3.16))/2.9;
for(let i=0;i<4;i++){
  const x=-23.35+i*3.16,z0=11.98,z1=19.09;
  function roofPiece(l,r,s,n){
    if(r<=l||n<=s)return;
    const y=a=>4.16+.54*(a-x)/2.9;
    quad(shop,"roof",[[l,y(l),s],[l,y(l),n],[r,y(r),n],[r,y(r),s]]);
    quad(shop,"endWood",[[l,y(l)-.08,s],[r,y(r)-.08,s],[r,y(r)-.08,n],[l,y(l)-.08,n]]);
  }
  const l=Math.max(x,roofLight.left),r=Math.min(x+2.9,roofLight.right);
  if(r>l){
    roofPiece(x,l,z0,z1); roofPiece(r,x+2.9,z0,z1);
    roofPiece(l,r,z0,roofLight.front); roofPiece(l,r,roofLight.back,z1);
  }else roofPiece(x,x+2.9,z0,z1);
  const glass=(s,n)=>block(shop,"glassSky",x+2.96,4.42,(s+n)/2,.09,.52,n-s);
  if(x+2.96>roofLight.left&&x+2.96<roofLight.right){
    glass(z0,roofLight.front);glass(roofLight.back,z1);
  }else glass(z0,z1);
}
for(const z of [roofLight.front,roofLight.back])rod(shop,"oakDark",[roofLight.left,roofY(roofLight.left),z],[roofLight.right,roofY(roofLight.right),z],.12);
for(const x of [roofLight.left,roofLight.right])block(shop,"oakDark",x,roofY(x),16.515,.12,.16,2.79);
const bench=find("shop-bench"),cradle=find("shop-cradle");
for(let plank=0;plank<3;plank++){
  block(shop,plank===1?"oakMid":"oakDark",bench.x,.86,bench.z+(plank-1)*.284,bench.w,.23,.278);
}
block(shop,"oakWear",bench.x,.925,bench.z-.426,bench.w-.12,.038,.014);
for(const x of [bench.x-1.94,bench.x+1.94])for(const z of [bench.z-.3,bench.z+.3])
  block(shop,"steel",x,.37,z,.13,.74,.14);
// Bottle-green ceramic backs a deep working bay. The upper rack projects
// far enough for the wooden patterns and rope to overlap in a sideways view.
block(shop,"tileMortar",bench.x,1.78,18.61,5.30,2.67,.10);
const glazes=["tidal","bottle","verdigris","tidal","bottle"];
for(let row=0;row<6;row++)for(let col=0;col<12;col++){
  const x=bench.x-2.42+col*.44,y=.68+row*.44;
  block(shop,glazes[(row*3+col*7+Math.floor(col/3))%5],x,y,18.534,.432,.432,.048);
}
for(const x of [bench.x-2.7,bench.x+2.7]){
  block(shop,"oakDark",x,1.96,18.43,.20,3.92,.42);
  block(shop,"stone",x,.21,18.42,.29,.42,.50);
  rod(shop,"saltWood",[x,2.81,18.37],[x,3.57,17.73],.145);
}
block(shop,"endWood",bench.x,3.49,18.10,5.62,.20,.98);
block(shop,"oakMid",bench.x,2.47,18.37,5.10,.15,.17);
for(const [i,length] of [[0,.82],[1,.70],[2,.57]]){
  const x=bench.x-2.14+i*.34;
  rod(shop,"bronze",[x,2.47,18.31],[x,2.47,18.13],.035);
  rod(shop,"oakWear",[x,2.38,18.16],[x+.07,2.08,18.16],.062);
  rod(shop,"whetstone",[x+.07,2.11,18.16],[x+.13,2.38-length,18.16],.095,.025);
}
// A shipwright's square and two nesting hull templates break up the silhouette.
rod(shop,"brass",[bench.x-.92,2.31,18.16],[bench.x-.92,1.53,18.16],.066);
rod(shop,"oakWear",[bench.x-.92,1.53,18.16],[bench.x-.23,1.53,18.16],.095);
for(let j=0;j<2;j++){
  const cx=bench.x+.37+j*.32,z=18.12-j*.05;
  const points=[[cx-.32,2.32,z],[cx-.25,2.08,z],[cx-.02,1.82,z],[cx+.33,1.65,z],[cx+.59,1.60,z]];
  for(let k=1;k<points.length;k++)rod(shop,j?"oakWear":"oakDark",points[k-1],points[k],.056);
}
for(let ring=0;ring<3;ring++){
  const points=Array.from({length:17},(_,i)=>[bench.x+1.77+(.20+ring*.025)*Math.cos(i*tau/16),
    1.92+(.36+ring*.025)*Math.sin(i*tau/16),18.19-ring*.021]);
  for(let i=1;i<points.length;i++)rod(shop,"rope",points[i-1],points[i],.049);
}
rod(shop,"rope",[bench.x+1.91,1.66,18.11],[bench.x+2.04,1.24,18.13],.042);
block(shop,"whetstone",bench.x+1.11,1.02,bench.z-.13,.47,.09,.22);
block(shop,"oakWear",bench.x-.91,1.04,bench.z+.06,.61,.14,.20);
rod(shop,"steel",[bench.x-1.03,1.07,bench.z+.05],[bench.x-.91,1.21,bench.z+.05],.075);

function clipRectangle(poly,left,right,bottom,top){
  for(const [axis,limit,sign] of [[0,left,1],[0,right,-1],[1,bottom,1],[1,top,-1]]){
    const next=[];
    for(let i=0;i<poly.length;i++){
      const a=poly[i],b=poly[(i+1)%poly.length],da=(a[axis]-limit)*sign,db=(b[axis]-limit)*sign;
      if(da>=0)next.push(a);
      if((da>=0)!==(db>=0))next.push(a.map((v,j)=>v+(b[j]-v)*da/(da-db)));
    }
    poly=next;
  }
  return poly;
}
// Each roof sash admits a separate beam of the bay's existing afternoon sun.
// Clip the beam to individual tiles and planks so it preserves the joints.
const sunX=.48/.78,sunZ=.39/.78;
for(let sash=0;sash<3;sash++){
  const l=roofLight.left+sash*(roofLight.right-roofLight.left)/3+.055;
  const r=roofLight.left+(sash+1)*(roofLight.right-roofLight.left)/3-.055;
  const opening=[[l,roofY(l),roofLight.front],[l,roofY(l),roofLight.back],
    [r,roofY(r),roofLight.back],[r,roofY(r),roofLight.front]];
  block(shop,"saltWood",l-.047,roofY(l),16.515,.09,.13,2.67);
  const wallZ=18.505;
  const wall=opening.map(([x,y,z])=>[x+(wallZ-z)*sunX/sunZ,y-(wallZ-z)/sunZ]);
  for(let row=0;row<6;row++)for(let col=0;col<12;col++){
    const x=bench.x-2.42+col*.44,y=.68+row*.44;
    const patch=clipRectangle(wall,x-.216,x+.216,y-.216,y+.216);
    if(patch.length>=3)quad(shop,"sunTile",patch.map(([px,py])=>[px,py,wallZ]));
  }
  function ontoFloor(y){return opening.map(([x,h,z])=>[x+(h-y)*sunX,z+(h-y)*sunZ]);}
  for(let plank=0;plank<3;plank++){
    const z=bench.z+(plank-1)*.284;
    const patch=clipRectangle(ontoFloor(.978),bench.x-bench.w/2,bench.x+bench.w/2,z-.139,z+.139);
    if(patch.length>=3)quad(shop,"sunOak",patch.map(([px,pz])=>[px,.978,pz]));
  }
  const litFloor=ontoFloor(.036);
  for(let row=0;row<6;row++)for(let j=0;j<10;j++){
    const x=-23.02+j*1.42-(row%2)*.71,z=12.40+row*1.04;
    const patch=clipRectangle(litFloor,x,x+1.41,z,z+1.03);
    if(patch.length>=3)quad(shop,"sunStone",patch.map(([px,pz])=>[px,.036,pz]));
  }
}
for(let j=0;j<3;j++){
  const x=cradle.x-1.19+j*1.18;
  for(const s of [-1,1])rod(shop,"wood",[x,.035,cradle.z-s*.37],[x,1.01,cradle.z+s*.40],.12);
}
for(const side of [-1,1]){
  const profile=[[-1.48,.84,.12],[-.87,.67,.38],[.1,.65,.44],[.92,.74,.33],[1.5,1.0,.04]];
  for(let i=1;i<profile.length;i++){
    const p=profile[i-1],q=profile[i];
    const edge=(a,h)=>[cradle.x+a[0],a[1]+h,cradle.z+side*a[2]*(1+h*.45)];
    quad(shop,"timber",[edge(p,0),edge(p,.25),edge(q,.25),edge(q,0)]);
  }
}
for(const x of [-20.7,-14.1]){
  rod(shop,"steel",[x,3.94,15.5],[x,3.37,15.5],.025);
  block(shop,"steel",x,3.29,15.5,.58,.13,.39);
  block(shop,"lamp",x,3.20,15.5,.49,.035,.30);
}

const houses=part("streets");
// A cantilevered sail loft marks the market turn. All brackets sit overhead.
// The gap over the door frames a view right through to the other street.
const loft=part("market-sail-loft");
const shadeRects=[];
for(const [from,to] of [[10.82,14.98],[16.04,19.03]]){
  const count=Math.ceil((to-from)/.52),span=(to-from)/count;
  for(let seam=0;seam<count;seam++){
    const z=from+seam*span;
    const profile=[[-10.75,3.99],[-10.01,3.73],[-9.30,3.37],[-8.83,3.29]];
    for(let i=1;i<profile.length;i++){
      const [x0,y0]=profile[i-1],[x1,y1]=profile[i];
      quad(loft,seam%4===0?"sand":seam%3===0?"sailLight":"sail",
        [[x0,y0,z],[x0,y0,z+span],[x1,y1,z+span],[x1,y1,z]]);
      quad(loft,"sailLining",[[x0,y0-.034,z],[x1,y1-.034,z],[x1,y1-.034,z+span],[x0,y0-.034,z+span]]);
    }
    const dip=.10+.055*Math.sin((seam+.5)*.9);
    quad(loft,seam%4===0?"sand":"sailHem",[[-8.82,3.30,z],[-8.82,3.30,z+span],
      [-8.82,3.21,z+span],[-8.82,3.21-dip,z+span*.5],[-8.82,3.21,z]]);
  }
  for(const z of [from+.07,(from+to)/2,to-.07]){
    rod(loft,"saltWood",[-10.72,3.74,z],[-8.85,3.19,z],.086,.11);
    rod(loft,"steel",[-10.72,2.77,z],[-9.14,3.22,z],.055);
    block(loft,"bronze",-10.74,2.80,z,.16,.29,.15);
  }
  rod(loft,"oakDark",[-8.9,3.20,from],[-8.9,3.20,to],.075);
  shadeRects.push([from,to]);
}
// Project the canopy to the original black-and-white paving. A ribbon
// retains its basalt even on the shaded side of the sun line.
function sailShade(base){
  const shade=mesh("rio-market-canopy-shade");
  const paving=base.meshes.find(m=>m.id==="rio-wave-promenade");
  for(const original of paving.faces){
    if(original.material!=="chalk"&&original.material!=="basalt")continue;
    const corners=original.indices.map(i=>paving.vertices[i]);
    if(corners.some(p=>p[1]>.02))continue;
    const y=corners[0][1]+.028;
    for(const [from,to] of shadeRects){
      const west=-10.75+(3.99-y)*sunX,east=-8.83+(3.29-y)*sunX;
      // Shear into the footprint coordinates so the shade follows the sloping eave.
      const dz=x=>((east-x)*3.99+(x-west)*3.29)/(east-west)*sunZ-y*sunZ;
      const plane=corners.map(([x,,z])=>[x,z-dz(x)]);
      const patch=clipRectangle(plane,west,east,from,to);
      if(patch.length>=3)face(shade,original.material==="basalt"?"basaltShade":"stoneShade",
        patch.map(([x,z])=>[x,y,z+dz(x)]));
    }
  }
  return shade;
}
function townHouse(b,index){
  const colors=["green","red","cream","gold","blue","rose"];
  const body=colors[index%colors.length],front=b.x+b.w/2,back=b.x-b.w/2;
  const lower=b.z-b.d/2,upper=b.z+b.d/2,h=b.h;
  block(houses,body,b.x,h/2,b.z,b.w,h,b.d);
  block(houses,"stone",b.x,.30,b.z,b.w+.09,.60,b.d+.09);
  block(houses,"cream",b.x,h-.08,b.z,b.w+.23,.18,b.d+.28);
  const ridge=b.x-.14*b.w;
  quad(houses,"roof",[[back-.18,h+.05,lower-.2],[back-.18,h+.05,upper+.2],
    [ridge,h+1.0,upper+.2],[ridge,h+1.0,lower-.2]]);
  quad(houses,"clay",[[ridge,h+1.0,lower-.2],[ridge,h+1.0,upper+.2],
    [front+.2,h+.05,upper+.2],[front+.2,h+.05,lower-.2]]);
  for(let j=0;j<3;j++){
    const cz=lower+b.d*(j+.5)/3;
    for(let level=0;level<h-1.4;level+=2.75){
      const y=1.45+level,door=level===0&&j===1,wh=door?2.38:1.25,cy=door?1.19:y;
      block(houses,"pitch",front+.02,cy,cz,.06,wh,1.25);
      block(houses,door?"wood":"glass",front+.065,cy,cz,.045,wh-.16,1.02);
      if(!door){
        block(houses,"glassSky",front+.102,y+.26,cz,.02,.22,.96);
        block(houses,"cream",front+.15,y-.65,cz,.28,.105,1.46);
        block(houses,"green",front+.12,y,cz+.80,.09,1.25,.36);
      }
    }
  }
  const faceZ=index%2?upper:lower,s=index%2?1:-1;
  for(let i=0;i<3;i++){
    const cx=back+b.w*(i+.5)/3;
    block(houses,"wood",cx,2.03,faceZ+s*.044,1.24,1.67,.095);
    block(houses,index%2?"tile":"glass",cx,2.05,faceZ+s*.106,1.04,1.37,.045);
    block(houses,"white",cx,2.1,faceZ+s*.135,.064,1.42,.03);
  }
  if(index%3===0){
    block(houses,"sand",front+.35,3.19,b.z,.78,.17,b.d-.64);
    for(const y of [3.42,3.92])block(houses,"steel",front+.70,y,b.z,.05,.055,b.d-.69);
    for(let z=lower+.48;z<upper-.32;z+=.89)block(houses,"steel",front+.70,3.58,z,.045,.70,.045);
  }
  block(houses,"red",back+b.w*.29,h+.66,b.z-.28*b.d,.51,1.4,.56);
}
mapBlocks.filter(b=>b.id.startsWith("district-house-")).forEach(townHouse);

const slope=part("terrace");
for(const g of grades){
  const {minX:l,maxX:r,minZ:s,maxZ:n,southY:a,northY:b}=g;
  quad(slope,g===square?"sand":"granite",[[l,a+.01,s],[l,b+.01,n],[r,b+.01,n],[r,a+.01,s]]);
  for(const x of [l,r])quad(slope,"stone",[[x,0,s],[x,a+.02,s],[x,b+.02,n],[x,0,n]]);
  for(let z=s+.25;z<n;z+=g===square?1.9:.71){
    const y=gradeY(g,z)+.015;
    quad(slope,"grout",[[l,y,z],[l,y+.004,z+.027],[r,y+.004,z+.027],[r,y,z]]);
  }
}
for(const b of mapBlocks.filter(b=>b.id.startsWith("district-rail-"))){
  const alongZ=b.d>b.w,grade=b.id.includes("ascent") ? ascent : b.id.includes("return") ? descent : square;
  const p=(t,h)=>{const x=b.x+(alongZ?0:b.w*(t-.5)),z=b.z+(alongZ?b.d*(t-.5):0);
    return [x,gradeY(grade,z)+h,z];};
  const count=Math.ceil(Math.max(b.w,b.d)/1.60);
  for(let i=0;i<=count;i++)rod(slope,"steel",p(i/count,0),p(i/count,1.02),.065);
  for(const h of [.40,.98])rod(slope,h>.5?"timber":"steel",p(0,h),p(1,h),h>.5?.115:.042);
}
const tower=part("cisterna"),tx=-40.5,tz=3.10;
for(const dx of [-1.17,1.17])for(const dz of [-1.17,1.17]){
  block(tower,"cream",tx+dx,5.11,tz+dz,.34,4.22,.34);
  rod(tower,"tileLight",[tx+dx,3.28,tz+dz],[tx-dx,6.94,tz+dz],.11);
}
function drum(id,low,high,r1,r2){
  for(let j=0;j<12;j++){
    const pt=(a,r,y)=>[tx+r*Math.cos(a*tau/12),y,tz+r*Math.sin(a*tau/12)];
    quad(tower,id,[pt(j,r1,low),pt(j,r2,high),pt(j+1,r2,high),pt(j+1,r1,low)]);
  }
}
drum("steel",6.86,7.35,1.64,1.94);drum("tile",7.35,10.70,1.93,1.93);
for(const h of [7.54,8.17,9.98,10.57])drum("white",h,h+.115,1.95,1.95);
drum("clay",10.70,11.55,2.16,.62);drum("copper",11.55,12.19,.62,.29);
block(tower,"brass",tx,12.36,tz,.08,.39,.08);
for(let i=0;i<12;i++){
  const a=i*tau/12,point=(dy,offset)=>[tx+1.951*Math.cos(a+offset),dy,tz+1.951*Math.sin(a+offset)];
  quad(tower,"white",[point(8.52,0),point(9.06,-.15),point(9.59,0),point(9.06,.15)]);
}
// Tiled basin and quay bollard provide the same blue-and-ivory cue at ground level.
for(const [x,z,y] of [[-36.8,4.55,3],[-11.65,11.44,0]]){
  block(tower,"tile",x,y+.38,z,.92,.76,.62);block(tower,"white",x,y+.79,z,1.02,.095,.71);
  block(tower,"brass",x,y+.91,z,.11,.20,.11);
}

// Clear the three original closed house bays. All other waterfront art,
// including the boats, radio, mosaic and panorama, keeps its original mesh.
function openFrontage(m){
  if(m.id!=="rio-waterfront-frontage")return m;
  const removed=[-8.7,9.6,15.7];
  return {...m,faces:m.faces.filter(f=>{
    const p=f.indices.map(i=>m.vertices[i]);
    if(!p.every(v=>v[0]>-19.5&&v[0]<-8.5))return true;
    const centre=p.reduce((sum,v)=>sum+v[2],0)/p.length;
    return !removed.some(z=>Math.abs(centre-z)<3.04);
  })};
}
export function withQuayDistrict(base){
  const district=[...models,sailShade(base)];
  return {...base,materials:{...base.materials,...materials},meshes:[...base.meshes.map(openFrontage),...district],
    instances:[...base.instances,...district.map(m=>instance(m.id,0,0,0))]};
}
