import {box,face,strut} from "../../depot/geometry.js";

export const glazeVisit={name:"Moon Jar Studio",x:-9.62,z:5.85,yaw:-Math.PI/2};
function ceramic(color,roughness=.33) {
  return {color,surface:{kind:"wet-tile",cell:2,metres:.83,strength:.025,roughness,specular:.39}};
}
export const glazeMaterials={
  moonWhite:ceramic("#fff8e7"), moonFoot:ceramic("#c4b9a0",.65),
  jade:ceramic("#8dbda2"), jadeLine:ceramic("#395f56"), inlay:ceramic("#d5cfb0"),
  cobalt:ceramic("#416586"), slip:ceramic("#d3cbb4"), umber:ceramic("#824e3e"),
  dampClay:{color:"#946749"}, leatherClay:{color:"#bd916f"}, dryClay:{color:"#dbbda0"},
  boardEnd:{color:"#d8b587"}, rackRope:{color:"#ccad75"}, curtainBlue:{color:"#394c67"},
  curtainLight:{color:"#64798a"}, curtainSeam:{color:"#a5b1b1"},
  warmClay:{color:"#b47f61"}, toolIron:{color:"#4b514e"},
  firebrick:{color:"#ac7559",surface:{kind:"limestone",cell:0,metres:.9,strength:.2,roughness:.97,specular:.02}},
  ashBrick:{color:"#92715e",surface:{kind:"limestone",cell:0,metres:1.1,strength:.23,roughness:.91,specular:.03}},
  kilnJoint:{color:"#655246"}, archBrick:{color:"#c88c65"}, soot:{color:"#49382e"},
  fired:{color:"#86523a"}, coal:{color:"#b86738"}, ember:{color:"#e9a354"},
  celadonShade:{color:"#709383"}, clayBody:{color:"#b49377"}, sealRed:{color:"#a34c3d"}
};

// Profiles descend into the neck to form a recessed mouth. A small shoulder
// offset gives each turned half of the white moon jar its own centre.
function pottery(m,x,y,z,profile,asymmetry=0,sides=22) {
  const rows=profile.map(([r,h])=>Array.from({length:sides},(_,i)=>{
    const angle=i*2*Math.PI/sides, drift=asymmetry*Math.sin(3.6*h);
    const radius=r*(1+asymmetry*Math.cos(angle+.8)*Math.sin(5*h));
    return [x+drift+radius*Math.cos(angle),y+h,z+radius*Math.sin(angle)];
  }));
  for(let n=1;n<rows.length;n++) for(let i=0;i<sides;i++){
    const j=(i+1)%sides;
    face(m,profile[n][2],[rows[n-1][i],rows[n][i],rows[n][j],rows[n-1][j]]);
  }
  face(m,profile.at(-1)[2],[...rows.at(-1)].reverse());
}

function kiln(m,b) {
  const front=b.x+b.w/2, rear=b.x-b.w/2, mid=b.z;
  const rad=b.d/2, spring=.79, mouth=.69, foot=.28;
  box(m,"smokedStone",b.x,foot/2,mid,b.w,foot,b.d+.05);
  const outline=(x,r,a,lift=0)=>[x,spring+lift+r*Math.sin(a),mid+r*Math.cos(a)];
  // A true open arch reveals the dark chamber and stacked kiln furniture.
  for(let i=0;i<15;i++){
    const a=i*Math.PI/15, e=(i+1)*Math.PI/15;
    face(m,i%3?"firebrick":"ashBrick",[outline(front,rad,a),outline(rear,rad,a,.22),
      outline(rear,rad,e,.22),outline(front,rad,e)]);
    const crown=.98;
    face(m,i%3?"archBrick":"firebrick",[outline(front+.030,mouth,a),outline(front+.030,crown,a),
      outline(front+.030,crown,e),outline(front+.030,mouth,e)]);
    face(m,i%3?"firebrick":"ashBrick",[outline(front+.025,crown,a),outline(front+.025,rad,a),
      outline(front+.025,rad,e),outline(front+.025,crown,e)]);
    face(m,"soot",[outline(front,mouth,a),outline(front-.48,mouth,a),
      outline(front-.48,mouth,e),outline(front,mouth,e)]);
    strut(m,"kilnJoint",outline(front+.039,mouth,a),outline(front+.039,crown,a),.016);
    strut(m,"kilnJoint",outline(front+.035,crown,a),outline(front+.035,crown,e),.021);
    strut(m,"kilnJoint",outline(front+.035,crown,(a+e)/2),outline(front+.035,rad,(a+e)/2),.016);
    for(let band=1;band<5;band++){
      const t=band/5, x=front+(rear-front)*t;
      strut(m,"kilnJoint",outline(x,rad+.005,a,.22*t),outline(x,rad+.005,e,.22*t),.014);
    }
  }
  for(const sign of [-1,1]){
    const side=mid+sign*(rad+mouth)/2;
    box(m,"firebrick",b.x,(spring+foot)/2,side,b.w,spring-foot,rad-mouth);
    const edge=mid+sign*rad;
    face(m,"ashBrick",[[front,spring,edge],[rear,spring+.22,edge],[rear,spring,edge]]);
    for(const level of [.45,.61])box(m,"kilnJoint",front+.018,level,side,.027,.025,rad-mouth);
  }
  box(m,"soot",front-.52,.91,mid,.12,1.30,1.38);
  for(let row=0;row<4;row++)for(let col=0;col<3;col++){
    const offset=col*.34-.34+(row%2)*.065;
    box(m,row===0?"archBrick":"fired",front-.452,.40+row*.18,mid+offset,.028,.166,.323);
  }
  box(m,"fired",front-.18,foot+.054,mid,.68,.11,1.29);
  box(m,"ashBrick",front-.23,.62,mid,.48,.055,1.24);
  for(const dz of [-.48,.48])box(m,"fired",front-.24,.48,mid+dz,.20,.26,.10);
  for(const dz of [-.31,.26]){
    pottery(m,front-.18,.65,mid+dz,[[.072,0],[.13,.07,"warmClay"],[.14,.23,"warmClay"],
      [.079,.29,"fired"],[.073,.306,"fired"],[.055,.25,"soot"]],0,12);
    box(m,"coal",front-.12,.39,mid+dz,.18,.07,.26);
    box(m,"ember",front-.027,.409,mid+dz,.013,.021,.12);
  }
  // A tapered masonry stack rises from the closed rear of the kiln.
  for(let n=0;n<11;n++){
    const width=.61-n*.014;
    box(m,n%3?"ashBrick":"firebrick",rear+.61,2.09+n*.143,mid,width,.135,width);
  }
  box(m,"soot",rear+.61,3.62,mid,.60,.10,.60);
}

function vesselShelf(m,s) {
  const top=s.h;
  box(m,"heartwood",s.x,top-.07,s.z,s.w,.14,s.d);
  box(m,"sunlitBoards",s.x+.01,top-.008,s.z,s.w+.04,.04,s.d+.06);
  for(const dz of [-1.51,1.51]){
    for(const dx of [-.34,.34])box(m,"oldWood",s.x+dx,.45,s.z+dz,.13,.90,.13);
    box(m,"timber",s.x,.3,s.z+dz,.78,.10,.14);
  }
  box(m,"timber",s.x,.32,s.z,.13,.12,3.11);
  const x=s.x+.04,y=top+.012;
  // A moon jar, an inlaid maebyeong and a brushed buncheong bowl have separate silhouettes.
  pottery(m,x,y,s.z-.96,[[.17,0],[.18,.061,"moonFoot"],[.27,.12,"moonWhite"],
    [.40,.29,"moonWhite"],[.46,.49,"moonWhite"],[.448,.64,"moonWhite"],[.37,.79,"moonWhite"],
    [.19,.91,"moonWhite"],[.162,.975,"moonWhite"],[.176,1.005,"moonFoot"],
    [.136,1.005,"moonWhite"],[.128,.918,"ink"]],.027);
  const vaseZ=s.z+.23;
  pottery(m,x,y,vaseZ,[[.135,0],[.145,.06,"moonFoot"],[.12,.16,"jade"],
    [.165,.38,"jade"],[.228,.55,"jade"],[.246,.65,"jade"],[.203,.75,"jade"],
    [.087,.82,"jade"],[.073,.885,"jade"],[.09,.904,"jadeLine"],[.06,.906,"jade"],[.05,.83,"jadeLine"]]);
  // Four pale cranes in slip, painted around the shoulder.
  for(let i=0;i<4;i++){
    const a=i*Math.PI/2+.10;
    function mark(theta,h,r){return [x+r*Math.cos(theta),y+h,vaseZ+r*Math.sin(theta)];}
    for(const dir of [-1,1])face(m,"inlay",[mark(a,.62,.25),mark(a+dir*.37,.672,.25),
      mark(a+dir*.55,.679,.246),mark(a+dir*.27,.638,.251)]);
  }
  pottery(m,x+.04,y,s.z+1.18,[[.125,0],[.14,.045,"jadeLine"],[.22,.105,"slip"],
    [.32,.22,"slip"],[.33,.247,"cobalt"],[.336,.275,"slip"],[.318,.281,"cobalt"],
    [.285,.22,"slip"],[.158,.098,"slip"]]);
}

// Greenware is stored on removable ware boards so it can move without lifting the rims.
function dryingRack(m,rack) {
  const {x,z,w,d}=rack, dx=w/2-.05, dz=d/2-.08;
  for(const side of [-1,1]){
    for(const end of [-1,1]){
      const px=x+side*dx,pz=z+end*dz;
      const postHeight=side===1?rack.h-.05:1.73;
      box(m,"oldWood",px,postHeight/2,pz,.087,postHeight,.095);
      box(m,"boardEnd",px,postHeight+.025,pz,.102,.05,.106);
    }
    strut(m,"timber",[x+dx,.27,z+side*dz],[x+dx,1.48,z-side*dz],.054);
  }
  box(m,"heartwood",x+dx,rack.h-.16,z,.075,.082,d-.12);
  for(const height of [.33,.88,1.48]){
    for(const side of [-1,1]) {
      box(m,"heartwood",x+side*dx,height-.09,z,.086,.11,d-.04);
      for(const end of [-1,1]){
        const px=x+side*dx, pz=z+end*dz;
        for(const offset of [-.022,.022]) box(m,"rackRope",px,height-.085+offset,pz,.099,.025,.108);
      }
    }
    // Split boards leave a finger gap at each end of the tray.
    for(const offset of [-.67,.67]){
      box(m,"boards",x,height-.025,z+offset,w-.075,.054,1.29);
      box(m,"boardEnd",x-dx-.006,height-.023,z+offset,.025,.045,1.255);
    }
  }
  const bowl=(height,cz,r,clay)=>{
    pottery(m,x,height,cz,[[r*.46,0],[r*.48,.035,clay],[r*.68,.085,clay],
      [r*.91,r*.75,clay],[r,r*.99,clay],[r,r*1.04,"dryClay"],
      [r*.90,r*1.04,clay],[r*.70,r*.59,clay],[r*.31,.067,clay]],0,16);
  };
  // Freshly turned half-jars, followed by the paler seam-joined body drying above.
  for(const off of [-.94,-.26,.49,.99])
    bowl(.882,z+off,off<.5?.25:.17,off<0?"dampClay":"leatherClay");
  for(const off of [-.86,.14]){
    const clay=off<0?"dryClay":"leatherClay";
    pottery(m,x,1.484,z+off,[[.11,0],[.117,.032,clay],[.18,.078,clay],
      [.251,.163,clay],[.267,.263,clay],[.267,.279,"leatherClay"],[.25,.36,clay],
      [.194,.44,clay],[.116,.485,clay],[.098,.5,clay],[.102,.531,clay],
      [.078,.534,"dryClay"],[.071,.48,"clayBody"]],.014,18);
  }
  bowl(1.484,z+.95,.245,"dryClay");
  for(let i=0;i<4;i++){
    const h=.36+.052*i;
    box(m,"cotton",x,h,z-.85,.47,.049,.65-i*.025);
    box(m,"indigo",x-.239,h,z-1.0,.008,.035,.023);
  }
  for(const offset of [-.17,.48,1.04])bowl(.332,z+offset,.21,"dampClay");
}

function courtyardGate(m,door,roof) {
  const {x,z,width,height}=door;
  for(const side of [-1,1]){
    const px=x+side*(width/2+.085);
    box(m,"oldWood",px,height/2,z,.165,height,.2);
    box(m,"granite",px,.16,z,.25,.32,.29);
    box(m,"bracket",px,height-.10,z,.32,.12,.32);
  }
  box(m,"heartwood",x,height+.065,z,width+.51,.17,.28);
  roof(m,x,height+.23,z,width+.94,1.25,.37);
  // A pair of pieced indigo panels are drawn back to expose the opening.
  for(const side of [-1,1]){
    const edge=x+side*width/2, at=(u,v)=>[edge-side*u,v,z-.14-.047*Math.sin(u*20+v*2)];
    const bands=[[2.57,.48],[2.29,.40],[1.72,.13],[1.51,.10],[1.23,.19]];
    for(let i=0;i<bands.length-1;i++){
      const [a,aw]=bands[i], [b,bw]=bands[i+1];
      for(let n=0;n<3;n++){
        const pts=[at(aw*n/3,a),at(aw*(n+1)/3,a),at(bw*(n+1)/3,b),at(bw*n/3,b)];
        const cloth=i===1&&n===1?"curtainLight":n===2?"indigo":"curtainBlue";
        face(m,cloth,pts);face(m,cloth,[...pts].reverse());
      }
      if(i<2)strut(m,"curtainSeam",at(0,b),at(bw,b),.012);
    }
    strut(m,"rackRope",at(0,1.62),at(.145,1.58),.028);
  }
  for(let i=0;i<4;i++){
    const cz=z+.24+i*.63;
    box(m,"joint",x+.04*(i%2),.019,cz,1.46,.036,.54);
    box(m,"paleStone",x+.04*(i%2),.041,cz,1.42,.013,.51);
  }
}

// The gallery faces the courtyard beyond the drying boards. Its screens and paving
// read through the gate and carry the visitor around the east end of the wall.
function galleryCourt(m,g) {
  const front=g.z-g.d/2, x=g.x;
  for(let row=0;row<4;row++){
    for(let col=0;col<7;col++){
      const west=x-3.98+col*1.27-(row%2)*.36, south=front-4.07+row;
      box(m,row%2===col%3?"sandstone":"pavement",west+.616,.012,south+.48,1.23,.02,.96);
    }
  }
  const y=1.71,z=front-.065;
  for(const dx of [-2.56,0,2.56]){
    const cx=x+dx;
    box(m,"oldWood",cx,y,z,2.22,1.58,.12);
    box(m,"hanji",cx,y,z-.068,2.035,1.38,.042);
    for(const ox of [-.70,-.36,0,.36,.70]){
      box(m,"timber",cx+ox,y,z-.099,.048,1.39,.049);
    }
    for(const oy of [-.41,.29,.50]){
      box(m,"timber",cx,y+oy,z-.11,2.04,.045,.045);
    }
    box(m,"heartwood",cx,y-.807,z-.034,2.36,.105,.24);
  }
  box(m,"bracket",x,2.68,front-.078,7.78,.13,.15);
  box(m,"lacquer",x,2.78,front-.094,7.86,.075,.18);
  for(const dx of [-3.86,-1.31,1.31,3.86]){
    box(m,"oldWood",x+dx,1.46,front-.034,.16,2.86,.11);
    box(m,"granite",x+dx,.26,front-.063,.25,.43,.17);
  }
  // Glaze trials hang on twine from the gallery beam. Their cool fired finishes
  // form a spot of colour visible from the warm greenware shelves.
  for(const [offset,drop,glaze] of [[-1.35,.40,"jade"],[-1.05,.67,"cobalt"],[-.75,.48,"moonWhite"]]){
    const px=x+offset, top=2.69-drop;
    strut(m,"rackRope",[px,2.72,front-.255],[px,top,front-.255],.019);
    const corners=Array.from({length:14},(_,i)=>{
      const a=i*2*Math.PI/14;
      return [px+.136*Math.cos(a),top-.115+.144*Math.sin(a),front-.256];
    });
    face(m,glaze,corners);face(m,glaze,[...corners].reverse());
  }
}

function wheel(m,b) {
  box(m,"oldWood",b.x,.18,b.z,b.w,.33,b.d);
  pottery(m,b.x,.33,b.z,[[.32,0],[.49,.045,"timber"],[.49,.102,"boards"],[.13,.127,"oldWood"],
    [.094,.27,"bronze"],[.35,.30,"toolIron"],[.39,.34,"slip"]]);
  pottery(m,b.x,.67,b.z,[[.075,0],[.13,.04,"clayBody"],[.168,.174,"clayBody"],
    [.14,.27,"warmClay"],[.148,.29,"clayBody"],[.114,.30,"clayBody"],[.10,.19,"warmClay"]]);
}

function hangingSign(m,x,z) {
  box(m,"oldWood",x,2.81,z,.16,.72,1.52);
  box(m,"dyed",x+.085,2.81,z,.025,.60,1.36);
  // A white slip moon jar floats above a red square potter’s seal.
  const points=[[-.11,-.20],[-.18,-.12],[-.20,.003],[-.16,.12],[-.063,.17],
    [-.063,.205],[.055,.205],[.065,.16],[.15,.115],[.187,.015],[.166,-.12],[.11,-.20]];
  face(m,"moonWhite",points.map(([u,v])=>[x+.103,2.82+v,z+u]));
  box(m,"sealRed",x+.107,2.67,z+.39,.018,.118,.115);
  for(const dz of [-.48,.48])strut(m,"bronze",[x,3.12,z+dz],[x,3.39,z+dz],.033);
}

export function buildGlazeStudio(m,layout,roof) {
  const anchor=name=>layout.blocks.find(b=>b.id==="glaze-"+name);
  for(const name of ["studio-west","studio-south","studio-east-south","studio-east-north","studio-north-west","studio-north-east"]){
    const b=anchor(name);
    box(m,name==="studio-west"?"paleStone":"plaster",b.x,b.h/2,b.z,b.w,b.h,b.d);
    box(m,"smokedStone",b.x,.22,b.z,b.w+.025,.44,b.d+.025);
    box(m,"tile",b.x,b.h+.06,b.z,b.w+.15,.12,b.d+.14);
  }
  const west=-21.26,east=-13.89,south=1.01,north=11.15;
  box(m,"joint",(west+east)/2,-.035,(north+south)/2,east-west,.098,north-south);
  for(let row=0,z=south;z<north;row++,z+=1.04){
    const hi=Math.min(z+1.04,north);
    for(let x=west-(row%2)*.84;x<east;x+=1.68){
      const a=Math.max(x,west)+.016,b=Math.min(x+1.68,east)-.016;
      if(b>a)box(m,row%4===1?"paleStone":"pavement",(a+b)/2,.017,(z+hi)/2,b-a,.015,hi-z-.031);
    }
  }
  // The short stone walk joins the paved north market street at z=7.5.
  const approach={west:-14.02,east:-8.52,south:4.34,north:8.44};
  for(let row=0,z=approach.south;z<approach.north;row++,z+=.91){
    const far=Math.min(z+.91,approach.north);
    for(let x=approach.west-(row%2)*.69;x<approach.east;x+=1.38){
      const a=Math.max(x,approach.west)+.014,b=Math.min(x+1.38,approach.east)-.014;
      if(b>a) box(m,row===0?"granite":"pavement",(a+b)/2,.015,(far+z)/2,b-a,.025,far-z-.020);
    }
  }
  // A shallow work shed shelters the glaze shelf; its open east side faces the firing yard.
  roof(m,-20.04,3.32,7.75,3.36,6.9,1.02);
  const post=anchor("shed-post");
  box(m,"oldWood",post.x,post.h/2,post.z,post.w,post.h,post.d);
  strut(m,"heartwood",[post.x,2.66,post.z],[post.x-.61,3.20,post.z],.098);
  strut(m,"oldWood",[-21.17,2.66,4.44],[-18.54,3.20,4.44],.15);
  box(m,"heartwood",-18.57,3.19,7.60,.22,.21,6.70);
  for(let z=4.50;z<10.71;z+=.5)strut(m,"timber",[-21.36,3.61,z],[-18.42,3.23,z],.072);
  for(const z of [4.20,7.51]){
    box(m,"oldWood",-14,1.55,z,.24,3.1,.22);
    box(m,"granite",-14,.18,z,.35,.36,.34);
  }
  box(m,"heartwood",-14,3.32,5.85,.34,.34,3.79);
  box(m,"tile",-14,3.51,5.85,.50,.10,3.95);
  hangingSign(m,-13.86,5.85);
  const shelf=anchor("display-shelf"); vesselShelf(m,shelf);
  kiln(m,anchor("kiln-base"));wheel(m,anchor("wheel-plinth"));
  dryingRack(m,anchor("drying-rack"));
  courtyardGate(m,layout.doors.find(door=>door.id==="glaze-north-door"),roof);
  galleryCourt(m,layout.blocks.find(block=>block.id==="courtyard-gallery"));
  // Translucent paper panes lighten the workbench wall. The upper transom
  // follows the thin timber lattice found on the street-facing hanok screens.
  box(m,"oldWood",-21.15,2.69,7.77,.11,.91,3.92);
  box(m,"hanji",-21.077,2.69,7.77,.041,.76,3.77);
  for(let z=5.99;z<9.68;z+=.34)box(m,"heartwood",-21.042,2.70,z,.038,.81,.034);
  for(const y of [2.60,2.92])box(m,"heartwood",-21.039,y,7.77,.042,.033,3.80);
  // Small clay test tiles show graded glaze samples on the gallery wall.
  for(let i=0;i<7;i++){
    const z=6.15+i*.48;
    box(m,"heartwood",-21.13,1.94,z,.16,.42,.30);
    box(m,i<2?"moonWhite":i<5?"jade":"cobalt",-21.03,1.91,z,.054,.32,.234);
  }
  box(m,"timber",-20.99,2.22,7.59,.39,.13,3.41);
}

const shadows=[];
function shade(y,points,opacity,color=[53,49,52]) {
  shadows.push({points:points.map(([x,z])=>[x,y,z]),color,opacity});
}
shade(.035,[[-21.23,4.12],[-17.98,4.49],[-17.70,10.97],[-21.20,10.92]],.23);
shade(.037,[[-20.9,2.0],[-18.37,2.0],[-17.95,2.91],[-18.11,4.98],[-20.61,4.75]],.22);
shade(.038,[[-18.45,2.71],[-17.55,2.86],[-17.43,4.07],[-18.41,4.23]],.09,[245,150,78]);
for(const z of [4.20,7.51])shade(.035,[[-14.17,z-.12],[-14.00,z+.13],[-13.29,z-.35],[-13.42,z-.43]],.24);
for(const [z,r] of [[6.7,.36],[7.89,.2],[8.84,.24]]){
  const p=Array.from({length:12},(_,i)=>[-20.04+r*Math.cos(i*Math.PI/6),z+.05+r*.72*Math.sin(i*Math.PI/6)]);
  shade(.974,p,.24);
}
export function glazeLighting(camera) {
  return Math.abs(camera.x+17)<21 && Math.abs(camera.z-6)<19 ? shadows : [];
}
