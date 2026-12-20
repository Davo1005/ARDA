import {box, face, instance, mesh, strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const visit={name:"Quay Sail Loft",x:-19,z:-31.4,yaw:0};
const palette={
  "loft-aqua":{color:"#4e8587"}, "loft-dark":{color:"#304d58"}, "loft-enamel":{color:"#2f646e"},
  "loft-cotton":{color:"#efdcac"}, "loft-buff":{color:"#e0c694"}, "loft-light":{color:"#fff0cd"},
  "loft-stripe":{color:"#b7553d"}, "loft-tab":{color:"#446575"}, "loft-thread":{color:"#715d48"},
  "ice-sign-face":{color:"#c8eeef"}, "ice-sign-shadow":{color:"#81b9c5"}, "ice-sign-glint":{color:"#eefbff"},
  "loft-zinc":{color:"#798c8a",surface:{kind:"brushed-metal",cell:2,metres:1.5,strength:.38,roughness:.7,specular:.2}}
};
const wood="capeArt-oak",darkWood="capeArt-cedar",iron="loft-dark",brass="capeArt-copper";

function ribbon(m,material,a,b,width){
  const dx=b[0]-a[0],dy=b[1]-a[1],length=Math.hypot(dx,dy);
  if(!length)return;
  const x=-dy*width/(2*length),y=dx*width/(2*length);
  face(m,material,[[a[0]+x,a[1]+y,a[2]],[b[0]+x,b[1]+y,b[2]],[b[0]-x,b[1]-y,b[2]],[a[0]-x,a[1]-y,a[2]]]);
}
function ring(m,material,x,y,z,rx,ry,thick,n=14) {
  const point=(a,t)=>[x+(rx-t)*Math.cos(a),y+(ry-t)*Math.sin(a),z];
  for(let i=0;i<n;i++){
    const a=i*2*Math.PI/n,b=(i+1)*2*Math.PI/n;
    face(m,material,[point(a,0),point(b,0),point(b,thick),point(a,thick)]);
  }
}

// Measure the planks on the actual slope so both top boards and both level
// thresholds meet exactly at the height sampled by the movement server.
function timberDeck(m,s){
  const x0=s.x-s.width/2,x1=s.x+s.width/2,z0=s.z-s.depth/2,z1=s.z+s.depth/2;
  const alongX=s.axis==="x";
  const point=(t,v)=>[alongX?x0+s.width*t:x0+s.width*v,s.startY+(s.endY-s.startY)*t,alongX?z0+s.depth*v:z0+s.depth*t];
  const top=[point(0,0),point(1,0),point(1,1),point(0,1)];
  for(let i=0;i<4;i++){
    const a=top[i],b=top[(i+1)%4];
    face(m,"capeArt-stoneShade",[[a[0],-.015,a[2]],[b[0],-.015,b[2]],b,a]);
  }
  const count=Math.ceil((alongX?s.width:s.depth)/.33);
  for(let i=0;i<count;i++){
    const t=i/count,u=(i+1)/count;
    face(m,[wood,wood,"capeArt-endGrain",wood,darkWood][i%5],[point(t,0),point(t,1),point(u,1),point(u,0)]);
    face(m,darkWood,[point(u-.004,0),point(u-.004,1),point(u,1),point(u,0)].map(([x,y,z])=>[x,y+.003,z]));
  }
  if(s.startY===s.endY)return;
  for(const v of [.025,.975]){
    for(const h of [.45,.93]){
      const raised=t=>{const [x,y,z]=point(t,v);return [x,y+h,z]};
      strut(m,h>.5?"loft-enamel":"capeArt-dustyIron",raised(0),raised(1),h>.5?.074:.045);
    }
    for(let i=0;i<=4;i++){
      const [x,y,z]=point(i/4,v);
      // The two posts at the foot of the quay used to project into the
      // open street. Cut them flush at the ramp start, keeping the uphill face.
      const foot=s.id==="repair-loft-quay-ramp" && i===0;
      const post=foot ? .051 : .102, cap=foot ? .058 : .116;
      box(m,iron,x,y+.47,z+(.102-post)/2,.102,.94,post);
      box(m,brass,x,y+.91,z+(.116-cap)/2,.116,.05,cap);
    }
  }
}

function shell(m,anchors){
  const get=id=>anchors.get("repair-loft-"+id);
  // The workshop windows are open above their half walls, behind guard bars.
  for(const side of ["water-wall","lane-wall"]){
    const b=get(side);
    box(m,"capeArt-stoneShade",b.x,1.09,b.z,b.w,2.18,b.d);
    box(m,"loft-aqua",b.x,2.27,b.z,b.w+.05,.22,b.d+.02);
    box(m,wood,b.x,4.59,b.z,b.w,.20,b.d);
    box(m,"loft-enamel",b.x,5.08,b.z,b.w, .78,b.d);
    for(let i=0;i<=8;i++){
      const z=-17.90+i*.975;
      box(m,i%2===0?darkWood:"loft-aqua",b.x,3.49,z,.18,2.2,i%2===0?.13:.055);
    }
    for(const h of [2.82,3.98])box(m,"capeArt-dustyIron",b.x,h,b.z,.080,.046,b.d);
  }
  for(const id of ["front-west","front-east","display-wall"]){
    const b=get(id);
    box(m,"capeArt-warmPaver",b.x,.85,b.z,b.w,1.7,b.d);
    box(m,id==="display-wall"?"loft-dark":"loft-aqua",b.x,3.51,b.z,b.w,3.72,b.d);
    for(let y=1.86;y<5.40;y+=.32)
      box(m,id==="display-wall"?"loft-enamel":"capeArt-dustyIron",b.x,y,b.z,b.w,.026,b.d+.022);
    for(const x of [b.x-b.w/2+.07,b.x+b.w/2-.07])
      box(m,"loft-enamel",x,3.51,b.z,.145,3.72,b.d+.055);
  }
  box(m,"loft-enamel",-19,5.09,-17.90,2.63,.68,.21);
  box(m,wood,-19,4.73,-17.91,2.71,.12,.26);
  for(const [id,h] of [["landing-west",2.58],["landing-north",2.58]]){
    const b=get(id),onX=b.w>b.d;
    box(m,"loft-enamel",b.x,h-.06,b.z,b.w,.12,b.d);
    box(m,"capeArt-dustyIron",b.x,h-.55,b.z,b.w,.05,b.d);
    for(const i of [-.45,.45]) box(m,iron,b.x+(onX?i*b.w:0),2.08,b.z+(onX?0:i*b.d),.11,.96,.11);
  }
  const ridge=-18.05;
  for(const x of [-21.66,-14.44]){
    const roofEnd=(z)=>[[ridge,6.75,z],[x,5.45,z]];
    const [a,b]=roofEnd(-18.43),[d,c]=roofEnd(-9.73);
    face(m,"loft-zinc",[a,b,c,d]);
    for(let z=-18.42;z<-9.72;z+=.50)strut(m,"capeArt-roofLight",[x,5.48,z],[ridge,6.78,z],.036);
    for(const z of [-18.18,-14.3,-10.01]){
      strut(m,darkWood,[x,5.39,z],[ridge,6.64,z],.14);
      strut(m,wood,[x,4.68,z],[x+.32*(ridge-x),5.66,z],.105);
    }
  }
  for(const z of [-18.18,-14.3,-10.01]){
    box(m,darkWood,ridge,5.42,z,7.27,.16,.16);
    box(m,wood,ridge,6.02,z,.13,1.22,.15);
  }
  for(const z of [-18.20,-9.98]){
    face(m,"capeArt-lime",[[-21.45,5.46,z],[-18.05,6.68,z],[-14.65,5.46,z]]);
    for(let i=0;i<5;i++)box(m,iron,-18.05,5.64+i*.11,z,.99-i*.14,.035,.09);
  }
}

const sailLetters={
    C:[[[1,.85],[.83,1],[.22,1],[0,.78],[0,.22],[.22,0],[.83,0],[1,.15]]],
    E:[[[1,1],[0,1],[0,0],[1,0]],[[0,.5],[.77,.5]]],
    S:[[[1,1],[.15,1],[0,.83],[.07,.59],[.89,.42],[1,.18],[.85,0],[0,0]]],
    A:[[[0,0],[.44,1],[.60,1],[1,0]],[[.17,.41],[.82,.41]]],
    I:[[[.5,0],[.5,1]],[[.12,1],[.88,1]],[[.12,0],[.88,0]]],L:[[[0,1],[0,0],[1,0]]],
    Q:[[[.16,1],[.84,1],[1,.84],[1,.17],[.84,0],[.16,0],[0,.17],[0,.84],[.16,1]],[[.58,.32],[1.12,-.12]]],
    U:[[[0,1],[0,.25],[.18,0],[.79,0],[1,.24],[1,1]]],
    Y:[[[0,1],[.50,.50],[1,1]],[[.50,.50],[.50,0]]],
    O:[[[.16,1],[.84,1],[1,.84],[1,.17],[.84,0],[.16,0],[0,.17],[0,.84],[.16,1]]],
    F:[[[0,0],[0,1],[1,1]],[[0,.5],[.77,.5]]],T:[[[0,1],[1,1]],[[.5,1],[.5,0]]]
  };

function quayDirections(m) {
  // Both market faces send the reader left. Their opposite orientations send
  // the south approach west, and the north approach east around the market.
  const signs=[
    {x:-3.1,y:1.91,z:-8.44,nx:0,nz:-1,scale:.91,arrow:-1},
    {x:1.51,y:1.89,z:8.31,nx:0,nz:1,scale:1.03,arrow:-1},
    {x:10.76,y:1.66,z:12.40,nx:-1,nz:0,scale:.96,arrow:1},
    {x:-10,y:.47,z:-19.365,nx:0,nz:-1,scale:.83,arrow:-1},
    {x:-3.03,y:1.83,z:-7.70,nx:0,nz:1,scale:.65,arrow:-1,label:"LOFT"},
    {x:-14.60,y:1.28,z:-10.98,nx:1,nz:0,scale:.67,arrow:1,label:"LOFT"},
    {x:-16.83,y:3.04,z:-17.77,nx:0,nz:1,scale:.67,arrow:1,label:"QUAY"},
    {x:-22.78,y:1.51,z:-25.30,nx:1,nz:0,scale:.80,arrow:1,label:"ICE"},
    {x:-22.78,y:1.51,z:7.50,nx:1,nz:0,scale:.75,arrow:1,label:"ICE"}
  ];
  for(const {x,y,z,nx,nz,scale,arrow,label} of signs){
    const at=(u,v,d=0)=>[x-nz*u*scale+nx*d,y+v*scale,z+nx*u*scale+nz*d];
    const plate=(mat,u0,v0,u1,v1,d)=>face(m,mat,[at(u0,v0,d),at(u0,v1,d),at(u1,v1,d),at(u1,v0,d)]);
    const poly=(mat,points,d)=>face(m,mat,points.map(([u,v])=>at(u,v,d)));
    const line=(ink,u0,v0,u1,v1,w,d)=>{
      const len=Math.hypot(u1-u0,v1-v0), ox=(v0-v1)*w/(2*len),oy=(u1-u0)*w/(2*len);
      poly(ink,[[u0+ox,v0+oy],[u1+ox,v1+oy],[u1-ox,v1-oy],[u0-ox,v0-oy]],d);
    };
    box(m,darkWood,x,y,z,nx?.065:2.38*scale,.81*scale,nx?2.38*scale:.065);
    plate("loft-buff",-1.17,-.388,1.17,.388,.038);
    plate("loft-dark",-1.13,-.352,1.13,.352,.042);
    const ix=arrow<0?.78:-.78;
    if(label==="ICE"){
      for(const u of [-.76,.76])box(m,iron,x-.07,1.26,z+u*scale,.055,.54,.05);
      poly("ice-sign-glint",[[ix-.22,.095],[ix,.195],[ix+.22,.095],[ix,-.015]],.052);
      poly("ice-sign-shadow",[[ix-.22,.07],[ix-.012,-.034],[ix-.012,-.22],[ix-.22,-.115]],.052);
      poly("ice-sign-face",[[ix+.012,-.034],[ix+.22,.07],[ix+.22,-.115],[ix+.012,-.22]],.052);
    } else {
      // The pennant repeats the sail emblem on the loading shutter.
      poly("loft-light",[[ix-.23,-.13],[ix+.20,-.13],[ix+.15,.255]],.051);
      poly("loft-stripe",[[ix-.11,-.02],[ix+.183,-.02],[ix+.17,.054],[ix-.038,.054]],.056);
      line("loft-buff",ix-.23,-.195,ix+.24,-.195,.047,.051);
    }
    for(const [row,word] of (label?[label]:["SAIL","LOFT"]).entries()){
      let cursor=-.445;
      for(const letter of word){
        for(const stroke of sailLetters[letter])for(let i=1;i<stroke.length;i++){
          const [u,v]=stroke[i-1],[a,b]=stroke[i],base=label?-.109:row===0?.044:-.263;
          line("loft-light",cursor+.175*u,base+.220*v,cursor+.175*a,base+.220*b,.034,.055);
        }
        cursor+=.242;
      }
    }
    const center=arrow*.79;
    plate("loft-light",center-.16,-.048,center+.16,.048,.055);
    poly("loft-light",[[center+arrow*.265,0],[center+arrow*.012,.155],[center+arrow*.012,-.155]],.057);
    for(const u of [-1.085,1.085])for(const v of [-.30,.30])
      plate(brass,u-.014,v-.014,u+.014,v+.014,.055);
  }
}



function paintedSign(m){

  box(m,"loft-dark",-18.05,4.97,-18.14,5.46,.79,.18);
  for(const h of [4.64,5.30])box(m,brass,-18.05,h,-18.24,5.34,.033,.026);
  let cursor=-20.1;
  for(const letter of "SAIL LOFT"){
    if(letter===" "){cursor+=.22;continue;}
    const at=([u,v])=>[cursor+u*.32,4.77+v*.40,-18.247];
    for(const stroke of sailLetters[letter])for(let i=1;i<stroke.length;i++)ribbon(m,"loft-light",at(stroke[i-1]),at(stroke[i]),.042);
    cursor+=.49;
  }
  // Hand-painted regatta burgee on the street-facing loading shutter.
  const x=-16.16,z=-18.038;
  box(m,"loft-enamel",x,3.20,z,2.52,2.33,.065);
  for(const xx of [x-1.19,x+1.19])box(m,wood,xx,3.2,z-.039,.045,2.27,.035);
  face(m,"loft-light",[[x-.7,2.64,z-.046],[x+.83,2.64,z-.046],[x+.39,3.98,z-.046]]);
  face(m,"loft-stripe",[[x-.46,2.96,z-.052],[x+.72,2.96,z-.052],[x+.65,3.17,z-.052],[x-.27,3.17,z-.052]]);
  strut(m,brass,[x-.72,2.54,z-.047],[x+.85,2.54,z-.047],.047);
}

// The dock scanner reads a tall mainsail, a short jib and an ochre line.
// Use the sack's proportions on the sail, the cutting pattern and the signs.
const navy="scInk",teal="scDeep",blue="scBay",mint="scFoam",gold="scYarn",
  ivory="scLinen",orange="scCopper",red="scSignal",shadow="scShade";
const printColours={
  [navy]:"#081c33",[teal]:"#07516a",[blue]:"#0a9cbb",[mint]:"#8ff7df",
  [gold]:"#ffc248",[ivory]:"#fff6d2",[orange]:"#e58431",[red]:"#ff514c",
  [shadow]:"#862337"
};

function twinSails(p,cloth,x,y,z,r){
  const at=(u,v)=>[x+u*r,y+v*r,z];
  p.patch(cloth,[at(-.46,-.21),at(-.064,.43),at(-.064,-.21)]);
  p.patch(cloth,[at(.063,-.21),at(.063,.262),at(.46,-.21)]);
  p.rect(gold,x,y-.314*r,z,.87*r,.077*r);
}

// Clip each piece to the original cloth triangles. Interpolate depth from
// their edges so the embroidery bends over the existing repair at every seam.
function sewPatch(m,patchPoint){
  const side=([x,y],[u,v],[s,t])=>(u-x)*(t-y)-(v-y)*(s-x);
  const cells=[];
  for(let i=0;i<3;i++)for(let j=0;j<3;j++){
    const a=patchPoint(i/3,j/3),b=patchPoint((i+1)/3,j/3);
    const c=patchPoint((i+1)/3,(j+1)/3),d=patchPoint(i/3,(j+1)/3);
    cells.push([a,b,c],[a,c,d]);
  }
  function piece(material,pattern){
    for(const [a,b,c] of cells){
      let points=pattern;
      for(const [start,end] of [[a,b],[b,c],[c,a]]){
        const inside=[];
        for(let i=0;i<points.length;i++){
          const p=points[i],q=points[(i+1)%points.length];
          const s=side(start,end,p),t=side(start,end,q);
          if(s>=0)inside.push(p);
          if((s<0)!==(t<0))inside.push(p.map((v,k)=>v+(q[k]-v)*s/(s-t)));
        }
        points=inside;
      }
      if(points.length<3)continue;
      const area=side(a,b,c);
      const project=([x,y,h])=>{
        const u=side(c,a,[x,y])/area,v=side(a,b,[x,y])/area;
        return [x,y,a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])-h];
      };
      if(side(points[0],points[1],points[2])>0)points.reverse();
      face(m,material,points.map(project));
    }
  }
  const cloth={patch:piece,rect:(mat,x,y,z,w,h)=>piece(mat,[
    [x-w/2,y-h/2,z],[x+w/2,y-h/2,z],[x+w/2,y+h/2,z],[x-w/2,y+h/2,z]
  ])};
  twinSails(cloth,ivory,-16.25,4.347,.004,.405);
  // Folded hems on the two different cuts. Leave the white edge stitches free.
  piece("loft-buff",[[-16.431,4.266,.0056],[-16.279,4.510,.0056],[-16.378,4.266,.0056]]);
  piece("loft-buff",[[-16.221,4.267,.0056],[-16.221,4.440,.0056],[-16.186,4.267,.0056]]);
  for(let i=0;i<5;i++)cloth.rect(mint,-16.39+i*.07,4.178,.004,.037,.008);
}

function cuttingPattern(m,b){
  // The stencil lies between the chalk dashes and the roll.
  const cloth=panel(m,([u,v,d])=>[b.x+.682+u,b.h+.019+d*.00065,b.z+.023+v],1);
  cloth.rect(navy,0,0,0,.505,.261);
  cloth.rect(teal,0,0,1,.481,.238);
  twinSails(cloth,ivory,0,-.008,2,.272);
  for(const side of [-1,1]){
    for(let i=-1;i<=1;i++)cloth.rect(gold,side*.208,i*.066,2,.011,.039);
    cloth.brace("loft-buff",side*.165,.13,side*.20,.084,.042,3);
  }
  // A brass inlay follows the slope of the cast arm.
  const plate=panel(m,([u,v,d])=>[b.x-.408+u,b.h+.525+v-u*.0222,b.z-.149-d*.0008],-1);
  plate.rect(orange,0,0,0,.336,.078);
  plate.rect(navy,0,0,1,.315,.065);
  twinSails(plate,ivory,0,-.002,2,.073);
  for(const s of [-1,1]){
    plate.disk(gold,s*.139,0,2,.009,6);
    plate.rect(gold,s*.082,0,2,.052,.008);
  }
}

// Three prints follow the rising market ramp. Seen from the ramp, the
// scanner is on the left. The thread passes the boat and ends at the water.
function marketPrints(m){
  const x0=-16.825;
  const sign=(cx,cy)=>panel(m,([u,v,d])=>[cx-u,cy+v,-9.986+d*.00065],1);
  const centres=[-15.59,x0,-18.06];
  const height=x=>1.405+(-14.2-x)/3;
  function cloth(x){
    const p=sign(x,height(x));
    function cut(color,w,h,c,d){
      const rim=[
        [-w+c,-h,d],[w-c,-h,d],[w,-h+c,d],[w,h-c,d],[w-c,h,d],[-w+c,h,d],[-w,h-c,d],[-w,-h+c,d]
      ];
      if(d===3){
        p.patch(color,rim);
        return;
      }
      // The top cloth covers a common window in the three lower layers.
      // Retain a wide overlap for oblique views from either ramp.
      const hole=[[-.417,-.315,d],[.417,-.315,d],[.417,.315,d],[-.417,.315,d]];
      for(let i=0;i<4;i++){
        const next=(i+1)%4;
        p.patch(color,[rim[2*i],rim[2*i+1],rim[2*next],hole[next],hole[i]]);
      }
    }
    cut(navy,.529,.431,.087,0);
    cut(gold,.510,.412,.079,1);
    cut(teal,.497,.399,.072,2);
    cut(navy,.468,.371,.058,3);
    for(const i of [-1,1])for(const j of [-1,1]){
      p.disk(orange,.455*i,.356*j,4,.022,8);
      p.disk(navy,.455*i,.356*j,5,.009,6);
    }
    return p;
  }
  for(const x of centres.slice(0,-1)){
    const p=sign(x,height(x));
    for(let i=0;i<5;i++){
      const u=.525+i*.041;
      p.brace(gold,u,u/3,u+.028,(u+.028)/3,.023,2);
    }
  }
  const eye=cloth(centres[0]);
  for(const s of [-1,1]){
    eye.rect(red,s*.372,.033,4,.026,.116);
    for(const j of [-1,1])eye.brace(orange,s*.371,.033+j*.06,s*.30,.033+j*.14,.021,4);
  }
  eye.patch(shadow,[[-.35,-.285,4],[-.09,.018,4],[.09,.018,4],[.35,-.285,4]]);
  for(const i of [-1,0,1])eye.brace(red,0,.02,i*.24,-.262,.012,5);
  eye.patch(red,[[-.334,.066,6],[-.17,.211,6],[0,.254,6],[.17,.211,6],[.334,.066,6],[.148,-.049,6],[0,-.086,6],[-.148,-.049,6]]);
  eye.disk(navy,0,.079,7,.137,16);
  eye.disk(orange,0,.079,8,.094,12);
  eye.disk(ivory,-.02,.098,9,.043,10);
  for(let i=-2;i<=2;i++)eye.rect(i===0?ivory:gold,i*.104,-.265,6,.062,.035);

  const boat=cloth(centres[1]);
  boat.disk(teal,0,.035,4,.305,20);
  boat.disk(orange,-.255,.188,5,.071,12);
  boat.disk(gold,-.244,.197,6,.056,12);
  twinSails(boat,ivory,0,.028,7,.68);
  boat.patch(orange,[[-.263,-.212,7],[.256,-.212,7],[.182,-.26,7],[-.196,-.26,7]]);
  for(const side of [-1,1]){
    boat.brace(mint,side*.346,.002,side*.346,.104,.018,5);
    for(const j of [-1,1])boat.rect(mint,side*.314,.053+j*.052,5,.078,.017);
  }

  const drop=cloth(centres[2]);
  const water=(x,y,r,tint,d)=>{
    drop.patch(tint,[[x,y+1.73*r,d],[x-.86*r,y+.50*r,d],[x+.86*r,y+.50*r,d]]);
    drop.disk(tint,x,y,d+.5,r,16);
  };
  water(0,-.048,.214,blue,4);
  water(.032,-.058,.166,mint,6);
  water(.052,-.035,.138,teal,8);
  drop.disk(ivory,-.099,.013,10,.038,8);
  for(const s of [-1,1]){
    drop.brace(gold,s*.27,.108,s*.32,.185,.018,7);
    drop.brace(gold,s*.296,.028,s*.396,.07,.018,7);
    drop.brace(gold,s*.284,-.066,s*.37,-.082,.018,7);
  }
  for(const p of [boat,drop])for(let i=0;i<8;i++){
    const u=-.384+i*.096;
    p.brace(i%2?mint:blue,u,-.307+(i%2)*.03,u+.096,-.277-(i%2)*.03,.023,10);
  }
}

// Read left from the market ramp, toward the bench rather than the sea.
function landingTurn(m,rail){
  const p=panel(m,([u,v,d])=>[rail.x+rail.w/2+.001+d*.0007,rail.h-.06+v,rail.z+u],1);
  p.rect(navy,0,0,0,.79,.099);
  twinSails(p,ivory,.012,-.003,1,.103);
  for(const u of [-.342,-.24,-.138]){
    for(const v of [-.036,.036])p.brace(gold,u,0,u+.063,v,.019,1);
  }
  for(let i=0;i<3;i++)p.rect(mint,.142+i*.087,0,1,.052,.016);
}

// Salvaged scanner shields now mark the water crew's protected approaches.
// The quay windbreak rises more slowly than the deck so the last bay sits
// below the old handrail. Both runs stay inside the original rail footprints.
function tideGuard(m,first,last=first) {
  const quay=first.d>first.w;
  const length=quay?last.z-first.z+first.d:first.w;
  // The high standing pair clips the market return at 691.52 mm
  // above the sloping base. Keep a small lip over that line while
  // clearing the crouched silhouette above the gold trim.
  const grade=quay ? .16 : 1/3, base=quay ? .72 : .74, height=quay ? .62 : .695;
  const depth=(quay?first.w:first.d)/2;
  const point=(u,v,n)=>{
    const y=base+height/2+u*grade+v;
    return quay?[first.x-n,y,first.z-first.d/2+u]:[first.x+first.w/2-u,y,first.z-n];
  };
  const rim=height/2,sheet=depth-.001;
  for(const s of [-1,1]){
    const v=s*rim,u=s<0?0:length;
    const edge=[point(0,v,-sheet),point(0,v,sheet),point(length,v,sheet),point(length,v,-sheet)];
    // The folded end must reach the inside corner. Oblique shots from
    // the market street can clip just the last millimetre of that return.
    const end=[point(u,-rim,-depth),point(u,rim,-depth),point(u,rim,depth),point(u,-rim,depth)];
    face(m,s>0?gold:iron,s>0?edge:edge.reverse());
    face(m,teal,s>0?end:end.reverse());
    const p=panel(m,([x,y,d])=>point(x,y,s*(sheet+d*.00031)),1);
    p.rect(navy,length/2,0,0,length,height);
    for(const side of [-1,1]){
      p.rect(side>0?gold:teal,length/2,side*(rim-.031),1,length,.053);
    }
    const bay=quay?first.d:length;
    for(const mark of (quay?[.10,bay-.10,length-.10]:[.10,bay-.10])){
      p.rect(blue,mark,0,1,.12,height-.18);
      for(const y of [-.17,.17])p.disk(ivory,mark,y,2,.023,6);
    }
    for(const sign of [-1,1]){
      for(const step of [.27,.39]){
        const x=bay/2+sign*(bay/2-step);
        p.brace(step===.27?gold:orange,x-.062,-.17,x+.062,.17,.063,1);
      }
    }
    if(quay){
      // The white overpaint cuts the scanner's eye.
      const outline=[[0,.202],[.382,0],[0,-.202],[-.382,0]];
      for(let i=0;i<4;i++){
        const a=outline[i],b=outline[(i+1)%4];
        const at=([x,y],r)=>[bay/2+x*r,y*r,1];
        p.patch(red,[at(a,1),at(b,1),at(b,.71),at(a,.71)]);
      }
      p.disk(red,bay/2,0,1,.100,12);
      p.brace(ivory,bay/2-.20,-.207,bay/2+.20,.207,.052,2);
      paintedChannel(p,bay,length,first.x < -19);
    }else{
      twinSails(p,ivory,bay/2,0,1,.56);
      p.rect(mint,bay/2+.073,.207,1,.133,.043);
    }
  }
}

// A pair of tide charts run up the outside and inside faces. The crew's
// boat sails past a beacon on one bank and the water towers on the other.
function paintedChannel(p,start,end,beacon){
  const left=start+.13,right=end-.19;
  const light=beacon?left+.52:right-.51;
  const ship=beacon?right-.92:left+.96;
  const direction=beacon?1:-1;
  p.rect(teal,(left+right)/2,-.143,1,right-left,.184);
  for(let i=0;i<8;i++){
    const x=left+(i+.5)*(right-left)/8;
    p.patch(i%2?blue:mint,[[x-.215,-.12,2],[x+.025,-.007,2],[x+.19,-.12,2]]);
    p.rect(blue,x+.04,-.181,2,i%2 ? .27 : .15,.024);
  }
  twinSails(p,ivory,ship,.086,2,.36);
  p.rect(orange,ship,-.054,3,.413,.035);
  if(beacon){
    p.patch(ivory,[[light-.088,-.05,1],[light+.088,-.05,1],[light+.05,.166,1],[light-.05,.166,1]]);
    p.rect(orange,light,.07,2,.127,.065);
    p.rect(red,light,.198,1,.14,.052);
    p.patch(gold,[[light+.109,.193,1],[light+.86,.122,1],[light+.86,.217,1]]);
  }else{
    for(const offset of [-.166,.166]){
      const x=light+offset;
      p.rect(orange,x,.036,1,.036,.16);
      p.rect(blue,x,.136,1,.237,.132);
      p.rect(ivory,x,.143,2,.237,.033);
      p.rect(mint,x,.212,1,.262,.02);
    }
  }
  for(const offset of [1.09,1.52]){
    const x=light+offset*direction;
    p.brace(mint,x-.095,.167,x,.118,.021,1);
    p.brace(mint,x,.118,x+.103,.19,.021,1);
  }
}

// A tide scale caps one opening between the paired lane-side mullions.
// Leave the view above the scale and the neighbouring bays clear.
function tideGauge(m,wall) {
  const z=wall.z+.975/2;
  box(m,navy,wall.x,2.475,z,.144,.21,.886);
  box(m,brass,wall.x,2.59,z,.16,.024,.902);
  for(const side of [-1,1]){
    const p=panel(m,([u,v,d])=>[wall.x-side*(.073+d*.001),2.48+v,z+u],1);
    for(const sign of [-1,1]){
      for(let i=0;i<5;i++){
        const height=i%2===0 ? .084 : .043;
        p.rect(i===4?gold:ivory,sign*(.142+i*.059),.089-height/2,0,.018,height);
      }
    }
    p.patch(mint,[[0,.077,0],[.052,0,0],[.035,-.046,0],[-.035,-.046,0],[-.052,0,0]]);
    p.rect(blue,0,-.068,0,.164,.011);
  }
}

function sailExhibit(m,marks){
  // Bilinear sections narrow from foot to head. Camber and the catenary
  // at the foot carry through the stripes, seams and separate repair patch.
  function point(u,v,lift=0){
    const x=-18.78+(3.12*v)+(3.65*(1-v))*u;
    const y=2.78+3.20*v+.18*u*(1-v)-.12*Math.sin(Math.PI*u)*(1-v);
    const z=-10.47-.24*Math.sin(Math.PI*u)*Math.sin(Math.PI*v)-.10*Math.sin(Math.PI*u)*(1-v)-lift;
    return [x,y,z];
  }
  const rows=[0,.09,.17,.23,.29,.40,.59,.78,1];
  const cols=[0,.17,.34,.51,.68,.85,1];
  for(let j=0;j<rows.length-1;j++)for(let i=0;i<cols.length-1;i++){
    const v=rows[j],w=rows[j+1],u=cols[i],t=cols[i+1];
    const color=j===2?"loft-stripe":j===3?"loft-buff":(i+j)%4===1?"loft-light":"loft-cotton";
    const a=point(u,v),b=point(t,v),c=point(t,w),d=point(u,w);
    face(m,color,[a,c,b]);
    if(w<1)face(m,color,[a,d,c]);
  }
  for(const u of cols.slice(1,-1)){
    for(let j=0;j<20;j++){
      const v=j*.046;
      ribbon(m,"loft-thread",point(u,v,.018),point(u,v+.026,.018),.014);
    }
  }
  for(const [u,v] of [[0,0],[1,0],[.5,1]]){
    const at=point(u,v,.023);
    const inner=v===1?[point(.025,.82,.014),point(.975,.82,.014)]
      :[point(u===0?.18:.82,0,.014),point(u,.19,.014)];
    face(m,"loft-buff",[at,...inner]);
    const attach=v===1?point(.62,.96,.035):point(u===0?.025:.96,.021,.035);
    ring(m,brass,...attach,.054,.054,.015,10);
    const [x,y,z]=at;
    strut(m,"capeArt-endGrain",[x,y,z],[x+(u===0?-.26:.18),y+(v===1?.20:-.08),-10.27],.033);
  }
  const patch=[[.39,.43],[.67,.40],[.75,.55],[.42,.60]];
  const patchPoint=(s,t)=>{
    const u=(1-t)*(patch[0][0]*(1-s)+patch[1][0]*s)+t*(patch[3][0]*(1-s)+patch[2][0]*s);
    const v=(1-t)*(patch[0][1]*(1-s)+patch[1][1]*s)+t*(patch[3][1]*(1-s)+patch[2][1]*s);
    return point(u,v,.040);
  };
  for(let i=0;i<3;i++)for(let j=0;j<3;j++){
    const u=i/3,t=j/3,v=(i+1)/3,w=(j+1)/3;
    face(m,"loft-tab",[patchPoint(u,t),patchPoint(v,t),patchPoint(v,w),patchPoint(u,w)]);
  }
  sewPatch(marks,patchPoint);
  for(let i=0;i<4;i++){
    const [u,v]=patch[i],[t,w]=patch[(i+1)%4];
    for(let j=0;j<5;j++){
      const at=s=>point(u+(t-u)*s,v+(w-v)*s,.048);
      ribbon(m,"loft-light",at((j+.08)/5),at((j+.64)/5),.016);
    }
  }
  for(const u of [.20,.40,.61,.80]){
    const [x,y,z]=point(u,.33,.020);
    ribbon(m,"loft-thread",[x,y,z],[x-.035,y-.15,z-.014],.016);
    ribbon(m,"loft-thread",[x,y,z],[x+.045,y-.11,z-.018],.015);
  }
}
function canvasRoll(m,x,y,z,length,radius){
  const n=12;
  const p=(i,d)=>[x+d,y+radius*Math.cos(i*Math.PI*2/n),z+radius*Math.sin(i*Math.PI*2/n)];
  for(let i=0;i<n;i++)face(m,i%4===2?"loft-buff":"loft-cotton",[p(i,0),p(i+1,0),p(i+1,length),p(i,length)]);
  for(const d of [0,length])face(m,"loft-buff",Array.from({length:n},(_,i)=>p(i,d)));
}

function cuttingBench(m,b){
  const x=b.x,y=b.h,z=b.z;
  box(m,darkWood,x,y-.08,z,b.w,.16,b.d);
  for(const a of [-1,1])for(const d of [-1,1])
    box(m,wood,x+a*(b.w/2-.11),2.0,z+d*(b.d/2-.11),.14,.80,.14);
  box(m,"capeArt-endGrain",x,1.91,z,b.w-.12,.08,b.d-.1);
  for(let i=0;i<3;i++)canvasRoll(m,x-.87,2.051+i*.024,z+.21-i*.24,1.16-i*.14,.105);
  // A belt-driven loft stitcher, with curved cast-iron arm, presser foot and
  // open handwheel. It sits in a brass-edged inset in the cutting surface.
  box(m,brass,x-.38,y+.012,z-.09,.92,.024,.42);
  box(m,"loft-dark",x-.38,y+.041,z-.09,.82,.058,.35);
  const machine=[[x-.04,y+.06],[x-.11,y+.37],[x-.18,y+.52],[x-.63,y+.53],[x-.74,y+.44],[x-.72,y+.29]];
  for(let i=1;i<machine.length;i++)strut(m,"loft-enamel",[...machine[i-1],z-.09],[...machine[i],z-.09],i<3?.115:.093,.115);
  box(m,brass,x-.72,y+.19,z-.09,.018,.25,.022);
  box(m,"capeArt-bolt",x-.72,y+.09,z-.1,.112,.023,.115);
  ring(m,iron,x-.03,y+.38,z-.19,.185,.185,.035);
  for(let i=0;i<3;i++){
    const a=i*Math.PI/3,dx=.165*Math.cos(a),dy=.165*Math.sin(a);
    ribbon(m,iron,[x-.03-dx,y+.38-dy,z-.19],[x-.03+dx,y+.38+dy,z-.19],.021);
  }
  // Unrolled edge and chalk marking sit on the other end of the bench.
  box(m,"loft-cotton",x+.70,y+.009,z+.02,1.01,.017,.64);
  canvasRoll(m,x+.20,y+.111,z+.26,.96,.10);
  for(let i=0;i<5;i++) box(m,"loft-thread",x+.29+i*.15,y+.019,z-.18,.071,.006,.014);
}
function floodLamp(m,x,y,z){
  box(m,iron,x,y+.23,z,.028,.46,.028);
  box(m,"loft-enamel",x,y-.014,z,.47,.093,.28);
  box(m,"loft-light",x,y-.069,z,.38,.035,.20);
}
const lightPatches=[];
for(let i=0;i<4;i++){
  const z=-16.7+i*1.55;
  lightPatches.push({points:[[-21.14,1.614,z],[-19.00,1.614,z+.70],[-18.98,1.614,z+1.15],[-21.14,1.614,z+.43]],color:[254,204,135],opacity:.17});
}
export function applyRepairLoft(city,layout){
  const m=mesh("cape-quay-sail-loft"),anchors=new Map(layout.blocks.map(b=>[b.id,b]));
  for(const s of layout.walkSurfaces.filter(s=>s.id?.startsWith("repair-loft-")))timberDeck(m,s);
  const guards=mesh("quay-tide-guards");
  for(const side of ["west","east"]){
    const rail=n=>anchors.get("repair-loft-quay-"+side+"-"+n);
    tideGuard(guards,rail(1),rail(3));
  }
  const market=anchors.get("repair-loft-market-north-3");
  tideGuard(guards,market);
  const gauge=mesh("quay-tide-gauge");
  tideGauge(gauge,anchors.get("repair-loft-lane-wall"));
  const marks=mesh("quay-sailmakers"),bench=anchors.get("repair-loft-cutting-bench");
  marks.decoration=true;
  shell(m,anchors); paintedSign(m); quayDirections(m); sailExhibit(m,marks); cuttingBench(m,bench);
  marks.groups={patch:marks.faces.length};
  cuttingPattern(marks,bench);
  marks.groups.bench=marks.faces.length;
  marketPrints(marks);
  marks.groups.market=marks.faces.length;
  landingTurn(marks,anchors.get("repair-loft-landing-west"));
  marks.groups.turn=marks.faces.length;
  for(const x of [-19.7,-16.4])floodLamp(m,x,4.95,-14.35);
  // A life ring on the open gallery locates the little turning landing.
  ring(m,"loft-stripe",-20.30,2.19,-7.94,.31,.31,.080);
  for(let i=0;i<4;i++){
    const a=i*Math.PI/2,point=(r,t)=>[-20.30+r*Math.cos(t),2.19+r*Math.sin(t),-7.949];
    face(m,"loft-light",[point(.31,a-.13),point(.31,a+.13),point(.23,a+.13),point(.23,a-.13)]);
  }
  const ink=Object.fromEntries(Object.entries(printColours).map(([key,color])=>[key,{color}]));
  return {...city,explorePlace:visit,materials:{...city.materials,...palette,...ink},
    meshes:[...city.meshes,m,marks,guards,gauge],
    instances:[...city.instances,...[m,marks,guards,gauge].map(part=>instance(part.id,0,0,0))],
    viewFaces:(camera,eye,context)=>(city.viewFaces?.(camera,eye,context)??[]).concat(
      Math.abs(camera.x+18)<16 && Math.abs(camera.z+14)<17?lightPatches:[])};
}
