import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import plan from "../../maps/gyumri.json" with {type:"json"};

// On the bare ends of the gatehouse, follow the thread from bowl to key.
// Both arrows turn into the lane at its southern corner. The destination
// changes sides on the way back. Leave the glass, lintels and sill untouched.
function plaque(wall,side){
  const m=mesh(side>0?"thread-yard":"thread-ramp");
  m.decoration=true;
  const end=wall.x+side*wall.w/2;
  const p=panel(m,([u,v,d])=>[end+side*d*.001,1.81+v,-18.54+side*u],-side);
  const gold="eastwindHoney",ivory="eastwindIvory",copper="rkFeather",ink="eastwindEnamel";
  const rim=(mat,w,h,d)=>{
    const a=w-.12,b=h-.12;
    p.patch(mat,[[-w,-b,d],[-a,-h,d],[a,-h,d],[w,-b,d],[w,b,d],[a,h,d],[-a,h,d],[-w,b,d]]);
  };
  rim(gold,1.04,.52,1.5);
  rim(ink,1,.48,2.7);

  // Three pressed copper vanes and an ivory spine on a pierced eye.
  for(const [x,y] of [[-.947,.21],[-.613,.385],[-.296,.21]]){
    const dx=x+.61,dy=y+.205,n=Math.hypot(dx,dy);
    const vane=(t,w,d)=>[-.61+dx*t-w*dy/n,-.205+dy*t+w*dx/n,d];
    p.patch(copper,[vane(.03,0,4),vane(.62,-.076,4),vane(.84,-.055,4),
      vane(1,0,4),vane(.68,.094,4)]);
    p.patch(ivory,[vane(.05,0,5),vane(.68,-.032,5),vane(.91,0,5),vane(.58,.019,5)]);
  }
  p.disk(gold,-.61,-.24,5.5,.103,8);
  p.disk(ink,-.61,-.24,6.6,.042,6);

  // The same gold foot, cream lip and two-colour flame as the ramp tile.
  p.patch(gold,[[.293,-.043,4],[.913,-.043,4],[.808,-.214,4],[.59,-.263,4],[.396,-.212,4]]);
  p.rect(ivory,.603,-.028,5,.679,.064);
  p.rect(gold,.603,-.293,4,.273,.053);
  p.patch("eastwindFault",[[.415,.055,4],[.455,.22,4],[.706,.36,4],[.556,.075,4]]);
  p.patch(ivory,[[.572,.04,5],[.697,.224,5],[.926,.272,5],[.746,.119,5]]);

  // Three short stitches identify the potters' mend in either direction.
  for(const u of [-.167,0,.167])p.brace(copper,u-.046,-.276,u+.046,-.184,.052,4);
  p.rect(ivory,side*.074,.068,4,.255,.065);
  p.patch(ivory,[[-side*.218,.068,4],[-side*.028,-.059,4],[-side*.028,.195,4]]);
  return m;
}

export function threadSign(){
  const wall=plan.blocks.find(b=>b.id==="gate-south");
  return [plaque(wall,1),plaque(wall,-1)];
}
