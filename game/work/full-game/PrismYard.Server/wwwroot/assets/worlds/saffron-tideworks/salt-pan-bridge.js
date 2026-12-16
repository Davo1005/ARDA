import {box, face, mesh, solid, strut} from "../../depot/geometry.js";

const finish=(color,kind,cell,metres,strength,roughness,specular)=>
  ({color,surface:{kind,cell,metres,strength,roughness,specular}});
const metal=color=>finish(color,"brushed-metal",2,1.42,.36,.64,.28);
const timber=color=>finish(color,"limestone",3,2.7,.23,.86,.07);
export const saltBridgeMaterials={
  panTimber:timber("#907d66"), panTimberLight:timber("#a39176"), panTimberGrey:timber("#948b77"),
  panIron:metal("#385551"), panPaint:metal("#57756b"), panSaltMetal:metal("#839286"),
  panOchre:metal("#b88336"), panSignal:metal("#deac4b"), panBolt:metal("#bcb9a0"),
  panRust:metal("#a97851"), panStone:finish("#b2a98b","limestone",0,1.27,.49,.87,.10)
};

function surfaceHeight(segment,x) {
  return segment.startY+(x-segment.x+segment.width/2)*(segment.endY-segment.startY)/segment.width;
}

// The plank tops, tread cleats and stringers share the walk surface interpolation at each end.
function inclinedSlab(m,mat,x0,x1,z0,z1,y0,y1,thickness) {
  solid(m,mat,[[x0,y0-thickness,z0],[x1,y1-thickness,z0],[x1,y1,z0],[x0,y0,z0],
    [x0,y0-thickness,z1],[x1,y1-thickness,z1],[x1,y1,z1],[x0,y0,z1]]);
}

function boarding(m,s) {
  const l=s.x-s.width/2,r=s.x+s.width/2, near=s.z-s.depth/2, far=s.z+s.depth/2;
  const y=x=>surfaceHeight(s,x);
  const count=Math.round(s.width/.25), pitch=s.width/count;
  const wood=["panTimberGrey","panTimberLight","panTimberGrey","panTimber","panTimberLight","panTimberGrey","panTimber"];
  for(let i=0;i<count;i++) {
    const start=l+i*pitch+.005,end=l+(i+1)*pitch-.005;
    inclinedSlab(m,wood[(i*3+Math.round(s.width))%wood.length],start,end,near+.065,far-.065,
      y(start)+.009,y(end)+.009,.105);
    if(i%3===1) {
      // Iron tie-downs sit over the two outer stringers.
      for(const z of [near+.19,far-.19]) {
        const mid=(start+end)/2;
        box(m,"panIron",mid,y(mid)+.013,z,.036,.008,.036);
      }
    }
    if(s.startY!==s.endY && i%3===0 && i>0 && i<count-1) {
      const a=start+.044,b=a+.039;
      // Two narrow, flush anti-slip strips spare the timber running joints.
      for(const [z0,z1] of [[near+.21,s.z-.09],[s.z+.09,far-.21]])
        inclinedSlab(m,"panIron",a,b,z0,z1,y(a)+.019,y(b)+.019,.012);
    }
  }
  for(const edge of [near+.065,far-.065]){
    // The top flange follows the deck profile instead of slicing through each ramp plank.
    inclinedSlab(m,"panPaint",l,r,edge-.062,edge+.062,y(l)+.022,y(r)+.022,.060);
    inclinedSlab(m,"panIron",l,r,edge-.037,edge+.037,y(l)-.038,y(r)-.038,.215);
    inclinedSlab(m,"panPaint",l,r,edge-.069,edge+.069,y(l)-.25,y(r)-.25,.039);
  }
  inclinedSlab(m,"panIron",l,r,s.z-.057,s.z+.057,y(l)-.09,y(r)-.09,.15);
}

// Cast-in piling shoes and narrow diagonal ties keep the open salt beds visible through the bridge.
function trestle(m,x,z,deckY,depth) {
  const half=depth/2-.24, top=deckY-.26;
  for(const side of [-1,1]) {
    const cz=z+side*half;
    box(m,"panStone",x,.055,cz,.59,.20,.54);
    box(m,"panSaltMetal",x,.172,cz,.366,.054,.316);
    box(m,"panPaint",x,(top+.19)/2,cz,.17,top-.19,.16);
    box(m,"panRust",x,.234,cz,.19,.088,.176);
    box(m,"panIron",x,top-.046,cz,.285,.119,.194);
    for(const hand of [-1,1]) {
      box(m,"panBolt",x+hand*.143,.205,cz,.041,.031,.043);
      box(m,"panBolt",x+hand*.089,top-.048,cz+side*.103,.034,.035,.023);
    }
    const inner=[x,top-.03,z+side*(half-.58)];
    strut(m,"panIron",[x,Math.max(.31,top-.59),cz],inner,.076);
  }
  box(m,"panPaint",x,top+.055,z,.21,.11,depth-.21);
}

function tube(m,mat,x0,x1,y,z,radius) {
  const ring=x=>Array.from({length:8},(_,i)=>{
    const a=(i+.5)*Math.PI/4;
    return [x,y+radius*Math.cos(a),z+radius*Math.sin(a)];
  });
  const a=ring(x0),b=ring(x1);
  for(let i=0;i<8;i++){
    const j=(i+1)%8;
    face(m,mat,[a[j],b[j],b[i],a[i]]);
  }
  face(m,mat,a.slice().reverse());face(m,mat,b);
}

function rail(m,b,deckY,centerZ) {
  const left=b.x-b.w/2,right=b.x+b.w/2,side=Math.sign(b.z-centerZ);
  tube(m,"panSignal",left,right,b.h-.044,b.z,.044);
  tube(m,"panPaint",left+.07,right-.07,deckY+.615,b.z,.027);
  for(let i=0;i<=4;i++){
    const x=left+.07+i*(b.w-.14)/4;
    box(m,"panIron",x,deckY+.037,b.z,.144,.074,.155);
    box(m,"panPaint",x,(deckY+b.h)/2,b.z,.071,b.h-deckY-.04,.071);
    box(m,"panSaltMetal",x,deckY+.13,b.z,.094,.12,.089);
    tube(m,"panOchre",x-.061,x+.061,b.h-.047,b.z,.047);
    box(m,"panBolt",x,deckY+.614,b.z-side*.044,.037,.037,.025);
  }
  // Raised gusset plates line the lower web; bolt spacing repeats at each splice.
  for(const x of [left+.22,b.x,right-.22]){
    box(m,"panSaltMetal",x,deckY-.136,b.z,.34,.166,.03);
    for(const dx of [-.105,.105]) for(const dy of [-.044,.044])
      box(m,"panBolt",x+dx,deckY-.136+dy,b.z+side*.020,.026,.026,.016);
  }
  // The low kick strip lies in the rail footprint, with drainage gaps between bays.
  for(let i=0;i<4;i++){
    const a=left+.14+i*(b.w-.28)/4, w=(b.w-.28)/4-.057;
    box(m,"panPaint",a+w/2,deckY+.116,b.z,w,.112,.037);
  }
}

function landing(m,x,z,depth,west) {
  const hand=west?-1:1, outward=x+hand*.68;
  inclinedSlab(m,"panStone",Math.min(x,outward),Math.max(x,outward),z-depth/2-.06,z+depth/2+.06,.005,.005,.074);
  for(const distance of [.12,.26,.40])
    box(m,"panSaltMetal",x+hand*distance,.008,z,.027,.008,depth-.24);
  for(const side of [-1,1]) {
    const edge=z+side*(depth/2+.012);
    box(m,"panIron",x+hand*.18,.037,edge,.49,.064,.10);
    box(m,"panSignal",x+hand*.36,.075,edge,.13,.024,.098);
  }
}

export function buildSaltPanBridge(plan) {
  const m=mesh("saffron-salt-pan-footbridge");
  const [west,deck,east]=["pan-west-ramp","pan-view-deck","pan-east-ramp"]
    .map(id=>plan.walkSurfaces.find(surface=>surface.id===id));
  for(const s of [west,deck,east]) boarding(m,s);
  const deckY=deck.startY,l=deck.x-deck.width/2,r=deck.x+deck.width/2;
  for(const x of [l,deck.x,r]) trestle(m,x,deck.z,deckY,deck.depth);
  for(const ramp of [west,east]) trestle(m,ramp.x,ramp.z,surfaceHeight(ramp,ramp.x),ramp.depth);
  for(const side of [-1,1]) {
    const z=deck.z+side*(deck.depth/2-.24);
    for(const [x0,x1] of [[l,deck.x],[deck.x,r]]) {
      strut(m,"panPaint",[x0+.09,.32,z],[x1-.09,deckY-.29,z],.072);
      strut(m,"panIron",[x0+.09,deckY-.29,z-.045],[x1-.09,.32,z-.045],.067);
      const x=(x0+x1)/2;
      box(m,"panRust",x,1.015,z+side*.054,.17,.14,.034);
      box(m,"panBolt",x,1.015,z+side*.078,.048,.048,.027);
    }
  }
  for(const b of plan.blocks.filter(b=>b.id==="pan-north-rail"||b.id==="pan-south-rail")) rail(m,b,deckY,deck.z);
  landing(m,west.x-west.width/2,west.z,west.depth,true);
  landing(m,east.x+east.width/2,east.z,east.depth,false);
  return m;
}
