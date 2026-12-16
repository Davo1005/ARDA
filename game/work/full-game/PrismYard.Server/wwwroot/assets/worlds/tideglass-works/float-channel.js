import {box,face,mesh,solid} from "../../depot/geometry.js";
import {floatChannelOutline} from "./float-channel-outline.js";

const colours={fcTar:"#5a6865",fcMortar:"#8a978f",fcStone:"#aab1a2",fcCut:"#bbc0ae",fcShade:"#9da99d",
  fcRim:"#74847a",fcRail:"#605d4c",fcNewOak:"#c0a57d",fcOak:"#ac926e",fcOldOak:"#9e896d",
  fcCopper:"#b89868",fcBore:"#645d4e",fcEnamel:"#37595b",fcWhite:"#e4dbc1",
  fcSea:"#66958a",fcAmber:"#bd8055"};
export const floatChannelMaterials=Object.fromEntries(Object.entries(colours).map(([id,color])=>[id,{color}]));

function floor(m,mat,points,y){face(m,mat,points.map(([x,z])=>[x,y,z]));}
function rect(m,mat,x,z,w,d,y){
  floor(m,mat,[[x-w/2,z-d/2],[x-w/2,z+d/2],[x+w/2,z+d/2],[x+w/2,z-d/2]],y);
}
function lens(m,mat,x,z,r,y,sides=12){
  floor(m,mat,Array.from({length:sides},(_,i)=>[x+r*Math.cos(-2*Math.PI*i/sides),z+r*Math.sin(-2*Math.PI*i/sides)]),y);
}

function apron(m){
  // Each bevel drains to the grooves at the perimeter. Both long aisles remain level.
  floor(m,"fcMortar",floatChannelOutline,-.044);
  const center=[-26.17,-21.75];
  const inward=(p,f)=>[center[0]+(p[0]-center[0])*f,center[1]+(p[1]-center[1])*f];
  floor(m,"fcStone",floatChannelOutline.map(p=>inward(p,.976)),-.031);
  for(let i=0;i<floatChannelOutline.length;i++){
    const a=floatChannelOutline[i],b=floatChannelOutline[(i+1)%floatChannelOutline.length];
    const count=Math.ceil(Math.hypot(a[0]-b[0],a[1]-b[1])/1.16);
    const edge=t=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
    for(let k=0;k<count;k++){
      const p=edge((k+.013)/count),q=edge((k+.987)/count);
      floor(m,k%5===1?"fcCut":"fcRim",[p,q,inward(q,.953),inward(p,.953)],-.019);
    }
  }
  // Removable rectangular covers sit over the two chamber drains.
  for(const x of [-29.15,-23.05]){
    for(let i=0;i<4;i++){
      const xx=x+(i-1.5)*.69,z=-22.43;
      rect(m,"fcRim",xx,z,.668,.27,-.017);rect(m,"fcTar",xx,z,.616,.22,-.012);
      for(let j=0;j<6;j++)rect(m,"fcRim",xx+(j-2.5)*.086,z,.035,.205,-.008);
    }
  }
  // The old timber slip is the public approach to the north landing.
  function slabs(a,b,width,n,base){
    const dx=b[0]-a[0],dz=b[1]-a[1],len=Math.hypot(dx,dz),s=width/(2*len);
    const at=(t,j)=>[a[0]+t*dx+dz*s*j,a[1]+t*dz-dx*s*j];
    for(let i=0;i<n;i++)for(let col=0;col<2;col++){
      const lo=(i+.012)/n,hi=(i+.988)/n,j=col-1;
      floor(m,(i+col)%4?"fcStone":"fcCut",[at(lo,j+.008),at(hi,j+.008),at(hi,j+.992),at(lo,j+.992)],base);
    }
  }
  slabs([-13.94,-16],[-23.10,-16.70],1.9,9,-.017);
  slabs([-23.09,-16.70],[-25.84,-17.55],1.84,3,-.010);
  slabs([-26.10,-27.82],[-26.10,-30.94],2.32,4,-.016);
  slabs([-23.24,-25.64],[-21.11,-26.65],1.52,3,-.017);
  // Inlaid instrument colours lead from the viewing apron to the correct chamber.
  for(const [x,mat] of [[-29.15,"fcSea"],[-23.05,"fcAmber"]]){
    rect(m,"fcRim",x,-24.55,1.52,.16,-.015);
    rect(m,mat,x,-24.55,1.40,.088,-.008);
    for(const sign of [-1,1])lens(m,"fcCopper",x+sign*.64,-24.55,.029,-.003,8);
  }
}

function crossing(m,surfaces){
  for(const s of surfaces){
    const {x,width,depth,startY,endY}=s,z0=s.z-depth/2,z1=s.z+depth/2;
    const at=z=>startY+(endY-startY)*(z-z0)/depth;
    function wedge(mat,l,r,a,b,top,lower){
      solid(m,mat,[[l,lower(a),a],[r,lower(a),a],[r,top(a),a],[l,top(a),a],
        [l,lower(b),b],[r,lower(b),b],[r,top(b),b],[l,top(b),b]]);
    }
    // The two fascia stringers extend under the planks right down to each toe.
    for(const side of [-1,1]){
      const edge=x+side*(width/2-.046);
      wedge("fcRail",edge-.041,edge+.041,z0,z1,z=>at(z)-.024,()=>-.091);
    }
    wedge("fcTar",x-width/2+.025,x+width/2-.025,z0,z1,z=>at(z)-.014,z=>at(z)-.044);
    const n=Math.round(depth/.19);
    for(let i=0;i<n;i++){
      const a=z0+depth*(i+.019)/n,b=z0+depth*(i+.981)/n;
      wedge(["fcOak","fcOak","fcOldOak","fcNewOak","fcOak"][(i+(startY?2:0))%5],
        x-width/2,x+width/2,a,b,at,z=>at(z)-.044);
      const mid=(a+b)/2;
      for(const side of [-1,1]){
        const bx=x+side*(width/2-.117);
        const nail=(r,mat,h)=>{
          const pts=Array.from({length:8},(_,k)=>{
            const t=-2*Math.PI*k/8,xx=bx+r*Math.cos(t),zz=mid+r*Math.sin(t);
            return [xx,at(zz)+h,zz];
          });
          face(m,mat,pts);
        };
        nail(.020,"fcBore",.001);nail(.012,"fcCopper",.002);
      }
    }
    if(startY===endY){
      for(const z of [z0+.21,z1-.21]){
        box(m,"fcRail",x,.078,z,width-.058,.156,.22);
      }
    }
  }
}

const glyphs={A:["010","101","111","101","101"],C:["111","100","100","100","111"],
 E:["111","100","110","100","111"],F:["111","100","110","100","100"],H:["101","101","111","101","101"],
 L:["100","100","100","100","111"],N:["1001","1101","1011","1001","1001"],O:["111","101","101","101","111"],T:["111","010","010","010","010"]};
function hallSign(m){
  // Seen from the float hall looking south, the doorway lies to the right of the sign.
  const x=-2.76,y=1.70,z=-9.743,at=(u,v,d)=>[x-u,y+v,z+d];
  const part=(mat,u,v,d,w,h,t)=>box(m,mat,...at(u,v,d),w,h,t);
  part("fcRim",0,0,0,2.00,.84,.120);part("fcCopper",0,0,.070,1.94,.78,.024);part("fcEnamel",0,0,.088,1.88,.72,.021);
  function word(text,v,pitch){
    const letters=[...text].map(c=>glyphs[c]);let left=-.045-(letters.reduce((n,g)=>n+g[0].length+1,0)-1)*pitch/2;
    for(const glyph of letters){
      glyph.forEach((row,i)=>{
        for(const run of row.matchAll(/1+/g)){
          const a=left+run.index*pitch,b=a+run[0].length*pitch,t=v+(2.5-i)*pitch;
          face(m,"fcWhite",[at(a,t,.104),at(b,t,.104),at(b,t-pitch,.104),at(a,t-pitch,.104)]);
        }
      });left+=(glyph[0].length+1)*pitch;
    }
  }
  word("FLOAT",.143,.047);word("CHANNEL",-.140,.039);
  for(const [u,level,mat] of [[-.816,-.032,"fcSea"],[-.676,.103,"fcAmber"]]){
    part("fcWhite",u,.019,.108,.020,.375,.008);
    part(mat,u,level,.114,.118,.042,.008);
  }
  part("fcWhite",.626,.058,.108,.224,.048,.009);
  face(m,"fcWhite",[at(.721,.162,.118),at(.868,.057,.118),at(.721,-.049,.118)]);
}

function groundMarks(m){
  for(const [x,z,yaw] of [[-8.22,-16,-Math.PI/2],[-17.48,-16.28,-1.66],[-24.64,-17.14,-2.04]]){
    const p=(u,v)=>[x+u*Math.cos(yaw)+v*Math.sin(yaw),z-u*Math.sin(yaw)+v*Math.cos(yaw)];
    lens(m,"fcRim",x,z,.395,.004,20);lens(m,"fcEnamel",x,z,.348,.009,20);
    floor(m,"fcWhite",[p(-.033,-.201),p(-.033,.060),p(.033,.060),p(.033,-.201)],.013);
    floor(m,"fcWhite",[p(-.119,.041),p(0,.214),p(.119,.041)],.014);
  }
}

export function buildFloatChannel(plan){
  const m=mesh("tideglass-float-channel");
  apron(m);crossing(m,plan.walkSurfaces);hallSign(m);groundMarks(m);
  return m;
}
