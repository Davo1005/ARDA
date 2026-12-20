import {mesh,face} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// Carry the enamel over the existing 48 facets, following the changes in
// slope of the thrown clay. The two old clay cords sit above the picture.
// World heights and radii in mm match the finished karas profile.
const bands=[[560,420],[810,540],[1010,610],[1180,650],[1320,660],[1500,610]];
const step=2*Math.PI/48,centre=Math.atan2(-2.08,3.15),pitch=step*626;
const ink="waitingSeam",night="karasBlue",jade="waitingEnamel",sea="flGlow",mint="ffJaw";
const gold="ffBrass",light="ffIvory",red="clock-vermilion",rust="karasBand";

function cut(poly,axis,bound,side){
  const out=[];
  let prev=poly.at(-1);
  for(const pt of poly){
    const i=side*(prev[axis]-bound),j=side*(pt[axis]-bound);
    if(i*j<0){
      const t=i/(i-j),q=prev.map((v,k)=>v+(pt[k]-v)*t);
      q[axis]=bound;
      out.push(q);
    }
    if(j>=0)out.push(pt);
    prev=pt;
  }
  return out;
}

function glaze(pattern,fired){
  const m=mesh("claywing-fired");
  m.decoration=true;
  const base=centre/step;
  for(const {indices,material} of pattern.faces){
    const poly=indices.map(i=>{
      const [u,v,d]=pattern.vertices[i];
      return [base+u/pitch,1010+v,d];
    });
    const wide=poly.map(p=>p[0]),last=Math.ceil(Math.max(...wide));
    for(let i=Math.floor(Math.min(...wide));i<last;i++){
      const strip=cut(cut(poly,0,i,1),0,i+1,-1);
      const ax=Math.cos(i*step),az=Math.sin(i*step),bx=Math.cos((i+1)*step),bz=Math.sin((i+1)*step);
      for(let j=1;j<bands.length;j++){
        const [y,r]=bands[j-1],[high,rim]=bands[j];
        const cell=cut(cut(strip,1,y,1),1,high,-1);
        if(cell.length<3)continue;
        face(m,material,cell.map(([u,v,d])=>{
          const t=u-i,radius=(r+(rim-r)*(v-y)/(high-y)+.29+d*.065)*.001;
          return [fired.x+radius*((1-t)*ax+t*bx),v*.001,
            fired.z+radius*((1-t)*az+t*bz)];
        }));
      }
    }
  }
  return [m];
}

function bird({patch,disk,brace}){
  // Pinion's raised crest, double-striped scarf, star-shaped winding pin.
  for(let i=0;i<3;i++){
    const end=15-i*60;
    patch(i===1?red:ink,5+i,[66,12],[314,end],[276,end-44],[56,-50]);
    brace(i===1?gold:sea,119,-24,282,end-16,14,9);
  }
  patch(ink,10,[-159,93],[128,47],[226,-32],[39,-126],[-122,-96],[-168,-21]);
  patch(sea,11,[-148,76],[109,38],[199,-29],[34,-109],[-114,-88],[-151,-18]);
  patch(gold,12,[-149,21],[105,-72],[32,-109],[-109,-87],[-145,-22]);
  patch(light,13,[-140,12],[-33,-78],[-96,-72]);
  for(const x of [-48,32]){
    brace(gold,x,-90,x-12,-155,14,14);
    brace(light,x-42,-155,x-4,-155,14,15);
  }
  for(let i=0;i<6;i++){
    const a=.088+i*.155,c=Math.cos(a),s=Math.sin(a),n=300+19*Math.sin(i*.8);
    const tip=(l,w)=>[-21+l*c-s*w,16+l*s+c*w];
    patch(ink,12+i*3,tip(0,0),tip(.62*n,-36),tip(n+9,0),tip(.63*n,40));
    patch([jade,sea,mint][i%3],13+i*3,tip(10,0),tip(.62*n,-28),tip(n-7,0),tip(.63*n,31));
    patch(gold,14+i*3,tip(n*.66,-11),tip(n-7,0),tip(n*.70,6));
  }
  disk(ink,-22,12,30,67,16);
  disk(gold,-22,12,31,55,16);
  disk(rust,-22,12,32,42,16);
  for(const k of [-1,1]){
    patch(light,33,[-22,12+k*37],[-36,12],[-8,12]);
    patch(gold,34,[-22+k*39,12],[-22,-1],[-22,25]);
  }
  patch(gold,6,[-173,157],[-96,269],[-102,150]);
  patch(red,7,[-158,164],[-103,245],[-112,158]);
  disk(ink,-144,117,14,91,20);
  disk(sea,-144,117,15,80,20);
  patch(jade,16,[-219,131],[-84,102],[-132,37],[-180,49]);
  patch(gold,17,[-212,137],[-312,92],[-204,73]);
  patch(light,18,[-213,129],[-303,95],[-211,99]);
  disk(red,-121,88,17,20);
  disk(light,-172,131,18,39,16);
  disk(ink,-177,132,19,27,14);
  disk(light,-187,143,20,10,8);
  brace(red,-178,55,-73,29,37,22);
  for(const x of [-110,-90])brace(light,x,14,x-8,56,10,23);
}

function protection({patch,brace,disk,rect}){
  // Fingertips turned to the lens, the other palm carrying the bird.
  patch(jade,2,[-534,-284],[-389,-250],[-242,-356],[-458,-376]);
  patch(red,3,[-385,-251],[-261,-193],[-167,-288],[-259,-365]);
  patch(light,4,[-314,-229],[-146,-162],[125,-160],[98,-218],[-166,-314],[-221,-318]);
  patch(gold,5,[-302,-240],[-145,-183],[79,-198],[-151,-296],[-236,-296]);
  patch(light,6,[-272,-228],[-199,-120],[-135,-82],[-110,-108],[-142,-163]);
  for(let i=0;i<3;i++)brace(rust,-34-i*43,-189-i*27,102-i*68,-187-i*32,7,7);
  brace(ink,-310,-216,-208,-323,34,8);
  brace(gold,-310,-216,-208,-323,16,9);
  patch(jade,2,[-418,-300],[-450,-94],[-337,-104],[-272,-258]);
  patch(gold,4,[-446,-122],[-453,48],[-344,93],[-310,66],[-346,-124]);
  for(let i=0;i<4;i++){
    const x=-440+i*30,y=184-Math.abs(i-1)*23;
    brace(light,x,41,x-19,y,25,5);
    disk(light,x-19,y,6,12,8);
  }
  patch(light,6,[-369,8],[-294,53],[-279,28],[-336,-46]);
  brace(red,-458,-107,-330,-107,40,7);
  brace(light,-451,-108,-339,-108,10,8);
  // Inspection slit and a broken beam.
  patch(ink,3,[-841,82],[-720,221],[-623,221],[-519,82],[-626,-31],[-728,-31]);
  patch(red,4,[-809,88],[-683,177],[-550,88],[-674,11]);
  disk(ink,-676,87,5,62,16);
  disk(gold,-676,87,6,33,12);
  disk(light,-686,99,7,12);
  brace(red,-560,87,-475,87,18,6);
  brace(gold,-560,87,-475,87,7,7);
  for(let i=-1;i<=1;i++)brace(light,-491,87+i*26,-520,87+i*57,10,7);
  for(const side of [-1,1])for(let i=-2;i<=2;i++)rect(ink,-678+39*i,93+side*(139-14*Math.abs(i)),3,18,44);
}

export function firedWing(fired={x:-45.75,z:57.68}){
  const draft=mesh("pattern"),p=panel(draft,q=>q,-1);
  const paint={...p,patch:(c,d,...points)=>p.patch(c,points.map(([x,y])=>[x,y,d]))};
  p.disk(night,0,0,0,327,34);
  p.disk(ink,0,0,1,300,32);
  for(const [x,y,l] of [[240,200,34],[398,129,52],[345,-54,23],[129,-265,35],[-274,207,27]]){
    paint.patch(light,2,[x,y+l],[x-8,y],[x,y-l],[x+8,y]);
    paint.patch(gold,3,[x+l,y],[x,y+8],[x-l,y],[x,y-8]);
  }
  // The clock's winding key rests beside the rescue scene.
  p.brace(ink,355,-169,552,16,53,1);
  p.brace(gold,347,-177,552,16,29,2);
  for(const x of [372,415])p.brace(gold,x,x-524,x+42,x-566,24,3);
  p.disk(ink,558,23,4,92,16);
  p.disk(gold,558,23,5,76,16);
  p.disk(night,558,23,6,58,16);
  for(const s of [-1,1]){
    paint.patch(light,7,[558,23+56*s],[538,23],[578,23]);
    paint.patch(gold,8,[558+56*s,23],[558,43],[558,3]);
  }
  protection(paint);
  bird(paint);
  return glaze(draft,fired);
}
