import {box,mesh} from "./geometry.js";
import {panel} from "./panel.js";

const ink="foInk",iron="flIron",steel="flSteel",rim="flAluminium",ivory="yardWrench";
const green="yardGuard",gold="semRails",stop="yardSensor",copper="yardLead",blue="flGlow";

// The driver can still throw the west points by hand. Follow the double
// gold rail from the evacuation cab to the open branch on this diagram.
function handSwitch(p){
  p.rect(green,0,.945,.435,2.76,1.44);
  p.rect(ink,-.66,1.006,.441,1.136,1.112);
  for(const offset of [-.08,.08]){
    const x=-.66+offset;
    p.brace(gold,x,.56,x,1.436,.046,.448);
    p.brace(ivory,x,.86,x+.354,1.31,.046,.447);
    p.brace(gold,x,1.39,x-offset*.86,1.472,.042,.449);
  }
  for(const y of [.63,.778,1.185,1.324])p.rect(gold,-.66,y,.451,.283,.029);
  p.rect(stop,-.304,1.337,.453,.315,.055);
  p.rect(steel,.69,.978,.442,1.034,.996);
  p.rect(ink,.69,.978,.448,.94,.905);
  p.disk(iron,.69,.88,.453,.334,18);
  p.disk(rim,.69,.88,.459,.27,18);
  p.disk(ink,.69,.88,.464,.204,16);
  p.brace(copper,.69,.88,.374,1.30,.087,.471);
  p.disk(gold,.69,.88,.478,.095,10);
  p.rect(stop,.387,1.288,.477,.285,.105);
  for(const x of [.36,.48,1.01])p.rect(ivory,x,.563,.454,.064,.033);
}

// The machine has sealed the other branch. Its live lens and red cross
// repeat the colours of the interlock and the raised semaphore.
function trackReader(p){
  p.rect(steel,0,.945,.435,2.76,1.44);
  p.rect(ink,0,.96,.44,2.6,1.265);
  for(const s of [-1,1]){
    for(let j=-2;j<=2;j++)p.rect(iron,s*.916,1+j*.184,.445,.565,.127);
    for(const k of [-1,1]){
      p.brace(stop,s*.916-.203,.99-.30*k,s*.916+.203,.99+.30*k,.076,.452);
      p.rect(copper,s*.545,.995+.333*k,.451,.076,.135);
    }
  }
  p.disk(iron,0,1.036,.445,.495,24);
  p.disk(rim,0,1.036,.45,.419,24);
  p.disk(ink,0,1.036,.455,.363,24);
  p.disk(blue,0,1.036,.461,.267,20);
  p.disk(ink,0,1.036,.468,.152,16);
  p.disk(ivory,-.098,1.156,.472,.047,9);
  // The crew joined the two stop circuits below the live eye. The two
  // gold leads follow the same route as the rails on the driver's board.
  for(const s of [-1,1]){
    p.rect(green,s*1.334,.735,.456,.228,.498);
    p.rect(ink,s*1.334,.735,.462,.18,.434);
    p.disk(rim,s*1.334,.82,.468,.074,12);
    p.disk(iron,s*1.334,.82,.474,.042,8);
    p.brace(ivory,s*1.36,.842,s*1.308,.798,.016,.48);
    for(let i=0;i<2;i++){
      const y=.344+i*.104, x=1.38-i*.096;
      p.brace(gold,s*x,.636,s*x,y+.122,.044,.466);
      p.brace(gold,s*x,y+.132,s*(x-.13),y,.044,.465);
      p.rect(copper,s*x,.635,.475,.07,.117);
    }
  }
  for(let i=0;i<2;i++)p.rect(gold,0,.344+i*.104,.467,2.52-i*.192,.044);
  for(const x of [-.792,.792]){
    p.rect(iron,x,.396,.477,.118,.231);
    p.rect(rim,x,.396,.485,.044,.218);
  }
}

// A freestanding fuse post guards the cable entering the south cabinet.
// Broad bands wrap all four sides so the post reads from either ramp.
function fusePost(m){
  box(m,iron,0,.5,0,.82,1,.82);
  m.faces.splice(-2,1); // The full-width footing covers the underside of the post.
  box(m,steel,0,.08,0,1,.16,1);
  box(m,ink,0,.78775,0,1,.0555,1);
  box(m,ink,0,.94525,0,1,.1095,1);
  box(m,stop,0,.853,0,1,.075,1);
  for(const y of [.31,.375,.693])box(m,gold,0,y,0,.88,.027,.88);
  for(const s of [-1,1]){
    const face=panel(m,([x,y,z])=>[s*x,y,s*z],1);
    face.rect(copper,0,.545,.416,.465,.25);
    face.rect(ink,0,.545,.425,.262,.187);
    face.rect(ivory,0,.545,.433,.127,.158);
  }
  return m;
}

export function lockplate(b,index){
  const m=mesh("frontline-screen-"+index);
  if(index===8)return fusePost(m);
  // The common screen transform turns local +Z towards the east siding.
  const side=b.x<0?-1:1;
  const front=panel(m,([x,y,z])=>[side*x/b.d,y/b.h,side*z],1);
  const width=side<0?1:.996;
  box(m,iron,0,.5,0,width,1,.856);
  m.faces.splice(-2,1); // The sill covers the underside of the backing.
  box(m,ink,0,.055,0,1,.11,1);
  box(m,steel,0,.962,0,1,.076,1);
  for(const sign of [-1,1]){
    if(side<0)box(m,rim,sign*.487,.517,0,.026,.82,1);
    else{
      box(m,rim,sign*.487,.517,0,.026,.814,1);
      m.faces.splice(m.faces.length-(sign<0?4:3),1); // Painted end below.
    }
    for(const y of [.287,1.61])front.disk(iron,sign*1.33,y,.45,.029,7);
    const edge=panel(m,([x,y,z])=>[sign*z,y/b.h,-sign*x],1);
    if(side<0){
      edge.rect(ink,0,1.01,.496,.852,1.308);
      for(const y of [.596,.798,1.223,1.425])edge.rect(gold,0,y,.498,.706,.102);
    }else{
      // Tile the entire end in one plane. The outer corners must coincide
      // with the hit box even at a grazing angle from the opposite track.
      let low=.11*b.h,high=low;
      function strip(mat,left,right=left){
        edge.patch(mat,[[-.5,low,.5],[.5,high,.5],[.5,right,.5],[-.5,left,.5]]);
        low=left;
        high=right;
      }
      for(const y of [.344,.448]){
        strip(ink,y-.026);
        strip(gold,y+.026);
      }
      for(const y of [.782,1.114,1.446]){
        strip(ink,y-.144,y+.032);
        strip(stop,y-.032,y+.144);
      }
      strip(ink,.924*b.h);
    }
  }
  if(side<0)handSwitch(front);
  else trackReader(front);
  return m;
}
