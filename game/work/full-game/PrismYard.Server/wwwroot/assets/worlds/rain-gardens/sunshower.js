import {mesh,face,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink=[23,25,55],blue=[30,135,176],aqua=[79,215,220],ice=[177,248,232];
const amber=[255,161,41],light=[255,249,193],rust=[209,65,41],gold=[255,209,62];
const tau=2*Math.PI;
const smooth=t=>t<=0?0:t>=1?1:t*t*(3-2*t);
const last=new WeakMap();

// Number the blossoms from the north aisle, where positive map X is on the left.
// Keep the head positions in sync with the fully grown nursery.
export function flowerHead(i,clock,growth){
  const sway=Math.sin(clock*3+i*1.37);
  return [i*.416+.033*i+.027*sway,1.98+.168+growth*(.316-.081*Math.abs(i))+.024*sway];
}

function blossom(slot){
  const [x,y]=flowerHead(2-slot,4.4,1);
  return [-5.5+x,y,11.237];
}

export function flowerAt(view,magnified,canvas,point){
  // Pick in CSS pixels so high-density and software canvases share the same targets.
  const rect=canvas.getBoundingClientRect();
  const x=point.clientX-rect.left-rect.width/2,y=point.clientY-rect.top-rect.height/2;
  const focal=Math.min(.77*rect.width,1.25*rect.height)*(magnified?2:1);
  const c=Math.cos(view.yaw),s=Math.sin(view.yaw);
  let nearest=Infinity,slot=-1;
  for(let i=0;i<5;i++){
    const [a,b,z]=blossom(i),dx=a-view.x,dz=z-view.z;
    const depth=dx*s+dz*c;
    if(depth<=0)continue;
    const scale=focal/depth;
    const u=x-(dx*c-dz*s)*scale;
    const v=y-(view.y+1.33-b)*scale;
    const distance=Math.hypot(u,v);
    if(distance<nearest && distance<Math.max(22,.22*scale)){
      nearest=distance;
      slot=i;
    }
  }
  return slot;
}

// Raised brass numerals and a light under each visited flower.
function label(p,index,lit){
  const x=(2-index)*.416,y=1.918;
  p.rect(ink,x,y,.139,.171,.148);
  p.rect(lit?amber:blue,x,y,.145,.148,.126);
  p.rect(lit?light:ink,x,y,.15,.129,.11);
  const bars=["bc","abdeg","abcdg","bcfg","acdfg"][index];
  for(const [i,at] of ["a","g","d"].entries())
    if(bars.includes(at))p.rect(lit?ink:light,x,y+(1-i)*.039,.156,.053,.014);
  for(const [i,at] of ["b","c","f","e"].entries())
    if(bars.includes(at))p.rect(lit?ink:light,x+(i<2?-.023:.023),y+(i%2?-.02:.02),.156,.015,.046);
}

const fore=[[.012,.013],[.039,.106],[.087,.188],[.152,.226],[.186,.21],[.202,.148],[.155,.083],[.082,.031]];
const hind=[[.012,.016],[.063,.114],[.03,.157],[-.025,.18],[-.077,.174],[-.103,.139],[-.155,.149],[-.094,.097],[-.084,.058]];

export function butterfly(m,place,t,flying){
  // Two hinged pairs of wings. Each membrane folds along a raised vein.
  const beat=.48+(flying?.85:.45)*Math.sin(t*(flying?37:14));
  for(const side of [-1,1]){
    const wing=(a,b,d=0)=>{
      const angle=beat-.17*b-.28*a;
      return place(side*(.007+Math.cos(angle)*b),a,Math.sin(angle)*b+d);
    };
    for(const shape of [hind,fore]){
      const project=(point,k,d=0)=>wing(point[0]*k,point[1]*k,d);
      for(let i=1;i<shape.length-1;i++){
        const a=shape[i],b=shape[i+1];
        const fill=(tone,inner,outer,edge)=>face(m,tone,
          [project(a,inner,edge),project(b,inner,edge),project(b,outer,edge),project(a,outer,edge)]);
        fill(ink,.06,1,0);
        fill(i%3===0?blue:aqua,.16,.72,.003);
        fill(shape===hind?amber:ice,.69,.8,.004);
        strut(m,ink,wing(.01,.015,.005),project(b,.82,.005),.0043);
        const pin=wing((a[0]+b[0])*.448,(a[1]+b[1])*.448,.006);
        const r=.006;
        face(m,light,[[pin[0]-r,pin[1],pin[2]],[pin[0],pin[1]-r,pin[2]],
          [pin[0]+r,pin[1],pin[2]],[pin[0],pin[1]+r,pin[2]]]);
      }
    }
    const spot=panel(m,([u,v,d])=>wing(-.041+v,.103+u,d),1);
    for(const [i,tone] of [ink,rust,gold,ink,ice].entries())
      spot.disk(tone,i===4?.007:0,i===4?.006:0,.009+i*.002,.038-i*.0078,12);
    strut(m,ink,place(0,.055,.015),place(.043*side,.119,.021),.0044);
    strut(m,ink,place(.043*side,.119,.021),place(.055*side,.126,.025),.008);
    for(let j=-1;j<=1;j++){
      const knee=place(.029*side,.017*j,-.014);
      strut(m,ink,place(0,.013*j,.018),knee,.003);
      strut(m,ink,knee,place(.041*side,.031*j,-.049),.003);
    }
  }
  strut(m,ink,place(0,-.089,.012),place(0,.054,.016),.022);
  strut(m,ink,place(0,-.018,.018),place(0,.058,.018),.037);
  strut(m,amber,place(0,-.055,.029),place(0,.01,.039),.009);
  strut(m,ink,place(0,.061,.017),place(0,.04,-.059),.003);
}

function visit(m,queue,clock){
  const panelFace=panel(m,([x,y,d])=>[-5.5+x,y,11.16+d],1);
  for(let i=0;i<5;i++){
    const stop=queue.find(mark=>mark.slot===i);
    const age=stop?clock-stop.at:-1;
    const lit=age>=.68;
    label(panelFace,i,lit);
    if(!lit)continue;
    const [x,y]=blossom(i);
    panelFace.disk(light,x+5.5,y,.099,.058,14);
    panelFace.disk(amber,x+5.5,y,.103,.041,14);
    const end=queue.length===3 && clock>=queue[2].at+.68;
    const pulse=end?clock-queue[2].at-.68:age-.68;
    for(let j=0;j<8;j++){
      const a=j*tau/8+.24;
      const r=.112+.075*Math.sin(Math.min(1,pulse)*Math.PI)+(end?.083:0);
      const u=x+5.5+r*Math.cos(a),v=y+r*Math.sin(a);
      panelFace.disk(j%2?light:gold,u,v,.117,end?.019:.012,5);
    }
  }
  const route=queue.filter(step=>step.at<=clock);
  const target=route.at(-1),previous=route.at(-2);
  const start=previous?blossom(previous.slot):[-4.45,2.63,11.31];
  const goal=target?blossom(target.slot):start;
  const age=target?clock-target.at:clock;
  const k=target?smooth(age/.72):0;
  const lift=target?Math.sin(Math.PI*k):0;
  const hover=target?0:.028*Math.sin(clock*3);
  const x=start[0]+(goal[0]-start[0])*k;
  const y=start[1]+(goal[1]-start[1])*k+.26*lift+hover;
  const z=start[2]+(goal[2]-start[2])*k+.07+.235*lift;
  const roll=-Math.sign(goal[0]-start[0])*lift*.78-.19;
  const place=(a,b,d)=>[x+a*Math.cos(roll)-b*Math.sin(roll),y+b*Math.cos(roll)+a*Math.sin(roll)-.032,z+d];
  butterfly(m,place,clock,lift>.03);
}

export function pollinationFaces(canvas,{pollen,elapsed,still}){
  const lastStop=pollen.at(-1);
  const duration=(lastStop?.at??0)+(pollen.length===3?1.76:1.26);
  const tick=Math.min(Math.round(duration*36),Math.max(0,Math.round(elapsed*.036)));
  const frame=still?Math.round(duration*36):tick;
  const prior=last.get(canvas);
  if(prior?.queue===pollen && prior.frame===frame)return prior.faces;
  const m=mesh("sunshower");
  visit(m,pollen,frame/36);
  const faces=m.faces.map(({material,indices})=>({color:material,points:indices.map(i=>m.vertices[i])}));
  last.set(canvas,{queue:pollen,frame,faces});
  return faces;
}
