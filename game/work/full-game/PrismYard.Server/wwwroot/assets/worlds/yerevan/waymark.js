import {platformInlay} from "./platform-inlay.js";
import {mesh,instance,box} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};

const iron="flSteel",brass="ffBrass",copper="flCopper";

// Two continuous end strips meet the corners of each case above the
// porters' badges. Use actual case dimensions even on the narrow clock.
function bind(m,b,width){
  for(const side of [-1,1]){
    box(m,iron,b.x+side*(b.w-width)/2,1.21,b.z,width,.006,b.d);
  }
}

const ink="flRubber",green="clock-deepgreen",ivory="ffIvory",lacquer="clock-lacquer",
  orange="flLamp",blue="flGlow",shadow="flGlass",wool="clock-jade";

// The porter and the passenger are painted on opposite ends of cases.
// Coordinates are millimetres from the badge centre, right as seen on foot.
// Each fold stays behind the end strip, including on the little clock.
function badge(m,b,side,paint){
  const inset=b.w*.00575;
  const p=panel(m,([x,y,l])=>[b.x+side*(b.w/2-inset+l*.00017),.894+y*.001,b.z+side*x*.001],-1);
  const cut=(mat,l,a,h)=>{
    const d=34;
    p.patch(mat,[[-a+d,-h],[a-d,-h],[a,-h+d],[a,h-d],[a-d,h],[-a+d,h],[-a,h-d],[-a,-h+d]]
      .map(([x,y])=>[x,y,l]));
  };
  cut(ink,0,211,255);
  cut(copper,1,205,249);
  cut(brass,2,197,241);
  cut(green,3,190,234);
  for(const i of [-1,1])for(const j of [-1,1]){
    const x=i*163,y=j*207;
    p.disk(ink,x,y,4,12,8);
    p.disk(brass,x,y,5,9,8);
    p.brace(copper,x-6,y-3,x+6,y+3,4,6);
  }
  paint(p);
}

function stitch(p,mat,l,w,points){
  for(let i=1;i<points.length;i++)p.brace(mat,...points[i-1],...points[i],w,l);
}

function needle(p){
  const lid=[[0,112],[86,78],[161,0],[86,-78],[0,-112],[-86,-78],[-161,0],[-86,78]];
  p.patch(ink,lid.map(([x,y])=>[x,y,4]));
  for(const i of [-1,1]){
    stitch(p,blue,5,9,[[-151,0],[-80,69*i],[0,102*i],[80,69*i],[151,0]]);
    for(let j=0;j<4;j++)p.rect(iron,i*(72+j*22),i*145,5,12,26);
  }
  p.disk(blue,0,0,6,79,20);
  p.disk(shadow,0,0,7,57,18);
  p.disk(ink,0,0,8,43,16);
  p.disk(ivory,-21,21,9,13,10);
  const loop=[[-148,-46],[-161,-92],[-130,-121],[-88,-133],[-57,-172],
    [0,-206],[80,-190],[134,-133],[142,-78]];
  p.disk(brass,142,-78,8,10,8);
  stitch(p,brass,10,12,loop);
  stitch(p,ivory,11,3,loop);
  p.patch(ink,[[-135,-111,11],[-98,-148,11],[166,179,11]]);
  p.patch(ivory,[[-126,-109,12],[-103,-131,12],[156,166,12]]);
  p.disk(ivory,-118,-124,13,18,10);
  p.disk(ink,-118,-124,14,10,10);
  p.brace(brass,-118,-124,-88,-133,9,15);
}

function peaks(p){
  stitch(p,brass,4,12,[[-152,63],[-69,179],[-24,127]]);
  stitch(p,brass,4,12,[[-47,103],[32,201],[148,67]]);
  p.patch(ivory,[[2,167,5],[32,204,5],[64,167,5]]);
  p.patch(ivory,[[-92,149,5],[-69,180,5],[-42,149,5]]);
}

// The two pale bands and the fringe survive the change of hands.
function scarf(p){
  p.patch(lacquer,[[-88,-23,15],[-73,-85,15],[83,-78,15],[88,-32,15]]);
  p.brace(orange,-77,-37,82,-45,13,16);
  p.brace(brass,-67,-66,62,-65,6,17);
  p.brace(lacquer,41,-58,103,-170,58,16);
  p.brace(copper,43,-60,100,-168,30,17);
  p.brace(orange,63,-59,119,-163,11,17);
  for(const [x,y] of [[81,-132],[92,-152]])p.brace(ivory,x-24,y-13,x+24,y+13,12,18);
  for(let i=-2;i<=2;i++)p.brace(ivory,103+i*11,-168+i*6,113+i*11,-188+i*6,5,19);
}

function portrait(p,porter){
  if(porter)peaks(p);
  else{
    // A loop of the same thread runs around the passenger's travelling hood.
    p.disk(ink,0,31,4,118,18);
    p.disk(wool,0,31,5,110,18);
    stitch(p,brass,6,8,[[-139,4],[-135,95],[-72,165],[3,178],[94,146],[138,73],[133,-31]]);
  }
  p.patch(ink,[[-135,-169,7],[-116,-87,7],[-7,-33,7],[116,-87,7],[135,-169,7]]);
  p.patch(porter?shadow:wool,[[-122,-160,8],[-106,-98,8],[-5,-49,8],[108,-98,8],[122,-160,8]]);
  for(const y of [-104,-140])p.disk(brass,-18,y,9,9,8);
  p.disk(ink,0,29,8,86,16);
  p.disk(ivory,0,18,9,68,16);
  for(const x of [-30,30])p.disk(ink,x,21,10,8,8);
  stitch(p,copper,10,7,[[-16,-9],[0,-15],[16,-9]]);
  if(porter){
    p.patch(ink,[[-105,103,10],[0,135,10],[105,103,10],[78,47,10],[-78,47,10]]);
    p.brace(brass,-86,69,86,69,12,11);
    p.disk(brass,0,97,11,17,10);
    p.disk(ivory,0,98,12,9,8);
    p.brace(iron,-72,49,86,49,11,12);
    p.brace(brass,-97,-107,-51,-85,11,10);
  }else{
    p.patch(copper,[[-65,40,10],[-28,99,10],[18,85,10],[-9,51,10]]);
    p.patch(copper,[[7,86,10],[43,72,10],[71,22,10],[43,37,10]]);
    p.brace(lacquer,-134,-34,-72,-136,23,11);
    p.rect(brass,-87,-112,12,32,27);
  }
  scarf(p);
}

function refuge(p){
  peaks(p);
  p.disk(ink,0,2,6,137,20);
  p.rect(ink,0,-91,6,274,180);
  p.band(copper,0,2,143,117,7,8,20);
  p.rect(ink,0,-94,9,294,186);
  for(const i of [-1,1]){
    p.rect(copper,i*130,-82,10,26,165);
    p.rect(brass,i*130,-15,11,44,16);
    p.rect(brass,i*130,-165,11,47,25);
  }
  // The mother holds the child's hand. Both scarves have a double hem.
  for(const [x,y,r] of [[-47,-3,34],[47,-55,26]]){
    const l=x===-47?-1:1;
    p.disk(copper,x,y+4,11,r+5,12);
    p.disk(ivory,x,y-5,12,r-3,12);
    p.brace(wool,x,y-r-7,x,-154,r*1.7,12);
    p.rect(lacquer,x,y-r-18,13,r*2,24);
    p.rect(orange,x,y-r-10,14,r*2,11);
    p.brace(lacquer,x+l*18,y-r-12,x+l*41,y-r-64,18,14);
    for(const i of [0,1])p.brace(ivory,x+l*(27+i*4),y-r-48-i*9,x+l*(43+i*4),y-r-41-i*9,4,15);
  }
  p.brace(ivory,-23,-76,7,-116,12,13);
  p.brace(ivory,7,-116,36,-101,11,13);
  p.disk(brass,5,-114,14,9,8);
  p.rect(brass,0,-184,16,321,12);
  // A four-point beacon, one long vertical ray above each half of the door.
  for(const sign of [-1,1]){
    p.patch(brass,[[-24,116,14],[0,116+sign*79,14],[24,116,14]]);
    p.patch(ivory,[[-64,116,15],[0,116+sign*21,15],[64,116,15]]);
  }
  p.disk(orange,0,116,16,9,8);
}

export function withWaymarks(scene){
  const m=mesh("rosevault-waymark");
  m.decoration=true;
  const {2:platform,4:luggage,8:points,9:clock}=lines.yerevan.cover;
  bind(m,clock,.018);
  bind(m,platform,.04);
  bind(m,luggage,.022);
  bind(m,points,.02);
  // A taller hinge protects the platform case at the foot of the ramp.
  box(m,copper,platform.x+platform.w/2-.016,1.5435,platform.z-platform.d/2+.05,.032,.093,.10);
  badge(m,clock,1,needle);
  badge(m,platform,-1,p=>portrait(p,true));
  badge(m,luggage,1,p=>portrait(p,false));
  badge(m,points,-1,refuge);
  const guide=platformInlay(points);
  return {...scene,meshes:[...scene.meshes,m,guide],
    instances:[...scene.instances,instance(m.id,0,0,0),instance(guide.id,0,0,0)]};
}
