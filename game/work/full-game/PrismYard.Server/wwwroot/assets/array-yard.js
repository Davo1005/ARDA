import {box, face, instance, mesh, strut} from "./depot/geometry.js";

const steel="flSteel", dark="flIron", rubber="flRubber", copper="flCopper", silver="flAluminium",
  brass="arBrass", vermilion="arEnamel", white="arIvory", blue="arGlassBlue", slate="arGlassIndigo",
  ice="arGlassIce", glow="flGlow", lamp="flLamp";
const turn=Math.PI*2;

function polygon(n,point){
  return Array.from({length:n},(_,i)=>point(i*turn/n));
}

// The active mirror lives on a pier beyond the west safety rail. The seven
// optical segments share a focal plane and have independent rear actuators.
function receiver(m){
  const x=-20.1,y=6.13,z=-2.85;
  const yaw=1.24,elevation=.32,sy=Math.sin(yaw),cy=Math.cos(yaw);
  const se=Math.sin(elevation),ce=Math.cos(elevation);
  const local=(u,v,h)=>[x+cy*u-sy*se*v+sy*ce*h,y+ce*v+se*h,z-sy*u-cy*se*v+cy*ce*h];
  const curvature=1/(4*2.07),depth=(u,v)=>curvature*(u*u+v*v);
  const polar=(a,r,h)=>local(Math.cos(a)*r,Math.sin(a)*r,h);
  const bar=(material,a,b,width)=>strut(m,material,a,b,width);
  box(m,"flConcrete",x,.24,z,3.98,3.8,4.85);
  box(m,dark,x,2.22,z,4.16,.28,4.98);
  for(const side of [-1,1]){
    const foot=local(side*2.02,-3.39,-.71);
    const pivot=local(side*2.21,-.11,-.86);
    box(m,steel,foot[0],2.48,foot[2],.79,.49,1.16);
    for(const d of [-.52,.52]){
      const anchor=[foot[0]+sy*d,2.48,foot[2]+cy*d];
      bar(d===.52?steel:dark,anchor,pivot,.31);
    }
    bar(steel,local(side*.66,-.74,-1.1),pivot,.31);
    bar(brass,local(side*1.86,-.11,-.86),local(side*2.4,-.11,-.86),.49);
    // Engraved quadrant and drive wheel on the outer ear of each trunnion.
    const hub=(a,r,d)=>local(side*d,-.11+r*Math.sin(a),-.86+r*Math.cos(a));
    for(let j=0;j<16;j++){
      const a=j*turn/16,b=(j+1)*turn/16;
      face(m,j%4===0?white:brass,[hub(a,.62,2.34),hub(b,.62,2.34),hub(b,.42,2.45),hub(a,.42,2.45)]);
    }
    face(m,steel,polygon(16,a=>hub(a,.42,2.45)));
    face(m,dark,polygon(6,a=>hub(a,.23,2.456)));
    for(let i=0;i<3;i++){
      const a=(side===1?-.73:2.41)+i*.63;
      bar(dark,local(0,0,-1.21),polar(a,3.36,depth(3.36,0)-.28),.145);
    }
  }
  bar(dark,local(-2.22,-.11,-.86),local(2.22,-.11,-.86),.47);
  const radius=1.37, spacing=2.402;
  for(let k=0;k<7;k++){
    const angle=(k-1)*turn/6+Math.PI/6,uc=k?spacing*Math.cos(angle):0,vc=k?spacing*Math.sin(angle):0;
    const point=(a,scale,offset)=>{
      const u=uc+radius*scale*Math.cos(a),v=vc+radius*scale*Math.sin(a);
      return local(u,v,depth(u,v)+offset);
    };
    for(let i=0;i<6;i++){
      const a=i*turn/6,b=(i+1)*turn/6;
      face(m,steel,[point(a,1,-.19),point(b,1,-.19),point(b,1,0),point(a,1,0)]);
      face(m,i===4?brass:silver,[point(a,1,0),point(b,1,0),point(b,.939,.024),point(a,.939,.024)]);
    }
    // The cold ridgeline repeats at slightly different elevations in the
    // individually aligned flat mirrors. Every strip lies in its mirror plane.
    const r=radius*.939;
    const pane=(side,v)=>{
      const u=side*r*(1-Math.abs(v)*.5),h=v*r*Math.sqrt(3)/2;
      return local(uc+u,vc+h,depth(uc,vc)+curvature*(2*uc*u+2*vc*h+r*r)+.024);
    };
    const shift=.11*Math.sin(uc*.61+vc*.47);
    const rows=[[-1,-1,-1],[-.51+shift,-.32+shift,-.46+shift],
      [-.36+shift,-.23+shift,-.27+shift],[0,0,0],[.24,.68+shift,.44+shift],[1,1,1]];
    const finish=[slate,blue,slate,blue,ice];
    for(let j=0;j<finish.length;j++)for(let i=0;i<2;i++){
      const a=i-1,b=i;
      face(m,finish[j],[pane(a,rows[j][i]),pane(b,rows[j][i+1]),pane(b,rows[j+1][i+1]),pane(a,rows[j+1][i])]);
    }
    if(k){
      const a=local(uc*.56,vc*.56,-.72),b=local(uc,vc,depth(uc,vc)-.12);
      bar(steel,a,b,.162);
    }
  }
  // Three slender spider vanes hold the baffled camera in front of the mirror.
  for(let i=0;i<3;i++){
    const a=Math.PI/2+i*turn/3;
    bar(dark,polar(a,3.53,depth(3.53,0)),polar(a,.34,2.41),.094);
  }
  const ring=(material,r1,r2,h1,h2)=>{
    for(let i=0;i<12;i++){
      const a=i*turn/12,b=(i+1)*turn/12;
      face(m,material,[polar(a,r1,h1),polar(b,r1,h1),polar(b,r2,h2),polar(a,r2,h2)]);
    }
  };
  face(m,blue,polygon(12,a=>polar(a,.32,2.069)).reverse());
  ring(dark,.32,.46,2.07,2.27);
  ring(steel,.46,.46,2.27,2.43);
  ring(brass,.46,.37,2.43,2.47);
  ring(dark,.37,.26,2.47,2.43);
  face(m,blue,polygon(12,a=>polar(a,.26,2.433)));
  face(m,glow,polygon(8,a=>polar(a,.113,2.442)));
}

// Dissimilar lengths of salvaged boom are scarfed together with a timber
// splint and three red bands. The open elements leave a clear skyline.
function roofAntenna(m){
  const x=-6.25,z=-.82,foot=(u,v,h)=>[x+u,h,z+v];
  for(const s of [-1,1]){
    for(const k of [-1,1]){
      const a=foot(s*1.13,k*.77,2.80);
      box(m,dark,a[0],2.84,a[2],.36,.19,.43);
      strut(m,steel,a,foot(s*.113,k*.11,4.71),.105);
    }
  }
  box(m,steel,x,4.48,z,.344,.94,.34);
  box(m,brass,x,4.88,z,.61,.21,.47);
  box(m,dark,x,5.037,z,.32,.246,.247);
  const boom=t=>[x+t,5.14-t*.077,z+t*.278];
  strut(m,copper,boom(-2.84),boom(.91),.138);
  strut(m,steel,boom(.91),boom(2.47),.122);
  strut(m,"flTimber",boom(.43).map((n,i)=>i===1?n-.09:n),boom(1.39).map((n,i)=>i===1?n-.09:n),.159);
  for(const t of [.49,.91,1.32]){
    const [u,h,v]=boom(t);
    box(m,vermilion,u,h-.034,v,.101,.281,.261);
  }
  for(const [i,t] of [-2.65,-2.09,-1.50,-.87,-.20,.50,1.29,2.22].entries()){
    const origin=boom(t),span=.64+i*.109;
    const at=d=>[origin[0]-d*.25,origin[1]+d*.69,origin[2]+d];
    strut(m,i<3?copper:silver,at(-span),at(span),.067);
    for(const sign of [-1,1])strut(m,i===6?vermilion:brass,at(sign*(span-.12)),at(sign*span),.088);
  }
  const cable=[[...boom(.91)],[x+.70,4.51,z+.25],[x+.19,4.13,z+.07],[x+.12,3.32,z]];
  for(let j=1;j<cable.length;j++)strut(m,rubber,cable[j-1],cable[j],.047);

  // The small canvas cone pulls west from a swivelling collar.
  const mast=foot(-.86,1.43,5.41);
  strut(m,steel,foot(-.86,1.43,2.91),mast,.079);
  const sock=(a,t)=>[mast[0]-.06-1.50*t,mast[1]+Math.cos(a)*(.222-.132*t)-.41*t*t,
    mast[2]+Math.sin(a)*(.222-.132*t)+.17*t];
  for(const a of [0,turn/3,turn*2/3])strut(m,rubber,mast,sock(a,0),.023);
  for(let j=0;j<5;j++)for(let i=0;i<8;i++){
    const a=i*turn/8,b=(i+1)*turn/8;
    face(m,j%2?white:vermilion,[sock(a,j/5),sock(b,j/5),sock(b,(j+1)/5),sock(a,(j+1)/5)]);
  }
}

// An analog slit spectrograph beside the south service door. The removable
// grating and a pair of reference spectra sit behind a bolted viewing hood.
function comparator(m,drum){
  const x=-7.68,z=-4.455;
  box(m,rubber,x,1.48,z,1.39,1.49,.096);
  box(m,steel,x,1.48,z-.045,1.34,1.43,.087);
  box(m,white,x,1.87,z-.097,1.22,.55,.013);
  box(m,dark,x,1.91,z-.106,1.11,.322,.01);
  const ink=(mat,cx,cy,w,h,offset)=>{
    const l=cx-w/2,r=cx+w/2,b=cy-h/2,t=cy+h/2,d=z-offset;
    face(m,mat,[[l,b,d],[l,t,d],[r,t,d],[r,b,d]]);
  };
  const bands=[
    [-.447,.025,blue],[-.381,.013,ice],[-.28,.024,blue],[-.24,.009,ice],[-.141,.035,glow],
    [-.046,.013,glow],[.078,.019,brass],[.151,.036,brass],[.287,.015,lamp],[.379,.027,vermilion],[.421,.011,vermilion]
  ];
  for(const [offset,width,material] of bands){
    for(const s of [-1,1])ink(material,x+offset+(s>0?.037:0),1.91+s*.072,width,.103,.115);
  }
  for(let i=0;i<14;i++)ink(steel,x+(i-6.5)*.077,1.698,.013,i%3?.041:.073,.114);
  box(m,dark,x,1.104,z-.071,1.19,.665,.067);
  // Factory stencil, vernier pointer and a serrated thumb wheel.
  const word=["111010001110111","100010000100010","111010000100010","001010000100010","111011101110010"];
  for(const [row,bits] of word.entries())for(const bit of bits.matchAll(/1+/g))
    ink(white,x-.48+(bit.index+bit[0].length/2)*.026,1.539-row*.022,.026*bit[0].length,.021,.095);
  face(m,vermilion,[[x+.123,1.618,z-.116],[x+.173,1.618,z-.116],[x+.148,1.681,z-.116]]);
  const wheel=x+.298;
  drum(m,brass,wheel,1.094,z-.101,.213,.213,.025,16);
  drum(m,dark,wheel,1.094,z-.12,.16,.16,.023,16);
  drum(m,steel,wheel,1.094,z-.13,.062,.062,.014,12);
  for(let i=0;i<9;i++){
    const a=i*turn/9;
    const p=r=>[wheel+r*Math.cos(a),1.094+r*Math.sin(a),z-.118];
    strut(m,i%3===0?white:steel,p(.19),p(.214),.014);
  }
  for(let i=0;i<3;i++){
    const a=i*turn/3+.20;
    strut(m,brass,[wheel,1.094,z-.137],[wheel+.177*Math.cos(a),1.094+.177*Math.sin(a),z-.137],.027);
  }
  for(let i=0;i<3;i++){
    const a=x-.436+i*.151;
    box(m,steel,a,1.104,z-.112,.081,.447,.026);
    box(m,i===1?vermilion:white,a,1.038+.071*i,z-.134,.117,.085,.022);
  }
  for(const s of [-1,1])for(const k of [-1,1])
    drum(m,brass,x+s*.609,1.48+k*.631,z-.103,.034,.034,.025,8);
}

export function arrayScreen(key,block,index){
  const m=mesh("frontline-screen-"+index), width=Math.max(block.w,block.d);
  const bays=Math.max(1,Math.round(width/1.32)),unit=.91/bays;
  box(m,steel,0,.51,0,.987,.914,.912);
  box(m,rubber,0,.053,0,1,.106,1);
  box(m,dark,0,.945,0,1,.11,1);
  for(const s of [-1,1]){
    const patch=(material,points)=>face(m,material,(s===1?points:points.slice().reverse()).map(([a,b,c])=>[a,b,s*c]));
    for(let i=0;i<bays;i++){
      const mid=(i+.5-bays/2)*unit;
      const rect=(material,x,y,w,h,d)=>{
        const l=x-w/2,r=x+w/2,b=y-h/2,t=y+h/2;
        patch(material,[[l,b,d],[r,b,d],[r,t,d],[l,t,d]]);
      };
      rect(rubber,mid,.52,unit*.922,.746,.459);
      rect(steel,mid,.519,unit*.892,.711,.462);
      const port=(a,r,d)=>[mid+Math.cos(a)*r/width,.516+Math.sin(a)*r/block.h,d];
      const radius=Math.min(unit*width*.412,block.h*.30);
      const ring=(material,outer,inner,h1,h2)=>{
        for(let j=0;j<6;j++){
          const a=turn*j/6,b=turn*(j+1)/6;
          patch(material,[port(a,outer*radius,h1),port(b,outer*radius,h1),port(b,inner*radius,h2),port(a,inner*radius,h2)]);
        }
      };
      ring(rubber,1,.85,.465,.477);
      ring(silver,.85,.77,.477,.479);
      ring(brass,.77,.64,.479,.468);
      for(let j=0;j<6;j++)patch([slate,blue,ice,silver,blue,slate][(j+index+i)%6],
        [port(0,0,.472),port(turn*j/6,radius*.64,.468),port(turn*(j+1)/6,radius*.64,.468)]);
      for(const k of [-1,1]){
        const x=mid+k*unit*.435;
        box(m,dark,x,.518,s*.465,.045/width,.699,.047);
        box(m,vermilion,x,.708,s*.482,.062/width,.099,.032);
      }
      for(const sign of [-1,1]){
        // The transport frames press against the rubber seat at four corners.
        for(const y of [.213,.816]){
          const u=mid+sign*unit*.391;
          rect(dark,u,y,unit*.139,.098,.483);
          rect(silver,u,y+.009,unit*.083,.055,.484);
          rect(brass,u,y+.014,unit*.033,.023,.486);
        }
        const get=(offset,h,d)=>[mid+sign*radius*offset/width,.516+radius*h/block.h,d];
        patch(silver,[get(.60,-.65,.487),get(.67,-.59,.487),get(.46,-.37,.487),get(.40,-.43,.487)]);
      }
      rect(dark,mid,.805,unit*.40,.094,.47);
      rect(silver,mid,.791,unit*.28,.018,.474);
      rect(white,mid-unit*.09,.198,unit*.29,.048,.471);
      for(let j=0;j<3;j++)rect(dark,mid+unit*(-.179+.046*j),.198,unit*.018,.039,.473);
      rect(vermilion,mid+unit*.115,.198,unit*.082,.046,.472);
      rect(brass,mid+unit*.19,.198,unit*.040,.046,.472);
    }
    box(m,steel,s*.492,.503,0,.016,.774,.86);
    box(m,rubber,s*.498,.511,0,.004,.216,.59);
  }
  return m;
}

export function addArraySite(scene,drum){
  scene.fitSweep(scene.meshes);
  Object.assign(scene.materials,{
    [brass]:{color:"#d7a34f"},[vermilion]:{color:"#df563c"},[white]:{color:"#ede4ca"},
    [ice]:{color:"#a9e2e3"},[slate]:{color:"#4c6996"},[blue]:{color:"#438399"}
  });
  const site=mesh("frontline-dispatch"),detail=mesh("frontline-workbench");
  receiver(site);
  roofAntenna(site);
  comparator(detail,drum);
  scene.meshes.push(site,detail);
  scene.instances.push(instance(site.id,0,0,0),instance(detail.id,0,0,0));
}
