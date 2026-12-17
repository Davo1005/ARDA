import {box,face,mesh,solid,strut} from "../../depot/geometry.js";

const colours={
  chamberAshlar:"#b5b19e",chamberPearl:"#c8c6aa",chamberStone:"#a6a898",chamberSalt:"#bebca5",
  chamberMortar:"#7f8479",chamberBase:"#818f89",chamberBronze:"#79614a",chamberBrass:"#cca674",
  chamberTeal:"#476e66",chamberInk:"#323b3b",chamberWall:"#373e3b",chamberFloor:"#494b46",
  chamberJoint:"#3c423f",chamberFelt:"#384341",chamberFold:"#404a45",chamberWool:"#414744",
  chamberOak:"#675b4d",chamberLeaf:"#ddd3ae",chamberSeam:"#646c61"
};
export const obscuraPavilionMaterials=Object.fromEntries(Object.entries(colours).map(([id,color])=>[id,{color}]));

const glyphs={
  A:["010","101","111","101","101"],B:["110","101","110","101","110"],C:["011","100","100","100","011"],
  D:["110","101","101","101","110"],E:["111","100","110","100","111"],M:["10001","11011","10101","10001","10001"],
  H:["101","101","111","101","101"],O:["010","101","101","101","010"],R:["110","101","110","101","101"],S:["011","100","010","001","110"],
  U:["101","101","101","101","111"]
};
export function engraved(m,word,pitch,at,ink="chamberLeaf"){
  const letters=[...word].map(c=>glyphs[c]);
  let x=-(letters.reduce((sum,rows)=>sum+rows[0].length+1,0)-1)*pitch/2;
  for(const rows of letters){
    rows.forEach((bits,i)=>{
      for(const run of bits.matchAll(/1+/g)){
        const l=x+pitch*run.index,r=l+pitch*run[0].length,top=pitch*(2.5-i);
        face(m,ink,[[l,top],[r,top],[r,top-pitch],[l,top-pitch]].map(([u,v])=>at(u,v)));
      }
    });
    x+=(rows[0].length+1)*pitch;
  }
}

function masonry(m,b){
  const alongX=b.w>b.d,n=alongX?Math.sign(b.z-22.5):Math.sign(b.x-22.5);
  const length=alongX?b.w:b.d;
  const part=(mat,u,y,out,w,h,d)=>box(m,mat,b.x+(alongX?u:n*out),y,b.z+(alongX?n*out:u),alongX?w:d,h,alongX?d:w);
  // The exterior ashlar and the opaque inner lining share one masonry core.
  part("chamberWall",0,b.h/2,0,length,b.h,.196);
  part("chamberMortar",0,1.67,.098,length,3.30,.013);
  const count=Math.ceil(length/1.18),course=length/count;
  const colours=["chamberAshlar","chamberStone","chamberSalt","chamberAshlar","chamberPearl"];
  for(let row=0;row<7;row++){
    for(let i=-1;i<count;i++){
      const start=-length/2+(i+(row%2)*.5)*course;
      const l=Math.max(-length/2+.009,start+.008),r=Math.min(length/2-.009,start+course-.008);
      if(r-l<.055)continue;
      const y=.383+row*.396;
      part(colours[(3*row+i+6)%5],(l+r)/2,y+.172,.107,r-l,.378,.029);
    }
  }
  part("chamberBase",0,.171,.108,length,.337,.105);
  part("pier",0,.344,.119,length,.054,.121);
  part("chamberPearl",0,3.202,.106,length,.155,.143);
  part("chamberBronze",0,3.296,.106,length,.035,.15);
  part("chamberJoint",0,.122,-.097,length,.243,.017);
}

function arch(m,door,dir){
  const at=(u,y,d)=>[door.x-dir*u,y,door.z+dir*d];
  const part=(mat,u,y,out,w,h,d)=>box(m,mat,...at(u,y,out),w,h,d);
  const width=door.width,height=door.height;
  part("chamberWall",0,(height+3.35)/2,0,width,3.35-height,.196);
  part("chamberAshlar",0,(height+3.35)/2,.101,width,3.35-height,.025);
  part("chamberOak",0,height+.041,0,width,.082,.229);
  for(const s of [-1,1]){
    const u=s*(width/2+.085);
    part("chamberBase",u,1.24,.088,.168,2.47,.21);
    part("chamberTeal",s*(width/2+.024),1.22,0,.046,2.43,.227);
    part("chamberPearl",u,.18,.116,.174,.35,.245);
    part("chamberPearl",u,height+.013,.132,.244,.122,.278);
  }
  // Each wedge includes its own front, soffit and outer edge. The opening stays rectangular below.
  const p=(t,thickness,out)=>at(Math.cos(t)*(width/2+.088+thickness),
    height+.049+Math.sin(t)*(.437+thickness),out);
  for(let i=0;i<15;i++){
    const a=i*Math.PI/15+.005,b=(i+1)*Math.PI/15-.005,thick=i===7?.20:.143;
    solid(m,i===7?"chamberPearl":i%3?"chamberSalt":"chamberAshlar",
      [p(a,0,.126),p(b,0,.126),p(b,thick,.126),p(a,thick,.126),
       p(a,0,.206),p(b,0,.206),p(b,thick,.206),p(a,thick,.206)]);
  }
  const signU=-1.96;
  part("chamberBronze",signU,1.76,.144,1.15,.87,.052);
  part("chamberTeal",signU,1.76,.175,1.08,.79,.026);
  for(const s of [-1,1])for(const y of [1.426,2.094])part("chamberBrass",signU+s*.482,y,.195,.032,.032,.011);
  if(dir<0){
    engraved(m,"CAMERA",.036,(u,v)=>at(signU+u,1.90+v,.194));
    engraved(m,"OBSCURA",.034,(u,v)=>at(signU+u,1.64+v,.194));
  }else{
    engraved(m,"ARCADE",.039,(u,v)=>at(signU+u,1.62+v,.194));
    for(const offset of [-.22,0,.22]){
      const r=.096;for(let i=0;i<8;i++){
        const p=k=>at(signU+offset+r*Math.cos(k*Math.PI/8),1.91+r*Math.sin(k*Math.PI/8),.195);
        strut(m,"chamberLeaf",p(i),p(i+1),.017);
      }
      for(const s of [-1,1])part("chamberLeaf",signU+offset+s*r,1.87,.194,.018,.092,.016);
    }
  }
  const outer=door.z+dir*.41;
  box(m,"chamberBase",door.x,-.011,outer,width+.44,.041,.76);
  for(const s of [-1,1])part("chamberBrass",s*(width/2-.084),.012,.41,.045,.006,.69);
}

function screen(m,b,dir){
  const base=.037,top=b.h-.068;
  box(m,"chamberInk",b.x,b.h/2,b.z,b.w,b.h,.095);
  // Folded, double-faced wool hangs inside the light trap. The centre aisle is open beyond its end.
  const pleats=Math.ceil(b.w/.23),pitch=b.w/pleats;
  for(const side of [-1,1])for(let i=0;i<pleats;i++){
    const l=b.x-b.w/2+i*pitch,mid=l+pitch*.54,r=l+pitch;
    const p=(u,y,depth)=>[u,y,b.z+side*depth];
    face(m,"chamberFelt",[p(l,base,.052),p(mid,base+.008,.082),p(mid,top,.082),p(l,top,.052)]);
    face(m,i%3?"chamberFold":"chamberWool",[p(mid,base+.008,.082),p(r,base,.052),p(r,top,.052),p(mid,top,.082)]);
  }
  box(m,"chamberOak",b.x,top+.030,b.z,b.w,.062,.176);
  for(const side of [-1,1]){
    box(m,"chamberOak",b.x+side*(b.w/2-.026),b.h/2,b.z,.052,b.h,.178);
  }
  // The soffit meets the baffle, closing the bright slot above each entrance.
  const doorZ=dir<0?19:26,edge=b.z-dir*.11;
  box(m,"chamberInk",b.x,2.476,(doorZ+edge)/2,b.w,.046,Math.abs(edge-doorZ));
  box(m,"chamberInk",b.x,(b.h+2.454)/2,b.z,b.w,2.454-b.h,.17);
  // An inlaid brass arrow points around the free end as seen from the open doorway.
  const turn=dir<0?-1:1,ax=dir<0?24:20.5,y=1.53,z=b.z+dir*.094;
  box(m,"chamberBronze",ax,y,z,1.28,.43,.022);
  box(m,"chamberTeal",ax,y,z+dir*.017,1.23,.38,.018);
  const p=(u,v)=>[ax+turn*u,y+v,z+dir*.031];
  strut(m,"chamberLeaf",p(-.34,0),p(.31,0),.046);
  strut(m,"chamberLeaf",p(.30,0),p(.16,.106),.046);
  strut(m,"chamberLeaf",p(.30,0),p(.16,-.106),.046);
}

function floor(m){
  box(m,"chamberJoint",22.50,-.014,22.5,9.03,.025,7.13);
  for(let row=0;row<8;row++)for(let col=-1;col<8;col++){
    const start=18+(col+.5*(row%2))*1.24;
    const l=Math.max(18.013,start+.012),r=Math.min(26.987,start+1.228);
    if(r<=l)continue;
    const z=18.967+row*.878;
    face(m,"chamberFloor",[[l,.001,z],[l,.001,z+.860],[r,.001,z+.860],[r,.001,z]]);
  }
  // Subdued studs along the two vestibules lead around the free ends of the blackout screens.
  for(const [points,step] of [[[[24,19.18],[24,19.80],[22.29,19.80],[22.29,20.68]],.28],
    [[[20.5,25.81],[20.5,25.26],[22.62,25.26],[22.62,24.33]],.28]]){
    for(let i=1;i<points.length;i++){
      const [x,z]=points[i-1],[u,v]=points[i],length=Math.hypot(u-x,v-z),n=Math.round(length/step);
      for(let j=0;j<n;j++){const t=j/n;box(m,"chamberSeam",x+t*(u-x),.005,z+t*(v-z),.060,.006,.060);}
    }
  }
}

function roof(m){
  const x=20.96,z=22.42,r=.20;
  // Four light-tight sheets form the working square aperture through the full thickness.
  for(const [l,u,n,f] of [[17.77,x-r,18.76,26.24],[x+r,27.23,18.76,26.24],
    [x-r,x+r,18.76,z-r],[x-r,x+r,z+r,26.24]]){
    box(m,"chamberInk",(l+u)/2,3.39,(n+f)/2,u-l,.08,f-n);
    box(m,"chamberBase",(l+u)/2,3.44,(n+f)/2,u-l,.02,f-n);
  }
  for(const xx of [18,27]){
    box(m,"chamberPearl",xx+.067*Math.sign(xx-22.5),3.334,22.50,.31,.083,7.46);
    box(m,"chamberTeal",xx,3.46,22.5,.49,.09,7.55);
  }
  for(const zz of [19,26]){
    box(m,"chamberPearl",22.5,3.334,zz+.067*Math.sign(zz-22.5),9,.083,.31);
    box(m,"chamberTeal",22.5,3.46,zz,9,.09,.49);
  }
  for(let i=0;i<7;i++){
    const xx=18.40+i*1.38;
    if(Math.abs(xx-x)<.51)continue;
    box(m,"chamberSeam",xx,3.463,22.50,.029,.026,6.91);
  }
  for(const zz of [20.96,23.67])box(m,"chamberWall",22.50,3.292,zz,8.81,.11,.09);
  for(const xx of [17.91,27.09])for(const zz of [18.91,26.09]){
    box(m,"chamberBase",xx,1.53,zz,.31,3.06,.31);
    box(m,"chamberPearl",xx,.185,zz,.354,.37,.354);
    box(m,"chamberPearl",xx,3.13,zz,.37,.24,.37);
  }
}

export function buildObscuraPavilion(plan){
  const m=mesh("opal-camera-obscura-pavilion");
  floor(m);
  for(const b of plan.blocks.filter(b=>b.id.startsWith("camera-") && b.kind==="wall"))masonry(m,b);
  for(const d of plan.doors.filter(d=>d.id.startsWith("camera-")))arch(m,d,Math.sign(d.z-22.5));
  for(const b of plan.blocks.filter(b=>b.id.startsWith("camera-") && b.kind==="screen"))screen(m,b,Math.sign(b.z-22.5));
  roof(m);return m;
}
