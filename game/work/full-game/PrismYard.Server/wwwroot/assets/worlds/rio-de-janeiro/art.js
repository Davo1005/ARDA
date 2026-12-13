// ARDA-CITY-RIO · Original environment design by UX/UI 03.
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import layout from "../../maps/rio-de-janeiro.json" with {type:"json"};

const colours = {
  chalk:"#e8dfc9", basalt:"#343c3e", joint:"#c4bba7", kerb:"#d7c8b0",
  surf:"#b2d8cf", sea:"#43878d", shallows:"#6fa7a2", shine:"#a5c7bd",
  distant:"#91a99d", forest:"#47776b", tree:"#365c53", granite:"#9b9a8a",
  graniteDark:"#778477", graniteLight:"#b8ae96", sunRock:"#c7b99c",
  bone:"#e9cfa7", coral:"#ce705b", ochre:"#e2a063", blush:"#e0a08b",
  whitewash:"#dcd8c0", glass:"#608787", recess:"#394f52", iron:"#3e5456",
  deepTeal:"#235f65", enamel:"#378684", brass:"#dfb572", cream:"#f3ddad",
  wood:"#936e48", shadow:"#827d69", palmTrunk:"#8a8368", palmRing:"#a09575",
  leaves:"#487459", leafSun:"#739360", leafShade:"#385d4d", lamp:"#ffdb90",
  canvasRed:"#d85e49",canvasIvory:"#f4dfb6",cup:"#f7e4c8",paper:"#e6d7b6",
  print:"#586a64",fold:"#c2b197",coffee:"#50362c",pine:"#376e69",lime:"#8ba454",
  stoneShade:"#8e9082",stoneHalfShade:"#b1b19d",contactStone:"#666d60",contactBasalt:"#1f2929",basaltShade:"#252e31",basaltHalfShade:"#2c3538",
  paneSea:"#486b70",paneSky:"#88abaa",paneInterior:"#3d5154",paneGlint:"#adc8c2",
  mullion:"#c1b7a2",canvasHem:"#9a503c",canvasShade:"#a49377",drip:"#b4ac93",
  tideLine:"#637e78",bayStone:"#a8ac95",bayLeaf:"#709080",bayMist:"#bbc7b7",
  mistForest:"#7f9687",mistLichen:"#97a18c",mistRock:"#adae96",hillForest:"#627c65",hillScrub:"#78866c",lichen:"#929780",rockBase:"#a3a490",rockWarm:"#aba995",rockCrown:"#b7b09b",
  distantPane:"#718e88",hullBlue:"#456e77",hullWhite:"#dfdbc6",hullRed:"#a36d55"
};
const materials = Object.fromEntries(Object.entries(colours).map(([key,color])=>[key,{color}]));
function finish(keys,kind,cell,metres,strength){
  for(const key of keys.split(" "))materials[key].surface={kind,cell,metres,strength};
}
finish("chalk basalt","limestone",0,1.24,.94);
finish("granite graniteDark graniteLight sunRock forest tree","limestone",1,8,.9);
finish("kerb bone whitewash coral blush ochre joint","limestone",3,1.12,.71);
finish("wood palmRing palmTrunk","limestone",2,.91,.92);
finish("enamel deepTeal brass iron","brushed-metal",3,.78,.54);
finish("sea shallows","wet-tile",2,4.4,.69);
finish("glass paneSea paneSky paneGlint","glass",3,3.2,.20);
finish("mistForest mistLichen mistRock hillForest hillScrub lichen rockBase rockWarm rockCrown","limestone",1,7.5,.76);
finish("contactStone contactBasalt stoneShade stoneHalfShade basaltShade basaltHalfShade","limestone",0,1.24,.94);
finish("bayStone drip","limestone",3,2.1,.55);
const tau = Math.PI*2;
const models=[];
function part(id){const model=mesh("rio-"+id);models.push(model);return model;}
function floor(model,material,x0,x1,z0,z1,y){
  face(model,material,[[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0]]);
}
function upright(model,material,cx,cz,y,h,radius,sides=12){
  for(let i=0;i<sides;i++){
    const a=tau*i/sides,b=tau*(i+1)/sides;
    const edge=(angle,height)=>[cx+radius*Math.cos(angle),height,cz+radius*Math.sin(angle)];
    face(model,material,[edge(a,y),edge(a,y+h),edge(b,y+h),edge(b,y)]);
  }
}

const shore=part("wave-promenade");
floor(shore,"chalk",-11,10.4,-31,31,0);
// The two narrow stone ribbons change width together but turn at different intervals.
for(const centre of [-7.8,-3.6,.6,4.8,8.3]){
  const outer=Math.abs(centre)>7;
  function stoneEdges(z){
    const bend=(outer?.55:.91)*Math.sin(z*.72+centre*.39)+.20*Math.sin(z*1.44+centre*.78);
    const width=.24+.13*(1+Math.cos(z*.72+centre*.39));
    return [centre+bend-width,centre+bend+width];
  }
  for(let z=-31;z<31;z+=.5){
    const [a,b]=stoneEdges(z),[c,d]=stoneEdges(z+.5);
    face(shore,"basalt",[[a,.012,z],[c,.012,z+.5],[d,.012,z+.5],[b,.012,z]]);
  }
}
for(let z=-30;z<31;z+=3)box(shore,"joint",-.3,.005,z,20.4,.007,.021);
box(shore,"kerb",10.4,.38,0,.7,.76,60);
box(shore,"chalk",10.4,.79,0,.90,.11,60);
floor(shore,"sea",10.76,118,-74,105,-1.52);
floor(shore,"shallows",10.76,15,-38,41,-1.495);
for(let i=0;i<105;i++){
  const x=12+((i*73)%799)/10,z=-35+((i*193)%1200)/10;
  const length=1.2+(i%7)*.44;
  face(shore,i%3?"shine":"surf",[[x,-1.47,z],[x+.25,-1.47,z+.09],
    [x+length,-1.47,z+.23],[x+length*.67,-1.47,z+.12]]);
}

// Split the projected fabric footprint at the edges of the paving ribbons so the
// same stone pattern and atlas continue from full light to the cool shade.
const pavingFaces=shore.faces.filter(f=>f.material==="chalk"||f.material==="basalt")
  .map(f=>({material:f.material,points:f.indices.map(i=>shore.vertices[i])}))
  .filter(f=>f.points.every(p=>p[1]<.02));
function clipToRim(points,rim){
  for(let i=0;i<rim.length&&points.length;i++){
    const a=rim[i],b=rim[(i+1)%rim.length];
    const side=p=>(b[0]-a[0])*(p[2]-a[2])-(b[2]-a[2])*(p[0]-a[0]);
    const next=[];
    for(let j=0;j<points.length;j++){
      const p=points[j],q=points[(j+1)%points.length],s=side(p),t=side(q);
      if(s>=0)next.push(p);
      if((s>=0)!==(t>=0))next.push(p.map((v,k)=>v+(q[k]-v)*s/(s-t)));
    }
    points=next;
  }
  return points;
}
function shadeRim(x,z,rx,rz){
  return Array.from({length:16},(_,i)=>[x+rx*Math.cos(tau*i/16),0,z+rz*Math.sin(tau*i/16)]);
}
function shadePaving(rim,lift,light,dark){
  const xs=rim.map(p=>p[0]),zs=rim.map(p=>p[2]);
  const x0=Math.min(...xs),x1=Math.max(...xs),z0=Math.min(...zs),z1=Math.max(...zs);
  for(const tile of pavingFaces){
    if(tile.points.every(p=>p[2]<z0)||tile.points.every(p=>p[2]>z1)||
       tile.points.every(p=>p[0]<x0)||tile.points.every(p=>p[0]>x1))continue;
    const clipped=clipToRim(tile.points,rim);
    if(clipped.length>=3)face(shore,tile.material==="basalt"?dark:light,clipped.map(([px,py,pz])=>[px,py+lift,pz]));
  }
}
function castCanopyShade(x,z,radius,height){
  const dx=.48/.78*height,dz=.39/.78*height;
  shadePaving(shadeRim(x+dx,z+dz,radius*1.055,radius*1.055),.009,"stoneHalfShade","basaltHalfShade");
  shadePaving(shadeRim(x+dx,z+dz,radius*.985,radius*.985),.016,"stoneShade","basaltShade");
  // The cross-foot, pole and fabric receive the same fixed afternoon light.
  // The short, dense contact patch joins the hard pole shadow to the canopy.
  shadePaving(shadeRim(x+.05,z+.05,.47,.40),.024,"stoneShade","basaltShade");
  shadePaving(shadeRim(x+.04,z+.03,.30,.26),.032,"contactStone","contactBasalt");
  const w=.075,len=Math.hypot(dx,dz),nx=-dz/len*w,nz=dx/len*w;
  shadePaving([[x-nx,0,z-nz],[x+dx-nx,0,z+dz-nz],[x+dx+nx,0,z+dz+nz],[x+nx,0,z+nz]],
    .036,"contactStone","contactBasalt");
}

const hills=part("bay-granite");
// Profile heights and the vegetation boundary vary continuously around the hill.
function headland(cx,cz,rx,rz,height,lean,seed){
  const profile=[[0,1],[.13,.91],[.38,.73],[.63,.56],[.84,.43],[.94,.30],[.99,.15],[1,0]];
  const sides=48;
  function point(angle,h){
    const upper=profile.findIndex((ring,i)=>i>0&&ring[0]>=h);
    const [lo,r0]=profile[upper-1],[hi,r1]=profile[upper];
    const radius=r0+(r1-r0)*(h-lo)/(hi-lo);
    const variation=1+.075*Math.cos(3*angle+seed)+.04*Math.sin(5*angle+2.3*h+seed);
    return [cx+h*lean+rx*radius*variation*Math.cos(angle),-2+h*height,
      cz+rz*radius*variation*Math.sin(angle)];
  }
  function slope(angle){
    const valley=.5+.5*Math.cos(3*angle+seed+.45*Math.sin(2*angle));
    const edge=.14+.27*valley+.055*Math.sin(7*angle+seed)+.025*Math.sin(13*angle+seed*.61);
    return [0,.48*edge,edge-.027,edge,edge+.027,.56,.71,.84,.93,.98,1];
  }
  const rock=["rockBase","rockBase","rockWarm","rockWarm","rockWarm","rockCrown"];
  for(let i=0;i<sides;i++){
    const a=tau*i/sides,b=tau*(i+1)/sides,ha=slope(a),hb=slope(b);
    for(let k=0;k<ha.length-1;k++){
      let mat=k<4?["hillForest","hillForest","hillScrub","lichen"][k]:rock[k-4];
      if(height<=20)mat=k<3?"mistForest":k<5?"mistLichen":"mistRock";
      const lo=point(a,ha[k]),hi=point(a,ha[k+1]),nextHi=point(b,hb[k+1]),nextLo=point(b,hb[k]);
      if(k<ha.length-2)face(hills,mat,[lo,hi,nextHi]);
      face(hills,mat,[lo,nextHi,nextLo]);
    }
  }
}
headland(13,63,19,14,29,3,1.2);
headland(-9,67,19,15,13,-2,3.4);
headland(37,65,24,12,10,3,2.7);
headland(-44,66,31,16,20,1,4.3);

// A curved inhabited shore below the larger headlands gives the water a far edge.
const coast=part("inhabited-bay");
const bank=[[10,37],[20,42],[30,47],[42,51],[54,51.5],[66,50],[79,45],[93,41]];
for(let i=0;i<bank.length-1;i++){
  const [x,z]=bank[i],[nx,nz]=bank[i+1];
  face(coast,"bayStone",[[x,-1.55,z],[x,-.50,z],[nx,-.50,nz],[nx,-1.55,nz]]);
  face(coast,"tideLine",[[x,-1.41,z-.03],[x,-1.10,z-.03],[nx,-1.10,nz-.03],[nx,-1.41,nz-.03]]);
  const rise=2.0+1.2*Math.sin(i*.85)**2,nextRise=2.0+1.2*Math.sin((i+1)*.85)**2;
  face(coast,"bayStone",[[x,-.50,z],[x,.05,z+2],[nx,.05,nz+2],[nx,-.50,nz]]);
  face(coast,"bayLeaf",[[x,.05,z+2],[x,rise,z+10],[nx,nextRise,nz+10],[nx,.05,nz+2]]);
  face(coast,"bayLeaf",[[x,rise,z+10],[x,rise+1.5,z+22],[nx,nextRise+1.5,nz+22],[nx,nextRise,nz+10]]);
  // Leave two wooded inlets between separate neighbourhoods. The second row
  // sits uphill, with parapets and window pairs visible above the nearer roofs.
  if(i===2||i===5)continue;
  const walls=["bayStone","bayMist","bone","blush","whitewash"];
  for(let row=0;row<2;row++)for(let k=0;k<3+(i%2);k++){
    const t=.13+k*.22+(row ? .11:0);
    const bx=x+(nx-x)*t,bz=z+(nz-z)*t+4.4+row*7.5+(k%2)*.32;
    const ground=.16+row*(rise-.1),w=2.15+((k*3+i)%4)*.49;
    const h=1.38+((i*3+k*5+row)%5)*.42+row*.66,depth=2.4;
    const facade=bz-depth/2;
    box(coast,walls[(i+k+row)%walls.length],bx,ground+h/2,bz,w,h,depth);
    box(coast,row?"bayStone":"hullRed",bx,ground+h+.07,bz,w+.17,.15,depth+.1);
    for(let yy=.78;yy<h-.22;yy+=.91)for(const sign of [-1,1]){
      box(coast,"distantPane",bx+sign*w*.23,ground+yy,facade-.02,w*.20,.36,.045);
    }
  }
}
function fishingBoat(x,z,length){
  const bow=x+length*.53,stern=x-length*.49,beam=length*.19,water=-1.43;
  const gunwale=[[stern,water+.35,z-beam*.72],[x,water+.40,z-beam],[bow,water+.53,z],
    [x,water+.4,z+beam],[stern,water+.35,z+beam*.72]];
  for(let i=0;i<gunwale.length;i++){
    const a=gunwale[i],b=gunwale[(i+1)%gunwale.length],low=p=>[x+(p[0]-x)*.92,water-.05,z+(p[2]-z)*.72];
    face(coast,"hullBlue",[a,b,low(b),low(a)]);
    strut(coast,"hullWhite",a,b,.05);
  }
  face(coast,"wood",[...gunwale].reverse());
  box(coast,"hullWhite",x-.2,water+.69,z,length*.31,.64,beam*.95);
  box(coast,"paneSea",x-.2,water+.81,z-beam*.49,length*.26,.23,.03);
  box(coast,"hullRed",x-.2,water+1.03,z,length*.39,.10,beam*1.25);
  strut(coast,"wood",[x+.47,water+.40,z],[x+.52,water+2.38,z],.045);
}
fishingBoat(19,26.8,4.3);fishingBoat(35.5,34.2,3.5);
for(let z=-28;z<29;z+=2.75){
  box(shore,"drip",10.34,.84,z,.87,.016,.021);
  box(shore,"joint",10.042,.38,z,.018,.68,.031);
}
const city=part("waterfront-frontage");
const plaster=["whitewash","blush","bone","coral","ochre"];
function frontage(x,z,width,depth,h,seed){
  const body=plaster[seed%plaster.length],front=x+width/2;
  box(city,body,x,h/2,z,width,h,depth);
  box(city,"chalk",x,h+.10,z,width+.26,.22,depth+.22);
  const floors=Math.floor((h-1.1)/1.65);
  for(let k=0;k<floors;k++){
    const y=1.4+k*1.65;
    box(city,"recess",front+.018,y,z,.06,.93,depth-.70);
    for(let j=0;j<4;j++){
      const cz=z+(j-1.5)*(depth-.60)/4;
      const pane=(depth-.8)/4-.10,light=(j+seed+k)%4;
      box(city,light===0?"paneInterior":"paneSea",front+.066,y,cz,.045,.82,pane);
      box(city,light===3?"paneSea":"paneSky",front+.094,y+.18,cz,.012,.31,pane-.045);
      if(light===1)box(city,"paneGlint",front+.103,y+.10,cz-pane*.23,.012,.14,pane*.40);
      if(light===0)box(city,"canvasShade",front+.094,y-.12,cz+pane*.27,.014,.42,pane*.18);
      box(city,"mullion",front+.108,y,cz,.029,.83,.034);
      if((j+seed+k)%7===2)box(city,"canvasShade",front+.123,y+.20,cz,.04,.40,pane*.86);
      box(city,"bone",front+.12,y,cz+(depth-.8)/8,.15,1.1,.11);
    }
    box(city,k%3?"whitewash":"bone",front+.17,y-.47,z,.44,.14,depth-.25);
  }
  // Windows on the street-facing corner catch a cooler reflection than the stucco.
  for(let level=0;level<floors;level++){
    const y=1.43+level*1.65,streetZ=z-depth/2;
    for(let n=0;n<3;n++){
      const wx=x+width/2-1.0-n*1.85;
      box(city,"recess",wx,y,streetZ-.025,1.36,1.05,.06);
      box(city,(seed+n+level)%4?"paneSea":"paneInterior",wx,y,streetZ-.07,1.23,.90,.035);
      if((seed+n+level)%4===1)box(city,"wood",wx-.39,y,streetZ-.145,.40,.91,.055);
      box(city,"paneSky",wx,y+.21,streetZ-.10,1.20,.31,.018);
      box(city,"mullion",wx+.15,y,streetZ-.125,.035,.94,.035);
      box(city,"chalk",wx,y-.54,streetZ-.13,1.51,.10,.30);
    }
  }
  box(city,"whitewash",x+.8,h+.55,z+.35,width*.48,.9,depth*.45);
  if(seed%2===0){
    // Fabric shades and café doors occupy the recessed ground floor.
    for(let j=0;j<9;j++){
      const z0=z-depth*.42+j*depth*.84/9,z1=z0+depth*.84/9;
      const awning=[[front,2.6,z0],[front,2.6,z1],[front+1.08,2.14,z1],[front+1.08,2.14,z0]];
      const cloth=j%2?"canvasIvory":seed%4?"pine":"canvasRed";
      face(city,cloth,awning);face(city,j%2?"canvasShade":"canvasHem",[...awning].reverse());
      box(city,cloth,front+1.07,2.04,(z0+z1)/2,.045,.19,z1-z0);
      box(city,"canvasHem",front+1.09,1.95,(z0+z1)/2,.018,.033,z1-z0);
    }
    for(const end of [-1,1])strut(city,"iron",[front,1.66,z+end*depth*.4],
      [front+1.07,2.14,z+end*depth*.4],.035);
  }
  if(seed%3===1){
    for(let j=0;j<6;j++)box(city,"chalk",front+.24,4.5,z-2.2+j*.75,.48,2.42,.105);
  }
}
for(let i=0;i<10;i++)frontage(-14.8,-27+i*6.1,7.6,5.7,5.8+(i*7%5)*1.55,i);
for(let i=0;i<13;i++){
  const h=3+(i*7%9)*.83,x=-27+i*3.1,z=49+(i%3)*1.2;
  box(city,plaster[(i+2)%5],x,h/2,z,2.76,h,3.3);
  const style=i%4;
  for(let y=1,level=0;y<h-.3;y+=1.35,level++){
    if(style===0){
      box(city,"recess",x,y,z-1.68,2.22,.82,.045);
      box(city,"paneSea",x-.46,y,z-1.72,.84,.74,.04);
      box(city,"bone",x,y-.34,z-1.89,2.45,.31,.42);
      box(city,"wood",x+.69,y+.11,z-1.75,.50,.59,.04);
    }else if(style===1){
      for(const off of [-.53,.53]){
        box(city,"paneSea",x+off,y,z-1.68,.58,.76,.045);
        box(city,"paneSky",x+off,y+.15,z-1.71,.56,.21,.025);
        box(city,"pine",x+off-.40,y,z-1.72,.17,.78,.07);
      }
    }else if(style===2){
      const offset=level%2?.22:-.22;
      box(city,"paneInterior",x+offset,y,z-1.68,1.51,.70,.05);
      box(city,"canvasShade",x+offset+.44,y+.06,z-1.72,.49,.53,.04);
      box(city,"whitewash",x+offset,y-.39,z-1.86,1.69,.11,.33);
      if(level===0)box(city,"canvasRed",x+offset,y+.44,z-1.89,1.69,.09,.47);
    }else{
      box(city,"paneSea",x,y,z-1.67,2.15,.47,.04);
      box(city,"paneSky",x,y+.12,z-1.70,2.07,.15,.02);
      box(city,"mullion",x+.25,y,z-1.73,.075,.51,.035);
    }
  }
  if(style===0||style===2)box(city,"bone",x-.35,h+.27,z+.29,1.30,.54,1.19);
}

const palms=part("wind-palms");
function palm(x,z,height,angle){
  const crown=[x+.48*Math.cos(angle),height,z+.48*Math.sin(angle)];
  const mid=[x+.08,height*.48,z+.13];
  strut(palms,"palmTrunk",[x,0,z],mid,.33,.32);
  strut(palms,"palmRing",mid,crown,.25,.24);
  for(let i=0;i<11;i++){
    const a=angle+i*tau/11,dx=Math.cos(a),dz=Math.sin(a);
    const span=2.7+.65*Math.sin(i*2.7),lift=.7+.30*Math.cos(i*2);
    const at=t=>[crown[0]+dx*span*t,crown[1]+Math.sin(t*Math.PI)*lift-t*t*.86,crown[2]+dz*span*t];
    for(let j=0;j<6;j++){
      const t=j/6,end=(j+1)/6,axis=at(t),next=at(end);
      const reach=(.13+.29*Math.sin(Math.PI*(t+.06)))*(1-.36*t);
      for(const sign of [-1,1]){
        const edge=at(end);
        edge[0]-=dz*reach*sign;edge[2]+=dx*reach*sign;edge[1]-=.12;
        const tri=[axis,next,edge],mat=sign>0?"leafSun":i%3?"leaves":"leafShade";
        face(palms,mat,tri);face(palms,mat,[...tri].reverse());
      }
    }
  }
}
for(const [id,angle] of [["palm-south",1.4],["palm-north",2.7],["palm-market",4.2]]){
  const point=layout.blocks.find(block=>block.id===id);
  palm(point.x,point.z,point.h,angle);
}
palm(-14,33,6,.4);palm(-18,34,6.8,2.5);palm(-20,36,5.2,4.1);

const kiosk=part("folded-shell-radio");
for(const block of layout.blocks.filter(b=>b.id.startsWith("radio-")&&b.id.endsWith("-post"))){
  upright(kiosk,"deepTeal",block.x,block.z,0,block.h,.13);
}
const counter=layout.blocks.find(b=>b.id==="radio-counter");
box(kiosk,"enamel",counter.x,.50,counter.z,counter.w,.98,counter.d);
box(kiosk,"cream",counter.x,1.03,counter.z,counter.w+.22,.12,counter.d+.2);
for(let x=-5.55;x<=-1.55;x+=.25)
  box(kiosk,"deepTeal",x,.46,6.51,.032,.83,.04);

// The roof flares toward the bay. Its thin terracotta ribs read from the promenade.
const wings=[];
for(let i=0;i<=18;i++){
  const u=i/18,x=-6.7+7.4*u;
  wings.push({x,front:4.45-.48*Math.sin(Math.PI*u),back:10.45+.22*Math.sin(Math.PI*u),
    y:3.23+.95*Math.sin(Math.PI*(u-.15))**2+.35*u});
}
for(let i=0;i<wings.length-1;i++){
  const a=wings[i],b=wings[i+1],roof=[ [a.x,a.y,a.front],[a.x,a.y+.1,a.back],[b.x,b.y+.1,b.back],[b.x,b.y,b.front] ];
  face(kiosk,"cream",roof);
  face(kiosk,i%3?"bone":"ochre",roof.map(([x,y,z])=>[x,y-.15,z]).reverse());
  face(kiosk,"coral",[[a.x,a.y,a.front],[b.x,b.y,b.front],[b.x,b.y-.15,b.front],[a.x,a.y-.15,a.front]]);
  strut(kiosk,"coral",[a.x,a.y-.17,a.front],[a.x,a.y-.07,a.back],.048,.07);
}
box(kiosk,"deepTeal",-3.4,2.86,5.63,3.35,.72,.19);
const letters={R:[[[0,0],[0,1],[.55,1],[.73,.83],[.73,.66],[.55,.50],[0,.5]],[[.35,.5],[.79,0]]],
  I:[[[.15,1],[.62,1]],[[.39,1],[.39,0]],[[.15,0],[.62,0]]],
  O:[[[.16,0],[0,.19],[0,.78],[.16,1],[.55,1],[.74,.8],[.74,.2],[.57,0],[.16,0]]]};
for(const [i,letter] of [..."RIO"].entries())for(const line of letters[letter]){
  const mark=([x,y])=>[-4.13+i*.61+x*.51,2.63+y*.47,5.50];
  for(let j=1;j<line.length;j++)strut(kiosk,"cream",mark(line[j-1]),mark(line[j]),.056);
}
// A 66 cm tabletop radio. Separate meshes retain the handle, dial pointer and grille at eye level.
const receiver=mesh("rio-tabletop-receiver");
box(receiver,"wood",0,.17,0,.66,.34,.24);
box(receiver,"deepTeal",0,.17,-.124,.61,.285,.015);
for(let i=0;i<15;i++)box(receiver,"brass",-.272+i*.018,.178,-.14,.006,.205,.012);
box(receiver,"cream",.142,.220,-.14,.213,.073,.013);
for(let i=0;i<12;i++)box(receiver,"print",.052+i*.016,.236,-.15,.003,i%3?.014:.025,.006);
box(receiver,"canvasRed",.159,.222,-.157,.006,.059,.004);
for(const x of [.084,.21]){
  const points=Array.from({length:14},(_,i)=>[x+.032*Math.cos(tau*i/14),.104+.032*Math.sin(tau*i/14),-.164]);
  face(receiver,"brass",points.reverse());
  strut(receiver,"iron",[x,.105,-.168],[x+.016,.121,-.168],.005);
}
strut(receiver,"iron",[-.245,.34,.070],[-.39,.74,.11],.008);
strut(receiver,"wood",[-.14,.392,0],[.14,.392,0],.023);
for(const x of [-.14,.14])box(receiver,"brass",x,.36,0,.018,.058,.022);
box(kiosk,"paper",-2.63,1.104,6.99,.39,.025,.26);
for(let i=0;i<7;i++)box(kiosk,"print",-2.63,1.12,6.90+i*.023,i%3?.13:.24,.005,.005);
upright(kiosk,"cup",-4.26,7.04,1.09,.13,.048);
floor(kiosk,"coffee",-4.286,-4.234,7.014,7.066,1.221);

const furniture=part("promenade-furniture");
function sunshade(x,z,radius,high){
  castCanopyShade(x,z,radius,high);
  box(furniture,"iron",x,.052,z,.51,.075,.125);
  box(furniture,"iron",x,.052,z,.125,.075,.51);
  upright(furniture,"wood",x,z,0,high,.039);
  const point=(a,r,y)=>[x+r*Math.cos(a),y,z+r*Math.sin(a)];
  for(let i=0;i<12;i++){
    const a=i*tau/12,b=(i+1)*tau/12,mid=(a+b)/2;
    const crown=[x,high+.5,z],tip=point(mid,radius*.99,high-.10);
    const aRim=point(a,radius,high),bRim=point(b,radius,high);
    const colour=i%2?"canvasIvory":"canvasRed";
    for(const triangle of [[aRim,crown,tip],[tip,crown,bRim]]){
      face(furniture,colour,triangle);face(furniture,i%2?"canvasShade":"canvasHem",[...triangle].reverse());
    }
    strut(furniture,"wood",[x,high+.40,z],aRim,.015);
  }
}
function bench(x,z,length){
  for(let i=0;i<4;i++)box(furniture,"wood",x-.18+i*.12,.44,z,.095,.068,length);
  for(const dz of [-length*.32,length*.32])for(const dx of [-.16,.16])
    strut(furniture,"pine",[x+dx,.03,z+dz],[x+dx*.7,.43,z+dz],.044);
  for(const dz of [-length*.34,length*.34])
    strut(furniture,"pine",[x+.16,.38,z+dz],[x+.27,.86,z+dz],.04);
  for(let i=0;i<2;i++)box(furniture,"wood",x+.23+.018*i,.66+i*.13,z,.075,.095,length);
}
sunshade(5.6,11.35,1.58,2.08);
sunshade(-8.7,.70,1.32,2.00);
bench(7.4,.8,2.65);bench(6.7,13.7,2.15);
for(const [x,z] of [[5.59,11.35],[-8.7,.70]]){
  box(furniture,"pine",x,.76,z,.80,.07,.68);
  // Folding trestles take the tabletop load. The umbrella has its own weighted base.
  for(const side of [-.26,.26]){
    const topA=[x+side,.725,z-.25],topB=[x+side,.725,z+.25];
    const footA=[x+side,.055,z-.32],footB=[x+side,.055,z+.32];
    strut(furniture,"pine",footA,topB,.048);
    strut(furniture,"pine",footB,topA,.048);
    for(const foot of [footA,footB]){
      box(furniture,"iron",foot[0],.043,foot[2],.10,.060,.10);
      shadePaving(shadeRim(foot[0]+.042,foot[2]+.035,.11,.084),.039,"contactStone","contactBasalt");
    }
  }
  box(furniture,"wood",x,.705,z,.66,.075,.087);
  for(const shift of [-.68,.68]){
    box(furniture,"coral",x,.42,z+shift,.39,.06,.34);
    for(const side of [-.14,.14])
      strut(furniture,"iron",[x+side,.02,z+shift-.14],[x-side,.41,z+shift+.14],.026);
  }
}

export const worldScene={
  surfaceAtlas:{url:new URL("./surfaces.png",import.meta.url).href},
  skylineUrl:new URL("./skyline.png",import.meta.url).href,
  materials,meshes:[...models,receiver],instances:[...models.map(model=>instance(model.id,0,0,0)),instance(receiver.id,-3.52,1.09,6.91)],
  lighting:{direction:[-.48,.78,-.39],color:"#ffe4ba",ambient:"#d7ebe5"}
};
