// ARDA-CITY-RIO · Original environment design by UX/UI 03.
import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import layout from "./layout.json" with {type:"json"};

const colours = {
  chalk:"#e8dfc9", basalt:"#343c3e", joint:"#c4bba7", kerb:"#d7c8b0",
  sea:"#416d7c", rippleLight:"#78a2a6", rippleDark:"#406b76",
  bone:"#e9cfa7", coral:"#ce705b", ochre:"#e2a063", blush:"#e0a08b",
  whitewash:"#dcd8c0", glass:"#608787", recess:"#394f52", iron:"#3e5456",
  deepTeal:"#235f65", enamel:"#378684", brass:"#dfb572", cream:"#f3ddad",
  wood:"#936e48", shadow:"#827d69", palmTrunk:"#8a8368", palmRing:"#a09575",
  leaves:"#487459", leafSun:"#739360", leafShade:"#385d4d", lamp:"#ffdb90",
  palmBase:"#827356", palmBark:"#9c9075", palmScar:"#796e59", palmSheath:"#776844",
  frondDeep:"#315941", frondGreen:"#527747", frondWax:"#759057",
  frondNew:"#819b5f", frondRib:"#748953", frondDry:"#93855f",
  canvasRed:"#d85e49",canvasIvory:"#f4dfb6",cup:"#f7e4c8",paper:"#e6d7b6",
  print:"#586a64",fold:"#c2b197",coffee:"#50362c",pine:"#376e69",lime:"#8ba454",
  stoneShade:"#8e9082",stoneHalfShade:"#b1b19d",contactStone:"#666d60",contactBasalt:"#1f2929",basaltShade:"#252e31",basaltHalfShade:"#2c3538",
  paneSea:"#486b70",paneSky:"#88abaa",paneInterior:"#3d5154",paneGlint:"#adc8c2",
  mullion:"#c1b7a2",canvasHem:"#9a503c",canvasShade:"#a49377",drip:"#b4ac93",
  tideLine:"#637e78",bayStone:"#a8ac95",bayLeaf:"#709080",bayMist:"#bbc7b7",
  distantPane:"#718e88",hullBlue:"#456e77",hullWhite:"#dfdbc6",hullRed:"#a36d55",
  limePlaster:"#dfc797", oldRose:"#cd8974", limewash:"#b6c7ae", ochreRender:"#cdab72",
  bakedTile:"#ad735a", tileEdge:"#c79573", shutterBlue:"#587a7a", roomShade:"#42575a",
  loggiaShade:"#796e5c", warmReveal:"#b59a78", sunSill:"#dfc9a2", plantShade:"#536d53",
  wetBank:"#617b77", bankRim:"#b5aa8e", pavingShade:"#969888", waveShade:"#273335",
  quayOchre:"#ca8c42", quayShutter:"#375e60",
  seaPaint:"#387575",seaPaintShade:"#336666",seaPaintBlue:"#478687",chalkedPaint:"#8caaa1",
  oxide:"#975448",wetKeel:"#344b4c",rubWood:"#a77951",sunWood:"#caa879",wornOak:"#8c7154",
  cabinCream:"#dfd0aa",cabinSun:"#eaddb9",cabinReveal:"#554c3d",cabinGlass:"#354d54",
  cabinHorizon:"#728c8b",cabinInterior:"#263d40",roofPaint:"#a85e49",roofBleach:"#ba7359",
  railMetal:"#adb8ae",railShadow:"#666f6c",railEdge:"#d4d4ba",ropeFlax:"#b5a084",
  tyre:"#343c3b",tyreEdge:"#525954"
};
const materials = Object.fromEntries(Object.entries(colours).map(([key,color])=>[key,{color}]));
function finish(keys,kind,cell,metres,strength){
  for(const key of keys.split(" "))materials[key].surface={kind,cell,metres,strength};
}
finish("chalk basalt","limestone",0,1.24,.94);
finish("kerb bone whitewash coral blush ochre joint","limestone",3,1.12,.71);
finish("wood palmRing palmTrunk","limestone",2,.91,.92);
finish("palmBase palmBark palmScar palmSheath","limestone",2,.62,.49);
finish("enamel deepTeal brass iron","brushed-metal",3,.78,.54);
finish("sea","wet-tile",1,9.2,.46);
finish("glass paneSea paneSky paneGlint","glass",3,3.2,.20);
finish("contactStone contactBasalt stoneShade stoneHalfShade basaltShade basaltHalfShade","limestone",0,1.24,.94);
finish("bayStone drip","limestone",3,2.1,.55);
finish("limePlaster oldRose limewash ochreRender warmReveal loggiaShade bankRim quayOchre","limestone",3,1.18,.76);
finish("pavingShade waveShade","limestone",0,1.24,.94);
finish("seaPaint seaPaintShade seaPaintBlue oxide cabinCream cabinSun roofPaint roofBleach","limestone",2,.71,.24);
finish("rubWood sunWood wornOak","limestone",2,.61,.53);
finish("railMetal railShadow railEdge","brushed-metal",3,.75,.28);
finish("cabinGlass cabinHorizon","glass",3,1.2,.14);
finish("wetKeel","wet-tile",1,.81,.13);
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
floor(shore,"sea",10.76,370,-360,370,-1.52);
// Fixed, wind-facing wavelets catch different parts of the actual sky and
// shore as the observer moves. The small capillary slopes live in the tile.
const windFaces=[];
let windSeed=759661;
function windSample(){windSeed=(Math.imul(windSeed,1664525)+1013904223)>>>0;return windSeed/4294967296;}
for(let i=0;i<1450;i++){
  const x=11.55+76*windSample()**1.25,z=-42+125*windSample();
  const reach=.23+.61*windSample()**1.6;
  const width=.025+.073*windSample(),bend=.07*Math.sin(x*.16+z*.23)+.06*(windSample()-.5);
  const slope=-.83+.25*Math.sin(z*.063)+.26*(windSample()-.5);
  const crest=(k,offset)=>[x+k*reach,-1.495,z+k*reach*slope+bend*(1-k*k)+offset];
  const points=[crest(-1,0),crest(-.37,-width*.54),crest(.41,-width*.42),crest(1,0),
    crest(.31,width*.50),crest(-.47,width*.26)];
  windFaces.push({x,z,points,nx:(windSample()-.5)*.21,nz:(windSample()-.5)*.31,
    opacity:.15+.15*windSample()});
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

// Project each roof or seat onto the same two paving stones at the afternoon
// sun angle. Clipping preserves the dark basalt ribbon within the shade.
function castOnPromenade(points,lift=.020){
  const rim=points.map(([x,y,z])=>[x+y*.48/.78,0,z+y*.39/.78]);
  const area=rim.reduce((sum,p,i)=>{const q=rim[(i+1)%rim.length];return sum+p[0]*q[2]-q[0]*p[2];},0);
  if(Math.abs(area)>.001)shadePaving(area>0?rim:rim.reverse(),lift,"pavingShade","waveShade");
}

const shoreReflectors=[], boatReflectors=[];
let nearBoat;
// Small crests in two stretches of water open to the sky, beside the
// mooring and just seaward of the gallery. Locations are fixed in metres.
const skyChips=[];
for(const [cx,cz,rx,rz] of [[20,26,5.6,6.2],[18.7,33.8,4.8,3.2]]){
  for(let i=0;i<76;i++){
    const angle=tau*windSample(),radius=Math.sqrt(windSample());
    const x=cx+rx*radius*Math.cos(angle),z=cz+rz*radius*Math.sin(angle);
    skyChips.push({x,z,span:.09+.32*windSample(),width:.025+.04*windSample(),
      bearing:-.54+.32*windSample(),tilt:.12+.10*windSample(),seed:windSample()*tau});
  }
}
let bayRadiance,loadingBayRadiance=false;
function readBayRadiance(){
  if(loadingBayRadiance || typeof Image==="undefined")return;
  loadingBayRadiance=true;
  const image=new Image();
  image.onload=()=>{
    const canvas=document.createElement("canvas");canvas.width=96;canvas.height=28;
    const ctx=canvas.getContext("2d",{willReadFrequently:true});
    ctx.drawImage(image,0,0,image.naturalWidth,image.naturalHeight*429/724,0,0,96,28);
    bayRadiance=ctx.getImageData(0,0,96,28).data;
  };
  image.src=new URL("../rio-de-janeiro/guanabara-afternoon.webp",import.meta.url).href;
}
function bayGlints(camera,eye){
  readBayRadiance();
  const faces=[];
  for(const patch of windFaces){
    const dx=patch.x-camera.x,dz=patch.z-camera.z,dy=-1.495-eye;
    if(dx*dx+dz*dz>80*80)continue;
    const {nx,nz}=patch;
    const bounce=-2*(dx*nx+dy+dz*nz)/(1+nx*nx+nz*nz);
    const rx=dx+bounce*nx,ry=dy+bounce,rz=dz+bounce*nz;
    const elevation=ry/Math.hypot(rx,rz);
    const u=.5+(Math.atan2(rx,rz)+.18)/Math.PI;
    let color=[140,173,190];
    if(elevation<0)color=[52,88,95];
    else if(bayRadiance && u>=0 && u<1){
      const row=Math.min(27,Math.max(0,Math.floor(28*(1-elevation*(2172/Math.PI)/429))));
      const index=(96*row+Math.floor(u*96))*4;
      color=[bayRadiance[index],bayRadiance[index+1],bayRadiance[index+2]];
    }
    // A ray that meets the low quay sees its wet stone or tide mark.
    if(rz>0 && patch.z<43){
      for(let i=1;i<bank.length;i++){
        const [x,z]=bank[i-1],sx=bank[i][0]-x,sz=bank[i][1]-z;
        const det=rx*sz-rz*sx;
        if(Math.abs(det)<.00001)continue;
        const qx=x-patch.x,qz=z-patch.z;
        const t=(qx*sz-qz*sx)/det,along=(qx*rz-qz*rx)/det;
        const height=-1.495+t*ry;
        if(t>0 && along>=0 && along<=1 && height>=-1.55 && height<=-.50){
          color=height>=-1.41 && height<=-1.10?[99,126,120]:[168,172,149];
          break;
        }
      }
    }
    faces.push({points:patch.points,color,opacity:patch.opacity,source:"bay-sky-and-shore"});
  }
  return faces;
}
const ochreFacadeBands=[];

// The coloured jambs, recessed shutters and lintel are real parts of a single
// gallery. Sample their visible fronts once, in metres, for the bay reflection.
function ochreGallery(model,x,front,width,base,height){
  function sample(material,left,right,low,high,frontZ,spanAt){
    const colour=colours[material];
    const rgb=[1,3,5].map(index=>parseInt(colour.slice(index,index+2),16));
    const count=Math.max(1,Math.ceil((high-low)/.135));
    for(let row=0;row<count;row++){
      const y=low+(high-low)*row/count;
      const phase=y*16.7+x*.49;
      const cell=(high-low)/count;
      const crest=cell*(.58+.19*Math.sin(phase*1.87));
      // Uneven lengths leave blue water visible through the pigment.
      const [start,end]=spanAt?spanAt(y+crest/2):[left,right];
      const span=end-start,cut=.08+.08*Math.sin(phase);
      const l=x+start+span*cut,r=x+end-span*(.10+.07*Math.cos(phase));
      const gap=l+(r-l)*(.5+.23*Math.sin(phase*.79));
      const parts=row%3===1?[[l,gap-.05],[gap+.06,r]]:[[l,r]];
      for(const [a,b] of parts)if(b>a){
        ochreFacadeBands.push({left:a,right:b,y,z:frontZ,crest,rgb,phase,material});
      }
    }
  }
  function panel(material,left,right,low,high,z,depth){
    box(model,material,x+(left+right)/2,(low+high)/2,z+depth/2,right-left,high-low,depth);
    sample(material,left,right,low,high,z);
  }
  const left=-width/2,right=width/2;
  const head=base+height*.82,top=base+height-.08;
  const openingL=left+width*.27,openingR=right-width*.18;
  const centre=(openingL+openingR)/2,radius=(openingR-openingL)/2;
  const spring=head-radius,z=front-.16;
  panel("quayShutter",openingL,openingR,base+.15,head,front+.29,.10);
  panel("quayOchre",left,openingL,base,head,z,.30);
  panel("quayOchre",openingR,right,base,head,z,.30);
  const archPoint=angle=>[x+centre+radius*Math.cos(angle),spring+radius*Math.sin(angle),z];
  for(let i=0;i<12;i++){
    const a=archPoint(Math.PI*(1-i/12)),b=archPoint(Math.PI*(1-(i+1)/12));
    face(model,"quayOchre",[a,[a[0],head,z],[b[0],head,z],b]);
    face(model,"warmReveal",[a,b,[b[0],b[1],z+.33],[a[0],a[1],z+.33]]);
  }
  const offset=y=>Math.sqrt(Math.max(0,radius*radius-(y-spring)**2));
  sample("quayOchre",openingL,centre,spring,head,z,y=>[openingL,centre-offset(y)]);
  sample("quayOchre",centre,openingR,spring,head,z,y=>[centre+offset(y),openingR]);
  panel("quayOchre",left,right,head,top,front-.16,.30);
  panel("sunSill",left-.04,right+.04,top,top+.11,front-.19,.36);
  for(let i=0;i<4;i++){
    const shutterX=x+width*(-.17+i*.125);
    box(model,"shutterBlue",shutterX,(head+base)/2,front+.268,.038,head-base-.23,.04);
  }
}
function arcade(model,x,z,width,floorY,levelHeight,material){
  const crown=floorY+levelHeight*.93,spring=floorY+levelHeight*.53,r=width*.43;
  const arch=(t,lip=0)=>[x+(r+lip)*Math.cos(t),spring+(crown-spring+lip)*Math.sin(t),z];
  for(let i=0;i<10;i++){
    const a=arch(Math.PI*(1-i/10)),b=arch(Math.PI*(1-(i+1)/10));
    face(model,material,[a,[a[0],floorY+levelHeight+.06,z],[b[0],floorY+levelHeight+.06,z],b]);
    face(model,"warmReveal",[a,b,[b[0],b[1],z+.35],[a[0],a[1],z+.35]]);
    const lipA=arch(Math.PI*(1-i/10),.077),lipB=arch(Math.PI*(1-(i+1)/10),.077);
    face(model,i%4?"sunSill":"warmReveal",[a,lipA,lipB,b].map(([px,py,pz])=>[px,py,pz-.024]));
  }
  for(const side of [-1,1]){
    box(model,"warmReveal",x+side*r,(spring+floorY)/2,z+.12,.14,spring-floorY,.34);
    box(model,"sunSill",x+side*r,spring-.04,z+.075,.26,.12,.48);
  }
}
function bayHouse(model,x,z,w,d,base,h,style,render,byWater){
  const front=z-d*.5,depth=.52+(style%3)*.13;
  const roof=base+h, floors=Math.max(1,Math.round(h/1.81)),levelHeight=h/floors;
  // The rear volume stops behind the gallery. Its opening is bounded by
  // projecting floor slabs, side piers and the underside of the slab above.
  box(model,render,x,base+h/2,z+depth*.5,w,h,d-depth);
  for(let k=0;k<floors;k++){
    const floorY=base+k*levelHeight,top=floorY+levelHeight;
    const inset=front+depth;
    box(model,"loggiaShade",x,(floorY+top)/2,inset-.014,w-.18,levelHeight-.17,.03);
    box(model,"sunSill",x,floorY+.09,front+depth*.43,w+.18,.18,depth+ .27);
    for(const side of [-1,1]){
      const post=.16+(style%3)*.055;
      box(model,render,x+side*(w/2-post/2),(floorY+top)/2,front+depth*.44,post,levelHeight,depth*1.06);
    }
    if(style%3===1){
      box(model,render,x-w*.13,(floorY+top)/2,front+.21,.16,levelHeight,.48);
    }
    const bayW=w*.31, faceZ=inset-.064, py=floorY+levelHeight*.53;
    if(!k&&style%3!==1)arcade(model,x,front-.09,w,floorY,levelHeight,render);
    if(!k&&style%3===1){
      const span=w*.86,arm=front-.61;
      const canopy=[[x-span/2,top-.14,front],[x+span/2,top-.14,front],
        [x+span/2,top-.41,arm],[x-span/2,top-.41,arm]];
      face(model,style%2?"pine":"canvasRed",canopy);
      face(model,"canvasShade",[...canopy].reverse());
      box(model,"canvasHem",x,top-.46,arm,span,.10,.04);
    }
    for(const side of [-1,1]){
      const cx=x+side*w*.22;
      box(model,"roomShade",cx,py,faceZ,bayW,levelHeight*.77,.035);
      box(model,(k+style)%2?"paneSky":"shutterBlue",cx+bayW*.13,py+.13,faceZ-.03,bayW*.53,levelHeight*.47,.025);
      if((style+k+(side===1?1:0))%3===0){
        box(model,"warmReveal",cx-bayW*.23,py,faceZ-.12,bayW*.21,levelHeight*.74,.20);
        for(let l=0;l<4;l++)box(model,"shutterBlue",cx-bayW*.23,py+(l-1.5)*.16,faceZ-.24,bayW*.24,.07,.06);
      }
    }
    if(k>0&&style%4===2){
      // A pair of open timber shutters sets one room forward of its neighbour.
      const cx=x-w*.18,sy=floorY+levelHeight*.54;
      for(const side of [-1,1]){
        const sx=cx+side*w*.22;
        box(model,"shutterBlue",sx,sy,front+.04,.32,levelHeight*.68,.15);
        for(let j=0;j<5;j++)box(model,"roomShade",sx,sy+(j-2)*.15,front-.05,.24,.04,.045);
      }
      box(model,"limePlaster",x+w*.21,sy,front+.20,w*.38,levelHeight-.16,.49);
    }else if(k>0){
      const y=floorY+.56;
      box(model,style%2?"warmReveal":"shutterBlue",x,y,front-.09,w-.20,.09,.09);
      for(const f of [-.36,-.18,0,.18,.36])box(model,"iron",x+w*f,floorY+.34,front-.08,.035,.48,.04);
      if((style+k)%3===0){
        box(model,"bakedTile",x-w*.22,floorY+.31,front+.12,w*.23,.26,.24);
        box(model,"plantShade",x-w*.22,floorY+.52,front+.12,w*.27,.25,.27);
      }
    }
    if(k===floors-1&&style%4===1){
      // Perforated clay screen: the room and sky appear between its courses.
      const left=x+w*.04,sz=front-.04;
      for(let j=0;j<4;j++){
        const y=floorY+.36+j*.26;
        box(model,"tileEdge",left+w*.15,y,sz,w*.34,.09,.16);
        for(let n=0;n<3;n++)box(model,"bakedTile",left+w*(n*.11+.035*(j%2)),y+.12,sz,.08,.19,.16);
      }
    }
  }
  box(model,"warmReveal",x,roof-.10,front+.12,w+.14,.20,.42);
  box(model,"sunSill",x,roof+.035,z,w+.28,.12,d+.29);
  if(style%3!==1){
    const eave=roof+.10,ridge=roof+.44+w*.055;
    for(const side of [-1,1]){
      const zs=z+side*(d*.5+.23);
      const plane=[[x-w*.52,eave,zs],[x+w*.52,eave,zs],[x+w*.52,ridge,z],[x-w*.52,ridge,z]];
      face(model,"bakedTile",side<0?plane.reverse():plane);
    }
    box(model,"tileEdge",x,ridge,z,w*1.07,.09,.15);
    for(let n=0;n<Math.floor(w/.33);n++) {
      const tx=x-w*.46+n*.33;
      strut(model,"tileEdge",[tx,eave+.015,z-d*.5-.23],[tx,ridge+.025,z],.045);
    }
  }else{
    box(model,render,x+w*.15,roof+.32,z+.13,w*.47,.55,d*.44);
  }
  if(byWater)shoreReflectors.push({x,z:front,w,base,roof,render});
}

// Reflected pieces meet the animated player's eye ray at the bay's water
// plane. The gaps between them let the wind texture break up the silhouette.
let lastReflection;
function stillReflections(camera,eye){
  if(lastReflection?.x===camera.x&&lastReflection?.z===camera.z&&lastReflection?.eye===eye &&
    lastReflection.radiance===bayRadiance)return lastReflection.faces;
  const faces=bayGlints(camera,eye),surfaceY=-1.48;
  function onWater(x,y,z){
    const t=(eye-surfaceY)/(eye+y-2*surfaceY);
    return [camera.x+(x-camera.x)*t,surfaceY,camera.z+(z-camera.z)*t];
  }
  // Mirror the actual hull, cabin and mast faces. Looking from a different
  // part of the promenade moves their reflection towards that observer.
  for(const piece of boatReflectors){
    const {bottom,top,colour,rows,opacity}=piece;
    const [a,b]=bottom;
    if((b[2]-a[2])*(camera.x-a[0])-(b[0]-a[0])*(camera.z-a[2])<0)continue;
    function point(side,t,shift){
      const p=bottom[side],q=top[side];
      const projected=onWater(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,p[2]+(q[2]-p[2])*t);
      projected[0]+=shift;
      return projected;
    }
    for(let row=0;row<rows;row++){
      const t=row/rows, end=(row+.64+.14*Math.sin(row*2.76))/rows;
      const shift=(.015+.13*t)*Math.sin(row*2.43+a[0]*.64);
      const points=[point(0,t,shift),point(1,t,shift),point(1,end,shift+.026),point(0,end,shift+.026)];
      faces.push({points,color:colour,opacity:opacity*(1-.22*t)});
    }
  }
  for(const house of shoreReflectors){
    const wall=colours[house.render];
    const rgb=[1,3,5].map(i=>parseInt(wall.slice(i,i+2),16));
    for(let row=0;row<19;row++){
      const t=(row+.25)/19, y=house.base+(house.roof-house.base)*t;
      const wiggle=.16*Math.sin(row*2.61+house.x);
      const half=house.w*(.31+.14*Math.cos(row*1.3+.4*house.x));
      const cx=house.x+wiggle, dh=(house.roof-house.base)*(.018+.011*Math.cos(row));
      const points=[onWater(cx-half,y,house.z),onWater(cx+half*.93,y+.018,house.z),
        onWater(cx+half,y+dh,house.z),onWater(cx-half*.78,y+dh,house.z)];
      const water=clipToRim(points,[[10.77,0,-36],[110,0,-36],[110,0,40],[10.77,0,40]]);
      if(water.length>=3)faces.push({points:water,color:row%5===2?[61,81,80]:rgb,opacity:.30+.15*(1-t)});
    }
  }
  lastReflection={x:camera.x,z:camera.z,eye,radiance:bayRadiance,faces};
  return faces;
}

function swell(x,z,seconds){
  return .68*Math.sin(x*1.58+z*.99-seconds*1.56)
    +.32*Math.sin(-x*.56+z*2.35-seconds*1.19);
}

function movingGallery(camera,eye,seconds){
  const water=-1.48,faces=[];
  function mirror(x,y,z){
    const t=(eye-water)/(eye+y-2*water);
    return [camera.x+(x-camera.x)*t,water,camera.z+(z-camera.z)*t];
  }
  for(const {left,right,y,z,crest,rgb,phase,material} of ochreFacadeBands){
    const centre=mirror((left+right)/2,y,z);
    const slope=swell(centre[0],centre[2],seconds);
    const turn=Math.sin(centre[0]*2.1-centre[2]*1.1+seconds*1.24);
    const shear=.045*Math.sin(phase)+.115*slope;
    const clipped=(right-left)*(.13+.105*turn);
    const l=left+shear+clipped,r=right+shear-.4*clipped;
    const end=y+crest*(.92+.22*slope);
    const points=[mirror(l,y,z),mirror(r,y+.012,z),mirror(r-.035,end,z),mirror(l+.035,end-.01,z)];
    for(const point of points)point[2]+=.071*turn;
    faces.push({points,color:rgb,opacity:.61+.16*slope-.06*Math.max(0,y)/3,
      source:"ochre-gallery",material});
  }
  return faces;
}

function openSkyGlints(camera,eye,seconds){
  const faces=[];
  for(const chip of skyChips){
    const {x,z,width,bearing,seed}=chip;
    const slope=swell(x,z,seconds);
    const light=.5+.5*Math.sin(x*.95+z*1.92-seconds*1.45+seed*.5);
    const span=chip.span*(.54+.42*light+.13*slope);
    const cx=x+.11*slope,cz=z+.075*light;
    const dx=cx-camera.x,dz=cz-camera.z,dy=-1.49-eye;
    // Reflect the eye ray off a sky-facing wind slope. A ray below the
    // bay skyline exposes more of the blue water beneath the small crest.
    const tilt=chip.tilt+.065*slope;
    const nx=-.88*tilt,nz=-.48*tilt+.025*Math.sin(seed+seconds*.8);
    const bounce=-2*(dx*nx+dy+dz*nz)/(1+nx*nx+nz*nz);
    const rx=dx+bounce*nx,rz=dz+bounce*nz;
    const elevation=(dy+bounce)/Math.hypot(rx,rz);
    const u=.5+(Math.atan2(rx,rz)+.18)/Math.PI;
    let color=[147,177,194];
    if(bayRadiance && u>=0 && u<1){
      const v=Math.max(0,Math.min(27,27*(1-elevation*(2172/Math.PI)/429)));
      const low=Math.floor(v),high=Math.min(27,low+1),f=v-low;
      const column=Math.floor(u*96),i=(96*low+column)*4,j=(96*high+column)*4;
      color=[0,1,2].map(c=>Math.round(bayRadiance[i+c]*(1-f)+bayRadiance[j+c]*f));
    }
    const opacity=(.10+.37*light*light)*Math.min(1,Math.max(0,.46+2.4*elevation));
    const point=(t,side)=>[cx+span*t,-1.49,cz+bearing*span*t+width*side];
    faces.push({points:[point(-1,0),point(-.28,-.43),point(.64,-.19),point(1,0),
      point(.24,.66),point(-.56,.35)],color,opacity,source:"bay-sky-and-shore",material:"open-sky-ripple"});
  }
  return faces;
}

function bowWave(seconds){
  const faces=[], {x,z,length,beam}=nearBoat;
  function point(t,side){
    const angle=Math.PI*(.75+1.22*t),taper=Math.sin(Math.PI*t);
    // A long swell travels down the moored hull; both ends dissolve in place.
    const shoulder=Math.sin(t*6.7-seconds*1.55);
    const radius=.045*Math.sin(angle*3)+taper*(.11+.18*shoulder+side*(1+.20*shoulder));
    return [x+(length*.63+radius)*Math.cos(angle),-1.467,z+(beam*1.36+radius)*Math.sin(angle)];
  }
  let left=[point(0,-.078),point(0,0),point(0,.074)];
  for(let j=1;j<=24;j++){
    const t=j/24,right=[point(t,-.078),point(t,0),point(t,.074)];
    const taper=Math.sin(Math.PI*(j-.5)/24),swell=.5+.5*Math.cos(t*6.7-seconds*1.55);
    const strength=taper*(.46+.54*swell);
    for(const [k,color,alpha] of [[0,[41,74,83],.45],[1,[157,187,188],.69]]){
      faces.push({points:[left[k],left[k+1],right[k+1],right[k]],color,opacity:strength*alpha,
        source:"near-boat-wave"});
    }
    left=right;
  }
  return faces;
}

function waterfrontReflections(camera,eye,context){
  const seconds=Number.isFinite(context?.now)?context.now/1000:0;
  return stillReflections(camera,eye).concat(openSkyGlints(camera,eye,seconds),
    movingGallery(camera,eye,seconds),bowWave(seconds));
}

// The modeled shoreline ends at a low modeled point. The bay beyond it
// is the CTO-authored panorama and turns with the camera.
const coast=part("inhabited-bay");
const bank=[[10,37],[18,40],[23.5,42.5],[28.4,42.9]];
for(let i=0;i<bank.length-1;i++){
  const [x,z]=bank[i],[nx,nz]=bank[i+1];
  face(coast,"bayStone",[[x,-1.55,z],[x,-.50,z],[nx,-.50,nz],[nx,-1.55,nz]]);
  face(coast,"tideLine",[[x,-1.41,z-.03],[x,-1.10,z-.03],[nx,-1.10,nz-.03],[nx,-1.41,nz-.03]]);
  const rise=[1.8,1.4,.8,.08][i],nextRise=[1.8,1.4,.8,.08][i+1];
  face(coast,"bayStone",[[x,-.50,z],[x,.05,z+2],[nx,.05,nz+2],[nx,-.50,nz]]);
  face(coast,"bayLeaf",[[x,.05,z+2],[x,rise,z+10],[nx,nextRise,nz+10],[nx,.05,nz+2]]);
  face(coast,"bayLeaf",[[x,rise,z+10],[x,rise+1.5,z+22],[nx,nextRise+1.5,nz+22],[nx,nextRise,nz+10]]);
  // The grassed tip stays open to the water. The second row
  // sits uphill, with parapets and window pairs visible above the nearer roofs.
  if(i===bank.length-2)continue;
  const walls=["oldRose","limewash","ochreRender","limePlaster","whitewash"];
  for(let row=0;row<2;row++)for(let k=0;k<3+(i%2);k++){
    const t=.13+k*.22+(row ? .11:0);
    const bx=x+(nx-x)*t,bz=z+(nz-z)*t+4.4+row*7.5+(k%2)*.32;
    const ground=.16+row*(rise-.1),w=2.15+((k*3+i)%4)*.49;
    const h=1.38+((i*3+k*5+row)%5)*.42+row*.66,depth=2.4;
    const ochreGalleryOnQuay=i===1&&row===0&&k===3;
    if(ochreGalleryOnQuay){
      // Keep the rear wall where it stood. The seaward gallery meets the
      // retaining wall on a masonry plinth, clear of the neighbour's awning.
      const extension=4.30,front=bz-depth*.5-extension;
      box(coast,"wetBank",bx,-.67,front+1.13,w+.12,1.65,2.34);
      box(coast,"bankRim",bx,.08,front+1.08,w+.22,.15,2.39);
      bayHouse(coast,bx,bz-extension/2,w,depth+extension,ground,h,k+i,"ochreRender",false);
      ochreGallery(coast,bx,front,w,ground,h);
    }else{
      bayHouse(coast,bx,bz,w,depth,ground,h,k+i+row,walls[(i+k+row)%walls.length],row===0);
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
    boatReflectors.push({bottom:[low(a),low(b)],top:[a,b],colour:[38,66,76],rows:8,opacity:.67});
  }
  face(coast,"wood",[...gunwale].reverse());
  box(coast,"hullWhite",x-.2,water+.69,z,length*.31,.64,beam*.95);
  box(coast,"paneSea",x-.2,water+.81,z-beam*.49,length*.26,.23,.03);
  box(coast,"hullRed",x-.2,water+1.03,z,length*.39,.10,beam*1.25);
  strut(coast,"wood",[x+.47,water+.40,z],[x+.52,water+2.38,z],.045);
  function reflectedBox(cx,cz,w,d,lo,hi,colour,rows,opacity){
    const ring=[[cx-w/2,cz-d/2],[cx+w/2,cz-d/2],[cx+w/2,cz+d/2],[cx-w/2,cz+d/2]];
    for(let i=0;i<4;i++){
      const l=ring[i],r=ring[(i+1)%4];
      boatReflectors.push({bottom:[[l[0],lo,l[1]],[r[0],lo,r[1]]],
        top:[[l[0],hi,l[1]],[r[0],hi,r[1]]],colour,rows,opacity});
    }
  }
  reflectedBox(x-.2,z,length*.31,beam*.95,water+.37,water+.97,[166,169,148],9,.68);
  reflectedBox(x-.2,z,length*.39,beam*1.25,water+.98,water+1.08,[153,108,89],3,.77);
  reflectedBox(x+.52,z,.074,.074,water+1.08,water+2.38,[115,103,80],12,.74);
}
// The short launch lies bow-out. The lower strakes tuck in below the chine,
// while the sheer rises at the stem and at the corners of the transom.
function mooredLaunch(x,z,length){
  const hull=part("moored-launch"),water=-1.43,beam=length*.19;
  nearBoat={x,z,length,beam};
  const stations=[
    [0,.62,.43],[.08,.79,.39],[.23,.95,.36],[.42,1,.35],[.61,.97,.38],
    [.77,.78,.44],[.88,.52,.52],[.96,.23,.63],[1,.025,.71]
  ];
  const at=(dx,h,dz)=>[x+dx,water+h,z+dz];
  const board=(mat,pts)=>face(hull,mat,pts);
  function sidePoint(station,level,side,offset=0){
    const [u,width,sheer]=station;
    const tucked=.68+.32*Math.sqrt(level);
    const rake=(1-level)*(.11-.35*u*u);
    return at((u-.49)*length+rake,-.20+(sheer+.20)*level,side*(width*beam*tucked+offset));
  }
  function reflect(bottom,top,material,rows,opacity){
    const hex=colours[material],colour=[1,3,5].map(i=>parseInt(hex.slice(i,i+2),16));
    boatReflectors.push({bottom,top,colour,rows,opacity});
  }
  const courses=[
    [0,.23,"oxide"],[.23,.34,"wetKeel"],[.34,.52,"seaPaintShade"],
    [.52,.71,"seaPaint"],[.71,.88,"seaPaintBlue"],[.88,.95,"rubWood"],[.95,1,"cabinCream"]
  ];
  for(let i=1;i<stations.length;i++){
    const a=stations[i-1],b=stations[i];
    for(const side of [-1,1]){
      for(const [lo,hi,material] of courses){
        const start=sidePoint(a,lo,side),end=sidePoint(b,lo,side);
        const topStart=sidePoint(a,hi,side,.012),topEnd=sidePoint(b,hi,side,.012);
        const corners=[start,topStart,topEnd,end];
        board(material,side<0?corners:corners.reverse());
      }
      const topA=sidePoint(a,1,side),topB=sidePoint(b,1,side);
      const inset=p=>[x+(p[0]-x)*.974,p[1]-.010,z+(p[2]-z)*.88];
      board("sunWood",[topA,inset(topA),inset(topB),topB]);
      const rimLevel=.91,aa=sidePoint(a,rimLevel,side,.016),bb=sidePoint(b,rimLevel,side,.016);
      strut(hull,"railShadow",aa,bb,.035,.039);
      strut(hull,"railMetal",aa.map((q,k)=>q+(k===1?.015:0)),bb.map((q,k)=>q+(k===1?.015:0)),.030,.022);
      const bottom=[sidePoint(a,.18,side),sidePoint(b,.18,side)],top=[topA,topB];
      reflect(side<0?bottom:bottom.reverse(),side<0?top:top.reverse(),"seaPaintShade",3,.57);
      // The berth polishes irregular lengths of paint on the proud edges.
      if(i>=2 && i<=7){
        const mix=(p,q,t)=>p.map((v,k)=>v+(q[k]-v)*t);
        const lo=.56+.045*Math.sin(i*1.3),from=.12+.18*(1+Math.sin(i*4.1+side));
        const p=sidePoint(a,lo,side,.017),q=sidePoint(b,lo,side,.017);
        const chip=mix(p,q,from),tip=mix(p,q,Math.min(.98,from+.23+.11*Math.sin(i)));
        board("wornOak",[chip,[chip[0]+.025,chip[1]+.014,chip[2]],tip,
          [tip[0]-.02,tip[1]-.009,tip[2]]]);
        const highA=sidePoint(a,.828,side,.020),highB=sidePoint(b,.828,side,.020);
        const worn=(t,lift)=>{const v=mix(highA,highB,t);v[1]+=lift;return v;};
        board(i%3===0?"sunWood":"chalkedPaint",[worn(.10,0),worn(.23,.013),worn(.46,.016),
          worn(.68,.002),worn(.47,-.008),worn(.29,-.003)]);
      }
    }
    const deckPoint=(station,fraction)=>{
      const p=sidePoint(station,.74,fraction<0?-1:1);
      return [p[0],p[1]+.011*(1-Math.abs(fraction)),z+(p[2]-z)*Math.abs(fraction)*.94];
    };
    for(let plank=0;plank<8;plank++){
      const l=-1+plank*.25,r=l+.242;
      board(["rubWood","wornOak","rubWood","wornOak"][plank%4],
        [deckPoint(a,l),deckPoint(a,r),deckPoint(b,r),deckPoint(b,l)]);
    }
  }
  const aft=stations[0],stem=stations.at(-1);
  for(const station of [aft,stem]){
    for(const [lo,hi,material] of courses){
      const corners=[sidePoint(station,lo,-1),sidePoint(station,lo,1),
        sidePoint(station,hi,1),sidePoint(station,hi,-1)];
      board(material,station===aft?corners:corners.reverse());
    }
  }
  strut(hull,"railEdge",sidePoint(stem,.23,-1),sidePoint(stem,1,-1),.037);
  board("sunWood",[at(-1.78,.345,-.60),at(-1.78,.345,.60),at(-1.48,.34,.65),at(-1.48,.34,-.65)]);
  for(const dz of [-.48,.48]){
    strut(hull,"rubWood",at(-1.55,.19,dz),at(-1.55,.34,dz),.072);
  }

  // The aft door is open, so the shaded cockpit and the forward bulkhead are
  // visible through the entrance. Window frames lean in beneath a cambered roof.
  const rear=-.74,front=.82;
  function wall(u,v,side,proud=0){
    return at(rear+(front-rear)*u+(.045-.21*u)*v,.35+.86*v,side*(.51-.062*v+proud));
  }
  for(const side of [-1,1]){
    function panel(mat,u0,u1,v0,v1,proud=0){
      const corners=[wall(u0,v0,side,proud),wall(u0,v1,side,proud),
        wall(u1,v1,side,proud),wall(u1,v0,side,proud)];
      board(mat,side<0?corners:corners.reverse());
    }
    panel("cabinCream",0,1,0,.43);panel("cabinSun",0,1,.92,1);
    for(const [u0,u1] of [[0,.068],[.47,.53],[.93,1]])panel("cabinCream",u0,u1,.43,.92);
    for(const [u0,u1] of [[.068,.47],[.53,.93]]){
      panel("cabinReveal",u0,u1,.43,.92,-.027);
      panel("cabinGlass",u0+.023,u1-.022,.472,.881,-.012);
      // A sloping horizon catches in each pane behind the timber frame.
      board("cabinHorizon",[wall(u0+.023,.73,side,.001),wall(u0+.023,.82,side,.001),
        wall(u1-.022,.75,side,.001),wall(u1-.022,.70,side,.001)]);
      panel("rubWood",u0-.015,u1+.015,.43,.464,.021);
    }
    panel("rubWood",0,1,.026,.087,.012);
    for(const v of [.18,.31])panel("wornOak",.016,.97,v,v+.012,.006);
    const aftBottom=wall(0,0,side),foreBottom=wall(1,0,side);
    const aftTop=wall(0,.93,side),foreTop=wall(1,.93,side);
    reflect(side<0?[aftBottom,foreBottom]:[foreBottom,aftBottom],
      side<0?[aftTop,foreTop]:[foreTop,aftTop],"cabinCream",7,.53);
  }
  function bulk(u,t,v,proud=0){
    const p=wall(u,v,1);
    return [p[0]+proud,p[1],z+(p[2]-z)*t];
  }
  function bulkPanel(mat,u,t0,t1,v0,v1,proud=0){
    board(mat,[bulk(u,t0,v0,proud),bulk(u,t1,v0,proud),bulk(u,t1,v1,proud),bulk(u,t0,v1,proud)]);
  }
  bulkPanel("cabinCream",1,-1,1,0,1);
  for(const [lo,hi] of [[-.87,-.07],[.07,.87]])bulkPanel("cabinGlass",1,lo,hi,.49,.87,.011);
  bulkPanel("cabinInterior",.81,-1,1,0,.94);
  for(const side of [-1,1]){
    board("cabinReveal",[wall(.025,.03,side,-.032),wall(.025,.91,side,-.032),
      wall(.81,.91,side,-.032),wall(.81,.03,side,-.032)]);
  }
  bulkPanel("cabinReveal",.08,.68,.99,0,.94);
  bulkPanel("cabinCream",0,-1,-.70,0,1);bulkPanel("cabinCream",0,.38,1,0,1);
  bulkPanel("cabinSun",0,-.70,.38,.88,1);
  bulkPanel("cabinGlass",0,.48,.90,.52,.82,-.012);
  for(const edge of [-.70,.38])strut(hull,"rubWood",bulk(0,edge,0,-.008),bulk(0,edge,.88,-.008),.042);
  strut(hull,"rubWood",bulk(0,-.72,.88,-.012),bulk(0,.40,.88,-.012),.050);
  box(hull,"wornOak",x-.45,water+.375,z, .51,.065,.59);
  strut(hull,"railEdge",bulk(0,-.83,.44,-.022),bulk(0,-.83,.61,-.022),.024);
  strut(hull,"sunWood",at(-.22,.63,.33),at(.21,.63,.33),.09,.16);
  // Narrow, rolled alloy drip edge and an oxidised red roof with cross camber.
  const roofProfile=[[-.64,1.205],[-.57,1.24],[-.34,1.285],[0,1.305],[.34,1.285],[.57,1.24],[.64,1.205]];
  const roof=(dx,[dz,h],lift=0)=>at(dx,h+lift,dz);
  for(let i=1;i<roofProfile.length;i++){
    const p=roofProfile[i-1],q=roofProfile[i];
    board(i%3===0?"roofBleach":"roofPaint",[roof(-.86,p),roof(-.86,q),roof(.80,q),roof(.80,p)]);
    for(const dx of [-.86,.80]){
      board("railShadow",[roof(dx,p,-.050),roof(dx,q,-.050),roof(dx,q),roof(dx,p)]);
      strut(hull,"railMetal",roof(dx,p),roof(dx,q),.019);
    }
  }
  for(const side of [-1,1]){
    strut(hull,"railMetal",at(-.86,1.18,side*.64),at(.80,1.18,side*.64),.03,.037);
    strut(hull,"rubWood",at(-.58,1.295,side*.27),at(.52,1.295,side*.27),.023);
    const ends=side<0?[-.86,.80]:[.80,-.86];
    reflect(ends.map(dx=>at(dx,1.18,side*.64)),ends.map(dx=>at(dx,1.25,side*.59)),"roofPaint",2,.59);
  }
  const lowerAft=[bulk(0,1,0),bulk(0,-1,0)],upperAft=[bulk(0,1,1),bulk(0,-1,1)];
  reflect(lowerAft,upperAft,"cabinReveal",5,.41);
  const sparFoot=at(.95,.36,0),sparTop=at(.87,2.22,0);
  strut(hull,"sunWood",sparFoot,sparTop,.052);
  strut(hull,"railShadow",at(.89,1.94,-.16),at(.89,1.94,.14),.028);
  strut(hull,"ropeFlax",sparTop,at(2.06,.62,0),.012);
  strut(hull,"ropeFlax",sparTop,at(-.62,1.24,.44),.012);
  // A single hanging rubber fender rides above the wet band at the berth.
  const fx=x-.99,fy=water+.225,fz=z-.832;
  for(let i=0;i<14;i++){
    const pt=(j,r,depth)=>[fx+r*Math.cos(j*tau/14),fy+r*1.10*Math.sin(j*tau/14),fz+depth];
    board(i<6?"tyreEdge":"tyre",[pt(i,.136,0),pt(i+1,.136,0),pt(i+1,.071,-.009),pt(i,.071,-.009)]);
    board("tyre",[pt(i,.136,0),pt(i+1,.136,0),pt(i+1,.136,.065),pt(i,.136,.065)]);
  }
  strut(hull,"ropeFlax",at(-.99,.32,-.826),at(-1.03,.426,-.735),.025);
  const cleat=at(-1.78,.435,-.49),tie=[10.79,.18,24.35];
  strut(hull,"railMetal",at(-1.90,.444,-.49),at(-1.64,.444,-.49),.044);
  let last=cleat;
  for(let i=1;i<=8;i++){
    const t=i/8,p=cleat.map((value,k)=>value+(tie[k]-value)*t);
    p[1]-=.23*4*t*(1-t);
    strut(hull,"ropeFlax",last,p,.025);last=p;
  }
}
mooredLaunch(19,26.8,4.3);
fishingBoat(35.5,34.2,3.5);
for(let z=-28;z<29;z+=2.75){
  box(shore,"drip",10.34,.84,z,.87,.016,.021);
  box(shore,"joint",10.042,.38,z,.018,.68,.031);
}
const city=part("waterfront-frontage");
const plaster=["whitewash","blush","bone","coral","ochre"];
function frontage(x,z,width,depth,h,seed){
  const body=plaster[seed%plaster.length],front=x+width/2;
  const inset=front-.58;
  box(city,body,x-.29,h/2,z,width-.58,h,depth);
  for(const side of [-1,1])box(city,body,front-.26,h/2,z+side*(depth*.5-.11),.67,h,.22);
  // Late sun comes over the western roofs and crosses the calçada in long,
  // stepped blocks. Each shadow is attached to its own building footprint.
  const reach=h*.48/.78,shift=h*.39/.78,za=z-depth/2,zb=z+depth/2;
  const cast=[[front,0,za],[front+reach,0,za+shift],[front+reach,0,zb+shift],[front,0,zb]];
  castOnPromenade(cast,.014);
  box(city,"chalk",x,h+.10,z,width+.26,.22,depth+.22);
  const floors=Math.floor((h-1.1)/1.65);
  for(let k=0;k<floors;k++){
    const y=1.4+k*1.65;
    box(city,"loggiaShade",inset+.018,y,z,.06,1.30,depth-.40);
    for(let j=0;j<4;j++){
      const cz=z+(j-1.5)*(depth-.60)/4;
      const pane=(depth-.8)/4-.10,light=(j+seed+k)%4;
      box(city,light===0?"paneInterior":"paneSea",inset+.066,y,cz,.045,.94,pane);
      box(city,light===3?"paneSea":"paneSky",inset+.094,y+.18,cz,.012,.31,pane-.045);
      if(light===1)box(city,"paneGlint",inset+.103,y+.10,cz-pane*.23,.012,.14,pane*.40);
      if(light===0)box(city,"canvasShade",inset+.094,y-.12,cz+pane*.27,.014,.42,pane*.18);
      box(city,"mullion",inset+.108,y,cz,.029,.94,.034);
      if((j+seed+k)%7===2)box(city,"canvasShade",inset+.123,y+.20,cz,.04,.40,pane*.86);
      if(j%2===0)box(city,"warmReveal",front-.19,y,cz+(depth-.8)/8,.49,1.54,.13);
    }
    box(city,k%3?"whitewash":"bone",front-.10,y-.56,z,1.02,.17,depth-.12);
    if(k>0){
      box(city,"shutterBlue",front+.31,y-.03,z,.07,.07,depth-.32);
      for(const f of [-.36,-.12,.12,.36])box(city,"iron",front+.31,y-.28,z+f*depth,.04,.50,.04);
    }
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
// The raised street connects the rear galleries to the quay around the point.
floor(city,"bayStone",-30,11.2,30.98,52,-.03);
for(let i=0;i<10;i++){
  const x=-27.86+i*4.28,front=43.2+.32*Math.sin(i*.8);
  box(city,"wetBank",x,-.50,front,4.29,1.66,.59);
  box(city,"bankRim",x,.33,front,4.29,.15,.74);
  box(city,"bayStone",x,.12,front+2.35,4.29,.38,4.7);
}
for(let i=0;i<13;i++){
  const h=3+(i*7%9)*.83,x=-27+i*3.1,z=49+(i%3)*1.2;
  bayHouse(city,x,z,2.84,3.3,.28,h,i,plaster[(i+2)%5],false);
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
// Both palms on the promenade cast their shadows from the trunk and crown
// geometry in the same afternoon light.
function palmByTheBay(x,z,height){
  const centre=t=>[x-.47*t*t+.09*Math.sin(t*Math.PI),height*t,z+.27*t*t];
  function trunkRing(t,radius){
    const [cx,cy,cz]=centre(t);
    return Array.from({length:10},(_,i)=>{
      const a=tau*i/10, r=radius*(1+.04*Math.cos(a*3));
      return [cx+r*Math.cos(a),cy,cz+r*Math.sin(a)];
    });
  }
  const radius=t=>.157+.095*Math.exp(-t*13)+.035*t;
  function trunkBand(t0,r0,t1,r1,material){
    const bottom=trunkRing(t0,r0),top=trunkRing(t1,r1);
    for(let i=0;i<bottom.length;i++){
      const next=(i+1)%bottom.length;
      face(palms,material,[bottom[i],top[i],top[next],bottom[next]]);
    }
  }
  for(let i=0;i<20;i++){
    const a=i/20,b=(i+1)/20, scar=b-.006;
    trunkBand(a,radius(a),scar,radius(scar),i<2?"palmBase":i>16?"palmSheath":"palmBark");
    trunkBand(scar,radius(scar)+.012,b,radius(b),"palmScar");
  }
  const project=([px,py,pz])=>[px+py*.48/.78,0,pz+py*.39/.78];
  function shadow(points){
    const rim=points.map(project);
    const area=rim.reduce((sum,p,i)=>{const q=rim[(i+1)%rim.length];return sum+p[0]*q[2]-q[0]*p[2];},0);
    if(Math.abs(area)>.0001)shadePaving(area>0?rim:rim.reverse(),.022,"stoneShade","basaltShade");
  }
  shadePaving(shadeRim(x+.035,z+.03,.36,.32),.035,"contactStone","contactBasalt");
  const foot=centre(0),head=centre(1);
  shadow([[foot[0]-.14,0,foot[2]+.13],[foot[0]+.14,0,foot[2]-.13],
    [head[0]+.13,height,head[2]-.12],[head[0]-.13,height,head[2]+.12]]);
  for(let n=0;n<16;n++){
    const az=n*2.39996+.24*Math.sin(n*1.7),dx=Math.cos(az),dz=Math.sin(az);
    const high=n>=12, spent=n===0;
    const length=(high?2.38:3.08)+.45*Math.sin(n*2.31);
    const rise=high?1.65:spent?.24:1.03,fall=spent?1.85:high?.17:1.13;
    function stalk(t){
      const drift=t*t*(.47+.24*Math.sin(n));
      return [head[0]+dx*length*t+drift,head[1]-.30+n*.022+rise*Math.sin(t*Math.PI*.88)-fall*t*t,
        head[2]+dz*length*t+.17*t*t*Math.sin(az+.4)];
    }
    for(let j=0;j<8;j++){
      const a=j/8,b=(j+1)/8;
      strut(palms,spent?"frondDry":"frondRib",stalk(a),stalk(b),.052*(1-a)+.013);
    }
    for(let j=1;j<=19;j++)for(const side of [-1,1]){
      const flutter=Math.sin(j*2.7+n*1.31+side);
      const t=(j+.30*flutter+(side+1)*.17)/21,root=stalk(t);
      const reach=(.15+.54*Math.sin(t*Math.PI))*(high?.82:1)*(1+.19*flutter);
      const along=.18+.29*t+.10*flutter, droop=.19+.36*Math.sin(t*Math.PI)+.17*t+.11*flutter;
      const tip=[root[0]+dx*along-dz*reach*side,root[1]-droop,root[2]+dz*along+dx*reach*side];
      const knuckle=[root[0]+(tip[0]-root[0])*.46,root[1]-.04+.055*flutter,root[2]+(tip[2]-root[2])*.46];
      const width=.025+.029*Math.sin(t*Math.PI);
      const leading=[knuckle[0]-dx*width,knuckle[1]-.026,knuckle[2]-dz*width];
      const trailing=[knuckle[0]+dx*width,knuckle[1]-.048,knuckle[2]+dz*width];
      const hue=spent?"frondDry":high?"frondNew":side*dx>.15?"frondWax":"frondGreen";
      for(const triangle of [[root,leading,knuckle],[knuckle,leading,tip],[root,knuckle,trailing],[knuckle,tip,trailing]]){
        face(palms,hue,triangle);
        face(palms,spent?"palmSheath":"frondDeep",[...triangle].reverse());
      }
      shadow([root,leading,tip,trailing]);
    }
  }
}
for(const [id,angle] of [["palm-south",1.4],["palm-north",2.7],["palm-market",4.2]]){
  const point=layout.blocks.find(block=>block.id===id);
  if(id==="palm-north"||id==="palm-south")palmByTheBay(point.x,point.z,point.h);
  else palm(point.x,point.z,point.h,angle);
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
  castOnPromenade(roof,.026);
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
  for(let i=0;i<4;i++){
    const cx=x-.18+i*.12;
    box(furniture,"wood",cx,.44,z,.095,.068,length);
    castOnPromenade([[cx-.048,.47,z-length/2],[cx+.048,.47,z-length/2],
      [cx+.048,.47,z+length/2],[cx-.048,.47,z+length/2]],.024);
  }
  for(const dz of [-length*.32,length*.32])for(const dx of [-.16,.16])
    strut(furniture,"pine",[x+dx,.03,z+dz],[x+dx*.7,.43,z+dz],.044);
  for(const dz of [-length*.34,length*.34])
    strut(furniture,"pine",[x+.16,.38,z+dz],[x+.27,.86,z+dz],.04);
  for(let i=0;i<2;i++){
    const cx=x+.23+.018*i,y=.66+i*.13;
    box(furniture,"wood",cx,y,z,.075,.095,length);
    castOnPromenade([[cx-.038,y-.048,z-length/2],[cx+.038,y+.048,z-length/2],
      [cx+.038,y+.048,z+length/2],[cx-.038,y-.048,z+length/2]],.025);
  }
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
  surfaceAtlas:{url:new URL("./waterfront-surfaces.png",import.meta.url).href},
  skylineUrl:new URL("../rio-de-janeiro/guanabara-afternoon.webp",import.meta.url).href,
  materials,viewFaces:waterfrontReflections,meshes:[...models,receiver],instances:[...models.map(model=>instance(model.id,0,0,0)),instance(receiver.id,-3.52,1.09,6.91)],
  lighting:{direction:[-.48,.78,-.39],color:"#ffe4ba",ambient:"#d7ebe5"}
};
