import {box,face,instance,mesh} from "../../depot/geometry.js";
import {buildWheelBanks,wheelMaterials} from "./wheelwright-bank.js";

const key=n=>"wright-yard-"+n;
const tones={ink:"#304c51",letter:"#f5dfb4",brass:"#deb26c",lime:"#cfae90",tuff:"#a77066",
  joint:"#896863",foot:"#665c5b",grit:"#b49f93",sawn:"#c59864",wood:"#886449",iron:"#515b58"};
const yardMaterials=Object.fromEntries(Object.entries(tones).map(([k,color])=>[key(k),{color}]));
const letters={A:["010","101","111","101","101"],C:["011","100","100","100","011"],E:["111","100","110","100","111"],
 H:["101","101","111","101","101"],I:["1","1","1","1","1"],L:["100","100","100","100","111"],O:["010","101","101","101","010"],
 P:["110","101","110","100","100"],R:["110","101","110","101","101"],S:["011","100","010","001","110"],
 T:["111","010","010","010","010"],W:["10001","10001","10101","10101","01010"]};

function lettering(m,at,word,center,pitch){
  let x=center-([...word].reduce((n,c)=>n+letters[c][0].length+1,0)-1)*pitch/2;
  for(const c of word){
    for(const [row,bits] of letters[c].entries())for(const part of bits.matchAll(/1+/g)){
      const u=x+part.index*pitch,v=(2.5-row)*pitch,w=part[0].length*pitch;
      face(m,key("letter"),[at(u,v,.006),at(u+w,v,.006),at(u+w,v-pitch,.006),at(u,v-pitch,.006)]);
    }
    x+=(letters[c][0].length+1)*pitch;
  }
}
function wheelBadge(m,at,r){
  const pt=(a,r,depth)=>at(Math.cos(a)*r,Math.sin(a)*r,depth);
  for(let i=0;i<16;i++){
    const a=i*Math.PI/8,b=(i+1)*Math.PI/8;
    face(m,key("brass"),[pt(a,r,.009),pt(b,r,.009),pt(b,r*.82,.009),pt(a,r*.82,.009)]);
  }
  for(let i=0;i<8;i++){
    const a=i*Math.PI/4;
    face(m,key("brass"),[pt(a-.22,r*.16,.009),pt(a+.22,r*.16,.009),pt(a+.068,r*.85,.009),pt(a-.068,r*.85,.009)]);
  }
  face(m,key("letter"),Array.from({length:8},(_,i)=>pt(i*Math.PI/4,r*.20,.011)));
}
function board(m,at,w,h){
  for(const [k,width,height,depth] of [["iron",w+.052,h+.044,-.006],["brass",w,h,0],["ink",w-.035,h-.03,.003]]){
    face(m,key(k),[at(-width/2,-height/2,depth),at(-width/2,height/2,depth),at(width/2,height/2,depth),at(width/2,-height/2,depth)]);
  }
}
function gateSign(m,d,nx,nz,offset,inside){
  for(const s of [1,-1]){
    const at=(u,v,depth)=>[d.x-nz*(offset+s*u)+nx*s*(.122+depth),.562+v,d.z+nx*(offset+s*u)+nz*s*(.122+depth)];
    board(m,at,1.15,.36);
    const badge=(u,v,h)=>at(u-.414,v,h);
    wheelBadge(m,badge,.089);
    lettering(m,at,s>0?"WHEELS":inside,.117,inside==="APRICOT"&&s<0?.0285:.034);
  }
}

function curb(m,b){
  const longX=b.w>b.d,h=b.h,span=longX?b.w:b.d;
  const course=(color,y,t,extra)=>box(m,key(color),b.x,y,b.z,b.w+(longX?0:extra),t,b.d+(longX?extra:0));
  course("tuff",h/2,h,0);course("foot",.099,.198,.023);course("lime",h-.067,.134,.022);
  const n=Math.max(1,Math.ceil(span/.58));
  for(const [row,y] of [[0,.34],[1,.60]]){
    course("joint",y-.124,.013,.011);
    for(let i=1;i<n;i++){
      const u=(i+row*.46)*span/n-span/2;
      box(m,key("joint"),b.x+(longX?u:0),y,b.z+(longX?0:u),longX?.011:b.w+.013,.23,longX?b.d+.013:.011);
    }
  }
}
function arrow(m,at,cx,width){
  const stroke=.076*width;
  const paint=points=>face(m,key("letter"),points.map(([u,v])=>at(u,v,.008)));
  paint([[cx-width*.40,-stroke],[cx+width*.07,-stroke],[cx+width*.07,stroke],[cx-width*.40,stroke]]);
  paint([[cx+width*.07,-width*.23],[cx+width*.43,0],[cx+width*.07,width*.23]]);
}
function approaches(m,plan,arch){
  const pier=plan.blocks.find(b=>b.id==="arch-north-pier");
  if(pier){
    const mark=(u,v,h)=>[pier.x+pier.w/2+.026+h,1.448+v,pier.z+u];
    board(m,mark,.93,.407);
    wheelBadge(m,(u,v,h)=>mark(-.220+u,v,h),.150);arrow(m,mark,.177,.459);
  }
  const gatehouse=plan.blocks.find(b=>b.id==="gate-north");
  if(gatehouse){
    // On the public approach the house corner hides the low curb. Set the advance sign on its street-facing end.
    const mark=(u,v,h)=>[gatehouse.x+gatehouse.w/2+.032+h,1.45+v,gatehouse.z+gatehouse.d/2-1.0+u];
    board(m,mark,1.65,.385);wheelBadge(m,(u,v,h)=>mark(u-.60,v,h),.118);
    lettering(m,mark,"WHEELS",-.04,.033);arrow(m,mark,.60,.33);
  }
  const floorMark=(x,z,dx,dz)=>{
    const at=(u,v,h)=>[x+dx*u-dz*v,.006+h,z+dz*u+dx*v];
    board(m,at,.94,.44);wheelBadge(m,(u,v,h)=>at(-.236+u,v,h),.15);arrow(m,at,.179,.44);
  };
  floorMark(arch.x+1.21,-6.86,0,1);
  floorMark(8.65,9.17,-1,0);
  floorMark(4.64,8.73,0,-1);
}
function stock(m,block){
  // Bent felloe blanks beside the trestles show the stock used to build the wooden rim.
  const x=block.x-.16,z=block.z+.355;
  box(m,key("wood"),x,.085,z,.70,.13,.236);
  for(let n=0;n<3;n++){
    const sheet=(i,r,y)=>{const t=(-34+i*8.5)*Math.PI/180;return [x+r*Math.sin(t),y,z+r*Math.cos(t)-.50];};
    const a=.17+n*.064,b=a+.049;
    for(let i=0;i<8;i++){
      face(m,key(n%2?"wood":"sawn"),[sheet(i,.44,b),sheet(i+1,.44,b),sheet(i+1,.54,b),sheet(i,.54,b)]);
      for(const r of [.44,.54])face(m,key("wood"),[sheet(i,r,a),sheet(i+1,r,a),sheet(i+1,r,b),sheet(i,r,b)]);
      if(i===0||i===7){
        const j=i===0?i:i+1;
        face(m,key("sawn"),[sheet(j,.44,a),sheet(j,.54,a),sheet(j,.54,b),sheet(j,.44,b)]);
      }
    }
  }
}
function shell(plan,curbs,bench,south,east){
  const m=mesh("gyumri-wheelwright-yard");
  for(const b of curbs)curb(m,b);
  gateSign(m,south,0,-1,-1.84,"ARCH");
  gateSign(m,east,1,0,1.71,"APRICOT");
  approaches(m,plan,south);
  stock(m,bench);
  return m;
}

export function withWheelwrightYard(scene,plan){
  if(!plan.rooms.some(r=>r.id==="wheelwrights-yard"))return scene;
  const bench=plan.blocks.find(b=>b.id==="wheelwright-wheel-bank"),curbs=plan.blocks.filter(b=>b.kind==="wheel-yard");
  const south=plan.doors.find(d=>d.id==="wheelwright-arch-gate"),east=plan.doors.find(d=>d.id==="wheelwright-apricot-gate");
  if(!bench||curbs.length!==6||!south||!east)return scene;
  const [resting,fitted]=buildWheelBanks(bench),yard=shell(plan,curbs,bench,south,east);
  function decorate(base){
    const materials={...base.materials,...wheelMaterials,...yardMaterials};
    const instances=[...base.instances,instance(yard.id,0,0,0),instance(resting.id,0,0,0)];
    function wheelwrightSpokeScene(position){
      if(position!==1&&position!==2)throw new RangeError("Choose spoke position 1 or 2.");
      return variants[position-1];
    }
    const variants=[resting,fitted].map(bank=>({...base,materials,instances,wheelwrightSpokeScene,
      meshes:[...base.meshes,yard,bank]}));
    let prepared;
    for(const [i,variant] of variants.entries()){
      if(base.prepareBackground)variant.prepareBackground=async()=>{
        prepared??=Promise.resolve(base.prepareBackground()).then(next=>next===base?variants:decorate(next));
        return (await prepared)[i];
      };
    }
    return variants;
  }
  return decorate(scene)[0];
}

