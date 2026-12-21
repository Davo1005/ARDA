import {glazes} from "./quillfire.js";
import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

export const rekindlePaint={
  ...glazes,
  rkFeather:{color:"#f2a158"},rkNick:{color:"#ffdc99"},rkEye:{color:"#ffcd72"},
  rkPatina:{color:"#345352"},rkCable:{color:"#ee8d52"},rkJaw:{color:"#88cccc"},
  rkCut:{color:"#241e25"}
};

// Three separately forged quills hinge on a common eye. The rolled edge
// and contrasting shaft distinguish them from either a flame or a hand.
function kilnKey(p){
  for(const [dx,dy] of [[-.43,.54],[-.035,.72],[.42,.59]]){
    const foot=[-.025,-.22],l=Math.hypot(dx,dy),nx=-dy/l,ny=dx/l;
    const vane=(t,w,z)=>[foot[0]+dx*t+nx*w,foot[1]+dy*t+ny*w,z];
    p.patch("rkPatina",[vane(0,0,.1),vane(.47,.109,.1),vane(.82,.104,.1),
      vane(1.09,.037,.1),vane(1.15,0,.1),vane(.83,-.081,.1),vane(.49,-.083,.1)]);
    p.patch("rkFeather",[vane(.04,0,.25),vane(.49,.084,.25),vane(.82,.078,.25),
      vane(1.08,.014,.25),vane(.84,-.057,.25),vane(.51,-.063,.25)]);
    p.patch("rkNick",[vane(.08,-.009,.38),vane(.72,.02,.38),vane(1.015,.008,.38),vane(.74,-.017,.38)]);
    p.patch("rkPatina",[vane(.58,-.068,.45),vane(.68,.006,.45),vane(.63,-.056,.45)]);
  }
  p.brace("rkFeather",-.026,-.21,-.075,-.39,.07,.45);
  p.disk("rkEye",-.075,-.34,.50,.092,10);
  p.disk("rkCut",-.075,-.34,.61,.043,8);
}

// Send the same die outline through the vessel's facet-clipping projection.
export function jarKey(mark){
  const die=mesh("key-die");
  kilnKey(panel(die,p=>p,1));
  for(const f of die.faces){
    const points=f.indices.map(i=>die.vertices[i]);
    mark(f.material,.0006+points[0][2]*.0027,
      points.map(([x,y])=>[-.52+x*.81,-.13+y*1.25]));
  }
}

function strippedCable(p){
  // The six copper strands on either side of the open cutter are disjoint.
  // Leave a strip of bare steel between the two sets of torn ends.
  p.patch("rkPatina",[[-.49,-.28,.10],[-.40,-.42,.10],[.38,-.42,.10],[.49,-.28,.10],[.49,.34,.10],[-.49,.34,.10]]);
  for(const y of [-.17,0,.17]){
    p.brace("rkCable",-.43,y*.85,-.22,y*.85,.056,.24);
    p.brace("rkCable",-.22,y*.85,-.10,y*1.25+.015,.053,.25);
    p.brace("rkCable",.09,y*1.2-.02,.26,y*.53,.055,.25);
    p.brace("rkCable",.26,y*.53,.425,.055+y*.42,.051,.24);
  }
  p.patch("rkJaw",[[-.20,.33,.39],[.19,.33,.39],[.078,.12,.39],[-.067,.015,.39],[-.104,.20,.39]]);
  p.patch("rkJaw",[[-.15,-.365,.39],[.19,-.365,.39],[.054,-.07,.39],[-.073,-.14,.39]]);
  p.brace("rkNick",-.11,.274,.106,.274,.033,.48);
}

export function fitRekindle(truck,bank){
  for(const s of [-1,1]){
    // Stamp both rear panels below the rivet. The jar placard covers the wheel arch.
    kilnKey(panel(truck,([u,v,z])=>[-.426+s*u*.104,.356+v*.16,s*(.4516+z*.0018)],s));
    strippedCable(panel(bank,([u,v,z])=>[.238+s*u*.176,.385+v*.091,s*(.4751+z*.0016)],s));
  }
}

export function stampRack(m){
  // The potters hang a full-sized key behind the empty left straw pad.
  kilnKey(panel(m,([u,v,z])=>[-.94+u*.78,.865+v*.74,-.387+z*.008],1));
}

// The kiln is read from the ramp across the street. A broad ivory rib
// stays between the two copper folds even at the return camera's 1× scale.
// The finer jar die, rack and van retain the original engraving.
function kilnBadge(p){
  p.disk("qfBrass",-.025,.04,0,.623,16);
  p.disk("qfNight",-.025,.04,.098,.571,16);
  for(const [dx,dy] of [[-.43,.54],[-.035,.72],[.42,.59]]){
    const length=Math.hypot(dx,dy);
    const at=(t,w,z)=>[-.025+dx*t-dy*w/length,-.22+dy*t+dx*w/length,z];
    p.patch("rkPatina",[at(0,0,.202),at(.52,.14,.202),at(.84,.14,.202),
      at(1.14,0,.202),at(.83,-.114,.202),at(.48,-.115,.202)]);
    p.patch("rkFeather",[at(.08,0,.31),at(.51,.115,.31),at(.81,.119,.31),
      at(1.09,0,.31),at(.8,-.092,.31),at(.52,-.089,.31)]);
    p.patch("rkNick",[at(.15,-.026,.424),at(.21,.035,.424),
      at(1.013,.033,.424),at(.99,-.032,.424)]);
    p.patch("qfNight",[at(.56,-.097,.537),at(.72,-.026,.537),at(.64,-.112,.537)]);
  }
  p.brace("rkFeather",-.026,-.21,-.075,-.39,.082,.55);
  p.disk("rkEye",-.075,-.34,.66,.113,10);
  p.disk("rkCut",-.075,-.34,.77,.053,8);
}

export function markedKiln(){
  const m=mesh("rekindle-firebox");
  // East-facing tour: model x=-12 is the screen-right kiln. The mark sits
  // on its shoulder, clear of the two existing vents, shutters and roof.
  kilnBadge(panel(m,([u,v,z])=>[-10.04+u*1.42,3.905+v*1.14,.209+z*.09],1));
  m.vertices=m.vertices.map(([u,y,z])=>[43-.88*z,.88*y,-21+.88*u]);
  return m;
}
